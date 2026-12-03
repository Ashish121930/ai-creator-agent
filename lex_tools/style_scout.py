"""Style Scout: find 2D animated / illustrated YouTube channels (20K-1.5M subs), have Gemini WATCH the
opening minutes of each channel's best recent video for visual craft, then compare OUR sample against them.

  python -m lex_tools.style_scout --sample path/to/our.mp4 --out style

Visual analysis only (shot pace, motion type, animation technique, text, sound) — no transcripts are
republished. Output: style/report.md (committed), style/data.json (artifact).
"""
from __future__ import annotations

import argparse, json, os, re, time, datetime as dt
import requests

from .channel_analyzer import yt, dur
from script_writer.gemini import BASE, _key

QUERIES = [
    "animated finance explained", "2d animation money story", "economics explained animation",
    "animated business case study", "how rich people avoid taxes animated", "animated personal finance",
    "the economics of animation", "animated history of company", "2d animated documentary",
    "animated psychology explained", "animated true story cartoon", "whiteboard animation money",
    "animated stories english", "animated explainer social security",
]
WATCH = """You are a senior motion-design director. Watch ONLY the visuals and sound design (ignore what is said).
Answer in compact English markdown with these exact headings:
**TECHNIQUE**: one of [AI video clips | still AI images with pans/zooms | layered 2D puppet/cut-out animation | frame-by-frame animation | motion graphics/infographics | whiteboard | stock footage | mixed] — and the % split if mixed.
**SHOT PACE**: average seconds per shot in the opening, and how often something new moves.
**CHARACTERS**: are there recurring characters? how do they move (walk cycles, lip-sync, blinks, gestures, only slides)?
**CAMERA**: types of camera moves used.
**TEXT ON SCREEN**: captions? key numbers? labels? style.
**TRANSITIONS**: what kinds.
**SOUND**: music style, SFX density, voice type (human/AI, accent).
**HOOK (first 15 s)**: what is SHOWN to stop the scroll.
**PREMIUM SCORE**: x/10 for visual polish, and the ONE thing that makes it look premium or cheap.
Be specific and short."""
COMPARE = """You are a strict senior motion-design director judging a 28-second sample for a new 2D animated US money/finance
YouTube channel (narrator = a lynx detective called Lex; story characters Frank & Margaret). Below are notes on how the
best 2D channels make their videos. Watch the sample and answer in compact markdown:
1. **Score /10** for visual polish, animation smoothness, pacing, sound balance, clarity of story — and overall.
2. **Glitches**: every moment (timestamp) that looks broken, jumpy, unnatural, inconsistent or cheap.
3. **What the sample does BETTER than these channels.**
4. **What it does WORSE / is missing** vs these channels.
5. **Top 10 concrete fixes**, most impactful first, each doable with flat 2D layered animation (backgrounds, cut-out
   characters with pose sheets, props, camera moves, motion graphics) plus optional short AI video clips.
Channel notes:
"""


_MODELS = None
_DEAD = set()


def models():
    global _MODELS
    if _MODELS is None:
        r = requests.get(BASE + "models", params={"key": _key(), "pageSize": 200}, timeout=30).json()
        names = [m["name"].split("/")[-1] for m in r.get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])]
        fl = [n for n in names if "flash" in n and "image" not in n and "tts" not in n and "live" not in n and "audio" not in n]
        ver = lambda n: float((re.search(r"(\d+\.\d+)", n) or [0, "0"])[1])
        _MODELS = sorted(fl, key=lambda n: (-ver(n), "lite" in n, "preview" in n))
        print("models:", _MODELS[:8], flush=True)
    return [m for m in _MODELS if m not in _DEAD]


def gem(parts, prompt, low=True, temperature=0.2):
    body = {"contents": [{"role": "user", "parts": parts + [{"text": prompt}]}],
            "generationConfig": {"temperature": temperature, **({"mediaResolution": "MEDIA_RESOLUTION_LOW"} if low else {})}}
    for m in models()[:6]:
        for attempt in range(2):
            try:
                r = requests.post(BASE + f"models/{m}:generateContent", params={"key": _key()}, json=body, timeout=300)
            except requests.RequestException as e:
                print("   net", e); continue
            if r.status_code == 200:
                c = (r.json().get("candidates") or [{}])[0]
                t = "".join(p.get("text", "") for p in c.get("content", {}).get("parts", []) if not p.get("thought"))
                if t.strip():
                    print(f"   ok via {m}", flush=True); return t
            msg = r.text[:200]
            print(f"   {m}: {r.status_code} {msg[:90]}", flush=True)
            if r.status_code == 429 and "quota" in msg.lower():
                _DEAD.add(m); break          # daily quota gone for this model: try the next model
            if r.status_code in (503, 500):
                time.sleep(15); continue
            break
    return None


def upload(path):
    size = os.path.getsize(path)
    r = requests.post("https://generativelanguage.googleapis.com/upload/v1beta/files", params={"key": _key()},
                      headers={"X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start",
                               "X-Goog-Upload-Header-Content-Length": str(size), "X-Goog-Upload-Header-Content-Type": "video/mp4",
                               "Content-Type": "application/json"}, json={"file": {"display_name": "sample"}}, timeout=60)
    url = r.headers["X-Goog-Upload-URL"]
    r = requests.post(url, headers={"X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize"},
                      data=open(path, "rb").read(), timeout=300)
    f = r.json()["file"]
    for _ in range(60):
        s = requests.get(BASE + f["name"], params={"key": _key()}, timeout=30).json()
        if s.get("state") == "ACTIVE":
            return s["uri"]
        time.sleep(5)
    raise RuntimeError("file not active")


