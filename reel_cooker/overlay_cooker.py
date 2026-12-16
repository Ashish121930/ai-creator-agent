# usage: python overlay_cooker.py LANG(en|hi) FRAMES_DIR OUT.mp4 [stills: "1,40,.."]
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); LANG = sys.argv[1]; FR = sys.argv[2]; OUT = sys.argv[3]; STILLS = sys.argv[4] if len(sys.argv) > 4 else None
W, H, FPS = 1080, 1920, 24
HI = LANG == "hi"
FN = "Mukta-ExtraBold.ttf" if HI else "Anton-Regular.ttf"
F = lambda s: ImageFont.truetype(os.path.join(D, FN), int(s)); FA = lambda s: ImageFont.truetype(os.path.join(D, "Anton-Regular.ttf"), int(s))
TL = json.load(open(os.path.join(D, "timeline.json"))); B = TL["starts"] + [TL["ends"][-1]]; TOTAL = TL["total"]
WORDS = json.load(open(os.path.join(D, f"words_{LANG}.json")))
def cl(x, a=0., b=1.): return max(a, min(b, x))
def k(t, a, b): return cl((t - a) / (b - a)) if b != a else 1.
def back(x): x = cl(x); c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
CH = []; cur = []
for w in WORDS:
    cur.append(w)
    if len(cur) >= (3 if HI else 4) or w["w"][-1] in ".,?!।" or w["beat"] != (WORDS[WORDS.index(w) + 1]["beat"] if WORDS.index(w) + 1 < len(WORDS) else w["beat"]): CH.append(cur); cur = []
if cur: CH.append(cur)
def clean(s): return s.strip().strip(".,?!।") if HI else s.strip().strip(".,?!").upper()
def txt(d, xy, s, font, fill, stroke=10, anchor="mm", sc="#101010"): d.text(xy, s, font=font, fill=fill, stroke_width=stroke, stroke_fill=sc, anchor=anchor)
def caption(d, t):
    for ch in CH:
        if ch[0]["s"] - .05 <= t < ch[-1]["e"] + .2:
            words = [clean(w["w"]) for w in ch]; base = 80 if HI else 92; font = F(base); sp = 22
            widths = [d.textlength(w, font=font) for w in words]; tw = sum(widths) + sp * (len(words) - 1)
            if tw > 980: font = F(int(base * 980 / tw)); widths = [d.textlength(w, font=font) for w in words]; tw = sum(widths) + sp * (len(words) - 1)
            x = (W - tw) / 2; y = 1450
            for w, wd, wo in zip(words, widths, ch):
                act = wo["s"] - .03 <= t < wo["e"] + .06; txt(d, (x + wd / 2, y), w, font, "#FFD23F" if act else "#FFFFFF", 12, "mm"); x += wd + sp
            return
