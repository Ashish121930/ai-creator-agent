"""
Lex Animator v1 — free 2D animation building blocks (CPU only, no paid tools).

  ParallaxScene : one still image -> 2.5D camera move (depth layers + inpainted plates)
  LexRig        : green-screen pose -> living character (breath, sway, head tilt,
                  blinks, pose "pop" switches, audio lip-flap)
  LineChart     : animated chart (grid draw-in, lines drawing on, glowing tip, counter)
  Dust          : floating light particles for atmosphere

Depth comes from Depth Anything V2 Small (Apache-2.0), run once per image and cached.
"""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30


def smooth(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def ease_out_back(t, s=1.7):
    t = min(max(t, 0.0), 1.0) - 1
    return 1 + t * t * ((s + 1) * t + s)


# ---------------------------------------------------------------------------
# depth
# ---------------------------------------------------------------------------
_DEPTH_PIPE = None


def depth_map(path: str) -> np.ndarray:
    """0..1 depth (1 = near), cached next to the image as <name>_depth.npy."""
    cache = Path(path).with_name(Path(path).stem + "_depth.npy")
    if cache.exists():
        return np.load(cache)
    global _DEPTH_PIPE
    if _DEPTH_PIPE is None:
        from transformers import pipeline
        _DEPTH_PIPE = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="cpu")
    im = Image.open(path).convert("RGB")
    d = np.asarray(_DEPTH_PIPE(im)["predicted_depth"].squeeze().numpy(), np.float32)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    d = np.asarray(Image.fromarray(d).resize(im.size, Image.BICUBIC), np.float32)
    np.save(cache, d)
    return d


