import AppKit
import CoreGraphics
import Foundation
import ImageIO
import UniformTypeIdentifiers

let arguments = CommandLine.arguments
guard arguments.count == 2 else {
    fatalError("usage: swift tests/test_compose.swift <compose-binary>")
}
let binary = arguments[1]
let temporary = FileManager.default.temporaryDirectory
    .appendingPathComponent("fppc-tests-\(UUID().uuidString)")
try FileManager.default.createDirectory(at: temporary, withIntermediateDirectories: true)

enum TestError: Error {
    case failed(String)
}

func require(_ condition: @autoclosure () -> Bool, _ message: String) throws {
    if !condition() { throw TestError.failed(message) }
}

func solidImage(width: Int, height: Int, red: CGFloat, green: CGFloat, blue: CGFloat) throws -> CGImage {
    guard let context = CGContext(
        data: nil,
        width: width,
        height: height,
        bitsPerComponent: 8,
        bytesPerRow: 0,
        space: CGColorSpaceCreateDeviceRGB(),
        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
    ) else { throw TestError.failed("cannot create fixture context") }
    context.setFillColor(red: red, green: green, blue: blue, alpha: 1)
    context.fill(CGRect(x: 0, y: 0, width: width, height: height))
    guard let image = context.makeImage() else {
        throw TestError.failed("cannot create fixture image")
    }
    return image
}

func writePNG(_ image: CGImage, to url: URL) throws {
    guard let destination = CGImageDestinationCreateWithURL(
        url as CFURL, UTType.png.identifier as CFString, 1, nil
    ) else { throw TestError.failed("cannot create fixture destination") }
    CGImageDestinationAddImage(destination, image, nil)
    guard CGImageDestinationFinalize(destination) else {
        throw TestError.failed("cannot write fixture")
    }
}

func runCompose(original: URL, generated: URL, layout: String, output: URL) throws {
    let process = Process()
    process.executableURL = URL(fileURLWithPath: binary)
    process.arguments = [
        "--original", original.path,
        "--generated", generated.path,
        "--layout", layout,
        "--output", output.path
    ]
    let errors = Pipe()
    process.standardError = errors
    try process.run()
    process.waitUntilExit()
    if process.terminationStatus != 0 {
        let data = errors.fileHandleForReading.readDataToEndOfFile()
        let message = String(data: data, encoding: .utf8) ?? "unknown error"
        throw TestError.failed("compose failed: \(message)")
    }
}

func loadPNG(_ url: URL) throws -> CGImage {
    guard let source = CGImageSourceCreateWithURL(url as CFURL, nil),
          let image = CGImageSourceCreateImageAtIndex(source, 0, nil) else {
        throw TestError.failed("cannot read \(url.path)")
    }
    return image
}

func pixel(_ image: CGImage, x: Int, y: Int) throws -> (Int, Int, Int) {
    var bytes = [UInt8](repeating: 0, count: image.width * image.height * 4)
    guard let context = CGContext(
        data: &bytes,
        width: image.width,
        height: image.height,
        bitsPerComponent: 8,
        bytesPerRow: image.width * 4,
        space: CGColorSpaceCreateDeviceRGB(),
        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
    ) else { throw TestError.failed("cannot create sampling context") }
    context.draw(image, in: CGRect(x: 0, y: 0, width: image.width, height: image.height))
    let offset = ((image.height - 1 - y) * image.width + x) * 4
    return (Int(bytes[offset]), Int(bytes[offset + 1]), Int(bytes[offset + 2]))
}

func expectPixel(
    _ image: CGImage,
    x: Int,
    y: Int,
    _ expected: (Int, Int, Int),
    _ label: String
) throws {
    let actual = try pixel(image, x: x, y: y)
    let channels = [abs(actual.0 - expected.0), abs(actual.1 - expected.1), abs(actual.2 - expected.2)]
    try require(channels.allSatisfy { $0 <= 2 }, "\(label): expected \(expected), got \(actual)")
}

do {
    let originalURL = temporary.appendingPathComponent("original.png")
    let generatedURL = temporary.appendingPathComponent("generated.png")
    let original = try solidImage(width: 200, height: 100, red: 220.0 / 255, green: 40.0 / 255, blue: 50.0 / 255)
    let generated = try solidImage(width: 300, height: 400, red: 20.0 / 255, green: 80.0 / 255, blue: 220.0 / 255)
    try writePNG(original, to: originalURL)
    try writePNG(generated, to: generatedURL)

    let margin = 16
    let width = 300
    let height = 400
    let red = (220, 40, 50)
    let blue = (20, 80, 220)
    let cream = (247, 242, 232)

    let horizontalURL = temporary.appendingPathComponent("horizontal.png")
    try runCompose(original: originalURL, generated: generatedURL, layout: "horizontal", output: horizontalURL)
    let horizontal = try loadPNG(horizontalURL)
    try require(horizontal.width == 648 && horizontal.height == 432, "horizontal canvas dimensions")
    try expectPixel(horizontal, x: margin + width / 2, y: margin + height / 2, red, "original left")
    try expectPixel(horizontal, x: margin + width + margin + width / 2, y: margin + height / 2, blue, "generated right")
    try expectPixel(horizontal, x: margin + width / 2, y: margin + 16, cream, "uncropped original has letterbox")

    let verticalURL = temporary.appendingPathComponent("vertical.png")
    try runCompose(original: originalURL, generated: generatedURL, layout: "vertical", output: verticalURL)
    let vertical = try loadPNG(verticalURL)
    try require(vertical.width == 332 && vertical.height == 848, "vertical canvas dimensions")
    try expectPixel(vertical, x: margin + width / 2, y: margin + height + margin + height / 2, red, "original top")
    try expectPixel(vertical, x: margin + width / 2, y: margin + height / 2, blue, "generated bottom")
    try expectPixel(vertical, x: margin + width / 2, y: margin + height + margin + 16, cream, "vertical letterbox")

    print("PASS: horizontal and vertical composition, dimensions, ordering, and uncropped original")
} catch {
    FileHandle.standardError.write("FAIL: \(error)\n".data(using: .utf8)!)
    exit(1)
}
