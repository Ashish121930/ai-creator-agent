"""Animation Kits: free open-source helpers for premium motion graphics, fetched on demand (never copied into this repo).
  python -m lex_tools.kits setup                 # download kits into ~/kits (pinned versions) + pip librosa
  python -m lex_tools.kits styles [word]         # list Lemo-Opuscar film styles (99+), filter by word
  python -m lex_tools.kits style <slug>          # print a style's STYLE.md path + demo folder (read it, then build in that look)
  python -m lex_tools.kits recipes [word]        # list Video-ShotCraft shot recipe cards (125), filter by word
  python -m lex_tools.kits recipe <name>         # print a recipe card
  python -m lex_tools.kits beats <audio> [--out beats.json]   # librosa: tempo, beat times, strong hits (cut reels on beat)
  python -m lex_tools.kits blender               # download headless Blender (for 3D renders on GitHub machines)
  python -m lex_tools.kits catalog [word]        # 44 skill repos from kits_catalog.json (motion, character, explainer, sound, editing, prompts, youtube)
  python -m lex_tools.kits setup-catalog         # download all catalog repos (text/code only, media stripped) into ~/kits/skills
  python -m lex_tools.kits skill <name>          # print path of a downloaded skill's SKILL.md (cinematic-film, still-to-film, shot-director, video, image)

Kits (licences checked 2026-12-04):
  - Video-ShotCraft  github.com/Vincentwei1021/video-shotcraft  Apache-2.0 (125 shot recipes, Remotion templates)
  - Lemo-Opuscar     github.com/lemomo-ai/lemo-opuscar          code MIT, docs CC BY-NC 4.0 + permission to use them to make
                     our own films (commercial OK, films are ours). Do NOT copy its docs into this public repo or sell them.
                     Skip anything with Clawd (Anthropic's character) and third-party logos.
  - Cinematic Skill  github.com/Moh4696/cinematic-skill            MIT (one camera gliding over one evidence-board world, hits on
                     the spoken word; Skia engine, beat table, SFX synth, captions) -> skills/cinematic-film/SKILL.md
  - Cinematic Skills github.com/AustinZ21/cinematic-skills          MIT (shot-director: 22 camera moves + shot specs;
                     still-to-film: depth-parallax camera + motion INSIDE every still, water/energy masks, film finish, QA)
  - Visual Skills    github.com/smixs/visual-skills                CC BY 4.0 (film-director dramaturgy for AI video/image prompts;
                     credit "Visual Skills by smixs" if we reuse its text)
  - librosa          github.com/librosa/librosa                 ISC (music beat/tempo analysis)
  - Blender          blender.org                                GPL (3D, scripted with bpy, headless)
"""
from __future__ import annotations
import glob, json, os, subprocess, sys

HOME = os.path.expanduser(os.environ.get("KITS_DIR", "~/kits"))
KITS = {"video-shotcraft": ("https://github.com/Vincentwei1021/video-shotcraft", "c358f0c"),
        "lemo-opuscar": ("https://github.com/lemomo-ai/lemo-opuscar", "439b98a"),
        "cinematic-skill": ("https://github.com/Moh4696/cinematic-skill", "bf43556"),
        "cinematic-skills": ("https://github.com/AustinZ21/cinematic-skills", "0e5b3fe"),
        "visual-skills": ("https://github.com/smixs/visual-skills", "61a60d3")}
BLENDER = "https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz"


def sh(*a):
    print("$", " ".join(a), flush=True); subprocess.run(a, check=True)


def setup():
    os.makedirs(HOME, exist_ok=True)
    for name, (url, rev) in KITS.items():
        d = f"{HOME}/{name}"
        if not os.path.isdir(d):
            sh("git", "clone", "-q", "--filter=blob:none", url, d)
        subprocess.run(["git", "-C", d, "fetch", "-q", "--depth", "50", "origin"], check=False)
        subprocess.run(["git", "-C", d, "checkout", "-q", rev], check=False)
    sh(sys.executable, "-m", "pip", "install", "-q", "librosa", "soundfile")
    print("kits ready in", HOME)


def styles(word=""):
    rows = []
    for f in sorted(glob.glob(f"{HOME}/lemo-opuscar/styles/*/style.json")):
        s = json.load(open(f)); txt = json.dumps(s).lower()
        if "clawd" in txt or "mascot-screencast" in f: continue
        if word and word.lower() not in txt: continue
        rows.append(f"{s['slug']:28} {s.get('category_en',''):22} {s['en']} — {s.get('line','')[:90]}")
    print("\n".join(rows) or "no match"); print(len(rows), "styles")


def style(slug):
    d = f"{HOME}/lemo-opuscar/styles/{slug}"
    if not os.path.isdir(d): sys.exit("no such style; run: kits styles")
    print(f"STYLE: {d}/STYLE.md\nDEMO:  {d}/DEMO.md\nCODE:  {d}/demo/\nPOSTER: {d}/poster.jpg")


