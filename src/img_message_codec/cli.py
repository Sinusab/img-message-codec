from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

from .codec import CodecError, decode_message_from_image, encode_message_to_image


DEFAULT_OUTPUT = Path("coded_img.PNG")


def _open_image(path: Path) -> Image.Image:
    if not path.exists():
        raise CodecError(f"File not found: {path}")

    try:
        with Image.open(path) as im:
            return im.copy()
    except Exception as e:
        raise CodecError(f"Could not open image '{path}': {e}") from e


def run_interactive() -> int:
    """Interactive flow (matches your original script behavior)."""
    message = input("Please type your message: ")
    try:
        img = encode_message_to_image(message)
        img.save(DEFAULT_OUTPUT)
        print(f"Your image has been saved as: {DEFAULT_OUTPUT.name}")
    except CodecError as e:
        print(f"Encode error: {e}")
        return 1

    img_address = input("Please Enter your coded image: ")
    try:
        coded_image = _open_image(Path(img_address))
        decoded = decode_message_from_image(coded_image)
        print(f"Your Coded text is: {decoded}")
    except CodecError as e:
        print(f"Decode error: {e}")
        return 1

    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="img-message-codec",
        description="Encode/decode a text message into an image via a simple pixel scheme.",
    )
    sub = parser.add_subparsers(dest="command")

    enc = sub.add_parser("encode", help="Encode a message and save an image.")
    enc.add_argument("message", help="Text to encode.")
    enc.add_argument("-o", "--output", type=Path, default=DEFAULT_OUTPUT, help="Output PNG path.")

    dec = sub.add_parser("decode", help="Decode a message from an image.")
    dec.add_argument("image", type=Path, help="Path to coded image.")

    return parser


def main(argv: list[str] | None = None) -> int:
    """
    CLI entrypoint.

    If no subcommand is provided, runs in interactive mode (like the original script).
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        return run_interactive()

    try:
        if args.command == "encode":
            img = encode_message_to_image(args.message)
            img.save(args.output)
            print(f"Saved: {args.output}")
            return 0

        if args.command == "decode":
            img = _open_image(args.image)
            print(decode_message_from_image(img))
            return 0

        parser.print_help()
        return 2
    except CodecError as e:
        print(e)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

