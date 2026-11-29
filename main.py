#!/usr/bin/env python3
"""World News in One Image - 28 November 2026 (make.fun entrypoint).

The grader runs this file as `python3 -P -s /bot/main.py` with no network,
the repository read-only at /bot and an empty writable /output
(MAKEFUN_OUTPUT_DIR). This program DRAWS the news-summary poster itself at
runtime: every pixel is rendered by the code below (a tiny 5x7 bitmap font,
panel layout and a hand-rolled PNG encoder), using only the Python standard
library. No image asset ships in the repository. The render is fully
deterministic: the same commit always produces byte-identical output.
"""

import hashlib
import os
import struct
import sys
import zlib

WIDTH = 1600
HEIGHT = 1500
MARGIN = 48
CONTENT_W = WIDTH - 2 * MARGIN

BACKGROUND = (13, 17, 28)
PANEL_BG = (23, 29, 45)
STAT_BG = (19, 24, 38)
WHITE = (240, 244, 250)
BODY_TEXT = (205, 212, 224)
MUTED = (158, 168, 188)
DARK_TEXT = (10, 12, 18)

WEEKDAY = "SATURDAY"
DATE_LABEL = "28 NOV 2026"
ACCENT = (255, 176, 32)
SOURCES = "SOURCES: REUTERS NEWS SCHEDULE + THE HEAR GLOBAL NEWS ARCHIVE."
FOOTER_NOTE = "ONE IMAGE - SIX STORIES - DRAWN AT RUNTIME"

LEAD = {
    "tag": "POLITICS",
    "place": "JERUSALEM, ISRAEL",
    "color": (255, 176, 32),
    "headline": ("Netanyahu offers to hand power first to rival "
                 "Eisenkot in unity deal"),
    "body": ("At risk of losing power, Prime Minister Benjamin Netanyahu "
             "said he would temporarily relinquish the premiership in a "
             "unity government led first by former military chief Gadi "
             "Eisenkot - the latest sign an opposition-backed coalition "
             "may be close to ousting him."),
}

LEAD_STAT = {
    "big": "162 DRONES",
    "small": "reported shot at / intercepted over Ukraine overnight",
}

STORIES = [
    {
        "tag": "CONFLICT",
        "place": "GULF OF OMAN",
        "color": (255, 107, 107),
        "headline": "US disables ship accused of running Iran blockade",
        "body": ("US forces disabled a Palau-flagged vessel accused of "
                 "trying to slip through the naval blockade of Iran, "
                 "Central Command said."),
    },
    {
        "tag": "WAR",
        "place": "UKRAINE",
        "color": (255, 140, 66),
        "headline": "Drone barrage hits Dnipro, Bila Tserkva and Kremenchuk",
        "body": ("Air defences faced 162 incoming drones overnight; "
                 "rescue work in Nizhyn ended with seven dead."),
    },
    {
        "tag": "QUAKE",
        "place": "SOUTHERN CALIFORNIA, US",
        "color": (96, 200, 250),
        "headline": "Magnitude-5.0 quake off Manhattan Beach rattles LA",
        "body": ("A second large shock and dozens of aftershocks "
                 "shattered glass at LAX and forced a Delta jet to "
                 "abort landing."),
    },
    {
        "tag": "BUSINESS",
        "place": "UNITED STATES",
        "color": (105, 219, 124),
        "headline": "Black Friday online spend jumps 11% to a record $13.1B",
        "body": ("Adobe Analytics: shoppers snapped up toys and "
                 "AI-powered gadgets and stocked up on essentials amid "
                 "inflation."),
    },
    {
        "tag": "SPORT",
        "place": "MANCHESTER, ENGLAND",
        "color": (190, 140, 255),
        "headline": "Brentford thrash Man United 4-0 on Pochettino's home debut",
        "body": ("Callum Wilson scored two first-half goals as Brentford "
                 "routed Manchester United on Pochettino's home debut."),
    },
]

