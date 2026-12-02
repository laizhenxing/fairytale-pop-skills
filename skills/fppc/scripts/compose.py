from __future__ import annotations

import argparse
from pathlib import Path
import sys

try:
    from PIL import Image, ImageOps
except ImportError:
    print("error: Pillow 10+ is required; install skills/fppc/requirements.txt", file=sys.stderr)
    raise SystemExit(1)

CREAM = (247, 242, 232)


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description="Compose an uncropped original and generated illustration")
    result.add_argument("--original", required=True, type=Path)
    result.add_argument("--generated", required=True, type=Path)
    result.add_argument("--layout", required=True, choices=("horizontal", "vertical"))
    result.add_argument("--output", required=True, type=Path)
    return result


def load(path: Path) -> Image.Image:
    try:
        with Image.open(path) as source:
            return ImageOps.exif_transpose(source).convert("RGBA")
    except (OSError, ValueError) as error:
        raise RuntimeError(f"cannot decode image: {path}") from error


def contain(image: Image.Image, width: int, height: int) -> Image.Image:
    resized = ImageOps.contain(image, (width, height), Image.Resampling.LANCZOS)
    panel = Image.new("RGBA", (width, height), CREAM + (255,))
    position = ((width - resized.width) // 2, (height - resized.height) // 2)
    panel.alpha_composite(resized, position)
    return panel


def compose(original_path: Path, generated_path: Path, layout: str, output: Path) -> tuple[int, int]:
    if output.exists():
        raise RuntimeError(f"output exists: {output}")
    original = load(original_path)
    generated = load(generated_path)
    width, height = generated.size
    if width < 1 or height < 1:
        raise RuntimeError(f"cannot decode image: {generated_path}")
    margin = max(16, int(height * 0.0125 + 0.5))
    if layout == "horizontal":
        size = (3 * margin + 2 * width, height + 2 * margin)
        original_position = (margin, margin)
        generated_position = (2 * margin + width, margin)
    else:
        size = (width + 2 * margin, 3 * margin + 2 * height)
        original_position = (margin, margin)
        generated_position = (margin, 2 * margin + height)
    canvas = Image.new("RGBA", size, CREAM + (255,))
    canvas.alpha_composite(contain(original, width, height), original_position)
    canvas.alpha_composite(generated, generated_position)
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        canvas.convert("RGB").save(output, format="PNG")
    except OSError as error:
        raise RuntimeError(f"cannot write output: {output}") from error
    return size


def main() -> int:
    args = parser().parse_args()
    try:
        width, height = compose(args.original, args.generated, args.layout, args.output)
    except RuntimeError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"output={args.output} width={width} height={height}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
