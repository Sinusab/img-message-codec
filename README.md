# img-message-codec

A tiny Python project that encodes a text message into an image by storing bytes in specific pixels,
and decodes it back again.

> Note: This is **not encryption**. It's a simple reversible encoding scheme (more like a toy steganography demo).

## Features
- Encode any Unicode text (UTF-8) into a PNG image
- Decode the message back from the image
- Interactive mode (like the original script)
- Simple CLI subcommands for encode/decode
- Pytest tests included

## Installation

### Local run (recommended for learning)

Create and activate a virtual environment:

**Windows (PowerShell)**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
