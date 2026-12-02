"""Video QC: automatic pre-upload check of a finished video (long video or Short/Reel). Needs ffmpeg.

  python -m lex_tools.video_qc final.mp4 [--kind long|short] [--out qc]

Checks: resolution/aspect, fps, duration (8:00+ for mid-rolls; Shorts <= 3:00, Reels best <= 90 s),
loudness (-14 LUFS ±1.5 for YouTube), true peak (<= -1 dBTP), black frames, frozen frames,
silent gaps, audio sample rate, file size. Prints a ✅/⚠️/❌ list. Takes ~1x realtime/4 on a laptop CPU.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stderr


def probe(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f], capture_output=True, text=True).stdout
    return json.loads(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--kind", choices=["long", "short"], default=None)
    ap.add_argument("--out", default="qc")
    a = ap.parse_args()
    p = probe(a.video)
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    au = next((s for s in p["streams"] if s["codec_type"] == "audio"), None)
    dur = float(p["format"]["duration"])
    w, h = int(v["width"]), int(v["height"])
    fps = eval(v.get("avg_frame_rate", "0/1")) if v.get("avg_frame_rate", "0/0") != "0/0" else 0
    kind = a.kind or ("short" if h > w else "long")
    R = []
    ok = lambda c, good, bad: R.append(("✅" if c else "❌", good if c else bad))
    warn = lambda c, good, bad: R.append(("✅" if c else "⚠️", good if c else bad))
    if kind == "long":
        ok(w >= 1920 and h >= 1080 and abs(w / h - 16 / 9) < 0.02, f"{w}x{h} 16:9", f"{w}x{h}: upload 1920x1080 (or 4K) 16:9")
        warn(dur >= 480, f"{dur / 60:.1f} min (mid-roll ads allowed)", f"{dur / 60:.1f} min: under 8:00, no mid-roll ads")
    else:
        ok(w == 1080 and h == 1920, f"{w}x{h} 9:16", f"{w}x{h}: use 1080x1920")
        ok(dur <= 180, f"{dur:.1f}s (Shorts ≤ 3 min)", f"{dur:.1f}s: too long for a Short")
        warn(dur <= 90, f"{dur:.1f}s (Reels sweet spot)", f"{dur:.1f}s: Reels over 90 s get fewer non-follower views")
    warn(23.9 <= fps <= 60.1, f"{fps:.2f} fps", f"{fps:.2f} fps: odd frame rate")
    if not au:
        R.append(("❌", "no audio track"))
    else:
        warn(int(au.get("sample_rate", 0)) in (44100, 48000), f"audio {au.get('sample_rate')} Hz", f"audio {au.get('sample_rate')} Hz: use 48000")
        s = run(["ffmpeg", "-nostats", "-i", a.video, "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"])
        I = re.findall(r"I:\s+(-?[\d.]+) LUFS", s)
        TP = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", s)
        if I:
            i = float(I[-1])
            warn(-15.5 <= i <= -12.5, f"loudness {i} LUFS", f"loudness {i} LUFS: aim for -14 (YouTube turns loud videos down, quiet ones sound weak)")
        if TP:
            tp = float(TP[-1])
            warn(tp <= -1.0, f"true peak {tp} dBTP", f"true peak {tp} dBTP: limit to -1 dBTP (clipping on phones)")
        sil = re.findall(r"silence_duration: ([\d.]+)", run(["ffmpeg", "-nostats", "-i", a.video, "-map", "0:a:0", "-af", "silencedetect=n=-45dB:d=1.2", "-f", "null", "-"]))
        warn(not sil, "no silent gaps > 1.2 s", f"{len(sil)} silent gaps > 1.2 s (viewers leave in silence)")
    s = run(["ffmpeg", "-nostats", "-i", a.video, "-map", "0:v:0", "-vf", "fps=10,scale=320:-2,blackdetect=d=0.4:pix_th=0.08,freezedetect=n=0.003:d=2.5", "-an", "-f", "null", "-"])
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", s)
    blacks = [b for b in blacks if float(b[0]) > 0.5 and float(b[1]) < dur - 1.0]
    warn(not blacks, "no black frames mid-video", "black frames at " + ", ".join(f"{float(b[0]):.1f}s" for b in blacks[:8]))
    fr = re.findall(r"freeze_start: ([\d.]+)", s)
    warn(len(fr) <= 2, f"{len(fr)} frozen stretches (≥2.5 s)", f"{len(fr)} frozen stretches ≥2.5 s at " + ", ".join(f"{float(x):.0f}s" for x in fr[:10]) + " — add motion")
    mb = os.path.getsize(a.video) / 1e6
    R.append(("ℹ️", f"{mb:.0f} MB, {dur:.1f} s, {kind}"))
    os.makedirs(a.out, exist_ok=True)
    L = [f"# 🎬 Video QC — {os.path.basename(a.video)}", ""] + [f"- {i} {t}" for i, t in R]
    bad = sum(i == "❌" for i, _ in R)
    L += ["", "**Ready to upload ✅**" if not bad else f"**Fix {bad} ❌ before uploading**"]
    open(f"{a.out}/{os.path.splitext(os.path.basename(a.video))[0]}_qc.md", "w").write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
