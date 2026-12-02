"""Code-made noir score + SFX for The Detective Lex (no samples, no licences needed)."""
from __future__ import annotations

import subprocess

import numpy as np
from scipy.signal import butter, lfilter

SR = 48000


def _lp(x, hz, order=2):
    b, a = butter(order, hz / (SR / 2), "low")
    return lfilter(b, a, x)


def _hp(x, hz, order=2):
    b, a = butter(order, hz / (SR / 2), "high")
    return lfilter(b, a, x)


def _note(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _env(n, a, r):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.linspace(1, 0, nr)
    return e


def noir(duration, bpm=84, seed=1):
    """Minor-key detective bed: warm pad, walking upright bass, brushed hats, sparse vibraphone."""
    rng = np.random.default_rng(seed)
    n = int(duration * SR) + SR
    out = np.zeros(n)
    beat = 60 / bpm
    bar = beat * 4
    prog = [(57, [57, 60, 64]), (53, [53, 57, 60]), (50, [50, 53, 57]), (52, [52, 56, 59])]   # Am F Dm E
    t = np.arange(n) / SR
    b = 0
    while b * bar < duration + bar:
        root, chord = prog[b % 4]
        s0, s1 = int(b * bar * SR), int(min((b + 1) * bar, duration + 1) * SR)
        if s0 >= n:
            break
        seg = t[s0:s1] - t[s0]
        pad = sum(np.sin(2 * np.pi * _note(m) * seg * (1 + d)) for m in chord for d in (-0.003, 0.003))
        out[s0:s1] += pad * _env(s1 - s0, 0.6, 0.6) * 0.035
        # walking bass: root, fifth, octave, approach
        walk = [root - 24, root - 17, root - 12, root - 13 if b % 4 != 3 else root - 22]
        for k, m in enumerate(walk):
            q0 = s0 + int(k * beat * SR)
            q1 = min(q0 + int(beat * SR), n)
            if q0 >= n:
                break
            sq = np.arange(q1 - q0) / SR
            f = _note(m)
            tone = np.sin(2 * np.pi * f * sq) + 0.35 * np.sin(4 * np.pi * f * sq)
            out[q0:q1] += tone * np.exp(-sq * 5.5) * 0.16
        # brushed hats on 2 and 4 + light ghost notes
        for k in range(8):
            h0 = s0 + int(k * beat / 2 * SR)
            if h0 >= n:
                break
            L = int(0.09 * SR)
            hn = rng.normal(0, 1, L) * np.exp(-np.arange(L) / SR * 40)
            out[h0:h0 + L] += hn[: n - h0] * (0.035 if k % 2 else 0.012)
        # vibraphone motif every other bar
        if b % 2 == 0:
            for k, m in enumerate([chord[2] + 12, chord[1] + 12]):
                v0 = s0 + int((2 + k * 1.5) * beat * SR)
                if v0 >= n:
                    break
                L = min(int(1.6 * SR), n - v0)
                sv = np.arange(L) / SR
                vib = np.sin(2 * np.pi * _note(m) * sv) * (1 + 0.2 * np.sin(2 * np.pi * 5 * sv))
                out[v0:v0 + L] += vib * np.exp(-sv * 2.2) * 0.05
        b += 1
    out = _hp(_lp(out, 6000), 40)
    return out[: int(duration * SR)]


def pop():
    L = int(0.12 * SR); s = np.arange(L) / SR
    f = 900 * np.exp(-s * 18) + 250
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s * 30) * 0.5


def tick():
    L = int(0.03 * SR); s = np.arange(L) / SR
    return np.sin(2 * np.pi * 2400 * s) * np.exp(-s * 220) * 0.35


def riser(d=1.2, seed=3):
    L = int(d * SR); s = np.arange(L) / SR
    nz = np.random.default_rng(seed).normal(0, 1, L)
    out = np.zeros(L)
    for i in range(0, L, 2400):                         # sweep a low-pass upward
        hz = 300 + 7000 * (i / L) ** 2
        out[i:i + 2400] = _lp(nz[i:i + 2400], hz)
    return out * (s / d) ** 2 * 0.25


def scribble(d=0.5, seed=4):
    L = int(d * SR); s = np.arange(L) / SR
    nz = _hp(np.random.default_rng(seed).normal(0, 1, L), 2500)
    return nz * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * s)) * np.exp(-((s - d / 2) / (d / 2)) ** 4) * 0.12


def _write(path, x):
    x = np.clip(x, -1, 1).astype(np.float32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", path],
                   input=x.tobytes(), check=True)


def mix(voice, out, duration, events, whooshes=()):
    """events: list of (time, kind) with kind in pop/tick/riser/scribble. Music ducks under the voice."""
    from sound import whoosh, thud
    sfx = np.zeros(int(duration * SR) + 2 * SR)
    lib = {"pop": pop, "tick": tick, "scribble": scribble, "thud": lambda: thud() * 0.9}
    for t, kind in events:
        if kind == "riser":
            w = riser(); i = max(int(t * SR) - len(w), 0)
        else:
            w = lib[kind](); i = int(t * SR)
        sfx[i:i + len(w)] += w[: len(sfx) - i]
    for j, c in enumerate(whooshes):
        w = whoosh(seed=j) * 0.6; i = max(int((c - 0.25) * SR), 0); sfx[i:i + len(w)] += w[: len(sfx) - i]
    _write("/tmp/music.wav", noir(duration))
    _write("/tmp/sfx2.wav", sfx[: int(duration * SR)])
    fc = ("[1:a]volume=0.55[m];[0:a]asplit=2[v][vk];[m][vk]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350[md];"
          "[2:a]volume=0.8[fx];[v][md][fx]amix=inputs=3:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice, "-i", "/tmp/music.wav", "-i", "/tmp/sfx2.wav",
                    "-filter_complex", fc, "-map", "[a]", "-ar", "48000", "-c:a", "aac", "-b:a", "256k",
                    "-t", str(duration), out], check=True)