# ---------------------------------------------------------------------------
# 2.5D parallax
# ---------------------------------------------------------------------------
class ParallaxScene:
    """Split an image into depth layers; each layer gets its own plate with the
    nearer layers inpainted away, so moving the camera reveals clean background."""

    def __init__(self, path: str, layers: int = 4, long_side: int = 2400):
        im = Image.open(path).convert("RGB")
        s = long_side / max(im.size)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        rgb = np.asarray(im).astype(np.float32) / 255.0
        d = cv2.resize(depth_map(path), (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_LINEAR)
        d = cv2.GaussianBlur(d, (0, 0), 1.5)
        cuts = np.quantile(d, np.linspace(0, 1, layers + 1)[1:-1])
        self.layers = []           # (rgb, alpha, depth_value), far -> near
        bounds = [-1.0, *cuts, 2.0]
        for i in range(layers):
            lo, hi = bounds[i], bounds[i + 1]
            # this layer = everything at or nearer than lo (so far layers stay complete under near ones)
            mask = (d >= lo).astype(np.float32) if i > 0 else np.ones_like(d)
            mask = cv2.GaussianBlur(mask, (0, 0), 1.2)
            nearer = (d >= hi).astype(np.uint8)
            plate = rgb
            if i < layers - 1 and nearer.any():
                plate = self._inpaint(rgb, nearer)
            dv = float(np.median(d[(d >= max(lo, 0)) & (d < min(hi, 1.0001))])) if i > 0 else 0.0
            self.layers.append((plate, mask, dv))
        self.sh, self.sw = rgb.shape[:2]

    @staticmethod
    def _inpaint(rgb, mask):
        small = cv2.resize((rgb * 255).astype(np.uint8), None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
        m = cv2.resize(mask * 255, (small.shape[1], small.shape[0]), interpolation=cv2.INTER_NEAREST)
        m = cv2.dilate(m, np.ones((5, 5), np.uint8))
        fill = cv2.inpaint(cv2.cvtColor(small, cv2.COLOR_RGB2BGR), m, 7, cv2.INPAINT_TELEA)
        fill = cv2.cvtColor(fill, cv2.COLOR_BGR2RGB)
        fill = cv2.resize(fill, (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        fill = cv2.GaussianBlur(fill, (0, 0), 3)
        big = cv2.dilate(mask, np.ones((9, 9), np.uint8)).astype(np.float32)[..., None]
        return rgb * (1 - big) + fill * big

    def render(self, zoom: float, pan_x: float, pan_y: float, strength: float = 1.0) -> np.ndarray:
        """zoom: camera push (1 = cover), pan in fraction of frame; nearer layers move more."""
        base = max(W / self.sw, H / self.sh) * 1.08
        out = np.zeros((H, W, 3), np.float32)
        for plate, mask, dv in self.layers:
            k = 0.35 + 0.9 * dv * strength          # parallax factor for this depth
            s = base * (1 + (zoom - 1) * k)
            tx = W / 2 - self.sw * s / 2 + pan_x * W * k
            ty = H / 2 - self.sh * s / 2 + pan_y * H * k
            M = np.array([[s, 0, tx], [0, s, ty]], np.float32)
            rgb = cv2.warpAffine(plate, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            a = cv2.warpAffine(mask, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., None]
            out = out * (1 - a) + rgb * a
        return out


# ---------------------------------------------------------------------------
# Lex rig
# ---------------------------------------------------------------------------
def _key(path: str):
    bgr = cv2.imread(path)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    g = cv2.inRange(hsv, (35, 80, 60), (90, 255, 255))
    alpha = 1.0 - cv2.GaussianBlur(g, (5, 5), 0).astype(np.float32) / 255.0
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    rgb[..., 1] = np.minimum(rgb[..., 1], np.maximum(rgb[..., 0], rgb[..., 2]) * 1.05)
    ys, xs = np.where(alpha > 0.5)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    pad = 40
    y0, x0 = max(y0 - pad, 0), max(x0 - pad, 0)
    y1, x1 = min(y1 + pad, alpha.shape[0]), min(x1 + pad, alpha.shape[1])
    return rgb[y0:y1, x0:x1].copy(), alpha[y0:y1, x0:x1].copy()


def _key_crop(path: str, crop=None):
    bgr = cv2.imread(path)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    g = cv2.inRange(hsv, (35, 80, 60), (90, 255, 255))
    alpha = 1.0 - cv2.GaussianBlur(g, (5, 5), 0).astype(np.float32) / 255.0
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    rgb[..., 1] = np.minimum(rgb[..., 1], np.maximum(rgb[..., 0], rgb[..., 2]) * 1.05)
    if crop is None:
        ys, xs = np.where(alpha > 0.5)
        pad = 40
        crop = (max(ys.min() - pad, 0), min(ys.max() + 1 + pad, alpha.shape[0]),
                max(xs.min() - pad, 0), min(xs.max() + 1 + pad, alpha.shape[1]))
    y0, y1, x0, x1 = crop
    return rgb[y0:y1, x0:x1].copy(), alpha[y0:y1, x0:x1].copy(), crop


def _eyes(rgb, alpha):
    """Find the two yellow eyes in the head area; return list of (mask, lid_colour)."""
    h = alpha.shape[0]
    hsv = cv2.cvtColor((rgb * 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
    yellow = cv2.inRange(hsv, (18, 120, 170), (34, 255, 255))
    yellow[int(h * 0.42):] = 0                     # scarf is also yellow: only search the head
    n, lab, stats, cent = cv2.connectedComponentsWithStats(yellow)
    cands = [(stats[i, cv2.CC_STAT_AREA], i) for i in range(1, n)
             if 60 < stats[i, cv2.CC_STAT_AREA] < h * h * 0.004 and cent[i][1] > h * 0.2]
    cands.sort(reverse=True)
    cands = cands[:6]
    best, pair = -1, []
    for a_ in range(len(cands)):                    # pick the two blobs that look like a pair of eyes
        for b_ in range(a_ + 1, len(cands)):
            i, j = cands[a_][1], cands[b_][1]
            dy = abs(cent[i][1] - cent[j][1]); dx = abs(cent[i][0] - cent[j][0])
            if dy < h * 0.07 and dx > h * 0.08:
                sc = cands[a_][0] + cands[b_][0] - dy * 20
                if sc > best:
                    best, pair = sc, [cands[a_], cands[b_]]
    eyes = []
    for _, i in pair:
        m = (lab == i).astype(np.uint8)
        cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        hull = np.zeros_like(m)
        cv2.fillPoly(hull, [cv2.convexHull(np.vstack(cnts))], 1)      # include the black pupil
        hull = cv2.dilate(hull, np.ones((5, 5), np.uint8))
        ring = cv2.dilate(hull, np.ones((25, 25), np.uint8)) - cv2.dilate(hull, np.ones((9, 9), np.uint8))
        hh = hsv[..., 0]
        fur = (ring > 0) & (hh >= 4) & (hh <= 17) & (hsv[..., 1] > 120) & (hsv[..., 2] > 120)
        col = np.median(rgb[fur], axis=0) if fur.sum() > 20 else np.array([0.88, 0.48, 0.12])
        x, y, w_, h_ = cv2.boundingRect(hull)
        eyes.append((hull.astype(np.float32), col, (x, y, w_, h_)))
    return eyes if len(eyes) == 2 else []


class LexRig:
    def __init__(self, pose_dir: str, height: int = 900):
        self.dir = Path(pose_dir)
        self.height = height
        self._cache = {}

    def pose(self, name: str, open_: bool):
        """Closed image is the base; the open image only lends its MOUTH area, so the body never jumps."""
        if (name, False) not in self._cache:
            rgb_c, a_c, crop = _key_crop(str(self.dir / f"{name}_closed.png"))
            rgb_o, a_o, _ = _key_crop(str(self.dir / f"{name}_open.png"), crop)
            diff = (np.abs(rgb_c - rgb_o).sum(2) > 0.24).astype(np.uint8)
            diff = cv2.morphologyEx(diff, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
            n, lab, st, ce = cv2.connectedComponentsWithStats(diff)
            h = diff.shape[0]
            # the mouth = biggest changed blob in the head area; keep only changes near it
            cands = [i for i in range(1, n) if 0.15 * h < ce[i][1] < 0.75 * h]
            m = np.zeros_like(diff, np.float32)
            if cands:
                i = max(cands, key=lambda j: st[j, 4])
                x, y, w_, h_ = st[i, :4]
                box = np.zeros_like(diff)
                pad = int(max(w_, h_) * 0.6)
                box[max(y - pad // 2, 0):y + h_ + pad, max(x - pad, 0):x + w_ + pad] = 1
                m = cv2.dilate(diff * box, np.ones((11, 11), np.uint8)).astype(np.float32)
                m = cv2.GaussianBlur(m, (0, 0), 3)
            rgb_open = rgb_c * (1 - m[..., None]) + rgb_o * m[..., None]
            a_open = np.maximum(a_c, a_o * m)
            # half-open: squash the open mouth area toward its top edge (upper lip stays put)
            rgb_half = rgb_c.copy()
            ys, xs = np.where(m > 0.05)
            if len(ys):
                y0, y1 = ys.min(), ys.max() + 1
                sq = lambda im: cv2.resize(im[y0:y1], (im.shape[1], max(int((y1 - y0) * 0.55), 1)), interpolation=cv2.INTER_AREA)
                ro, mo = sq(rgb_open), sq(m)
                hh = ro.shape[0]
                mm = (mo * 1.0)[..., None]
                rgb_half[y0:y0 + hh] = rgb_half[y0:y0 + hh] * (1 - mm) + ro * mm
            self._half = getattr(self, "_half", {})
            s = self.height / rgb_c.shape[0]
            size = (round(rgb_c.shape[1] * s), self.height)
            rs = lambda im: cv2.resize(im, size, interpolation=cv2.INTER_AREA)
            rc, ac = rs(rgb_c), rs(a_c)
            eyes = _eyes(rc, ac)
            self._cache[(name, False)] = (rc, ac, eyes)
            self._cache[(name, True)] = (rs(rgb_open.astype(np.float32)), rs(a_open), eyes)
            self._cache[(name, "half")] = (rs(rgb_half.astype(np.float32)), ac, eyes)
        return self._cache[(name, open_)]

    @staticmethod
    def blink_amount(t: float, seed: int = 3) -> float:
        """0 = open, 1 = shut. Blinks every ~2.5-4.5 s, 5 frames long."""
        rng = np.random.default_rng(seed)
        times = np.cumsum(rng.uniform(2.5, 4.5, 60)) - 1.0
        for bt in times:
            dt = t - bt
            if 0 <= dt < 5 / FPS:
                return [0.5, 1, 1, 0.6, 0.2][int(dt * FPS)]
        return 0.0

    def draw(self, frame, name, open_, t, x_center, base_y, emphasis=0.0, pop=1.0, scale=1.0, flip=False):
        rgb, a, eyes = self.pose(name, open_)
        rgb = rgb.copy()
        # --- blink: paint lids over the eyes
        b = self.blink_amount(t)
        if b > 0 and eyes:
            for m, col, (x, y, w_, h_) in eyes:
                lid = m.copy()
                cut = int(y + h_ * b)                      # lid comes down from the top
                lid[cut:] = 0
                lid = cv2.GaussianBlur(lid, (0, 0), 0.8)[..., None]
                rgb = rgb * (1 - lid) + col * lid
                if b >= 0.99:                              # closed: a dark lash line, slightly curved
                    pts = np.array([(x + w_ * u, y + h_ * (0.62 + 0.12 * math.sin(math.pi * u)))
                                    for u in np.linspace(0.05, 0.95, 9)], np.int32)
                    cv2.polylines(rgb, [pts], False, (0.10, 0.05, 0.03), 4, cv2.LINE_AA)
        if flip:
            rgb, a = rgb[:, ::-1], a[:, ::-1]
        h, w = a.shape
        # --- body motion: breathing, idle sway, emphasis tilt, pop scale
        breathe = 1 + 0.010 * math.sin(2 * math.pi * t / 3.4)
        sway = 0.7 * math.sin(2 * math.pi * t / 5.3) + 2.6 * emphasis
        sc = scale * pop
        M = cv2.getRotationMatrix2D((w / 2, h), sway, 1.0)       # pivot at the feet
        M[:, :2] *= sc
        M[1, 1] *= breathe
        M[1, 0] *= breathe
        # place feet at (x_center, base_y)
        M[0, 2] = x_center - (M[0, 0] * w / 2 + M[0, 1] * h)
        M[1, 2] = base_y - (M[1, 0] * w / 2 + M[1, 1] * h)
        bob = 6 * emphasis
        M[1, 2] -= bob
        frgb = cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        fa = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)[..., None]
        # soft contact shadow
        sh = np.zeros((H, W), np.float32)
        cv2.ellipse(sh, (int(x_center), int(base_y) - 8), (int(w * 0.33 * sc), 22), 0, 0, 360, 1, -1)
        sh = cv2.GaussianBlur(sh, (0, 0), 18)[..., None] * 0.35
        frame[:] = frame * (1 - sh)
        frame[:] = frame * (1 - fa) + frgb * fa
        return frame


# ---------------------------------------------------------------------------
# atmosphere
# ---------------------------------------------------------------------------
class Dust:
    def __init__(self, n=70, seed=7, color=(1.0, 0.85, 0.55)):
        r = np.random.default_rng(seed)
        self.p = r.uniform(0, 1, (n, 2))
        self.v = r.uniform(-0.01, 0.01, (n, 2)) + np.array([0.004, -0.012])
        self.s = r.uniform(1.5, 4.5, n)
        self.ph = r.uniform(0, 6.28, n)
        self.color = np.array(color, np.float32)

    def draw(self, frame, t, amount=1.0):
        layer = np.zeros((H, W), np.float32)
        pos = (self.p + self.v * t) % 1.0
        for (x, y), s, ph in zip(pos, self.s, self.ph):
            cv2.circle(layer, (int(x * W), int(y * H)), int(s), 0.5 + 0.5 * math.sin(t * 1.7 + ph), -1, cv2.LINE_AA)
        layer = cv2.GaussianBlur(layer, (0, 0), 2.2)[..., None] * 0.55 * amount
        frame[:] = frame + layer * self.color
        return frame


def light_sweep(frame, t, cx=0.72, cy=0.35, strength=0.18):
    yy, xx = np.ogrid[:H, :W]
    d = np.sqrt(((xx / W - cx) * 1.6) ** 2 + (yy / H - cy) ** 2)
    glow = np.exp(-(d / 0.35) ** 2) * strength * (0.85 + 0.15 * math.sin(t * 2.1))
    frame[:] = frame + glow[..., None] * np.array([1.0, 0.62, 0.25], np.float32)
    return frame


# ---------------------------------------------------------------------------
# animated line chart
# ---------------------------------------------------------------------------
class LineChart:
    def __init__(self, anton: str, mono: str, series, title, note, box=(260, 210, 1660, 800)):
        self.font = lambda s: ImageFont.truetype(anton, s)
        self.mono = lambda s: ImageFont.truetype(mono, s)
        self.series = series      # [(label, color(rgb 0-255), ys 0..1 list)]
        self.title, self.note, self.box = title, note, box

    def draw(self, frame, t, dur):
        x0, y0, x1, y1 = self.box
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # panel
        a = smooth(t / 0.4)
        d.rounded_rectangle((x0 - 70, y0 - 130, x1 + 70, y1 + 110), 26, fill=(12, 10, 10, int(205 * a)))
        d.text((x0, y0 - 105), self.title, font=self.font(58), fill=(255, 214, 64, int(255 * a)))
        # grid draws in
        g = smooth((t - 0.2) / 0.6)
        for i in range(5):
            yy = y1 - (y1 - y0) * i / 4
            d.line((x0, yy, x0 + (x1 - x0) * g, yy), fill=(255, 255, 255, 40), width=2)
        d.line((x0, y0, x0, y1), fill=(255, 255, 255, int(120 * g)), width=3)
        d.line((x0, y1, x0 + (x1 - x0) * g, y1), fill=(255, 255, 255, int(120 * g)), width=3)
        # lines draw on, one after another
        tips = []
        for k, (label, col, ys) in enumerate(self.series):
            p = smooth((t - 0.7 - k * 0.5) / max(dur * 0.55, 0.1))
            if p <= 0:
                continue
            n = len(ys)
            pts = [(x0 + (x1 - x0) * i / (n - 1), y1 - (y1 - y0) * ys[i]) for i in range(n)]
            dense = []
            for i in range(n - 1):
                for s in np.linspace(0, 1, 12, endpoint=False):
                    dense.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * s, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * s))
            dense.append(pts[-1])
            m = max(2, int(len(dense) * p))
            seg = dense[:m]
            d.line(seg, fill=(*col, 70), width=18, joint="curve")
            d.line(seg, fill=(*col, 255), width=8, joint="curve")
            tips.append((seg[-1], col, label, p))
        for (tx, ty), col, label, p in tips:
            r = 13 + 3 * math.sin(t * 8)
            d.ellipse((tx - r * 2, ty - r * 2, tx + r * 2, ty + r * 2), fill=(*col, 60))
            d.ellipse((tx - r, ty - r, tx + r, ty + r), fill=(255, 255, 255, 255))
            f = self.font(40)
            tw = d.textlength(label, font=f)
            lx = min(tx - tw / 2, x1 + 60 - tw)
            d.text((lx, ty - 78), label, font=f, fill=(*col, int(255 * min(1, p * 3))))
        d.text((x0, y1 + 40), self.note, font=self.mono(28), fill=(220, 220, 220, int(200 * a)))
        arr = np.asarray(im).astype(np.float32) / 255
        al = arr[..., 3:4]
        frame[:] = frame * (1 - al) + arr[..., :3] * al
        return frame


# ---------------------------------------------------------------------------
# v2: camera language, motion graphics, scene life
# ---------------------------------------------------------------------------
def handheld(frame, t, amp=3.0, zoom=1.0):
    """Subtle handheld drift + optional punch-in zoom, applied to a finished frame."""
    dx = amp * (math.sin(t * 1.3) + 0.5 * math.sin(t * 3.1 + 1))
    dy = amp * (math.sin(t * 1.7 + 2) + 0.5 * math.sin(t * 2.6))
    z = zoom * 1.012
    M = np.array([[z, 0, (1 - z) * W / 2 + dx], [0, z, (1 - z) * H / 2 + dy]], np.float32)
    return cv2.warpAffine(frame, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def punch(t, hits, size=0.07, attack=0.12, release=0.9):
    """Zoom factor that jumps in on each hit time and eases back."""
    z = 1.0
    for h_ in hits:
        d = t - h_
        if 0 <= d < attack:
            z += size * smooth(d / attack)
        elif attack <= d < attack + release:
            z += size * (1 - smooth((d - attack) / release)) * 0.6 + size * 0.4 * (1 - (d - attack) / release)
    return z


def whip(frame_a, frame_b, p, direction=1):
    """Whip-pan between two frames, p 0..1, with horizontal motion blur."""
    e = smooth(p)
    off = int(direction * W * e)
    out = np.zeros_like(frame_a)
    out = np.roll(frame_a, -off, axis=1) * (1 - e) + np.roll(frame_b, W * direction - off, axis=1) * e
    k = int(10 + 140 * math.sin(math.pi * p))
    out = cv2.blur(out, (k, 1))
    return out


def light_leak(frame, p, side=1):
    """Warm film light-leak that flares across a cut (p 0..1..0)."""
    yy, xx = np.ogrid[:H, :W]
    cx = W * (0.15 if side < 0 else 0.85)
    g = np.exp(-(((xx - cx) / (W * 0.35)) ** 2 + ((yy - H * 0.4) / (H * 0.6)) ** 2))
    frame[:] = frame + (g * p * 0.55)[..., None] * np.array([1.0, 0.55, 0.2], np.float32)
    return frame


class Twinkle:
    """Flickers the lit windows of a city plate (bright warm pixels)."""
    def __init__(self, ps: "ParallaxScene", layer: int = 0, seed=5):
        plate = ps.layers[layer][0]
        hsv = cv2.cvtColor((plate * 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
        m = ((hsv[..., 2] > 200) & (hsv[..., 1] > 90) & (hsv[..., 0] < 35)).astype(np.float32)
        m[: int(m.shape[0] * 0.3)] = 0                        # ignore the sky / sun
        self.mask = cv2.GaussianBlur(m, (0, 0), 1.0)[..., None]
        self.ps, self.layer, self.base = ps, layer, plate.copy()
        self.rng = np.random.default_rng(seed)
        gh, gw = 40, 70
        self.phase = self.rng.uniform(0, 6.28, (gh, gw)).astype(np.float32)
        self.speed = self.rng.uniform(0.4, 2.2, (gh, gw)).astype(np.float32)

    def update(self, t):
        f = 0.75 + 0.35 * np.sin(self.phase + self.speed * t)
        f = cv2.resize(f, (self.base.shape[1], self.base.shape[0]), interpolation=cv2.INTER_NEAREST)[..., None]
        plate = self.base * (1 - self.mask) + np.clip(self.base * f, 0, 1) * self.mask
        p, m, dv = self.ps.layers[self.layer]
        self.ps.layers[self.layer] = (plate, m, dv)


class Overlay:
    """Pillow-drawn motion-graphics on a transparent layer, composited in one go."""
    def __init__(self, anton, mono):
        self.anton, self.mono = anton, mono
        self.im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def f(self, size, mono=False):
        return _font(self.mono if mono else self.anton, size)

    def case_tag(self, t, x, y, case, title):
        """Lower-third case-file tag: red tab slides in, title types on."""
        if t < 0:
            return
        p = smooth(t / 0.35)
        w = 640
        xs = x - (1 - p) * (w + 80)
        self.d.rectangle((xs, y, xs + 210, y + 74), fill=(178, 28, 28, 235))
        self.d.text((xs + 18, y + 6), case, font=self.f(52), fill=(255, 230, 120, 255))
        n = int(len(title) * smooth((t - 0.3) / 0.9))
        w = 780
        self.d.rectangle((xs + 210, y, xs + w, y + 74), fill=(14, 12, 12, 220))
        self.d.text((xs + 232, y + 18), title[:n] + ("_" if int(t * 3) % 2 and n < len(title) else ""),
                    font=self.f(38, True), fill=(240, 240, 240, 255))

    def big_number(self, t, x, y, value, suffix, sub, color=(255, 214, 64)):
        """Counter that ticks up with an overshoot pop and glow."""
        if t < 0:
            return
        v = value * smooth(t / 0.6)
        s = 0.6 + 0.4 * ease_out_back(t / 0.35)
        txt = f"{v:.0f}{suffix}"
        font = self.f(int(190 * s))
        tw = self.d.textlength(txt, font=font)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.text((x - tw / 2, y - 120 * s), txt, font=font, fill=(*color, 150))
        self.im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18)))
        self.d.text((x - tw / 2, y - 120 * s), txt, font=font, fill=(*color, 255),
                    stroke_width=5, stroke_fill=(20, 10, 5, 255))
        if t > 0.25:
            sf = self.f(46)
            sw = self.d.textlength(sub, font=sf)
            a = int(255 * smooth((t - 0.25) / 0.3))
            self.d.text((x - sw / 2, y + 95), sub, font=sf, fill=(255, 255, 255, a),
                        stroke_width=4, stroke_fill=(0, 0, 0, a))

    def marker_circle(self, t, cx, cy, rx, ry, color=(230, 40, 40), dur=0.5):
        """Hand-drawn red marker ellipse that draws itself."""
        if t < 0:
            return
        p = smooth(t / dur)
        pts = []
        for u in np.linspace(0, 2 * math.pi * 1.08 * p, 90):
            wob = 1 + 0.04 * math.sin(u * 3.3)
            pts.append((cx + rx * wob * math.cos(u - 2.2), cy + ry * wob * math.sin(u - 2.2)))
        if len(pts) > 1:
            self.d.line(pts, fill=(*color, 255), width=9, joint="curve")

    def exhibit_tab(self, t, x, y, text):
        if t < 0:
            return
        p = ease_out_back(t / 0.3)
        self.d.rectangle((x, y - 52 * p, x + 230, y), fill=(178, 28, 28, 240))
        if p > 0.6:
            self.d.text((x + 14, y - 50), text, font=self.f(40), fill=(255, 230, 120, 255))

    def composite(self, frame, alpha=1.0):
        a = np.asarray(self.im).astype(np.float32) / 255
        al = a[..., 3:4] * alpha
        frame[:] = frame * (1 - al) + a[..., :3] * al
        return frame


from PIL import ImageFilter  # noqa: E402


@lru_cache(maxsize=64)
def _font(path, size):
    return ImageFont.truetype(path, size)


class DollarRain:
    """Small '$' glyphs drifting upward (for wealth beats)."""
    def __init__(self, anton, n=26, seed=11, region=(0.55, 0.95)):
        r = np.random.default_rng(seed)
        self.x = r.uniform(*region, n); self.y0 = r.uniform(0.6, 1.2, n)
        self.v = r.uniform(0.05, 0.12, n); self.s = r.integers(28, 58, n); self.ph = r.uniform(0, 6.28, n)
        self.font = anton

    def draw(self, ov: Overlay, t, alpha=1.0):
        for x, y0, v, s, ph in zip(self.x, self.y0, self.v, self.s, self.ph):
            y = (y0 - v * t) % 1.2 - 0.1
            a = int(200 * alpha * min(1, (1 - abs(y - 0.5) * 2) * 2))
            if a <= 0:
                continue
            ov.d.text((x * W + 12 * math.sin(t * 2 + ph), y * H), "$", font=_font(self.font, int(s)),
                      fill=(120, 230, 120, a))


def _project(self, u, v, dv, zoom, pan_x, pan_y, strength=1.0):
    """Screen position of image point (u, v) [0..1] at depth dv, for the same camera as render()."""
    base = max(W / self.sw, H / self.sh) * 1.08
    k = 0.35 + 0.9 * dv * strength
    s = base * (1 + (zoom - 1) * k)
    tx = W / 2 - self.sw * s / 2 + pan_x * W * k
    ty = H / 2 - self.sh * s / 2 + pan_y * H * k
    return u * self.sw * s + tx, v * self.sh * s + ty, s


ParallaxScene.project = _project


def glow(frame, x, y, r, color, strength):
    """Additive soft light at (x, y)."""
    x0, x1 = int(max(x - 3 * r, 0)), int(min(x + 3 * r, W))
    y0, y1 = int(max(y - 3 * r, 0)), int(min(y + 3 * r, H))
    if x1 <= x0 or y1 <= y0:
        return frame
    yy, xx = np.mgrid[y0:y1, x0:x1]
    g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r)) * strength
    frame[y0:y1, x0:x1] += g[..., None] * np.array(color, np.float32)
    return frame


def glint(frame, x, y, size, p):
    """Four-point star sparkle, p 0..1..0."""
    if p <= 0:
        return frame
    layer = np.zeros((H, W), np.float32)
    L = int(size * p)
    cv2.line(layer, (int(x - L), int(y)), (int(x + L), int(y)), 1.0, 2, cv2.LINE_AA)
    cv2.line(layer, (int(x), int(y - L)), (int(x), int(y + L)), 1.0, 2, cv2.LINE_AA)
    layer = cv2.GaussianBlur(layer, (0, 0), 1.2) * p
    frame[:] = frame + layer[..., None] * np.array([1.0, 0.95, 0.85], np.float32)
    return glow(frame, x, y, size * 0.25, (1.0, 0.9, 0.7), 0.5 * p)
