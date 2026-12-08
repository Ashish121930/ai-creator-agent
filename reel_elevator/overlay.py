# Burn captions / labels / grade onto rendered frames and encode the final reel with audio.
# usage: python overlay.py FRAMES_DIR OUT.mp4 [frame list for stills mode: 1,40,...]
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); FR = sys.argv[1]; OUT = sys.argv[2]; STILLS = sys.argv[3] if len(sys.argv) > 3 else None
W, H, FPS = 1080, 1920, 24
F = lambda s: ImageFont.truetype(os.path.join(D, "Anton-Regular.ttf"), s)
FK = lambda s: ImageFont.truetype(os.path.join(D, "Kalam-Bold.ttf"), s)
WORDS = json.load(open(os.path.join(D, "words.json")))
def cl(x, a=0., b=1.): return max(a, min(b, x))
def k(t, a, b): return cl((t - a) / (b - a))
def back(x): x = cl(x); c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
# caption chunks: up to 4 words, break after punctuation
CH = []; cur = []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 4 or w["w"][-1] in ".,?!" or w["w"].endswith('..."') or w["w"].endswith("..."):
        CH.append(cur); cur = []
if cur: CH.append(cur)
def clean(s): return s.replace("...", "").replace('"', "").upper()
HL = {"SNAP?", "ONE.", "EIGHT", "ITSELF.", "FAIL.", "GOVERNOR", "WEIGHTS", "RATCHET", "LOCKS.", "LEVER", "WEDGES", "STOP.", "1854,", "OTIS", "SAFE,", "SAFE.", "FOLLOW"}
def txt(d, xy, s, font, fill, stroke=10, anchor="mm", sc="#101010"): d.text(xy, s, font=font, fill=fill, stroke_width=stroke, stroke_fill=sc, anchor=anchor)
def caption(d, t):
    for ch in CH:
        if ch[0]["s"] - .05 <= t < (ch[-1]["e"] + .25):
            words = [clean(w["w"]) for w in ch]; font = F(92); sp = 22
            widths = [d.textlength(w, font=font) for w in words]; tw = sum(widths) + sp * (len(words) - 1)
            if tw > 980: font = F(int(92 * 980 / tw)); widths = [d.textlength(w, font=font) for w in words]; tw = sum(widths) + sp * (len(words) - 1)
            x = (W - tw) / 2; y = 1395; pop = back(k(t, ch[0]["s"] - .05, ch[0]["s"] + .12)) * .12 + .88
            for w, wd, wobj in zip(words, widths, ch):
                act = wobj["s"] - .03 <= t < wobj["e"] + .08; key = clean(wobj["w"]) in HL or wobj["w"].upper() in HL
                col = "#FFD23F" if (act or key) else "#FFFFFF"
                txt(d, (x + wd / 2, y), w, font, col, 12, "mm"); x += wd + sp
            return
def chip(img, t, a, b, s, col="#FFD23F", y=300, tc="#111111", size=64):
    if not (a <= t < b): return
    sc = back(k(t, a, a + .3)); al = 1 - k(t, b - .2, b)
    if sc <= 0.01 or al <= 0: return
    font = F(int(size * sc)); d = ImageDraw.Draw(img, "RGBA"); w = d.textlength(s, font=font) + 70 * sc; h = size * 1.45 * sc
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    dl.rounded_rectangle([W / 2 - w / 2, y - h / 2, W / 2 + w / 2, y + h / 2], radius=h / 2, fill=col); dl.text((W / 2, y + 2), s, font=font, fill=tc, anchor="mm")
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * al))); img.alpha_composite(lay)
def label(img, t, a, b, s, xy, txy, col="#FFD23F"):
    if not (a <= t < b): return
    p = k(t, a, a + .35); al = 1 - k(t, b - .2, b); d = ImageDraw.Draw(img, "RGBA")
    ex = xy[0] + (txy[0] - xy[0]) * p; ey = xy[1] + (txy[1] - xy[1]) * p
    d.line([xy, (ex, ey)], fill=col + "%02x" % int(255 * al), width=7); d.ellipse([xy[0] - 14, xy[1] - 14, xy[0] + 14, xy[1] + 14], outline=col, width=6)
    if p >= 1:
        font = F(58); w = d.textlength(s, font=font) + 50; x0 = txy[0] - w / 2
        d.rounded_rectangle([x0, txy[1] - 46, x0 + w, txy[1] + 46], radius=46, fill=(12, 14, 20, int(220 * al)), outline=col, width=5); d.text((txy[0], txy[1] + 2), s, font=font, fill=col, anchor="mm")