def recipes(word=""):
    fs = sorted(glob.glob(f"{HOME}/video-shotcraft/references/shots/*/*.md"))
    fs = [f for f in fs if not f.endswith("ATTRIBUTION.md") and (not word or word.lower() in open(f).read().lower())]
    for f in fs:
        first = next((l.split(":", 1)[1].strip() for l in open(f) if l.startswith(("一句话:", "description:"))), "")
        print(f"{f.split('/')[-2]:12} {os.path.basename(f)[:-3]:34} {first[:70]}")
    print(len(fs), "recipes")


def recipe(name):
    fs = glob.glob(f"{HOME}/video-shotcraft/references/shots/*/{name}.md")
    if not fs: sys.exit("no such recipe; run: kits recipes")
    print(open(fs[0]).read())


def beats(path, out=None):
    import librosa, numpy as np
    y, sr = librosa.load(path, sr=22050, mono=True)
    tempo, bt = librosa.beat.beat_track(y=y, sr=sr)
    env = librosa.onset.onset_strength(y=y, sr=sr)
    on = librosa.onset.onset_detect(onset_envelope=env, sr=sr)
    strength = env[on]; thr = np.percentile(strength, 85) if len(strength) else 0
    hits = [round(float(t), 3) for t, s in zip(librosa.frames_to_time(on, sr=sr), strength) if s >= thr]
    r = {"tempo_bpm": round(float(np.atleast_1d(tempo)[0]), 1), "duration": round(len(y) / sr, 2),
         "beats": [round(float(t), 3) for t in librosa.frames_to_time(bt, sr=sr)], "strong_hits": hits}
    if out: json.dump(r, open(out, "w"), indent=1)
    print(f"tempo {r['tempo_bpm']} bpm · {len(r['beats'])} beats · {len(hits)} strong hits · {r['duration']} s" + (f" -> {out}" if out else ""))
    return r


SKILLS = {"cinematic-film": "cinematic-skill/skills/cinematic-film/SKILL.md", "still-to-film": "cinematic-skills/skills/still-to-film/SKILL.md",
          "shot-director": "cinematic-skills/skills/shot-director/SKILL.md", "video": "visual-skills/video/SKILL.md", "image": "visual-skills/image/SKILL.md"}


def skill(name):
    if name not in SKILLS:
        hits = glob.glob(f"{HOME}/skills/*/**/{name}/SKILL.md", recursive=True) + glob.glob(f"{HOME}/skills/*{name}*/**/SKILL.md", recursive=True)
        print("\n".join(sorted(set(hits))) or "no match"); return
    p = f"{HOME}/{SKILLS[name]}"
    print(p if os.path.exists(p) else "not downloaded; run: kits setup")


CAT = os.path.join(os.path.dirname(__file__), "kits_catalog.json")


def catalog(word=""):
    rows = json.load(open(CAT)); n = 0
    for r in rows:
        txt = json.dumps(r).lower()
        if word and word.lower() not in txt: continue
        n += 1; print(f"[{r['category']:9}] {r['repo']:45} {r['purpose'][:70]}  ({len(r['skills'])} skills)")
    print(n, "repos ·", sum(len(r["skills"]) for r in rows), "SKILL.md files in catalog")


def setup_catalog():
    base = f"{HOME}/skills"; os.makedirs(base, exist_ok=True)
    for r in json.load(open(CAT)):
        d = f"{base}/{r['repo'].replace('/', '__')}"
        if os.path.isdir(d): continue
        subprocess.run(["git", "clone", "-q", "--filter=blob:limit=1m", f"https://github.com/{r['repo']}", d], check=False)
        subprocess.run(["git", "-C", d, "checkout", "-q", r["commit"]], check=False)
        subprocess.run(["bash", "-c", f"cd '{d}' && rm -rf .git && find . -type f \\( -iname '*.mp4' -o -iname '*.webm' -o -iname '*.mov' -o -iname '*.gif' -o -iname '*.wav' -o -iname '*.mp3' \\) -delete"], check=False)
    print("catalog ready in", base)


def blender():
    d = f"{HOME}/blender"
    if not os.path.isdir(d):
        os.makedirs(d, exist_ok=True)
        sh("bash", "-c", f"curl -sL {BLENDER} | tar -xJ -C {d} --strip-components=1")
    print("blender:", f"{d}/blender", "(run: blender -b -P script.py)")


if __name__ == "__main__":
    a = sys.argv[1:] or ["help"]; c = a[0]
    if c == "setup": setup()
    elif c == "styles": styles(a[1] if len(a) > 1 else "")
    elif c == "style": style(a[1])
    elif c == "recipes": recipes(a[1] if len(a) > 1 else "")
    elif c == "recipe": recipe(a[1])
    elif c == "beats": beats(a[1], a[a.index("--out") + 1] if "--out" in a else None)
    elif c == "blender": blender()
    elif c == "skill": skill(a[1])
    elif c == "catalog": catalog(a[1] if len(a) > 1 else "")
    elif c == "setup-catalog": setup_catalog()
    else: print(__doc__)
