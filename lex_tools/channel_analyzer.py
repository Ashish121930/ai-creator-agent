"""Channel Analyzer: deep comparison of chosen competitor channels (titles, length, cadence, outliers,
chapters = script structure, hooks from the first minute of captions, thumbnails).

  python -m lex_tools.channel_analyzer --handles GoDocumentaries,moneycode_mc --out compare

Official YouTube Data API for all numbers (uploads playlist: 1 unit per 50 videos).
Captions: the first ~90 seconds of the top videos are read for HOOK analysis only (short quotes, never
republished in full). Thumbnails of top videos are saved to compare/thumbs/ (artifact) for visual review.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import statistics as st

import requests

from . import ai

API = "https://www.googleapis.com/youtube/v3/"
NOW = dt.datetime.now(dt.timezone.utc)


def yt(ep, **p):
    p["key"] = os.environ["YOUTUBE_API_KEY"]
    r = requests.get(API + ep, params=p, timeout=30)
    if r.status_code != 200:
        print("  ", ep, r.status_code, r.text[:120])
        return {}
    return r.json()


def dur(s):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s or "")
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0


def chapters(desc):
    out = []
    for ln in desc.splitlines():
        m = re.match(r"^\s*\(?(\d{1,2}:\d{2}(?::\d{2})?)\)?\s*[-–—|:]?\s*(.+)", ln)
        if m:
            out.append((m.group(1), m.group(2).strip()[:70]))
    return out if len(out) >= 3 else []


def captions(vid, seconds=90):
    """First `seconds` of captions (any language) for hook analysis. Returns '' when unavailable."""
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        api = YouTubeTranscriptApi()
        tl = api.list(vid)
        t = None
        for langs in (["en", "en-US", "en-GB"], ["hi"]):
            try:
                t = tl.find_transcript(langs); break
            except Exception:
                continue
        if t is None:
            t = next(iter(tl))
        segs = t.fetch()
        txt = " ".join(s.text for s in segs if s.start < seconds)
        full_len = len(segs)
        return re.sub(r"\s+", " ", txt), t.language_code, full_len
    except Exception as e:
        return "", "", 0


WATCH_TOP = int(os.getenv("WATCH_TOP", "1"))
WATCH_PROMPT = ("You are a YouTube retention analyst. For this video, answer in English, max 250 words: "
                "1) HOOK: what happens in the first 30 seconds (paraphrase, quote at most 12 words), and why it works; "
                "2) BEATS: the story beats with rough timestamps; 3) VISUALS: style, shot length, motion, text on screen; "
                "4) RE-HOOKS: how it keeps people watching; 5) ENDING/CTA.")


def analyze(handle, n_uploads=150, n_caps=3, thumbs_dir=None):
    d = yt("channels", part="snippet,statistics,contentDetails", forHandle="@" + handle.lstrip("@"))
    if not d.get("items"):
        return None
    ch = d["items"][0]
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, tok = [], None
    while len(ids) < n_uploads:
        r = yt("playlistItems", part="contentDetails", playlistId=up, maxResults=50, **({"pageToken": tok} if tok else {}))
        ids += [x["contentDetails"]["videoId"] for x in r.get("items", [])]
        tok = r.get("nextPageToken")
        if not tok:
            break
    vids = []
    for i in range(0, len(ids), 50):
        for v in yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).get("items", []):
            pub = dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
            age = max(1, (NOW - pub).days)
            vids.append(dict(id=v["id"], title=v["snippet"]["title"], pub=pub.date().isoformat(), age=age,
                             views=int(v["statistics"].get("viewCount", 0)), likes=int(v["statistics"].get("likeCount", 0)),
                             comments=int(v["statistics"].get("commentCount", 0)), secs=dur(v["contentDetails"]["duration"]),
                             desc=v["snippet"].get("description", ""), lang=v["snippet"].get("defaultAudioLanguage", "")))
    longs = [v for v in vids if v["secs"] > 180]
    shorts = [v for v in vids if v["secs"] <= 180]
    med = st.median([v["views"] for v in longs]) if longs else 0
    for v in vids:
        v["outlier"] = round(v["views"] / med, 2) if med else 0
    top = sorted(longs, key=lambda v: v["views"], reverse=True)
    newest = sorted(longs, key=lambda v: v["pub"], reverse=True)
    gaps = []
    srt = sorted(longs, key=lambda v: v["pub"])
    for a, b in zip(srt, srt[1:]):
        gaps.append((dt.date.fromisoformat(b["pub"]) - dt.date.fromisoformat(a["pub"])).days)
    caps = []
    for i, v in enumerate(top[:n_caps] + [x for x in newest[:1] if x not in top[:n_caps]]):
        txt, lang, nseg = captions(v["id"])
        watched = ""
        if i < WATCH_TOP:   # Gemini watches the public video (official API) for the hook + structure
            watched = ai.ask_youtube(f"https://www.youtube.com/watch?v={v['id']}", WATCH_PROMPT) or ""
            ai.pace(8)
        caps.append(dict(id=v["id"], title=v["title"], views=v["views"], lang=lang, hook=txt[:1800], watched=watched))
    if thumbs_dir:
        os.makedirs(thumbs_dir, exist_ok=True)
        for v in top[:4] + newest[:2]:
            for q in ("maxresdefault", "hqdefault"):
                r = requests.get(f"https://i.ytimg.com/vi/{v['id']}/{q}.jpg", timeout=20)
                if r.status_code == 200:
                    open(f"{thumbs_dir}/{handle}_{v['id']}.jpg", "wb").write(r.content); break
    s = ch["statistics"]
    return dict(handle=handle, title=ch["snippet"]["title"], country=ch["snippet"].get("country", ""),
                created=ch["snippet"]["publishedAt"][:10], subs=int(s.get("subscriberCount", 0)), views=int(s.get("viewCount", 0)),
                videos=int(s.get("videoCount", 0)), n_long=len(longs), n_short=len(shorts),
                median_long=int(med), median_len_min=round(st.median([v["secs"] for v in longs]) / 60, 1) if longs else 0,
                upload_gap_days=st.median(gaps) if gaps else None,
                top=[{k: v[k] for k in ("id", "title", "views", "secs", "pub", "outlier")} | {"chapters": chapters(v["desc"])} for v in top[:8]],
                newest=[{k: v[k] for k in ("id", "title", "views", "secs", "pub", "outlier")} for v in newest[:5]],
                shorts_median=int(st.median([v["views"] for v in shorts])) if shorts else 0, caps=caps)


SYS = """You are a YouTube strategist analyzing competitor channels for "The Detective Lex" (English, US/UK/EU audience,
money stories as detective case files with an AI lynx detective narrator, comic-noir art + motion graphics).
Be concrete and specific; quote at most 12 words from any caption. Never suggest copying anyone's content."""