PJ = {}; TPX = (1.0, 0, 0)
def lab(img, t, a, b, s, name, col="#FFD23F"):
    if not (a <= t < b): return
    p = PJ.get(name)
    if not p: return
    z, x0, y0 = TPX; x = (p[0] - x0) * z; y = (p[1] - y0) * z
    if not (90 < x < W - 90 and 480 < y < 1330): return
    ty = y - 300 if y - 300 > 560 else y + 300
    label(img, t, a, b, s, (x, y), (min(max(x, 300), 780), min(ty, 1250)), col)
def stamp(img, t, t0, s, col, dur=1.3):
    if not (t0 <= t < t0 + dur): return
    u = k(t, t0, t0 + .18); sc = 1.9 - .9 * u; al = 1 - k(t, t0 + dur - .3, t0 + dur)
    lay = Image.new("RGBA", (900, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); font = F(150)
    d.rounded_rectangle([20, 30, 880, 270], radius=26, outline=col, width=16); d.text((450, 152), s, font=font, fill=col, anchor="mm")
    lay = lay.rotate(-8, expand=True, resample=Image.BICUBIC); lay = lay.resize((int(lay.width * sc * .66), int(lay.height * sc * .66)))
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * al))); img.alpha_composite(lay, (int(W / 2 - lay.width / 2), int(640 - lay.height / 2)))
# punch-in micro-cuts on speech beats (zoom, focus x, focus y); shot changes reset to 1.0
SHOTS = [0, 3.6, 6.1, 7.6, 9.6, 12.4, 13.3, 14.35, 16.3, 17.9, 18.9, 20.5, 22.4, 23.7, 25.0, 25.6, 27.0, 28.6, 29.5, 30.7, 31.6, 33.2, 35.7, 37.2, 38.6, 39.9, 41.5, 42.3, 99]
CUTS = [1.56, 4.72, 6.16, 7.6, 9.6, 11.2, 13.04, 15.68, 17.15, 18.88, 20.72, 22.36, 23.68, 26.32, 27.92, 29.52, 32.0, 33.76, 35.68, 37.36, 38.92, 40.32, 41.24, 43.84]
CUTS = [c for c in CUTS if min(abs(c - sh) for sh in SHOTS) > .6]
ZL = [1.12, 1.0, 1.15, 1.06]
def punch(t):
    seg = max(i for i, a in enumerate(SHOTS) if t >= a); cs = [c for c in CUTS if SHOTS[seg] < c <= t]
    if not cs: return 1.0, .5, .5
    n = len(cs); z = ZL[(n - 1) % len(ZL)]
    return z, .5, .46
def sepia(im, amt):
    g = im.convert("L"); sep = Image.merge("RGB", [g.point(lambda v: min(255, int(v * 1.07 + 18))), g.point(lambda v: int(v * .9 + 8)), g.point(lambda v: int(v * .68))])
    return Image.blend(im, sep, amt)
def vignette():
    v = Image.new("L", (W, H), 0); d = ImageDraw.Draw(v)
    for i in range(40): d.ellipse([-260 + i * 9, -380 + i * 13, W + 260 - i * 9, H + 380 - i * 13], fill=int(i * 6.4))
    return v.filter(ImageFilter.GaussianBlur(60))
