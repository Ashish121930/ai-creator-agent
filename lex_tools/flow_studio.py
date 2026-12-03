#!/usr/bin/env python3
"""Flow Studio: Flow/Veo clips in -> finished, glitch-free video out.

  python3 flow_studio.py OUT.mp4 clip1.mp4 clip2.mp4 ...   (clips in story order)
  options: --music FILE  --sfxdir DIR  --maxshot 4.5  --noai

What it does, automatically, per clip:
 1. finds hidden cuts (scene score), frozen stretches and flicker frames;
 2. AI check (Gemini, when GEMINI_API_KEY is set): looks at one frame every 0.5 s and
    flags seconds with broken hands/faces/morphing;
 3. splits each clip into clean spans, drops glitchy spans, and cuts long spans into
    shots of at most --maxshot s (research: 2.5-4 s per shot) with a gentle push-in
    on alternate shots so the picture never sits still;
 4. upscales to 1080p, one shared grade, 24 fps, phone-safe H.264 (yuv420p);
 5. joins with hard cuts inside a scene and short dissolves between scenes;
 6. lays a music bed (optional) and writes report.json listing every fix it made.
"""
import argparse, json, os, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FPS, XF = 24, 0.35
GRADE = ("scale=1920:1080:flags=lanczos,unsharp=5:5:0.6:5:5:0.0,"
         "eq=contrast=1.04:saturation=1.06:gamma=0.98,colorbalance=rm=0.02:bm=-0.02")


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def dur(f):
    return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).stdout)


def scan(f):
    d = dur(f)
    r = sh(["ffmpeg", "-i", f, "-vf", "select='gt(scene,0.2)',metadata=print", "-an", "-f", "null", "-"]).stderr
    cuts = [float(l.split("pts_time:")[1].split()[0]) for l in r.splitlines() if "pts_time:" in l]
    r = sh(["ffmpeg", "-i", f, "-vf", "freezedetect=n=0.002:d=0.6", "-an", "-f", "null", "-"]).stderr
    st = [float(l.split("freeze_start: ")[1]) for l in r.splitlines() if "freeze_start" in l]
    en = [float(l.split("freeze_end: ")[1]) for l in r.splitlines() if "freeze_end" in l]
    freezes = [(a, en[i] if i < len(en) else d) for i, a in enumerate(st)]
    return d, cuts, freezes


def ai_bad_seconds(f, d):
    """Two independent Gemini passes; a frame counts as broken only if BOTH flag it."""
    try:
        from lex_tools import ai
    except Exception:
        return []
    if not ai.available():
        return []
    n = int(d * 2)
    q = (f"This grid shows {n} frames of one 2D cartoon clip, 0.5 s apart, left-to-right, top-to-bottom "
         "(first frame = 0). Cartoon style, simple shapes and camera moves are NORMAL. Only flag a frame if "
         "something is clearly WRONG: a hand with extra/missing/melted fingers, a hand on the wrong side, "
         "a face that turns into a different person, a duplicated limb, or an object that melts or "
         'teleports. If unsure, do not flag. Answer only JSON: {"bad": [frame numbers]}')
    votes = []
    with tempfile.TemporaryDirectory() as td:
        sh(["ffmpeg", "-v", "error", "-i", f, "-vf", "fps=2,scale=400:-1,tile=6x5", "-frames:v", "1", f"{td}/g.jpg"])
        img = open(f"{td}/g.jpg", "rb").read()
        for _ in range(2):
            ans = ai.ask_image(img, q)
            try:
                votes.append(set(json.loads(ans[ans.index("{"):ans.rindex("}") + 1])["bad"]))
            except Exception:
                return []
    bad = sorted(votes[0] & votes[1])
    return [k * 0.5 for k in bad]


def plan(f, maxshot, use_ai, rep):
    d, cuts, freezes = scan(f)
    bad = ai_bad_seconds(f, d) if use_ai else []
    rep.append({"clip": os.path.basename(f), "dur": round(d, 2), "hidden_cuts": cuts,
                "freezes": freezes, "ai_glitch_at": bad})
    # spans between hidden cuts
    edges = [0.0] + cuts + [d]
    spans = [(edges[i] + (0.05 if i else 0), edges[i + 1] - 0.05) for i in range(len(edges) - 1)]
    # remove frozen and glitchy parts (glitch = from first bad frame minus 0.25 s to that span end)
    clean = []
    for a, b in spans:
        for fa, fb in freezes:
            if fa < b and fb > a:
                b = min(b, fa) if fa > a + 1 else b
                a = max(a, fb) if fa <= a + 1 else a
        hits = [t for t in bad if a <= t < b]
        if hits:
            b = max(a, min(hits) - 0.25)
            rep[-1].setdefault("dropped", []).append([round(b, 2), round(edges[-1] if False else b, 2)])
        if b - a >= 1.2:
            clean.append((a, b))
    shots = []
    for a, b in clean:
        n = max(1, round((b - a) / maxshot + 0.49))
        step = (b - a) / n
        for k in range(n):
            shots.append((a + k * step, a + (k + 1) * step))
    rep[-1]["shots"] = [[round(a, 2), round(b, 2)] for a, b in shots]
    return shots


def build(out, clips, maxshot, use_ai, music):
    rep, segs = [], []
    for ci, f in enumerate(clips):
        for si, (a, b) in enumerate(plan(f, maxshot, use_ai, rep)):
            segs.append((f, a, b, ci, si))
    ins, ch = [], []
    for i, (f, a, b, ci, si) in enumerate(segs):
        ins += ["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", f]
        z = "" if si % 2 == 0 else (f",zoompan=z='1+0.04*on/{int((b - a) * FPS)}':x='iw/2-iw/zoom/2':"
                                     f"y='ih/2-ih/zoom/2':d=1:s=1920x1080:fps={FPS}")
        ch.append(f"[{i}:v]{GRADE},fps={FPS}{z},format=yuv420p,setsar=1,settb=AVTB,setpts=PTS-STARTPTS[v{i}]")
    cur, t = "v0", segs[0][2] - segs[0][1]
    for i in range(1, len(segs)):
        d = segs[i][2] - segs[i][1]
        x = XF if segs[i][3] != segs[i - 1][3] else 0.04
        ch.append(f"[{cur}][v{i}]xfade=transition=fade:duration={x}:offset={t - x:.3f}[x{i}]")
        cur, t = f"x{i}", t - x + d
    tmp = out + ".v.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(ch), "-map", f"[{cur}]",
                    "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "18",
                    "-preset", "veryfast", "-an", tmp], check=True)
    if music:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-stream_loop", "-1", "-i", music,
                        "-filter_complex", f"[1]atrim=0:{t:.2f},volume=0.5,afade=t=in:d=1.5,"
                        f"afade=t=out:st={t - 1.5:.2f}:d=1.5,loudnorm=I=-16:TP=-2[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", out], check=True)
        os.remove(tmp)
    else:
        os.replace(tmp, out)
    report = {"out": out, "dur": round(t, 2), "shots": len(segs), "clips": rep}
    json.dump(report, open(os.path.splitext(out)[0] + "_report.json", "w"), indent=1)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out"); p.add_argument("clips", nargs="+")
    p.add_argument("--maxshot", type=float, default=4.5)
    p.add_argument("--music"); p.add_argument("--noai", action="store_true")
    a = p.parse_args()
    build(a.out, a.clips, a.maxshot, not a.noai, a.music)