def discover(max_channels):
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=400)).strftime("%Y-%m-%dT%H:%M:%SZ")
    cands = {}
    for q in QUERIES:
        res = yt("search", part="snippet", q=q, type="video", videoDuration="medium", relevanceLanguage="en",
                 order="viewCount", publishedAfter=since, maxResults=25)
        for it in res.get("items", []):
            cid = it["snippet"]["channelId"]
            cands.setdefault(cid, {"title": it["snippet"]["channelTitle"], "hits": 0, "q": set()})
            cands[cid]["hits"] += 1; cands[cid]["q"].add(q)
    ids = list(cands)
    chans = []
    for i in range(0, len(ids), 50):
        r = yt("channels", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))
        for c in r.get("items", []):
            s = c["statistics"]; subs = int(s.get("subscriberCount", 0))
            if 20000 <= subs <= 1500000:
                chans.append({"id": c["id"], "title": c["snippet"]["title"], "subs": subs, "views": int(s.get("viewCount", 0)),
                              "videos": int(s.get("videoCount", 0)), "uploads": c["contentDetails"]["relatedPlaylists"]["uploads"],
                              "country": c["snippet"].get("country", ""), "hits": cands[c["id"]]["hits"]})
    chans.sort(key=lambda c: (c["hits"], c["views"] / max(c["videos"], 1)), reverse=True)
    return chans[:max_channels]


def best_video(ch):
    pl = yt("playlistItems", part="contentDetails", playlistId=ch["uploads"], maxResults=50)
    vids = [i["contentDetails"]["videoId"] for i in pl.get("items", [])]
    if not vids:
        return None
    v = yt("videos", part="snippet,statistics,contentDetails", id=",".join(vids))
    best = []
    for it in v.get("items", []):
        d = dur(it["contentDetails"]["duration"])
        if d < 240:
            continue
        best.append({"id": it["id"], "title": it["snippet"]["title"], "views": int(it["statistics"].get("viewCount", 0)), "dur": d})
    best.sort(key=lambda x: x["views"], reverse=True)
    durs = sorted(x["dur"] for x in best)
    ch["median_len_min"] = round(durs[len(durs) // 2] / 60, 1) if durs else 0
    return best[0] if best else None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--sample"); ap.add_argument("--out", default="style")
    ap.add_argument("--max", type=int, default=14); ap.add_argument("--nowatch", action="store_true"); ap.add_argument("--handles", default="")
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    chans = discover(a.max)
    for h in [x.strip().lstrip("@") for x in a.handles.split(",") if x.strip()]:
        r = yt("channels", part="snippet,statistics,contentDetails", forHandle=h)
        for c in r.get("items", []):
            s = c["statistics"]
            chans.insert(0, {"id": c["id"], "title": c["snippet"]["title"], "subs": int(s.get("subscriberCount", 0)),
                             "views": int(s.get("viewCount", 0)), "videos": int(s.get("videoCount", 0)),
                             "uploads": c["contentDetails"]["relatedPlaylists"]["uploads"], "country": c["snippet"].get("country", ""), "hits": 99})
    print("channels:", [c["title"] for c in chans], flush=True)
    notes = []
    for ch in chans:
        v = best_video(ch)
        if not v:
            continue
        ch["best"] = v
        print(f"watching {ch['title']} — {v['title'][:60]}", flush=True)
        parts = [{"file_data": {"file_uri": f"https://www.youtube.com/watch?v={v['id']}"},
                  "videoMetadata": {"startOffset": "0s", "endOffset": "150s"}}]
        ch["watch"] = gem(parts, WATCH) or "(not available)"
        notes.append(f"### {ch['title']} ({ch['subs']:,} subs) — best video: {v['title']} ({v['views']:,} views, {v['dur']//60} min)\n{ch['watch']}")
        time.sleep(20)
    verdict = ""
    if a.sample and os.path.exists(a.sample):
        print("uploading our sample…", flush=True)
        uri = upload(a.sample)
        verdict = gem([{"file_data": {"file_uri": uri, "mime_type": "video/mp4"}}], COMPARE + "\n\n".join(notes)[:60000], low=False) or "(not available)"
    synth = gem([], "From these notes on top 2D YouTube channels, write the STYLE PLAYBOOK for a premium 2D animated US finance "
                    "channel: (a) what techniques the most successful use and their split, (b) pacing numbers, (c) character animation "
                    "level that is expected, (d) sound design norms, (e) the 7 things that separate premium from cheap. Compact markdown.\n\n"
                    + "\n\n".join(notes)[:60000]) or ""
    md = [f"# Style Scout — {dt.date.today()}", "", "## Channels studied", "| Channel | Subs | Median length | Best video | Views |", "|---|---|---|---|---|"]
    for c in chans:
        if c.get("best"):
            md.append(f"| {c['title']} | {c['subs']:,} | {c.get('median_len_min')} min | {c['best']['title'][:50]} | {c['best']['views']:,} |")
    md += ["", "## Playbook (synthesis)", synth, "", "## Our sample vs. them", verdict, "", "## Per-channel visual notes", *notes]
    open(f"{a.out}/report.md", "w").write("\n".join(md))
    json.dump(chans, open(f"{a.out}/data.json", "w"), indent=1, default=list)
    print("\n".join(md)[:3000])


if __name__ == "__main__":
    main()