VIG = vignette(); BLACK = Image.new("RGB", (W, H), (0, 0, 0))
def frame(f):
    t = (f - 1) / FPS; base = Image.open(os.path.join(FR, f"f_{f:04d}.jpg")).convert("RGB")
    z, fx, fy = punch(t); global PJ, TPX
    jp = os.path.join(FR, f"f_{f:04d}.json"); PJ = json.load(open(jp)) if os.path.exists(jp) else {}; TPX = (1.0, 0, 0)
    if z > 1.001:
        cw, chh = W / z, H / z; x0 = min(max(fx * W - cw / 2, 0), W - cw); y0 = min(max(fy * H - chh / 2, 0), H - chh); TPX = (z, x0, y0)
        base = base.crop((int(x0), int(y0), int(x0 + cw), int(y0 + chh))).resize((W, H), Image.LANCZOS)
    if 31.6 <= t < 42.3: base = sepia(base, .78); base = ImageEnhance.Contrast(base).enhance(1.08)
    base = Image.composite(base, BLACK, VIG.point(lambda v: min(255, v + 120)))
    img = base.convert("RGBA"); d = ImageDraw.Draw(img, "RGBA")
    # top gradient for chips
    grad = Image.new("L", (1, 520)); [grad.putpixel((0, y), int(150 * (1 - y / 520))) for y in range(520)]
    img.alpha_composite(Image.merge("RGBA", [Image.new("L", (W, 520), 0)] * 3 + [grad.resize((W, 520))]), (0, 0))
    bot = Image.new("L", (1, 700)); [bot.putpixel((0, y), int(170 * (y / 700) ** 1.4)) for y in range(700)]
    img.alpha_composite(Image.merge("RGBA", [Image.new("L", (W, 700), 0)] * 3 + [bot.resize((W, 700))]), (0, H - 700))
    chip(img, t, .15, 3.7, "WHAT IF THE CABLES SNAP?", "#E8453C", 300, "#FFFFFF", 66)
    chip(img, t, 7.5, 9.85, "4 – 8 STEEL ROPES", "#FFFFFF", 300); chip(img, t, 9.9, 12.4, "1 ROPE CAN HOLD IT ALL", "#FFD23F", 300)
    chip(img, t, 12.45, 14.35, "ALL ROPES GONE", "#E8453C", 300, "#FFFFFF")
    chip(img, t, 14.5, 25.0, "SAFETY LAYER #1 · THE GOVERNOR", "#FFFFFF", 300, "#111111", 52)
    chip(img, t, 25.05, 31.6, "SAFETY LAYER #2 · THE WEDGES", "#FFFFFF", 300, "#111111", 52)
    chip(img, t, 31.7, 42.2, "1854 · NEW YORK CRYSTAL PALACE", "#E9D3A6", 300, "#2A1D10", 52)
    lab(img, t, 15.6, 20.6, "GOVERNOR", "gov")
    lab(img, t, 20.8, 22.4, "FLYWEIGHTS", "fly", "#FF6B5B"); lab(img, t, 22.5, 24.0, "RATCHET", "ratchet")
    lab(img, t, 25.7, 27.0, "LEVER", "lever"); lab(img, t, 27.4, 30.7, "SAFETY WEDGES", "wedge", "#FF9A3C")
    stamp(img, t, 24.1, "LOCKED", "#E8453C"); stamp(img, t, 30.75, "STOPPED", "#3FD27A", .8); stamp(img, t, 36.55, "CUT!", "#E8453C")
    if 39.85 <= t < 42.3:
        al = k(t, 39.85, 40.15) * (1 - k(t, 42.0, 42.3)); fk = FK(70)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.text((W / 2, 640), "“All safe, gentlemen.", font=fk, fill="#F6E6C4", anchor="mm", stroke_width=6, stroke_fill="#2A1D10"); dl.text((W / 2, 740), "All safe.”", font=fk, fill="#F6E6C4", anchor="mm", stroke_width=6, stroke_fill="#2A1D10")
        dl.text((W / 2, 830), "— Elisha Otis", font=FK(44), fill="#E9D3A6", anchor="mm", stroke_width=4, stroke_fill="#2A1D10")
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * al))); img.alpha_composite(lay)
    if t >= 42.4:
        al = k(t, 42.4, 42.8); img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(90 * al)))); lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle([170, 230, 910, 380], radius=75, fill=(232, 69, 60, 245)); dl.text((540, 307), "FOLLOW FOR MORE", font=F(78), fill="#FFFFFF", anchor="mm")
        dl.text((540, 480), "COMMENT WHAT I SHOULD CRACK OPEN NEXT", font=F(50), fill="#FFD23F", anchor="mm", stroke_width=8, stroke_fill="#101010")
        dl.text((540, 1840), "Sources: HowStuffWorks · Otis · Britannica · ASME A17.1", font=FK(34), fill="#EEEEEE", anchor="mm", stroke_width=4, stroke_fill="#000000")
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * al))); img.alpha_composite(lay)
    caption(ImageDraw.Draw(img, "RGBA"), t)
    for c in (3.6, 12.4, 14.35, 25.0, 31.6, 42.3):   # flash cuts
        dd = abs(t - c)
        if dd < .09: img.alpha_composite(Image.new("RGBA", img.size, (255, 255, 255, int(150 * (1 - dd / .09)))))
    if t < .2: img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * (1 - t / .2)))))
    return img.convert("RGB")
if STILLS:
    os.makedirs(OUT, exist_ok=True)
    for f in [int(x) for x in STILLS.split(",")]:
        if os.path.exists(os.path.join(FR, f"f_{f:04d}.jpg")): frame(f).resize((540, 960)).save(os.path.join(OUT, f"o_{f:04d}.jpg"), quality=88)
    sys.exit(0)
n = len([x for x in os.listdir(FR) if x.endswith(".jpg")])
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p", "video.mp4"], stdin=subprocess.PIPE)
for f in range(1, n + 1): p.stdin.write(frame(f).tobytes())
p.stdin.close(); p.wait()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "video.mp4", "-i", os.path.join(D, "vo.mp3"), "-i", "music.wav", "-i", "sfx.wav", "-filter_complex",
                "[1:a]aresample=44100,volume=1.0,asplit=2[vo][sc];[2:a]volume=0.16[m];[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];[3:a]volume=0.55[s];[vo][md][s]amix=inputs=3:normalize=0,afade=t=out:st=45.3:d=0.7,loudnorm=I=-14:TP=-1.2[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], check=True)
print("done", OUT)
