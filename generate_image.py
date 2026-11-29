#!/usr/bin/env python3
"""Render this entry's one-image world-news summary (1600x1500 PNG).

Usage: python3 generate_image.py news.json entry.png
Needs Pillow and the DejaVu fonts; main.py does not use this file - it
ships the rendered image as news_image.b64 so the grader needs no Pillow.
"""
import json, sys
from PIL import Image, ImageDraw, ImageFont

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

W, H = 1600, 1500
BG = (13, 20, 38)
PANEL = (24, 34, 58)
PANEL2 = (30, 43, 72)
WHITE = (240, 244, 252)
MUTED = (168, 182, 205)
LINE = (52, 68, 102)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def chip(draw, x, y, text, color):
    color = tuple(color)
    f = font(FB, 21)
    w = draw.textlength(text, font=f) + 26
    draw.rounded_rectangle([x, y, x + w, y + 34], 17, fill=color)
    draw.text((x + 13, y + 5), text, font=f, fill=(10, 14, 24))
    return w


def story_block(draw, x, y, w, story, accent, big=False):
    cw = chip(draw, x, y, story["tag"].upper(), story.get("color", accent))
    if big:
        draw.text((x, y + 46), story.get("place", ""), font=font(FB, 20), fill=MUTED)
    else:
        draw.text((x + cw + 14, y + 6), story.get("place", ""), font=font(FB, 19), fill=MUTED)
    hf = font(FB, 40 if big else 28)
    lines = wrap(draw, story["headline"], hf, w)
    ly = y + (74 if big else 46)
    for ln in lines[:3]:
        draw.text((x, ly), ln, font=hf, fill=WHITE)
        ly += (50 if big else 37)
    bf = font(FR, 24 if big else 20)
    ly += 4
    for ln in wrap(draw, story["body"], bf, w)[: (7 if big else 3)]:
        draw.text((x, ly), ln, font=bf, fill=MUTED)
        ly += (32 if big else 28)
    return ly


def main():
    cfg = json.load(open(sys.argv[1]))
    accent = tuple(cfg.get("accent", [255, 176, 32]))
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    d.rectangle([0, 0, W, 168], fill=(8, 13, 26))
    d.rectangle([0, 168, W, 176], fill=accent)
    d.text((56, 34), "WORLD NEWS", font=font(FB, 64), fill=WHITE)
    d.text((58, 108), "IN ONE IMAGE", font=font(FB, 30), fill=accent)
    dl = cfg["date_label"]
    dw = d.textlength(dl, font=font(FB, 40))
    d.text((W - 56 - dw, 48), dl, font=font(FB, 40), fill=WHITE)
    wd = cfg["weekday"]
    ww = d.textlength(wd, font=font(FR, 26))
    d.text((W - 56 - ww, 100), wd, font=font(FR, 26), fill=MUTED)

    d.rounded_rectangle([48, 204, 800, 1330], 18, fill=PANEL)
    d.rectangle([48, 204, 800, 222], fill=accent)
    story_block(d, 80, 246, 688, cfg["lead"], accent, big=True)
    if cfg.get("lead_stat"):
        sy = 1150
        d.line([80, sy - 18, 768, sy - 18], fill=LINE, width=2)
        d.text((80, sy), cfg["lead_stat"]["big"], font=font(FB, 54), fill=accent)
        d.text((80, sy + 66), cfg["lead_stat"]["small"], font=font(FR, 22), fill=MUTED)

    stories = cfg["stories"]
    x0, x1 = 832, 1552
    top, bottom = 204, 1330
    n = len(stories)
    gap = 16
    ph = (bottom - top - gap * (n - 1)) // n
    y = top
    for s in stories:
        d.rounded_rectangle([x0, y, x1, y + ph], 14, fill=PANEL2)
        story_block(d, x0 + 26, y + 18, x1 - x0 - 52, s, accent)
        y += ph + gap

    d.text((56, 1362), "Sources: " + cfg["sources"], font=font(FR, 21), fill=MUTED)
    d.text((56, 1398), "Compiled from the day's reporting. One image, the whole day.",
           font=font(FR, 21), fill=MUTED)
    tag = "make.fun bounty entry"
    tw = d.textlength(tag, font=font(FB, 21))
    d.text((W - 56 - tw, 1398), tag, font=font(FB, 21), fill=accent)

    img.save(sys.argv[2], "PNG", optimize=True)
    print("wrote", sys.argv[2], img.size)


if __name__ == "__main__":
    main()