def chip(img, t, a, b, s, col="#FFD23F", y=290, tc="#111111", size=60):
    if not (a <= t < b): return
    sc = back(k(t, a, a + .3)); al = 1 - k(t, b - .2, b)
    if sc <= .01 or al <= 0: return
    font = F(size * sc); d = ImageDraw.Draw(img, "RGBA"); w = d.textlength(s, font=font) + 70 * sc; w = min(w, 1020)
    h = size * 1.5 * sc; lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    dl.rounded_rectangle([W / 2 - w / 2, y - h / 2, W / 2 + w / 2, y + h / 2], radius=h / 2, fill=col); dl.text((W / 2, y + 2), s, font=font, fill=tc, anchor="mm")
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * al))); img.alpha_composite(lay)
def stamp(img, t, t0, s, col, dur=1.5, y=700, size=190):
    if not (t0 <= t < t0 + dur): return
    u = k(t, t0, t0 + .18); sc = 1.9 - .9 * u; al = 1 - k(t, t0 + dur - .3, t0 + dur)
    lay = Image.new("RGBA", (900, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); f = F(size) if not HI else F(size * .8)
    d.rounded_rectangle([20, 30, 880, 300], radius=28, outline=col, width=16); d.text((450, 165), s, font=f, fill=col, anchor="mm")
    lay = lay.rotate(-7, expand=True, resample=Image.BICUBIC); lay = lay.resize((int(lay.width * sc * .8), int(lay.height * sc * .8)))
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * al))); img.alpha_composite(lay, (int(W / 2 - lay.width / 2), int(y - lay.height / 2)))
def lerp(a, b, u): return a + (b - a) * u
def counter(img, t):
    a0 = B[1] + .0; a1 = B[3] - .2
    if not (B[0] + 4.4 <= t < a1): return
    al = k(t, B[0] + 4.4, B[0] + 4.8) * (1 - k(t, a1 - .3, a1))
    u = cl((t - (B[2] + 4.5)) / 4.5); u = u * u * (3 - 2 * u)
    c = lerp(100, 121, u) if t >= B[2] else 100; fv = lerp(212, 250, u) if t >= B[2] else 212
    col = (255, int(lerp(255, 120, u)), int(lerp(255, 40, u)))
    big = f"{c:.0f}°C" if HI else f"{fv:.0f}°F"; small = "" if HI else f"{c:.0f}°C"
    sub = ("पानी का उबाल-बिंदु" if HI else "WATER BOILS AT")
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([250, 380, 830, 640 if small else 600], radius=40, fill=(8, 12, 20, 190), outline=(255, 210, 63, 255), width=5)
    d.text((540, 425), sub, font=F(46), fill="#FFD23F", anchor="mm"); d.text((540, 520), big, font=FA(150), fill=col, anchor="mm", stroke_width=4, stroke_fill="#101010")
    if small: d.text((540, 612), small, font=FA(52), fill="#CFE6FF", anchor="mm")
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * al))); img.alpha_composite(lay)
T = {
 "en": dict(c1="WHY DOES IT WHISTLE?", c2="OPEN POT · NO MATTER THE FLAME", c3="LID LOCKED · STEAM TRAPPED", c4="THE WEIGHT VALVE", c5a="BACKUP 1 · FOOD CLOGS THE VENT", c5b="BACKUP 2 · SAFETY VALVE OPENS", c5c="BACKUP 3 · RUBBER RING RELEASES", c5d="3 LAYERS OF SAFETY", c6="1679 · DENIS PAPIN", c6b="THE STEAM DIGESTER", s1="1", s2="2", s3="3", cta1="SUBSCRIBE", cta2="COMMENT: WHAT SHOULD I EXPLAIN NEXT?", src="Sources: Modernist Cuisine · HyperPhysics · Wikipedia · HowStuffWorks"),
 "hi": dict(c1="सीटी क्यों बजती है?", c2="खुला बर्तन · आँच कितनी भी हो", c3="ढक्कन बंद · भाप फँसी", c4="वेट वाल्व (सीटी)", c5a="बैकअप 1 · वेंट बंद हो गया", c5b="बैकअप 2 · सेफ्टी वाल्व खुला", c5c="बैकअप 3 · रबर रिंग निकली", c5d="3 सुरक्षा परतें", c6="1679 · डेनिस पेपिन", c6b="पहला प्रेशर कुकर", s1="1", s2="2", s3="3", cta1="सब्सक्राइब करो", cta2="कमेंट: अगला कौन सा विषय?", src="Sources: Modernist Cuisine · HyperPhysics · Wikipedia · HowStuffWorks")}[LANG]
def vignette():
    v = Image.new("L", (W, H), 0); d = ImageDraw.Draw(v)
    for i in range(40): d.ellipse([-260 + i * 9, -380 + i * 13, W + 260 - i * 9, H + 380 - i * 13], fill=int(i * 6.4))
    return v.filter(ImageFilter.GaussianBlur(60))
VIG = vignette().point(lambda v: min(255, v + 150)); BLACK = Image.new("RGB", (W, H), (0, 0, 0))
GT = Image.new("L", (1, 520)); [GT.putpixel((0, y), int(140 * (1 - y / 520))) for y in range(520)]; GT = GT.resize((W, 520))
GB = Image.new("L", (1, 760)); [GB.putpixel((0, y), int(185 * (y / 760) ** 1.4)) for y in range(760)]; GB = GB.resize((W, 760))
GTL = Image.merge("RGBA", [Image.new("L", (W, 520), 0)] * 3 + [GT]); GBL = Image.merge("RGBA", [Image.new("L", (W, 760), 0)] * 3 + [GB])
def pick(f):
    g = f
    while g > 0 and not os.path.exists(os.path.join(FR, f"f_{g:04d}.jpg")): g -= 1
    if g != f: print("missing", f, "using", g, flush=True)
    return os.path.join(FR, f"f_{g:04d}.jpg")
