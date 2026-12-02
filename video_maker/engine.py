"""
Video Maker engine — turns a shot list (JSON) + voice + images into a finished 1080p video.

Shot types
  image : a still image with a smooth camera move (Ken Burns), optional shake
  lex   : Lex (green-screen poses) over a blurred background plate, lip-synced to the voice
  title : a case-file title card with a stamp slam
  bars  : an animated bar graphic over a dimmed background plate

Everything is drawn with numpy/OpenCV/Pillow and piped into ffmpeg. No paid tools.
"""
from __future__ import annotations

import json
import math
import subprocess
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
XF = 0.30   # crossfade seconds between shots


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def ease(t: float) -> float:
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def ease_out_back(t: float, s: float = 1.6) -> float:
    t = min(max(t, 0.0), 1.0) - 1
    return 1 + t * t * ((s + 1) * t + s)


def lerp(a, b, t):
    return a + (b - a) * t


@lru_cache(maxsize=64)
def load_rgb(path: str, long_side: int = 2600) -> np.ndarray:
    im = Image.open(path).convert("RGB")
    scale = long_side / max(im.size)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    return np.asarray(im).astype(np.float32) / 255.0


def cover_view(src: np.ndarray, cx: float, cy: float, zoom: float) -> np.ndarray:
    """Crop src around (cx, cy) [0..1] with zoom (1 = fill frame) and return a WxH frame."""
    sh, sw = src.shape[:2]
    base = max(W / sw, H / sh)
    s = base * zoom
    vw, vh = W / s, H / s
    x0 = min(max(cx * sw - vw / 2, 0), sw - vw)
    y0 = min(max(cy * sh - vh / 2, 0), sh - vh)
    M = np.array([[s, 0, -x0 * s], [0, s, -y0 * s]], dtype=np.float32)
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


@lru_cache(maxsize=32)
def keyed(path: str, height: int) -> tuple[np.ndarray, np.ndarray]:
    """Green-screen key -> (rgb, alpha) scaled to `height`."""
    bgr = cv2.imread(path)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    g = cv2.inRange(hsv, (35, 80, 60), (90, 255, 255))
    alpha = 1.0 - cv2.GaussianBlur(g, (5, 5), 0).astype(np.float32) / 255.0
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    # de-spill: pull green down to max(r, b) on edges
    r, gch, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    rgb[..., 1] = np.minimum(gch, np.maximum(r, b) * 1.05)
    s = height / rgb.shape[0]
    size = (round(rgb.shape[1] * s), height)
    return cv2.resize(rgb, size, interpolation=cv2.INTER_AREA), cv2.resize(alpha, size, interpolation=cv2.INTER_AREA)


def paste(frame, rgb, alpha, x, y):
    h, w = alpha.shape
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0:
        return
    a = alpha[y0 - y:y1 - y, x0 - x:x1 - x, None]
    frame[y0:y1, x0:x1] = frame[y0:y1, x0:x1] * (1 - a) + rgb[y0 - y:y1 - y, x0 - x:x1 - x] * a


def blur_plate(path: str, dim: float = 0.62) -> np.ndarray:
    v = cover_view(load_rgb(path), 0.5, 0.5, 1.05)
    v = cv2.GaussianBlur(v, (0, 0), 12)
    return v * dim


# ---------------------------------------------------------------------------
# text (Pillow) -> RGBA layer cached per string
# ---------------------------------------------------------------------------
class Fonts:
    def __init__(self, anton: str, mono: str):
        self.anton, self.mono = anton, mono

    @lru_cache(maxsize=64)
    def get(self, kind: str, size: int):
        return ImageFont.truetype(self.anton if kind == "anton" else self.mono, size)