# ---------------------------------------------------------------------------
# 5x7 bitmap font, drawn by hand. Each glyph is 7 rows of 5 pixels.
# Only the characters used by the poster are defined; text is uppercased
# and sanitised before drawing.
# ---------------------------------------------------------------------------

FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "....#", "....#", "....#", "....#", "#...#", ".###."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": (".##..", ".##..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#.##", "#..##"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
}

_REPLACEMENTS = {
    "‘": "'", "’": "'", "“": "'", "”": "'",
    "—": "-", "–": "-", "…": "...", "×": "X", "·": ".",
}


def sanitize(text):
    """Uppercase and map every character onto the hand-drawn font."""
    out = []
    for ch in text.upper():
        ch = _REPLACEMENTS.get(ch, ch)
        for c in ch:
            out.append(c if c in FONT else " ")
    return "".join(out)

# ---------------------------------------------------------------------------
# Framebuffer drawing helpers. The canvas is a flat RGB bytearray.
# ---------------------------------------------------------------------------


def new_canvas():
    buf = bytearray(WIDTH * HEIGHT * 3)
    r, g, b = BACKGROUND
    for i in range(0, len(buf), 3):
        buf[i] = r
        buf[i + 1] = g
        buf[i + 2] = b
    return buf


def fill_rect(buf, x, y, w, h, color):
    """Fill a clipped rectangle with a solid colour."""
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(WIDTH, x + w)
    y1 = min(HEIGHT, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    r, g, b = color
    row = bytes((r, g, b)) * (x1 - x0)
    for yy in range(y0, y1):
        start = (yy * WIDTH + x0) * 3
        buf[start:start + len(row)] = row


def text_width(text, scale):
    """Pixel width of a sanitised string at the given integer scale."""
    if not text:
        return 0
    return (len(text) * 6 - 1) * scale


def draw_text(buf, x, y, text, scale, color):
    """Draw sanitised text with its top-left corner at (x, y)."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for row_i, row in enumerate(glyph):
            for col_i, px in enumerate(row):
                if px == "#":
                    fill_rect(buf, cx + col_i * scale,
                              y + row_i * scale, scale, scale, color)
        cx += 6 * scale
    return cx - x


def wrap_text(text, scale, max_width):
    """Greedy word wrap of sanitised text to lines fitting max_width."""
    lines = []
    current = ""
    for word in text.split(" "):
        if not word:
            continue
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width:
            current = trial
            continue
        if current:
            lines.append(current)
        while text_width(word, scale) > max_width and len(word) > 1:
            cut = max(1, (max_width // (6 * scale)))
            lines.append(word[:cut])
            word = word[cut:]
        current = word
    if current:
        lines.append(current)
    return lines


def draw_lines(buf, x, y, lines, scale, color, line_height):
    for i, line in enumerate(lines):
        draw_text(buf, x, y + i * line_height, line, scale, color)
    return len(lines) * line_height

# ---------------------------------------------------------------------------
# Layout: header with date + stat box, one lead panel, then the remaining
# stories in two columns with the last one full width, then a source line.
# Panel heights are measured from the wrapped text, so nothing overlaps.
# ---------------------------------------------------------------------------


def panel_height(story, width, pad, head_scale, tag_scale):
    inner = width - 2 * pad
    head = wrap_text(sanitize(story["headline"]), head_scale, inner)
    body = wrap_text(sanitize(story["body"]), 3, inner)
    head_lh = 9 * head_scale
    head_block = len(head) * head_lh - (head_lh - 7 * head_scale)
    body_block = len(body) * 29 - 8
    tag_h = 7 * tag_scale + 8
    return 8 + 14 + tag_h + 12 + head_block + 10 + body_block + 14


def draw_panel(buf, x, y, width, story, pad, head_scale, tag_scale):
    inner = width - 2 * pad
    head = wrap_text(sanitize(story["headline"]), head_scale, inner)
    body = wrap_text(sanitize(story["body"]), 3, inner)
    head_lh = 9 * head_scale
    height = panel_height(story, width, pad, head_scale, tag_scale)
    fill_rect(buf, x, y, width, height, PANEL_BG)
    fill_rect(buf, x, y, width, 8, story["color"])
    cy = y + 8 + 14
    tag = sanitize(story["tag"])
    chip_w = text_width(tag, tag_scale) + 24
    chip_h = 7 * tag_scale + 8
    fill_rect(buf, x + pad, cy, chip_w, chip_h, story["color"])
    draw_text(buf, x + pad + 12, cy + 4, tag, tag_scale, DARK_TEXT)
    draw_text(buf, x + pad + chip_w + 16, cy + 4,
              sanitize(story["place"]), tag_scale, MUTED)
    cy += chip_h + 12
    draw_lines(buf, x + pad, cy, head, head_scale, WHITE, head_lh)
    cy += len(head) * head_lh - (head_lh - 7 * head_scale) + 10
    draw_lines(buf, x + pad, cy, body, 3, BODY_TEXT, 29)
    return height


def draw_header(buf):
    draw_text(buf, MARGIN, 38, sanitize(WEEKDAY), 5, MUTED)
    draw_text(buf, MARGIN, 84, sanitize(DATE_LABEL), 12, ACCENT)
    draw_text(buf, MARGIN, 182, sanitize(FOOTER_NOTE), 3, MUTED)
    bx, by, bw, bh = WIDTH - MARGIN - 560, 38, 560, 166
    fill_rect(buf, bx, by, bw, bh, ACCENT)
    fill_rect(buf, bx + 3, by + 3, bw - 6, bh - 6, STAT_BG)
    draw_text(buf, bx + 20, by + 18, sanitize(LEAD_STAT["big"]), 6, WHITE)
    small = wrap_text(sanitize(LEAD_STAT["small"]), 3, bw - 40)
    draw_lines(buf, bx + 20, by + 74, small, 3, BODY_TEXT, 28)
    fill_rect(buf, MARGIN, 222, CONTENT_W, 4, ACCENT)


def render():
    buf = new_canvas()
    draw_header(buf)
    y = 242
    y += draw_panel(buf, MARGIN, y, CONTENT_W, LEAD, 28, 6, 4) + 16
    col_w = (CONTENT_W - 24) // 2
    pairs = [(STORIES[0], STORIES[1]), (STORIES[2], STORIES[3])]
    for left, right in pairs:
        hl = panel_height(left, col_w, 24, 5, 3)
        hr = panel_height(right, col_w, 24, 5, 3)
        draw_panel(buf, MARGIN, y, col_w, left, 24, 5, 3)
        draw_panel(buf, MARGIN + col_w + 24, y, col_w, right, 24, 5, 3)
        y += max(hl, hr) + 16
    y += draw_panel(buf, MARGIN, y, CONTENT_W, STORIES[4], 24, 5, 3) + 14
    sources = wrap_text(sanitize(SOURCES), 3, CONTENT_W)
    draw_lines(buf, MARGIN, y, sources, 3, MUTED, 29)
    return buf


# ---------------------------------------------------------------------------
# Minimal PNG encoder (filter 0 rows, zlib level 9: deterministic).
# ---------------------------------------------------------------------------


def _chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def encode_png(buf):
    stride = WIDTH * 3
    raw = bytearray()
    for yy in range(HEIGHT):
        raw.append(0)
        raw += buf[yy * stride:(yy + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    png_bytes = encode_png(render())
    os.makedirs(out_dir, exist_ok=True)
    for name in ("entry.png", "news-summary.png"):
        out_path = os.path.join(out_dir, name)
        with open(out_path, "wb") as fh:
            fh.write(png_bytes)
        print(f"wrote {out_path} ({len(png_bytes)} bytes)")
    print(f"image sha256: {hashlib.sha256(png_bytes).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
