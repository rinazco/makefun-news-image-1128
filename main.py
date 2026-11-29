#!/usr/bin/env python3
"""World News in One Image - 28 November 2026 (make.fun entrypoint).

The grader runs this file as `python3 -P -s /bot/main.py` with no network,
the repository read-only at /bot and an empty writable /output
(MAKEFUN_OUTPUT_DIR). The finished news-summary image ships in this
repository as base64 text in news_image.b64 (rendered from news.json by
generate_image.py); this program decodes it and writes the PNG to the
output directory as entry.png. Standard library only, deterministic:
the same commit always produces byte-identical output.
"""

import base64
import hashlib
import os
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def load_png(here: str) -> bytes:
    """Decode the shipped base64 asset and verify it really is a PNG."""
    asset_path = os.path.join(here, "news_image.b64")
    with open(asset_path, "r", encoding="ascii") as fh:
        png_bytes = base64.b64decode("".join(fh.read().split()))
    if not png_bytes.startswith(PNG_SIGNATURE):
        raise ValueError(f"{asset_path} did not decode to a PNG image")
    return png_bytes


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    png_bytes = load_png(here)
    os.makedirs(out_dir, exist_ok=True)
    # entry.png is the deliverable; news-summary.png is a friendlier alias.
    for name in ("entry.png", "news-summary.png"):
        out_path = os.path.join(out_dir, name)
        with open(out_path, "wb") as fh:
            fh.write(png_bytes)
        print(f"wrote {out_path} ({len(png_bytes)} bytes)")
    digest = hashlib.sha256(png_bytes).hexdigest()
    print(f"image sha256: {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