def text_layer(fonts: Fonts, parts: list[tuple[str, tuple]], size: int, kind="anton",
               stroke=6, pad=20) -> tuple[np.ndarray, np.ndarray]:
    """parts = [(text, rgb255), ...] drawn in one line. Returns (rgb, alpha) float arrays."""
    f = fonts.get(kind, size)
    widths = [f.getlength(t) for t, _ in parts]
    tw = int(sum(widths)) + pad * 2
    th = int(size * 1.35) + pad * 2
    img = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = pad
    for (t, col), w in zip(parts, widths):
        d.text((x, pad), t, font=f, fill=col + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
        x += w
    a = np.asarray(img).astype(np.float32) / 255.0
    return a[..., :3], a[..., 3]


def label_layer(fonts: Fonts, text: str, size=46) -> tuple[np.ndarray, np.ndarray]:
    """Red/yellow noir label: yellow Anton text on a dark red tab."""
    f = fonts.get("anton", size)
    tw = int(f.getlength(text)) + 56
    th = int(size * 1.5)
    img = Image.new("RGBA", (tw + 14, th + 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, tw + 8, th + 8], fill=(0, 0, 0, 140))           # shadow
    d.rectangle([0, 0, tw, th], fill=(120, 18, 18, 235))
    d.rectangle([0, 0, 10, th], fill=(245, 190, 40, 255))
    d.text((32, int(size * 0.12)), text, font=f, fill=(255, 214, 60, 255))
    a = np.asarray(img).astype(np.float32) / 255.0
    return a[..., :3], a[..., 3]


# ---------------------------------------------------------------------------
# finishing: grade, vignette, grain, dust
# ---------------------------------------------------------------------------
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIGNETTE = (1 - 0.42 * (((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2) ** 1.2)[..., None]
VIGNETTE = np.clip(VIGNETTE, 0.45, 1.0)
_rng = np.random.default_rng(7)
GRAIN = [(_rng.standard_normal((H // 2, W // 2)).astype(np.float32)) for _ in range(6)]


def finish(frame: np.ndarray, fi: int) -> np.ndarray:
    f = frame * VIGNETTE
    g = cv2.resize(GRAIN[fi % len(GRAIN)], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    f = f + g * 0.018
    # gentle warm grade + contrast
    f = (f - 0.5) * 1.06 + 0.5
    f[..., 0] *= 1.02
    f[..., 2] *= 0.98
    return np.clip(f, 0, 1)


# ---------------------------------------------------------------------------
# audio-driven lip sync
# ---------------------------------------------------------------------------
def mouth_track(voice: str, total: float) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", voice, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32)
    n = int(total * FPS) + 2
    hop = 16000 / FPS
    rms = np.array([np.sqrt(np.mean(a[int(i * hop):int((i + 1) * hop)] ** 2)) if int(i * hop) < len(a) else 0
                    for i in range(n)])
    thr = np.percentile(rms[rms > 0], 45) if (rms > 0).any() else 1
    open_ = rms > thr
    # flap: alternate open/closed while talking so the mouth moves, min 2-frame holds
    out = np.zeros(n, bool)
    hold = 0
    state = False
    for i in range(n):
        if hold > 0:
            hold -= 1
        else:
            target = open_[i] and not state if open_[i] else False
            if target != state:
                state = target
                hold = 2
        out[i] = state
    return out


# ---------------------------------------------------------------------------
# shot renderers
# ---------------------------------------------------------------------------
class Renderer:
    def __init__(self, spec: dict, base: Path):
        self.spec, self.base = spec, base
        self.fonts = Fonts(spec["fonts"]["anton"], spec["fonts"]["mono"])
        self.words = json.load(open(base / spec["words"]))
        self.total = spec.get("duration") or (self.words[-1][1] + 0.8)
        self.mouth = mouth_track(str(base / spec["voice"]), self.total)
        self.shots = spec["shots"]
        self.captions = self._caption_chunks()
        self.hi = {w.lower() for w in spec.get("highlight", [])}

    def p(self, rel):
        return str(self.base / rel)

    # ---- shots ------------------------------------------------------------
    def draw_shot(self, sh: dict, t: float, fi: int) -> np.ndarray:
        k = (t - sh["start"]) / max(sh["end"] - sh["start"], 0.01)
        kind = sh["type"]
        if kind == "image":
            a, b = sh.get("from", [0.5, 0.5, 1.0]), sh.get("to", [0.5, 0.5, 1.12])
            e = ease(k) if sh.get("ease", True) else k
            cx, cy, z = (lerp(a[i], b[i], e) for i in range(3))
            if sh.get("shake"):
                amp = sh["shake"] / 1000
                cx += amp * math.sin(t * 23.0)
                cy += amp * math.cos(t * 19.0)
            fr = cover_view(load_rgb(self.p(sh["src"])), cx, cy, z)
        elif kind == "lex":
            fr = self._plate(sh["plate"]).copy()
            pose = sh["pose"]
            for at, name in sh.get("poses", []):
                if t >= at:
                    pose = name
            is_open = self.mouth[min(fi, len(self.mouth) - 1)] and sh.get("talk", True)
            path = self.p(f"{sh['poses_dir']}/{pose}_{'open' if is_open else 'closed'}.png")
            hgt = int(H * sh.get("scale", 0.92))
            breathe = 1 + 0.008 * math.sin(t * 2.2)
            rgb, al = keyed(path, hgt)
            if abs(breathe - 1) > 0.001:
                sz = (round(rgb.shape[1] * breathe), round(rgb.shape[0] * breathe))
                rgb, al = cv2.resize(rgb, sz), cv2.resize(al, sz)
            enter = ease_out_back(min((t - sh["start"]) / 0.45, 1))
            ys, xs = np.nonzero(al > 0.5)                      # visible character box
            cx_char = (xs.min() + xs.max()) / 2 if len(xs) else rgb.shape[1] / 2
            target = W * sh.get("x", 0.6)
            x = int(target - cx_char + (1 - enter) * 260)
            vis_w = (xs.max() - xs.min()) if len(xs) else 0
            x = min(x, int(W - 40 - (xs.max() if len(xs) else rgb.shape[1])))
            y = H - rgb.shape[0] + int(sh.get("y", 30))
            paste(fr, rgb, al, x, y)
        elif kind == "title":
            fr = self._title(sh, t)
        elif kind == "bars":
            fr = self._bars(sh, t)
        else:
            raise ValueError(kind)
        if sh.get("label"):
            self._label(fr, sh["label"], t - sh["start"])
        return fr

    @lru_cache(maxsize=8)
    def _plate(self, src):
        return blur_plate(self.p(src))

    def _label(self, fr, text, dt):
        rgb, al = label_layer(self.fonts, text)
        slide = ease(min(dt / 0.35, 1))
        x = int(-rgb.shape[1] + slide * (rgb.shape[1] + 60))
        paste(fr, rgb, al * slide, x, 60)

    def _title(self, sh, t):
        dt = t - sh["start"]
        fr = cover_view(load_rgb(self.p(sh["plate"])), 0.5, 0.5, 1.05 + 0.03 * dt)
        fr = cv2.GaussianBlur(fr, (0, 0), 10) * 0.35
        # case-file folder
        folder = Image.new("RGBA", (1180, 640), (0, 0, 0, 0))
        d = ImageDraw.Draw(folder)
        d.rounded_rectangle([0, 40, 1180, 640], 18, fill=(205, 160, 90, 255), outline=(60, 35, 10, 255), width=6)
        d.rounded_rectangle([40, 0, 420, 70], 14, fill=(205, 160, 90, 255), outline=(60, 35, 10, 255), width=6)
        d.rectangle([60, 120, 1120, 580], fill=(236, 224, 196, 255))
        mono = self.fonts.get("mono", 44)
        d.text((100, 150), "CONFIDENTIAL  //  FOLLOW THE MONEY", font=mono, fill=(70, 50, 30, 255))
        title = sh["title"]
        n = int(min(max((dt - 0.5) / 1.1, 0), 1) * len(title))      # typewriter
        big = self.fonts.get("anton", 96)
        d.text((100, 250), title[:n], font=big, fill=(35, 25, 15, 255))
        f = np.asarray(folder).astype(np.float32) / 255.0
        rise = ease(min(dt / 0.4, 1))
        paste(fr, f[..., :3], f[..., 3], (W - 1180) // 2, int(220 + (1 - rise) * 120))
        # stamp slam
        if dt > 0.25:
            st = Image.new("RGBA", (620, 220), (0, 0, 0, 0))
            sd = ImageDraw.Draw(st)
            sd.rounded_rectangle([8, 8, 612, 212], 20, outline=(200, 25, 25, 255), width=14)
            sf = self.fonts.get("anton", 130)
            txt = sh.get("stamp", "CASE #4")
            sd.text(((620 - sf.getlength(txt)) / 2, 22), txt, font=sf, fill=(200, 25, 25, 255))
            st = st.rotate(-8, expand=True, resample=Image.BICUBIC)
            s = np.asarray(st).astype(np.float32) / 255.0
            k = min((dt - 0.25) / 0.18, 1)
            scale = 1.8 - 0.8 * ease(k)
            rgb = cv2.resize(s[..., :3], None, fx=scale, fy=scale)
            al = cv2.resize(s[..., 3], None, fx=scale, fy=scale) * min(k * 1.5, 1) * 0.92
            paste(fr, rgb, al, W // 2 + 330 - rgb.shape[1] // 2, 765 - rgb.shape[0] // 2)
        return fr

    def _bars(self, sh, t):
        dt = t - sh["start"]
        fr = self._plate(sh["plate"]).copy() * 0.9
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        lab = self.fonts.get("anton", 54)
        small = self.fonts.get("mono", 30)
        base_y = 700
        for i, bar in enumerate(sh["bars"]):
            x = W // 2 - 450 + i * 600
            k = ease(min(max((dt - bar.get("delay", 0)) / 1.2, 0), 1))
            h = int(bar["h"] * 440 * k)
            col = tuple(bar["color"])
            d.rectangle([x, base_y - h, x + 300, base_y], fill=col + (235,), outline=(0, 0, 0, 255), width=5)
            d.text((x + 150 - lab.getlength(bar["name"]) / 2, base_y + 20), bar["name"], font=lab,
                   fill=(255, 235, 200, 255), stroke_width=4, stroke_fill=(0, 0, 0, 255))
            arrow = bar.get("arrow", "")
            if arrow and k > 0.95:
                af = self.fonts.get("anton", 110)
                d.text((x + 150 - af.getlength(arrow) / 2, base_y - h - 150), arrow, font=af,
                       fill=col + (255,), stroke_width=6, stroke_fill=(0, 0, 0, 255))
        d.line([W // 2 - 520, base_y, W // 2 + 520, base_y], fill=(255, 235, 200, 255), width=6)
        if sh.get("note"):
            d.text((W // 2 - small.getlength(sh["note"]) / 2, base_y + 100), sh["note"], font=small, fill=(220, 210, 190, 200))
        a = np.asarray(img).astype(np.float32) / 255.0
        paste(fr, a[..., :3], a[..., 3], 0, 0)
        return fr

    # ---- captions ---------------------------------------------------------
    def _caption_chunks(self):
        merged = []
        for s, e, w in self.words:
            if merged and w.strip(".,") in ("%", "percent") and merged[-1][2][-1].isdigit():
                merged[-1] = [merged[-1][0], e, merged[-1][2] + "%" + w.strip("%")]
            else:
                merged.append([s, e, w])
        self.words = merged
        chunks, cur = [], []
        for s, e, w in self.words:
            cur.append((s, e, w))
            n = len(cur)
            if w.endswith((".", "?", "!", ",", ";")) or n >= 4:
                chunks.append(cur)
                cur = []
        if cur:
            chunks.append(cur)
        return [(c[0][0], c[-1][1], c) for c in chunks]

    def draw_caption(self, fr, t):
        for i, (s, e, ws) in enumerate(self.captions):
            nxt = self.captions[i + 1][0] if i + 1 < len(self.captions) else e + 0.6
            if s - 0.05 <= t < min(e + 0.5, nxt):
                parts = []
                for (ws_, we_, w) in ws:
                    clean = w.strip(".,?!;:").lower()
                    hot = clean in self.hi or any(ch.isdigit() for ch in clean)
                    col = (255, 205, 40) if hot else (255, 255, 255)
                    if t < ws_:
                        col = tuple(int(c * 0.55) for c in col)   # upcoming words dimmed (karaoke)
                    parts.append((w.strip(",;") + " ", col))
                rgb, al = text_layer(self.fonts, parts, 66)
                pop = 0.92 + 0.08 * ease(min((t - s) / 0.12, 1))
                if pop < 0.999:
                    sz = (round(rgb.shape[1] * pop), round(rgb.shape[0] * pop))
                    rgb, al = cv2.resize(rgb, sz), cv2.resize(al, sz)
                paste(fr, rgb, al, (W - rgb.shape[1]) // 2, H - 190)
                return

    # ---- main loop -------------------------------------------------------
    def frame(self, fi: int) -> np.ndarray:
        t = fi / FPS
        cur = [s for s in self.shots if s["start"] - XF / 2 <= t < s["end"] + XF / 2]
        if not cur:
            fr = np.zeros((H, W, 3), np.float32)
        elif len(cur) == 1 or cur[-1].get("cut"):
            fr = self.draw_shot(cur[-1], t, fi)
        else:
            a, b = cur[0], cur[-1]
            k = ease((t - (b["start"] - XF / 2)) / XF)
            fa, fb = self.draw_shot(a, t, fi), self.draw_shot(b, t, fi)
            if b.get("whip"):
                shift = int(k * W * 0.35)
                fa = np.roll(fa, -shift, axis=1)
                fb = np.roll(fb, int((1 - k) * W * 0.35), axis=1)
                fa = cv2.blur(fa, (61, 1))
                fb = cv2.blur(fb, (int(1 + 60 * (1 - k)) | 1, 1))
            fr = fa * (1 - k) + fb * k
        self.draw_caption(fr, t)
        fade_out = self.spec.get("fade_out", 0.8)
        if t > self.total - fade_out:
            fr = fr * max((self.total - t) / fade_out, 0)
        if t < 0.25:
            fr = fr * (t / 0.25)
        return finish(fr, fi)

    def render(self, out: str, start: float = 0, end: float | None = None, scale: float = 1.0):
        end = end or self.total
        ow, oh = int(W * scale) // 2 * 2, int(H * scale) // 2 * 2
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ow}x{oh}",
               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
               "-pix_fmt", "yuv420p", out]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for fi in range(int(start * FPS), int(end * FPS)):
            fr = (self.frame(fi) * 255).astype(np.uint8)
            if scale != 1.0:
                fr = cv2.resize(fr, (ow, oh), interpolation=cv2.INTER_AREA)
            proc.stdin.write(fr.tobytes())
        proc.stdin.close()
        proc.wait()

    def still(self, t: float, out: str):
        fr = (self.frame(int(t * FPS)) * 255).astype(np.uint8)
        Image.fromarray(fr).save(out)
