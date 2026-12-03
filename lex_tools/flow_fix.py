#!/usr/bin/env python3
"""Flow Fix: clean up and join Google Flow / Veo clips.

Usage:
  python3 flow_fix.py scan clip.mp4 [...]        # hidden cuts, length, audio level
  python3 flow_fix.py build out.mp4 "a.mp4:0:5.2" "b.mp4:1:4|cut" ...

Each segment is file:start:end. Add "|cut" for a hard cut into it (default is a
0.35 s cross-dissolve). Every segment is upscaled to 1920x1080 (lanczos + light
sharpen), graded with one shared look so clips match, kept at 24 fps (no
interpolation warping on cartoons) and stripped of Flow's own audio.
"""
import subprocess, sys, json

FPS = 24
XF = 0.35
GRADE = ("scale=1920:1080:flags=lanczos,unsharp=5:5:0.6:5:5:0.0,"
         "eq=contrast=1.04:saturation=1.06:gamma=0.98,"
         "colorbalance=rm=0.02:bm=-0.02,fps=%d,format=yuv420p,setsar=1" % FPS)


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def scan(files):
    for f in files:
        d = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                       "-of", "csv=p=0", f]).stdout)
        r = run(["ffmpeg", "-i", f, "-vf", "select='gt(scene,0.2)',metadata=print",
                 "-an", "-f", "null", "-"]).stderr
        cuts = [l.split("pts_time:")[1].split()[0] for l in r.splitlines() if "pts_time:" in l]
        print(json.dumps({"file": f, "dur": round(d, 2), "hidden_cuts": cuts}))


def build(out, segs):
    inputs, chains = [], []
    parsed = []
    for i, s in enumerate(segs):
        hard = s.endswith("|cut")
        s = s.replace("|cut", "")
        f, a, b = s.rsplit(":", 2)
        a, b = float(a), float(b)
        inputs += ["-ss", str(a), "-t", str(b - a), "-i", f]
        chains.append(f"[{i}:v]{GRADE},settb=AVTB,setpts=PTS-STARTPTS[v{i}]")
        parsed.append((b - a, hard))
    cur, t = "v0", parsed[0][0]
    for i in range(1, len(parsed)):
        dur, hard = parsed[i]
        x = 0.001 if hard else XF
        chains.append(f"[{cur}][v{i}]xfade=transition=fade:duration={x}:offset={t - x:.3f}[x{i}]")
        cur, t = f"x{i}", t - x + dur
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex",
                    ";".join(chains), "-map", f"[{cur}]", "-c:v", "libx264", "-crf", "17",
                    "-preset", "veryfast", "-pix_fmt", "yuv420p", "-profile:v", "high", "-movflags", "+faststart", "-an", out], check=True)
    print(json.dumps({"out": out, "dur": round(t, 2)}))


if __name__ == "__main__":
    if sys.argv[1] == "scan":
        scan(sys.argv[2:])
    else:
        build(sys.argv[2], sys.argv[3:])
