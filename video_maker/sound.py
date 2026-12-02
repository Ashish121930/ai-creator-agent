"""Sound design made in code (no downloads, no copyright): noir drone bed + whooshes + stamp thud,
ducked under the voice and normalized to YouTube loudness (-14 LUFS)."""
import subprocess
import wave

import numpy as np

SR = 48000


def _write(path, x):
    x = np.clip(x, -1, 1)
    st = np.stack([x, x], 1) if x.ndim == 1 else x
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


def drone(dur, seed=3):
    t = np.arange(int(dur * SR)) / SR
    rng = np.random.default_rng(seed)
    x = np.zeros_like(t)
    for f, a in [(55, .5), (82.4, .3), (110.3, .22), (164.8, .08)]:
        x += a * np.sin(2 * np.pi * f * t + rng.random() * 6) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.07 * t + rng.random() * 6))
    n = rng.standard_normal(len(t))
    k = np.exp(-np.arange(2000) / 300); k /= k.sum()
    x += 0.15 * np.convolve(n, k, "same")          # soft air
    # slow pulse every 2 s (clock-like tension)
    pulse = np.zeros_like(t)
    for s in np.arange(0, dur, 2.0):
        i = int(s * SR); L = int(0.25 * SR)
        if i + L < len(t):
            pulse[i:i + L] += np.sin(2 * np.pi * 70 * t[:L]) * np.exp(-t[:L] * 18)
    x += 0.35 * pulse
    fade = np.minimum(1, np.minimum(t / 2, (dur - t) / 2))
    return x / np.abs(x).max() * 0.9 * fade


def whoosh(L=0.45, seed=0):
    rng = np.random.default_rng(seed)
    n = rng.standard_normal(int(L * SR))
    t = np.arange(len(n)) / SR
    env = np.sin(np.pi * t / L) ** 2
    out = np.zeros_like(n); y = 0.0
    for i, v in enumerate(n):                        # sweeping one-pole lowpass
        a = 0.02 + 0.25 * (i / len(n))
        y += a * (v - y); out[i] = y
    return out * env / (np.abs(out).max() + 1e-9)


def thud(L=0.6):
    t = np.arange(int(L * SR)) / SR
    return (np.sin(2 * np.pi * (48 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 7)
            + 0.3 * np.random.default_rng(1).standard_normal(len(t)) * np.exp(-t * 40))


def build(voice, out, duration, cut_times, stamp_times, tmp="/tmp"):
    bed = drone(duration)
    sfx = np.zeros(int(duration * SR) + SR)
    for j, c in enumerate(cut_times):
        w = whoosh(seed=j) * 0.5
        i = max(int((c - 0.25) * SR), 0); sfx[i:i + len(w)] += w[:len(sfx) - i]
    for c in stamp_times:
        th = thud() * 0.9
        i = int(c * SR); sfx[i:i + len(th)] += th[:len(sfx) - i]
    _write(f"{tmp}/bed.wav", bed * 0.5)
    _write(f"{tmp}/sfx.wav", sfx[:int(duration * SR)] * 0.6)
    fc = ("[1:a]volume=0.30[bed];[0:a]asplit=2[v][vk];[bed][vk]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[bd];"
          "[2:a]volume=0.45[fx];[v][bd][fx]amix=inputs=3:normalize=0:duration=longest,"
          "loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice, "-i", f"{tmp}/bed.wav", "-i", f"{tmp}/sfx.wav",
                    "-filter_complex", fc, "-map", "[a]", "-ar", "48000", "-c:a", "aac", "-b:a", "256k",
                    "-t", str(duration), out], check=True)
