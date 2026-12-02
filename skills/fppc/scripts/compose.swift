import CoreGraphics
import Foundation
import ImageIO
import UniformTypeIdentifiers

enum Layout: String {
    case horizontal
    case vertical
}

enum ComposeError: Error, CustomStringConvertible {
    case arguments(String)
    case unreadable(String)
    case invalidImage(String)
    case context
    case output(String)

    var description: String {
        switch self {
        case .arguments(let message), .output(let message): return message
        case .unreadable(let path): return "file is not readable: \(path)"
        case .invalidImage(let path): return "cannot decode image: \(path)"
        case .context: return "cannot create graphics context"
        }
    }
}

struct Options {
    let original: String
    let generated: String
    let layout: Layout
    let output: String
}

func parseOptions() throws -> Options {
    let arguments = Array(CommandLine.arguments.dropFirst())
    var values: [String: String] = [:]
    var index = 0
    while index < arguments.count {
        let flag = arguments[index]
        guard ["--original", "--generated", "--layout", "--output"].contains(flag) else {
            throw ComposeError.arguments("unknown argument: \(flag)")
        }
        guard index + 1 < arguments.count else {
            throw ComposeError.arguments("missing value after \(flag)")
        }
        values[flag] = arguments[index + 1]
        index += 2
    }
    guard let original = values["--original"],
          let generated = values["--generated"],
          let layoutText = values["--layout"],
          let output = values["--output"] else {
        throw ComposeError.arguments("usage: compose --original <path> --generated <path> --layout horizontal|vertical --output <path>")
    }
    guard let layout = Layout(rawValue: layoutText) else {
        throw ComposeError.arguments("layout must be horizontal or vertical")
    }
    return Options(original: original, generated: generated, layout: layout, output: output)
}

func loadOrientedImage(_ path: String) throws -> CGImage {
    guard FileManager.default.isReadableFile(atPath: path) else {
        throw ComposeError.unreadable(path)
    }
    let url = URL(fileURLWithPath: path)
    guard let source = CGImageSourceCreateWithURL(url as CFURL, nil),
          let raw = CGImageSourceCreateImageAtIndex(source, 0, nil) else {
        throw ComposeError.invalidImage(path)
    }
    let options = [
        kCGImageSourceCreateThumbnailWithTransform: true,
        kCGImageSourceCreateThumbnailFromImageAlways: true,
        kCGImageSourceShouldCache: true,
        kCGImageSourceThumbnailMaxPixelSize: max(raw.width, raw.height)
    ] as CFDictionary
    guard let image = CGImageSourceCreateThumbnailAtIndex(source, 0, options) else {
        throw ComposeError.invalidImage(path)
    }
    return image
}

func drawContained(_ image: CGImage, in panel: CGRect, context: CGContext) {
    let scale = min(
        panel.width / CGFloat(image.width),
        panel.height / CGFloat(image.height)
    )
    let size = CGSize(
        width: CGFloat(image.width) * scale,
        height: CGFloat(image.height) * scale
    )
    let target = CGRect(
        x: panel.minX + (panel.width - size.width) / 2,
        y: panel.minY + (panel.height - size.height) / 2,
        width: size.width,
        height: size.height
    )
    context.draw(image, in: target)
}

func compose(_ options: Options) throws -> (width: Int, height: Int) {
    let original = try loadOrientedImage(options.original)
    let generated = try loadOrientedImage(options.generated)
    let panelWidth = generated.width
    let panelHeight = generated.height
    let margin = max(16, Int((Double(panelHeight) * 0.0125).rounded()))
    let canvasWidth: Int
    let canvasHeight: Int
    switch options.layout {
    case .horizontal:
        canvasWidth = 2 * margin + 2 * panelWidth + margin
        canvasHeight = panelHeight + 2 * margin
    case .vertical:
        canvasWidth = panelWidth + 2 * margin
        canvasHeight = 2 * margin + 2 * panelHeight + margin
    }
    guard let context = CGContext(
        data: nil,
        width: canvasWidth,
        height: canvasHeight,
        bitsPerComponent: 8,
        bytesPerRow: 0,
        space: CGColorSpaceCreateDeviceRGB(),
        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
    ) else { throw ComposeError.context }
    context.interpolationQuality = .high
    context.setFillColor(red: 247.0 / 255, green: 242.0 / 255, blue: 232.0 / 255, alpha: 1)
    context.fill(CGRect(x: 0, y: 0, width: canvasWidth, height: canvasHeight))

    let generatedPanel: CGRect
    let originalPanel: CGRect
    switch options.layout {
    case .horizontal:
        originalPanel = CGRect(x: margin, y: margin, width: panelWidth, height: panelHeight)
        generatedPanel = CGRect(x: 2 * margin + panelWidth, y: margin, width: panelWidth, height: panelHeight)
    case .vertical:
        originalPanel = CGRect(x: margin, y: 2 * margin + panelHeight, width: panelWidth, height: panelHeight)
        generatedPanel = CGRect(x: margin, y: margin, width: panelWidth, height: panelHeight)
    }
    drawContained(original, in: originalPanel, context: context)
    context.draw(generated, in: generatedPanel)

    guard let result = context.makeImage() else { throw ComposeError.context }
    let outputURL = URL(fileURLWithPath: options.output)
    try FileManager.default.createDirectory(
        at: outputURL.deletingLastPathComponent(),
        withIntermediateDirectories: true
    )
    guard let destination = CGImageDestinationCreateWithURL(
        outputURL as CFURL, UTType.png.identifier as CFString, 1, nil
    ) else { throw ComposeError.output("cannot create output: \(options.output)") }
    CGImageDestinationAddImage(destination, result, nil)
    guard CGImageDestinationFinalize(destination) else {
        throw ComposeError.output("cannot write output: \(options.output)")
    }
    return (canvasWidth, canvasHeight)
}

do {
    let options = try parseOptions()
    let size = try compose(options)
    print("output=\(options.output) width=\(size.width) height=\(size.height)")
} catch {
    FileHandle.standardError.write("error: \(error)\n".data(using: .utf8)!)
    exit(1)
}
