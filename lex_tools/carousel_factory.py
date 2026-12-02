"""Carousel Factory: Instagram carousels (1080x1350) in the Lex case-file style, from a small JSON.

  python -m lex_tools.carousel_factory spec.json --out carousels/case5

Why: carousels get SAVES and SHARES (the signals that push posts to non-followers) and people swipe
to the last slide, where the "Follow for Case #N" sits. One case = one reel + one carousel.

spec.json:
{
  "case": 5, "handle": "@thedetectivelex",
  "cover": {"kicker": "CASE #5", "title": "WHO GETS BUFFETT'S $157B?", "image": "path/or/empty.jpg"},
  "slides": [
     {"big": "$157B", "line": "Warren Buffett's fortune at his death", "image": "optional.jpg"},
     {"big": "99%+", "line": "pledged to charity", "note": "Source: Giving Pledge letter, 2010"}
  ],
  "sources": ["Reuters, Dec 2026", "AP"],
  "cta": "Which case next? Comment below."
}
Images are FIT inside the frame (never cropped): full picture with a blurred fill behind it.
"""
from __future__ import annotations

import argparse
import json
import os
import textwrap

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1350
F = os.path.join(os.path.dirname(__file__), "..", "assets", "fonts")
ANTON = lambda s: ImageFont.truetype(os.path.join(F, "Anton-Regular.ttf"), s)
POPB = lambda s: ImageFont.truetype(os.path.join(F, "Poppins-Bold.ttf"), s)
POPM = lambda s: ImageFont.truetype(os.path.join(F, "Poppins-Medium.ttf"), s)
GOLD, YEL, RED, INK, PAPER = (212, 175, 55), (255, 214, 10), (225, 55, 55), (14, 14, 18), (246, 238, 222)


