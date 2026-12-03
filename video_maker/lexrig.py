"""
Lex cutout rig (v3): assembles Lex from separate parts so every piece can move.

Parts (green-screen sheets made once in ChatGPT, keyed by extract step):
  heads_0..5   neutral, smug, surprised, angry, worried, thinking (mouth closed)
  mouths_0..7  closed, slight, A, E(smile), O, U, F/V, tongue
  torso_0      coat + scarf, no head, no arms
  arms_right_0..5  (viewer's right)  hang, finger_up, point, palm, folder, thumbs_up
  arms_left_0..5   (viewer's left)   hang, reach, fist, palm, magnifier, coffee

Lip-sync: visemes from word timings (letters -> mouth shape), gated by voice energy.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

import cv2
import numpy as np
from PIL import Image


def ease_out_back(t, s=1.7):
    t = min(max(t, 0.0), 1.0) - 1
    return 1 + t * t * ((s + 1) * t + s)

EXPR = {"neutral": 0, "smug": 1, "surprised": 2, "angry": 3, "worried": 4, "thinking": 5}
MOUTH = {"closed": 0, "slight": 1, "A": 2, "E": 3, "O": 4, "U": 5, "F": 6, "L": 1}
ARM_R = {"hang": 0, "finger_up": 1, "point": 2, "palm": 3, "folder": 4, "thumbs_up": 5}
ARM_L = {"hang": 0, "reach": 1, "fist": 2, "palm": 3, "magnifier": 4, "coffee": 5}
# shoulder pivot inside each arm piece (piece pixels)
PIV_R = [(100, 40), (82, 70), (70, 40), (60, 45), (60, 40), (80, 40)]
PIV_L = [(85, 40), (245, 45), (280, 40), (335, 45), (320, 60), (390, 40)]


def _load(p):
    a = np.asarray(Image.open(p).convert("RGBA")).astype(np.float32) / 255
    return a[..., :3].copy(), a[..., 3].copy()


def _nose(rgb, top_frac=0.0, bot_frac=1.0):
    hsv = cv2.cvtColor((rgb * 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
    red = (((hsv[..., 0] < 8) | (hsv[..., 0] > 170)) & (hsv[..., 1] > 90) & (hsv[..., 2] > 110)).astype(np.uint8)
    h = red.shape[0]
    red[: int(h * top_frac)] = 0
    red[int(h * bot_frac):] = 0
    n, _, st, _ = cv2.connectedComponentsWithStats(red)
    i = 1 + int(np.argmax(st[1:, 4]))
    x, y, w, hh = st[i, :4]
    return x + w / 2, y + hh, w                         # centre x, bottom y, width


def _eyes(rgb, alpha):
    h = alpha.shape[0]
    hsv = cv2.cvtColor((rgb * 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
    yel = cv2.inRange(hsv, (18, 120, 170), (34, 255, 255))
    yel[: int(h * 0.35)] = 0
    yel[int(h * 0.75):] = 0
    n, lab, st, ce = cv2.connectedComponentsWithStats(yel)
    c = sorted([(st[i, 4], i) for i in range(1, n) if st[i, 4] > 150], reverse=True)[:2]
    eyes = []
    for _, i in c:
        m = (lab == i).astype(np.uint8)
        cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        hull = np.zeros_like(m)
        cv2.fillPoly(hull, [cv2.convexHull(np.vstack(cnts))], 1)
        hull = cv2.dilate(hull, np.ones((5, 5), np.uint8))
        ring = cv2.dilate(hull, np.ones((25, 25), np.uint8)) - cv2.dilate(hull, np.ones((9, 9), np.uint8))
        fur = (ring > 0) & (hsv[..., 0] >= 4) & (hsv[..., 0] <= 17) & (hsv[..., 1] > 120) & (hsv[..., 2] > 120)
        col = np.median(rgb[fur], axis=0) if fur.sum() > 20 else np.array([0.9, 0.5, 0.15])
        eyes.append((hull.astype(np.float32), col, cv2.boundingRect(hull)))
    return eyes if len(eyes) == 2 else []


class CutoutLex:
    CANVAS = (1400, 1500)                               # w, h of the character's own canvas

    def __init__(self, parts_dir: str):
        d = Path(parts_dir)
        self.torso = _load(d / "torso_0.png")
        self.heads = [_load(d / f"heads_{i}.png") for i in range(6)]
        self.mouths = [_load(d / f"mouths_{i}.png") for i in range(8)]
        self.arm_r = [_load(d / f"arms_right_{i}.png") for i in range(6)]
        self.arm_l = [_load(d / f"arms_left_{i}.png") for i in range(6)]
        self.eyes = [_eyes(*h) for h in self.heads]
        # mouth patches pre-scaled to each head (align the noses)
        self.patch = {}
        for hi, (hr, ha) in enumerate(self.heads):
            hx, hy, hw = _nose(hr, 0.55)
            for mi, (mr, ma) in enumerate(self.mouths):
                mx, my, mw = _nose(mr, 0, 0.45)
                s = hw / mw
                rgb = cv2.resize(mr, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
                al = cv2.resize(ma, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
                m = np.zeros(al.shape, np.float32)
                cx, by = mx * s, my * s
                cv2.ellipse(m, (int(cx), int(by + 58 * s)), (int(100 * s), int(68 * s)), 0, 0, 360, 1, -1)
                m[: int(by + 3 * s)] = 0                     # never cover the nose itself
                m = cv2.GaussianBlur(m, (0, 0), 3 * s + 1) * al
                self.patch[(hi, mi)] = (rgb, m, int(round(hx - cx)), int(round(hy - by)))
        tw = self.torso[1].shape[1]
        self.torso_xy = ((self.CANVAS[0] - tw) // 2, 560)
        tx, ty = self.torso_xy
        self.neck = (tx + tw / 2, ty + 135)
        self.sh_l = (tx + 48, ty + 205)                      # viewer-left shoulder socket
        self.sh_r = (tx + tw - 48, ty + 205)
        self.head_scale = 1.32

    # ---------------------------------------------------------------- pieces
    @staticmethod
    def _put(canvas, ca, rgb, a, M):
        W, H = canvas.shape[1], canvas.shape[0]
        r = cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        al = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        canvas[:] = canvas * (1 - al[..., None]) + r * al[..., None]
        ca[:] = np.maximum(ca, al)

    @staticmethod
    def _M(pivot_src, pivot_dst, angle=0.0, scale=1.0):
        M = cv2.getRotationMatrix2D(pivot_src, angle, scale)
        M[0, 2] += pivot_dst[0] - pivot_src[0]
        M[1, 2] += pivot_dst[1] - pivot_src[1]
        return M

    def head_image(self, expr, mouth, blink):
        rgb, a = self.heads[expr]
        rgb = rgb.copy()
        if mouth != 0:
            pr, pm, ox, oy = self.patch[(expr, mouth)]
            h, w = pm.shape
            y0, x0 = max(oy, 0), max(ox, 0)
            y1, x1 = min(oy + h, rgb.shape[0]), min(ox + w, rgb.shape[1])
            sub = pm[y0 - oy:y1 - oy, x0 - ox:x1 - ox, None]
            rgb[y0:y1, x0:x1] = rgb[y0:y1, x0:x1] * (1 - sub) + pr[y0 - oy:y1 - oy, x0 - ox:x1 - ox] * sub
        if blink > 0 and self.eyes[expr]:
            for m, col, (x, y, w_, h_) in self.eyes[expr]:
                lid = m.copy()
                lid[int(y + h_ * blink):] = 0
                lid = cv2.GaussianBlur(lid, (0, 0), 0.8)[..., None]
                rgb = rgb * (1 - lid) + col * lid
                if blink >= 0.99:
                    pts = np.array([(x + w_ * u, y + h_ * (0.6 + 0.12 * math.sin(math.pi * u)))
                                    for u in np.linspace(0.05, 0.95, 9)], np.int32)
                    cv2.polylines(rgb, [pts], False, (0.1, 0.05, 0.03), 4, cv2.LINE_AA)
        return rgb, a

    def _arm(self, canvas, ca, side, idx, prev, since, t, arm_swing):
        """One arm with secondary motion; on a change it swings in from the old pose with a smear."""
        parts, piv, sh, sgn = ((self.arm_l, PIV_L, self.sh_l, -1) if side == "l" else (self.arm_r, PIV_R, self.sh_r, 1))
        def base_angle(i, tt):
            if i == 0:                                     # hanging: pendulum that lags the body
                return sgn * (8 + 2.5 * math.sin(2 * math.pi * tt / 2.7 + (0 if sgn > 0 else 1.3)) + 0.6 * abs(arm_swing))
            return sgn * (2.0 * math.sin(2 * math.pi * tt / 4.1) + arm_swing)
        D = 0.24
        if prev is not None and prev != idx and since < D:
            p = since / D
            if since < 0.07:                               # old pose leaves fast
                rgb, a = parts[prev]
                fade = 1 - since / 0.07
                self._put(canvas, ca, rgb, a * fade, self._M(piv[prev], sh, base_angle(prev, t) + sgn * 30 * since / 0.07))
            off = -sgn * 26 * (1 - ease_out_back(p))       # new pose swings in and overshoots
            rgb, a = parts[idx]
            if p < 0.55:                                   # motion smear: trailing ghosts
                for g, w in ((14, 0.25), (7, 0.45)):
                    self._put(canvas, ca, rgb, a * w * (1 - p / 0.55), self._M(piv[idx], sh, base_angle(idx, t) + off - sgn * g * (1 - p)))
            self._put(canvas, ca, rgb, a, self._M(piv[idx], sh, base_angle(idx, t) + off, 0.9 + 0.1 * min(1, p * 1.6)))
        else:
            rgb, a = parts[idx]
            self._put(canvas, ca, rgb, a, self._M(piv[idx], sh, base_angle(idx, t)))

    @staticmethod
    def _yaw(rgb, a, yaw):
        """Fake a small head turn: perspective squash toward one side."""
        if abs(yaw) < 0.01:
            return rgb, a
        h, w = a.shape
        k = 0.07 * yaw
        src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
        dst = np.float32([[w * max(k, 0) * 1.2, h * max(k, 0) * 0.5], [w - w * max(-k, 0) * 1.2, h * max(-k, 0) * 0.5],
                          [w - w * max(-k, 0) * 1.2, h - h * max(-k, 0) * 0.5], [w * max(k, 0) * 1.2, h - h * max(k, 0) * 0.5]])
        dst[:, 0] += w * k * 0.6
        P = cv2.getPerspectiveTransform(src, dst)
        return (cv2.warpPerspective(rgb, P, (w, h), flags=cv2.INTER_LINEAR),
                cv2.warpPerspective(a, P, (w, h), flags=cv2.INTER_LINEAR))

    def render(self, expr="neutral", mouth="closed", arm_l="hang", arm_r="hang", t=0.0,
               head_tilt=0.0, arm_swing=0.0, blink=0.0, pop_l=1.0, pop_r=1.0,
               prev_l=None, prev_r=None, since_l=9.0, since_r=9.0, head_yaw=0.0):
        """Returns (rgb, alpha) of the character on its own canvas, feet/waist at the bottom."""
        Wc, Hc = self.CANVAS
        canvas = np.zeros((Hc, Wc, 3), np.float32)
        ca = np.zeros((Hc, Wc), np.float32)
        breathe = math.sin(2 * math.pi * t / 3.4)
        # arms behind the torso, each with its own secondary motion
        self._arm(canvas, ca, "l", ARM_L[arm_l], ARM_L[prev_l] if prev_l else None, since_l, t, arm_swing)
        self._arm(canvas, ca, "r", ARM_R[arm_r], ARM_R[prev_r] if prev_r else None, since_r, t, arm_swing)
        # torso breathes (tiny vertical stretch from the waist)
        tr, ta = self.torso
        tx, ty = self.torso_xy
        s = 1 + 0.006 * breathe
        M = np.array([[1, 0, tx], [0, s, ty + ta.shape[0] * (1 - s)]], np.float32)
        self._put(canvas, ca, tr, ta, M)
        # head pivots at the chin, bobs with breath, tilts on emphasis
        hr, ha = self.head_image(EXPR[expr], MOUTH[mouth], blink)
        hr, ha = self._yaw(hr, ha, head_yaw)
        chin = (ha.shape[1] / 2, ha.shape[0] - 25)
        neck = (self.neck[0], self.neck[1] - 4 * breathe)
        self._put(canvas, ca, hr, ha, self._M(chin, neck, head_tilt + 1.2 * math.sin(2 * math.pi * t / 5.3), self.head_scale))
        return canvas, ca

    def draw(self, frame, x_center, base_y, height, **kw):
        rgb, a = self.render(**kw)
        Wc, Hc = self.CANVAS
        ys = np.where(a.max(1) > 0.05)[0]
        top = ys.min() if len(ys) else 0
        s = height / (Hc - top)
        M = np.array([[s, 0, x_center - Wc / 2 * s], [0, s, base_y - Hc * s]], np.float32)
        H, W = frame.shape[:2]
        r = cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_AREA)
        al = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_AREA)[..., None]
        frame[:] = frame * (1 - al) + r * al
        return frame


# ---------------------------------------------------------------------------
# visemes from word timings
# ---------------------------------------------------------------------------
_V = [("oo", "U"), ("ou", "O"), ("ow", "O"), ("ee", "E"), ("ea", "E"), ("th", "L"), ("ch", "E"), ("sh", "E"),
      ("a", "A"), ("e", "E"), ("i", "E"), ("y", "E"), ("o", "O"), ("u", "U"), ("w", "U"), ("q", "U"),
      ("m", "closed"), ("b", "closed"), ("p", "closed"), ("f", "F"), ("v", "F"),
      ("l", "L"), ("t", "L"), ("d", "L"), ("n", "L"), ("r", "O"), ("s", "E"), ("z", "E"), ("c", "slight"),
      ("k", "slight"), ("g", "slight"), ("h", "slight"), ("j", "E"), ("x", "E")]


_ARPA = {}
for v, ph in {"A": "AA AE AY AW", "E": "EH EY IH IY Y", "O": "AO OW OY ER R", "U": "UH UW W",
              "closed": "M B P", "F": "F V"}.items():
    for p in ph.split():
        _ARPA[p] = v
_NUM = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six",
        "7": "seven", "8": "eight", "9": "nine", "%": "percent", "$": "dollars"}
_CMU = None


def word_visemes(word):
    """[(viseme, weight)] for one word, from the CMU pronouncing dictionary (letters as fallback)."""
    global _CMU
    if _CMU is None:
        try:
            import cmudict
            _CMU = cmudict.dict()
        except Exception:
            _CMU = {}
    w = word.lower()
    if w.strip() in _NUM:
        w = _NUM[w.strip()]
    w = re.sub(r"[^a-z']", "", w)
    out = []
    if w in _CMU:
        for ph in _CMU[w][0]:
            base = re.sub(r"\d", "", ph)
            vis = _ARPA.get(base, "slight")
            if base == "AH" and ph.endswith("0"):
                vis = "slight"                               # unstressed schwa barely opens
            out.append((vis, 2.0 if base[0] in "AEIOU" else 1.0))
    else:
        for ch in w:
            vis = {"a": "A", "e": "E", "i": "E", "o": "O", "u": "U", "m": "closed", "b": "closed", "p": "closed",
                   "f": "F", "v": "F", "w": "U"}.get(ch, "slight")
            out.append((vis, 2.0 if ch in "aeiou" else 1.0))
    return out or [("slight", 1.0)]


def viseme_track(words, duration, fps, energy=None):
    n = int(duration * fps) + 2
    track = ["closed"] * n
    for t0, t1, txt in words:
        vs = word_visemes(txt)
        tot = sum(w for _, w in vs)
        f0 = int(t0 * fps)
        span = max(int(t1 * fps) - f0, 1)
        acc = 0.0
        for v, w in vs:
            a0, acc = acc, acc + w
            for k in range(int(a0 / tot * span), max(int(acc / tot * span), int(a0 / tot * span) + 1)):
                if 0 <= f0 + k < n:
                    track[f0 + k] = v
    if energy is not None:                                   # quiet frames close the mouth down a step
        for i in range(min(n, len(energy))):
            if not energy[i]:
                track[i] = {"A": "slight", "O": "U", "E": "slight"}.get(track[i], track[i])
    for i in range(1, n - 1):                                # no 1-frame flickers
        if track[i] != track[i - 1] and track[i] != track[i + 1]:
            track[i] = track[i - 1]
    return track


# ---------------------------------------------------------------------------
# audio-driven mouth (v2): opens on every syllable, closes in pauses and on M/B/P
# ---------------------------------------------------------------------------
def mouth_from_audio(voice, duration, fps, visemes=None, lead_frames=1):
    """Boolean per frame. Driven by the voice's own loudness envelope, so the mouth can never sit
    closed while words are audible. Syllable dips close it briefly; M/B/P visemes force it shut."""
    import subprocess
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", voice, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32)
    n = int(duration * fps) + 2
    hop = 16000 / fps
    rms = np.array([np.sqrt(np.mean(a[int(i * hop):int((i + 1) * hop)] ** 2) + 1e-12) if int(i * hop) < len(a) else 0
                    for i in range(n)])
    env = np.convolve(rms, np.ones(2) / 2, mode="same")
    floor = np.percentile(env[env > 0], 30) * 1.6
    w = max(int(fps * 0.25), 3)
    local_max = np.array([env[max(0, i - w):i + w].max() for i in range(n)])
    open_ = (env > floor) & (env > 0.45 * local_max)
    if visemes is not None:
        for i in range(min(n, len(visemes))):
            if visemes[i] == "closed" and env[i] < 0.8 * local_max[i]:
                open_[i] = False
    # tidy: no 1-frame blips either way
    for i in range(1, n - 1):
        if open_[i] != open_[i - 1] and open_[i] != open_[i + 1]:
            open_[i] = open_[i - 1]
    if lead_frames:                                  # animators open the mouth a frame before the sound
        open_ = np.concatenate([open_[lead_frames:], np.zeros(lead_frames, bool)])
    return open_