def frame(f):
    t = (f - 1) / FPS; base = Image.open(pick(f)).convert("RGB"); base = Image.composite(base, BLACK, VIG)
    img = base.convert("RGBA"); img.alpha_composite(GTL, (0, 0)); img.alpha_composite(GBL, (0, H - 760))
    chip(img, t, .15, B[1] - .1, T["c1"], "#E8453C", 290, "#FFFFFF", 64)
    chip(img, t, B[1] + .1, B[2] - .1, T["c2"], "#FFFFFF", 290, "#111111", 50)
    chip(img, t, B[2] + .1, B[3] - .1, T["c3"], "#FFD23F", 290, "#111111", 50)
    chip(img, t, B[3] + .1, B[4] - .1, T["c4"], "#FFFFFF", 290, "#111111", 56)
    u0 = B[4]
    chip(img, t, u0 + .1, u0 + 2.2, T["c5a"], "#7CE08A", 290, "#111111", 48); chip(img, t, u0 + 2.35, u0 + 4.8, T["c5b"], "#FF6B5B", 290, "#FFFFFF", 48)
    chip(img, t, u0 + 4.95, u0 + 8.0, T["c5c"], "#FFD23F", 290, "#111111", 48); chip(img, t, u0 + 8.15, B[5] - .05, T["c5d"], "#FFFFFF", 290, "#111111", 56)
    stamp(img, t, u0 + .35, T["s1"], "#7CE08A", 1.4, 780); stamp(img, t, u0 + 2.45, T["s2"], "#FF6B5B", 1.4, 780); stamp(img, t, u0 + 5.05, T["s3"], "#FFD23F", 1.4, 780)
    chip(img, t, B[5] + .1, B[6] - .1, T["c6"], "#E9D3A6", 290, "#2A1D10", 56); chip(img, t, B[5] + .6, B[6] - .1, T["c6b"], "#FFFFFF", 390, "#2A1D10", 44)
    counter(img, t)
    if t >= B[6] + .5:
        al = k(t, B[6] + .5, B[6] + .9); lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle([140, 230, 940, 390], radius=80, fill=(232, 69, 60, 245)); dl.text((540, 312), T["cta1"], font=F(86), fill="#FFFFFF", anchor="mm")
        dl.text((540, 480), T["cta2"], font=F(46), fill="#FFD23F", anchor="mm", stroke_width=7, stroke_fill="#101010")
        dl.text((540, 1850), T["src"], font=ImageFont.truetype(os.path.join(D, "Kalam-Bold.ttf"), 28), fill="#DDDDDD", anchor="mm", stroke_width=3, stroke_fill="#000000")
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * al))); img.alpha_composite(lay)
    caption(ImageDraw.Draw(img, "RGBA"), t)
    for c in B[1:7]:
        dd = abs(t - c)
        if dd < .08: img.alpha_composite(Image.new("RGBA", img.size, (255, 255, 255, int(130 * (1 - dd / .08)))))
    if t < .2: img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * (1 - t / .2)))))
    return img.convert("RGB")
if STILLS:
    os.makedirs(OUT, exist_ok=True)
    for f in [int(x) for x in STILLS.split(",")]:
        if os.path.exists(os.path.join(FR, f"f_{f:04d}.jpg")): frame(f).resize((540, 960)).save(os.path.join(OUT, f"o_{LANG}_{f:04d}.jpg"), quality=88)
    sys.exit(0)
n = TL["total"] and int(round(TL["total"] * FPS))
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p", f"video_{LANG}.mp4"], stdin=subprocess.PIPE)
for f in range(1, n + 1): p.stdin.write(frame(f).tobytes())
p.stdin.close(); p.wait()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"video_{LANG}.mp4", "-i", os.path.join(D, f"vo_{LANG}.wav"), "-i", os.path.join(D, "music.wav"), "-i", os.path.join(D, "sfx.wav"), "-filter_complex",
  f"[1:a]aresample=44100,asplit=2[vo][sc];[2:a]volume=0.5[m];[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];[3:a]volume=0.7[s];[vo][md][s]amix=inputs=3:normalize=0,afade=t=out:st={TOTAL-.7:.2f}:d=0.7,loudnorm=I=-14:TP=-1.2[a]",
  "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], check=True)
print("done", OUT)