def fit_image(path, box_w, box_h):
    """Whole image visible (no crop) + blurred fill of the same image behind it."""
    im = Image.open(path).convert("RGB")
    s = max(box_w / im.width, box_h / im.height)
    bg = im.resize((int(im.width * s) + 1, int(im.height * s) + 1)).filter(ImageFilter.GaussianBlur(30))
    bg = bg.crop(((bg.width - box_w) // 2, (bg.height - box_h) // 2, (bg.width - box_w) // 2 + box_w, (bg.height - box_h) // 2 + box_h))
    bg = Image.blend(bg, Image.new("RGB", bg.size, INK), 0.45)
    s = min(box_w / im.width, box_h / im.height)
    fg = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    bg.paste(fg, ((box_w - fg.width) // 2, (box_h - fg.height) // 2))
    return bg


def base(n, total, handle):
    c = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(c)
    # subtle paper grain bars
    for y in range(0, H, 6):
        d.line([(0, y), (W, y)], fill=(18, 18, 23))
    return c


def frame(c, n, total, handle):
    d = ImageDraw.Draw(c, "RGBA")
    d.rectangle([14, 14, W - 15, H - 15], outline=GOLD, width=6)
    f = POPB(28)
    d.text((44, H - 70), handle, font=f, fill=(235, 225, 200))
    t = f"{n}/{total}"
    d.text((W - 44 - d.textlength(t, font=f), H - 70), t, font=f, fill=(235, 225, 200))
    if n < total:
        a = "SWIPE ›"
        d.text(((W - d.textlength(a, font=f)) / 2, H - 70), a, font=f, fill=YEL)
    return c


def wrap_fit(d, text, font_fn, max_w, start, min_size=40, max_lines=4):
    size = start
    while size >= min_size:
        f = font_fn(size)
        words, lines, cur = text.split(), [], ""
        for w in words:
            if d.textlength((cur + " " + w).strip(), font=f) <= max_w:
                cur = (cur + " " + w).strip()
            else:
                lines.append(cur); cur = w
        lines.append(cur)
        if len(lines) <= max_lines:
            return f, lines, size
        size -= 6
    return font_fn(min_size), textwrap.wrap(text, 30)[:max_lines], min_size


def cover(spec, total):
    c = base(1, total, spec["handle"])
    cv = spec["cover"]
    d = ImageDraw.Draw(c, "RGBA")
    k = cv.get("kicker", f"CASE #{spec.get('case', '')}")
    f = ANTON(52)
    kw = d.textlength(k, font=f)
    d.rounded_rectangle([(W - kw) / 2 - 30, 70, (W + kw) / 2 + 30, 150], 20, fill=RED)
    d.text(((W - kw) / 2, 78), k, font=f, fill="white")
    fnt, lines, size = wrap_fit(d, cv["title"].upper(), ANTON, W - 120, 132, 70, 3)
    y = 180
    for i, ln in enumerate(lines):
        d.text(((W - d.textlength(ln, font=fnt)) / 2, y), ln, font=fnt, fill="white" if i < len(lines) - 1 else YEL,
               stroke_width=5, stroke_fill="black")
        y += int(size * 1.18)
    if cv.get("image") and os.path.exists(cv["image"]):
        ih = H - 110 - (y + 20)
        c.paste(fit_image(cv["image"], W - 60, ih), (30, y + 20))
    return frame(c, 1, total, spec["handle"])


def fact(spec, s, n, total):
    c = base(n, total, spec["handle"])
    d = ImageDraw.Draw(c, "RGBA")
    img_h = 0
    if s.get("image") and os.path.exists(s["image"]):
        c.paste(fit_image(s["image"], W - 60, 600), (30, 30))
        img_h = 630
        d = ImageDraw.Draw(c, "RGBA")
    fb, lb, sb = wrap_fit(d, s["big"], ANTON, W - 120, 220 if not img_h else 160, 90, 2)
    fl, ll, sl = wrap_fit(d, s["line"], POPB, W - 160, 58 if not img_h else 50, 34, 4)
    block = len(lb) * int(sb * 1.22) + 30 + len(ll) * int(sl * 1.35)
    top = 40 + img_h + max(0, (H - 140 - img_h - 40 - block) // 2)
    for ln in lb:
        d.text(((W - d.textlength(ln, font=fb)) / 2, top), ln, font=fb, fill=YEL, stroke_width=4, stroke_fill="black")
        top += int(sb * 1.22)
    top += 30
    for ln in ll:
        d.text(((W - d.textlength(ln, font=fl)) / 2, top), ln, font=fl, fill=PAPER)
        top += int(sl * 1.35)
    if s.get("note"):
        f = POPM(28)
        for ln in textwrap.wrap(s["note"], 60)[:2]:
            d.text(((W - d.textlength(ln, font=f)) / 2, H - 150), ln, font=f, fill=(170, 165, 150))
    return frame(c, n, total, spec["handle"])


def final(spec, total):
    c = base(total, total, spec["handle"])
    d = ImageDraw.Draw(c, "RGBA")
    y = 120
    if spec.get("sources"):
        d.text((80, y), "SOURCES", font=ANTON(54), fill=GOLD); y += 80
        for s in spec["sources"][:6]:
            for ln in textwrap.wrap("• " + s, 48):
                d.text((80, y), ln, font=POPM(32), fill=PAPER); y += 46
        y += 40
    for txt, f, col in [("FOLLOW FOR", ANTON(110), "white"), (f"CASE #{int(spec.get('case', 0)) + 1}", ANTON(130), YEL)]:
        d.text(((W - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=col, stroke_width=4, stroke_fill="black"); y += 165
    y += 30
    for txt in ["🔖 SAVE this case", "📤 SEND it to someone who needs it"]:
        txt = txt.replace("🔖 ", "").replace("📤 ", "")
        f = POPB(40)
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 30, y, (W + tw) / 2 + 30, y + 74], 22, outline=GOLD, width=4)
        d.text(((W - tw) / 2, y + 12), txt, font=f, fill=PAPER); y += 100
    if spec.get("cta"):
        f = POPM(34)
        for ln in textwrap.wrap(spec["cta"], 44)[:2]:
            d.text(((W - d.textlength(ln, font=f)) / 2, y + 10), ln, font=f, fill=(200, 195, 180)); y += 46
    d.text(((W - d.textlength("Education only. Not financial advice.", font=POPM(24))) / 2, H - 120),
           "Education only. Not financial advice.", font=POPM(24), fill=(140, 135, 125))
    return frame(c, total, total, spec["handle"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--out", default="carousel")
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    spec.setdefault("handle", "@thedetectivelex")
    os.makedirs(a.out, exist_ok=True)
    total = len(spec["slides"]) + 2
    pages = [cover(spec, total)] + [fact(spec, s, i + 2, total) for i, s in enumerate(spec["slides"])] + [final(spec, total)]
    for i, p in enumerate(pages, 1):
        p.save(f"{a.out}/slide_{i:02d}.jpg", quality=92)
    print(f"{len(pages)} slides -> {a.out}")


if __name__ == "__main__":
    main()
