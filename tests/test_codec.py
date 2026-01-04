from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image

from img_message_codec.codec import CodecError, decode_message_from_image, encode_message_to_image


def test_roundtrip_ascii():
    msg = "hello world"
    img = encode_message_to_image(msg)
    decoded = decode_message_from_image(img)
    assert decoded == msg


def test_roundtrip_unicode():
    msg = "Hello 🙂 café 你好"
    img = encode_message_to_image(msg)
    decoded = decode_message_from_image(img)
    assert decoded == msg


def test_empty_message_raises():
    with pytest.raises(CodecError):
        encode_message_to_image("")


def test_decode_rejects_non_codec_image():
    img = Image.new("RGB", (101, 101))  # not divisible by spacing 10
    with pytest.raises(CodecError):
        decode_message_from_image(img)


def test_save_and_open_roundtrip(tmp_path: Path):
    msg = "persisted"
    out = tmp_path / "coded.png"
    encode_message_to_image(msg).save(out)

    reopened = Image.open(out)
    assert decode_message_from_image(reopened) == msg