def ai_channel(c):
    caps = "\n".join(f"- [{x['views']:,} views] {x['title']}\n  FIRST 90s: {x['hook'][:1500]}\n  WATCHED: {x.get('watched', '')[:1500]}"
                      for x in c["caps"] if x["hook"] or x.get("watched"))
    tops = "\n".join(f"- {t['title']} | {t['views']:,} views | {t['secs'] // 60} min | {t['outlier']}x | chapters: "
                     + "; ".join(h for _, h in t["chapters"][:12]) for t in c["top"])
    return ai.ask(
        f"CHANNEL {c['title']} (@{c['handle']}): {c['subs']:,} subs, {c['videos']} videos, median long video {c['median_long']:,} views, "
        f"median length {c['median_len_min']} min, uploads every {c['upload_gap_days']} days.\n\nTOP VIDEOS:\n{tops}\n\nHOOKS:\n{caps or '(no captions)'}\n\n"
        "Write in simple English, max 220 words, these headings: TOPIC FORMULA (what kind of topics win), TITLE FORMULA, "
        "HOOK PATTERN (how the first 30 s works, with a short example), SCRIPT STRUCTURE (from chapters/hooks: the beats in order), "
        "RETENTION TRICKS, WEAKNESS (what they do badly), STEAL FOR LEX (3 specific, ethical things to apply).",
        system=SYS, temperature=0.4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--handles", required=True)
    ap.add_argument("--out", default="compare")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = []
    for h in [x.strip().lstrip("@") for x in a.handles.split(",") if x.strip()]:
        print("==", h, flush=True)
        c = analyze(h, thumbs_dir=f"{a.out}/thumbs")
        if not c:
            print("   not found"); continue
        c["ai"] = ai_channel(c)
        ai.pace(5)
        res.append(c)
    L = [f"# 🔍 Competitor deep-dive — {NOW:%Y-%m-%d}", "",
         "| Channel | Subs | Videos | Median long views | Median length | Upload every | Shorts median |", "|---|---|---|---|---|---|---|"]
    for c in sorted(res, key=lambda c: -c["subs"]):
        L.append(f"| {c['title']} | {c['subs']:,} | {c['videos']} | {c['median_long']:,} | {c['median_len_min']} min | "
                 f"{c['upload_gap_days']} d | {c['shorts_median']:,} ({c['n_short']}) |")
    for c in res:
        L += ["", f"## {c['title']} (@{c['handle']}) · {c['country'] or '?'} · since {c['created']}", "**Top videos:**"]
        for t in c["top"][:6]:
            L.append(f"- {t['title']} — {t['views']:,} views · {t['secs'] // 60}:{t['secs'] % 60:02d} · {t['outlier']}x"
                     + (f"  \n  _chapters: {' → '.join(h for _, h in t['chapters'][:10])}_" if t["chapters"] else ""))
        for x in c["caps"]:
            if x.get("watched"):
                L += [f"**🎬 Watched by Gemini: {x['title'][:70]}**", x["watched"], ""]
        if c.get("ai"):
            L += ["", c["ai"]]
    synth = ai.ask("Here are analyses of competitor channels:\n\n" + "\n\n".join(f"{c['title']}: {c.get('ai') or ''}" for c in res)
                   + "\n\nWrite the MASTER PLAYBOOK for The Detective Lex (max 350 words): 1) the winning video formula across these "
                   "channels, 2) hook template for the first 30 seconds, 3) script beat sheet for a 14-18 min video with timestamps, "
                   "4) title + thumbnail rules, 5) visuals/motion rules, 6) the 3 biggest mistakes to avoid, 7) 8 video ideas for a "
                   "US/UK/EU audience that fit our money-detective format.", system=SYS, temperature=0.5)
    if synth:
        L[2:2] = ["## 🧭 Master playbook (all channels)", synth, ""]
    open(f"{a.out}/report.md", "w").write("\n".join(L))
    json.dump(res, open(f"{a.out}/data.json", "w"), indent=1, ensure_ascii=False)
    print("\n".join(L[:80]))


if __name__ == "__main__":
    main()
