"""Turbo render: split any frame-based timeline into chunks, render them in parallel, join without re-encoding.

    from video_maker.turbo import render_parallel
    render_parallel(engine, "final.mp4", workers=8)                 # full quality
    render_parallel(engine, "preview.mp4", scale=0.5, preview=True)  # 480p-ish draft in a fraction of the time

`engine` is anything with .frame(fi) -> float RGB array in 0..1 (or uint8), .total (seconds) and FPS.
Every frame is computed from its own index, so chunks are independent and the joined file is
identical to a single-process render. Speed scales with CPU cores (GitHub runners: 4, laptops 8+).
On GitHub Actions the same idea scales out across machines: render chunk k of n per job (--chunk k/n),
then join the parts with join_parts().
"""
from __future__ import annotations

import multiprocessing as mp
import os
import subprocess
import tempfile
import time

import cv2
import numpy as np

_ENGINE = None


def _encode(args):
    i, f0, f1, out, w, h, fps, scale, preview = args
    eng = _ENGINE
    cv2.setNumThreads(1)                         # one core per worker, no oversubscription
    crf, preset = ("26", "ultrafast") if preview else ("18", "veryfast")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
           "-c:v", "libx264", "-preset", preset, "-crf", crf, "-pix_fmt", "yuv420p", "-g", str(fps * 2), out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        fr = eng.frame(fi)
        if fr.dtype != np.uint8:
            fr = (np.clip(fr, 0, 1) * 255).astype(np.uint8)
        if scale != 1.0:
            fr = cv2.resize(fr, (w, h), interpolation=cv2.INTER_AREA)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    p.wait()
    return i, out


def join_parts(parts, out, audio=None):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        for pth in parts:
            f.write(f"file '{os.path.abspath(pth)}'\n")
        lst = f.name
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst]
    if audio:
        cmd += ["-i", audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "copy", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    os.unlink(lst)


def render_parallel(engine, out, workers=None, scale=1.0, preview=False, audio=None, fps=None, size=None,
                    start=0.0, end=None, chunk=None):
    """chunk='k/n' renders only part k of n (for spreading one video over several CI machines)."""
    global _ENGINE
    _ENGINE = engine
    fps = fps or getattr(engine, "FPS", None) or 30
    W, H = size or (getattr(engine, "W", 1920), getattr(engine, "H", 1080))
    w, h = int(W * scale) // 2 * 2, int(H * scale) // 2 * 2
    f_start, f_end = int(start * fps), int((end or engine.total) * fps)
    workers = workers or os.cpu_count() or 2
    n = max(workers * 2, 4)                      # more chunks than cores = better load balance
    edges = np.linspace(f_start, f_end, n + 1).astype(int)
    jobs = [(i, int(edges[i]), int(edges[i + 1]), f"{out}.part{i:03d}.mp4", w, h, fps, scale, preview) for i in range(n)]
    if chunk:
        k, m = map(int, chunk.split("/"))
        jobs = [j for j in jobs if j[0] % m == k]
    t0 = time.time()
    ctx = mp.get_context("fork")
    with ctx.Pool(workers) as pool:
        done = sorted(pool.map(_encode, jobs))
    parts = [p for _, p in done]
    if chunk:
        print(f"rendered {len(parts)} parts in {time.time() - t0:.0f}s")
        return parts
    join_parts(parts, out, audio)
    for p in parts:
        os.unlink(p)
    secs = (f_end - f_start) / fps
    print(f"turbo: {secs:.0f}s of video in {time.time() - t0:.0f}s on {workers} cores ({secs / max(1e-6, time.time() - t0):.2f}x realtime)")
    return out
