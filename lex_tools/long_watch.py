"""Long Watch: Gemini watches a very long public YouTube video in segments (official file_uri + videoMetadata
offsets, low media resolution), then writes one synthesis. Metadata/chapters from YouTube Data API.
  python -m lex_tools.long_watch --video ID --seg 2400 --out long
"""
import argparse, json, os, re, time
import requests
from . import ai
from .channel_analyzer import yt


def dur(s):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s or "")
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (86400, 3600, 60, 1))) if m else 0

SEG_PROMPT = os.environ.get("LW_SEG") or ("You are analysing a segment ({a}-{b}) of a long tutorial/course video for a faceless YouTube creator who makes "
              "US personal-finance explainer videos with AI (scripts, AI voice, AI images/video, motion graphics, editing). "
              "In English, max 450 words, as bullets with timestamps (h:mm:ss): 1) TOPICS covered; 2) every TOOL / app / website / "
              "model / library named (name, free or paid, what it is used for, exact settings or prompts shown); 3) step-by-step "
              "WORKFLOWS demonstrated; 4) concrete TIPS, numbers, rules (YouTube growth, monetization, retention, policy); "
              "5) anything shown being automated with code or AI agents. Only what is actually said or shown; mark claims as CLAIM.")


def watch_seg(url, a, b):
    body = {"contents": [{"role": "user", "parts": [
        {"file_data": {"file_uri": url}, "video_metadata": {"start_offset": f"{a}s", "end_offset": f"{b}s"}},
        {"text": SEG_PROMPT.format(a=ts(a), b=ts(b))}]}],
        "generationConfig": {"temperature": 0.2, "mediaResolution": "MEDIA_RESOLUTION_LOW"}}
    for m in ai._client().models[:4]:
        for attempt in range(3):
            try:
                r = requests.post(ai.BASE + f"models/{m}:generateContent", params={"key": ai._key()}, json=body, timeout=600)
            except requests.RequestException as e:
                print("  err", e); time.sleep(20); continue
            if r.status_code == 429:
                print("  429, wait"); time.sleep(60); continue
            if r.status_code != 200:
                print(f"  {m}: {r.status_code} {r.text[:150]}"); break
            c = (r.json().get("candidates") or [{}])[0]
            t = "".join(p.get("text", "") for p in c.get("content", {}).get("parts", []) if not p.get("thought"))
            if t.strip():
                return t
            break
    return ""


def ts(s):
    s = int(s); return f"{s//3600}:{s%3600//60:02d}:{s%60:02d}"


def ONLY(spec):
    out = set()
    for part in spec.split(","):
        if "-" in part: x, y = part.split("-"); out.update(range(int(x), int(y) + 1))
        elif part.strip(): out.add(int(part))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--video"); ap.add_argument("--seg", type=int, default=2400)
    ap.add_argument("--out", default="long"); ap.add_argument("--k", type=int, default=0); ap.add_argument("--n", type=int, default=1)
    ap.add_argument("--synth", action="store_true"); ap.add_argument("--only", default=""); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    if a.synth:
        parts = sorted(f for f in os.listdir(a.out) if f.startswith("seg_"))
        notes = "\n\n".join(open(os.path.join(a.out, f)).read() for f in parts)
        meta = open(os.path.join(a.out, "meta.md")).read() if os.path.exists(os.path.join(a.out, "meta.md")) else ""
        q0 = os.environ.get("LW_SYN","")
        q = ("Below are segment notes from one very long video. Write a deep, well-organised English report for a faceless US "
             "personal-finance YouTube creator who works only from a phone, with Claude as his agent (Claude writes scripts, makes "
             "voice, research, renders video in GitHub Actions; he makes images/clips in Google Flow and ChatGPT). Sections: "
             "A) What the video teaches (overview, chapters with timestamps); B) Complete TOOLS table (name, free/paid, use, "
             "timestamp); C) Workflows worth copying, step by step; D) Growth/monetization/policy rules with timestamps; "
             "E) Claims that are unverified or risky; F) Exactly what to adopt for our channel, ranked by impact; "
             "G) What to ignore. Be specific, no fluff.\n\nMETA:\n" + meta + "\n\nNOTES:\n" + notes[:900000])
        if q0: q = q0 + "\n\nMETA:\n" + meta + "\n\nNOTES:\n" + notes[:900000]
        open(os.path.join(a.out, "report.md"), "w").write(meta + "\n\n" + (ai.ask(q, temperature=0.2) or "synthesis failed") + "\n\n# Segment notes\n\n" + notes)
        return
    it = yt("videos", part="snippet,contentDetails,statistics", id=a.video)["items"][0]
    D = dur(it["contentDetails"]["duration"]); sn = it["snippet"]
    if a.k == 0:
        open(os.path.join(a.out, "meta.md"), "w").write(
            f"# {sn['title']}\nChannel: {sn['channelTitle']} | published {sn['publishedAt'][:10]} | {ts(D)} | "
            f"{it['statistics'].get('viewCount')} views\n\n## Description\n{sn.get('description','')[:6000]}\n")
    url = f"https://www.youtube.com/watch?v={a.video}"
    segs = [(s, min(s + a.seg, D)) for s in range(0, D, a.seg)]
    for i, (s, e) in enumerate(segs):
        if i % a.n != a.k: continue
        if a.only and i not in ONLY(a.only): continue
        t = time.time(); txt = watch_seg(url, s, e)
        open(os.path.join(a.out, f"seg_{i:03d}.md"), "w").write(f"## Segment {ts(s)} - {ts(e)}\n{txt or '(no answer)'}\n")
        print(i, ts(s), len(txt), f"{time.time()-t:.0f}s", flush=True)


if __name__ == "__main__":
    main()
