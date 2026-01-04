from __future__ import annotations

import random
from PIL import Image

IMAGE_SIZE = 1000  # Always create a 1000x1000 image.
MAGIC = b"IMC1"    # 4-byte signature to recognize our format.
LEN_BYTES = 4      # store payload length in 4 bytes (unsigned int)


class CodecError(ValueError):
    """Raised when an image cannot be encoded/decoded with this codec."""


def _to_payload_bytes(message: str) -> bytes:
    """Convert text to bytes for embedding (UTF-8 supports all Unicode)."""
    return message.encode("utf-8")


def _from_payload_bytes(payload: bytes) -> str:
    """Convert embedded bytes back to text (UTF-8)."""
    return payload.decode("utf-8")


def _idx_to_xy(idx: int, width: int) -> tuple[int, int]:
    """Map a linear pixel index to (x, y) in row-major order."""
    x = idx % width
    y = idx // width
    return x, y


def encode_message_to_image(message: str) -> Image.Image:
    """
    Encode a text message into a fixed 1000x1000 RGB image.

    Layout (each item stored in the RED channel of consecutive pixels):
      - First 4 pixels: MAGIC (b"IMC1")
      - Next 4 pixels: payload length (4 bytes, big-endian)
      - Next N pixels: payload bytes (UTF-8)

    All other pixels are random RGB noise.
    """
    if not isinstance(message, str):
        raise TypeError("message must be a str")

    payload = _to_payload_bytes(message)
    if len(payload) == 0:
        raise CodecError("Message is empty. Please provide at least one character.")

    width = height = IMAGE_SIZE
    total_pixels = width * height

    header = MAGIC + len(payload).to_bytes(LEN_BYTES, byteorder="big", signed=False)
    header_len = len(header)  # 8 bytes
    capacity = total_pixels - header_len

    if len(payload) > capacity:
        raise CodecError(
            f"Message is too long for a {IMAGE_SIZE}x{IMAGE_SIZE} image. "
            f"Max payload bytes: {capacity}, got: {len(payload)}."
        )

    # Fill full image with random RGB pixels.
    background: list[tuple[int, int, int]] = [
        (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
        for _ in range(total_pixels)
    ]
    img = Image.new("RGB", (width, height))
    img.putdata(background)

    px = img.load()

    # Write header bytes into the first pixels (R channel).
    for i, b in enumerate(header):
        x, y = _idx_to_xy(i, width)
        px[x, y] = (b, random.randint(0, 255), random.randint(0, 255))

    # Write payload bytes right after header (R channel).
    start = header_len
    for i, b in enumerate(payload):
        x, y = _idx_to_xy(start + i, width)
        px[x, y] = (b, random.randint(0, 255), random.randint(0, 255))

    return img


def decode_message_from_image(image: Image.Image) -> str:
    """
    Decode a message from an image created by encode_message_to_image().

    Reads:
      - First 4 pixels -> MAGIC
      - Next 4 pixels -> payload length
      - Next N pixels -> payload bytes
    """
    if image is None:
        raise TypeError("image must be a PIL.Image.Image, not None")

    width, height = image.size
    if (width, height) != (IMAGE_SIZE, IMAGE_SIZE):
        raise CodecError(
            f"Expected image size {IMAGE_SIZE}x{IMAGE_SIZE}, got {width}x{height}."
        )

    px = image.load()

    # Read header: first 8 bytes from red channel
    header_len = len(MAGIC) + LEN_BYTES  # 8
    header_bytes = bytearray()

    for i in range(header_len):
        x, y = _idx_to_xy(i, width)
        r, _g, _b = px[x, y]
        header_bytes.append(r)

    magic = bytes(header_bytes[: len(MAGIC)])
    if magic != MAGIC:
        raise CodecError("This image does not look like it was created by this codec (bad MAGIC).")

    payload_len = int.from_bytes(
        header_bytes[len(MAGIC) : len(MAGIC) + LEN_BYTES],
        byteorder="big",
        signed=False,
    )

    total_pixels = width * height
    capacity = total_pixels - header_len
    if payload_len < 0 or payload_len > capacity:
        raise CodecError("Invalid payload length stored in the image.")

    # Read payload bytes
    payload_bytes = bytearray()
    start = header_len
    for i in range(payload_len):
        x, y = _idx_to_xy(start + i, width)
        r, _g, _b = px[x, y]
        payload_bytes.append(r)

    try:
        return _from_payload_bytes(bytes(payload_bytes))
    except UnicodeDecodeError as e:
        raise CodecError(
            "Failed to decode UTF-8 payload. The image may have been modified."
        ) from e
