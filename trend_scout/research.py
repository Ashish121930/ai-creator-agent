"""
YouTube Research — a free, vidIQ-style research tool for our niche.

What it finds (YouTube Data API key + free public signals, no paid tools):
  1. VIRAL NOW    : English money videos from the last 48 hours, ranked by views per hour and by
                    "outlier score" (views vs. that channel's own median) — what is blowing up.
  2. HOT TOPICS   : topics many creators are making this week AND that pull big views (demand).
  3. GAPS         : topics with big views but few videos — the best openings for a new channel.
  4. SEARCH DEMAND: what people type into YouTube search (YouTube autocomplete).
  5. RISING CHANNELS: small channels getting views far above their size (formats worth studying).
  6. HOW TO BEAT IT: Gemini turns the data into 5 Lex video ideas with the angle competitors missed.

Quota: about 700 of the free 10,000 daily units (6-8 search calls).
"""
from __future__ import annotations

import datetime as dt
import json
import math
import os
import re
import statistics
from collections import defaultdict

import requests

API = "https://www.googleapis.com/youtube/v3/"
UA = {"User-Agent": "ai-creator-agent-research/1.0"}

SEED_QUERIES = [
    "money explained", "personal finance", "stock market news", "economy news",
    "billionaire", "credit card debt", "AI stocks", "why prices",
]
AUTOCOMPLETE_SEEDS = ["why is money", "why are prices", "how do billionaires", "is the stock market",
                      "should i pay off", "how to save money", "why is everything", "what happens if"]
STOP = set("""a an the and or but of to in on for with at by from as is are was were be been it its this that these those
i you he she we they my your our their me him her us them what why how when who which will would can could should do does
did not no yes just new now all more most very about into over after before up down out off than then so if vs vs. here
there his hers ours theirs i'm it's you're don't can't won't im youre dont cant wont get got make made one two 2025 2026
video official full episode part live shorts ft feat""".split())

BLOCK = re.compile(r"\b(hindi|india|indian|urdu|telugu|tamil|live|livestream|fortnite|minecraft|roblox|gta)\b", re.I)


def _key() -> str:
    return os.getenv("YOUTUBE_API_KEY", "").strip()


class YT:
    def __init__(self):
        self.units = 0

    def get(self, path, cost, **params):
        params["key"] = _key()
        r = requests.get(API + path, params=params, timeout=30)
        r.raise_for_status()
        self.units += cost
        return r.json()


def _parse_dur(iso: str) -> int:
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    h, mi, s = (int(x or 0) for x in m.groups())
    return h * 3600 + mi * 60 + s


def collect(yt: YT, hours: int = 48) -> list[dict]:
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
    ids = []
    try:
        for q in SEED_QUERIES:
            d = yt.get("search", 100, part="id", q=q, type="video", order="viewCount", publishedAfter=since,
                       relevanceLanguage="en", regionCode="US", maxResults=50)
            ids += [it["id"]["videoId"] for it in d.get("items", [])]
    except requests.HTTPError as e:
        # search quota used up today -> fall back to the competitor channels' latest uploads (cheap calls)
        print(f"   search unavailable ({e.response.status_code}); using competitor uploads instead")
        from .competitors import CHANNELS
        for h in CHANNELS:
            try:
                c = yt.get("channels", 1, part="contentDetails", forHandle=h.lstrip("@"))
                up = c["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
                pl = yt.get("playlistItems", 1, part="contentDetails", playlistId=up, maxResults=10)
                ids += [x["contentDetails"]["videoId"] for x in pl.get("items", [])
                        if x["contentDetails"].get("videoPublishedAt", "") >= since]
            except Exception:
                continue
    ids = list(dict.fromkeys(ids))
    vids = []
    for i in range(0, len(ids), 50):
        d = yt.get("videos", 1, part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))
        for it in d.get("items", []):
            sn, st = it["snippet"], it["statistics"]
            title = sn.get("title", "")
            lang = (sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or "en").lower()
            if not lang.startswith("en") or BLOCK.search(title + " " + sn.get("channelTitle", "")):
                continue
            if sum(ch.isascii() for ch in title) < 0.9 * len(title):
                continue
            pub = dt.datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))
            age_h = max((dt.datetime.now(dt.timezone.utc) - pub).total_seconds() / 3600, 1)
            views = int(st.get("viewCount", 0) or 0)
            vids.append({"id": it["id"], "title": title, "channel": sn.get("channelTitle", ""),
                         "channel_id": sn.get("channelId", ""), "views": views, "age_h": age_h,
                         "vph": views / age_h, "likes": int(st.get("likeCount", 0) or 0),
                         "comments": int(st.get("commentCount", 0) or 0),
                         "dur": _parse_dur(it["contentDetails"].get("duration", "")),
                         "url": f"https://www.youtube.com/watch?v={it['id']}"})
    return vids


def add_channel_context(yt: YT, vids: list[dict], top_n: int = 40):
    """Outlier score = this video's views vs the channel's median of recent long videos."""
    cand = sorted(vids, key=lambda v: v["vph"], reverse=True)[:top_n]
    ch_ids = list(dict.fromkeys(v["channel_id"] for v in cand))
    info = {}
    for i in range(0, len(ch_ids), 50):
        d = yt.get("channels", 1, part="statistics,contentDetails", id=",".join(ch_ids[i:i + 50]))
        for it in d.get("items", []):
            info[it["id"]] = {"subs": int(it["statistics"].get("subscriberCount", 0) or 0),
                              "uploads": it["contentDetails"]["relatedPlaylists"]["uploads"]}
    medians = {}
    for cid, ci in info.items():
        try:
            pl = yt.get("playlistItems", 1, part="contentDetails", playlistId=ci["uploads"], maxResults=20)
            ids = [x["contentDetails"]["videoId"] for x in pl.get("items", [])]
            d = yt.get("videos", 1, part="statistics", id=",".join(ids))
            views = [int(x["statistics"].get("viewCount", 0) or 0) for x in d.get("items", [])]
            medians[cid] = statistics.median(views) if views else 0
        except Exception:
            medians[cid] = 0
    for v in vids:
        ci = info.get(v["channel_id"], {})
        v["subs"] = ci.get("subs")
        med = medians.get(v["channel_id"])
        v["outlier"] = (v["views"] / med) if med else None
        v["views_per_sub"] = (v["views"] / v["subs"]) if v.get("subs") else None


def _terms(title: str) -> set[str]:
    words = [w for w in re.findall(r"[a-z0-9$%']+", title.lower()) if w not in STOP and len(w) > 2]
    grams = set(words)
    grams |= {f"{a} {b}" for a, b in zip(words, words[1:])}
    return grams


def topics(vids: list[dict]) -> tuple[list[dict], list[dict]]:
    agg = defaultdict(lambda: {"n": 0, "views": 0, "vph": 0.0, "titles": []})
    for v in vids:
        for t in _terms(v["title"]):
            a = agg[t]
            a["n"] += 1; a["views"] += v["views"]; a["vph"] += v["vph"]; a["titles"].append(v["title"])
    rows = [{"term": t, **a, "avg_vph": a["vph"] / a["n"]} for t, a in agg.items()]
    # HOT: many creators + strong views (prefer 2-word phrases)
    hot = [r for r in rows if r["n"] >= 4]
    hot.sort(key=lambda r: r["avg_vph"] * math.log(r["n"] + 1) * (1.3 if " " in r["term"] else 1), reverse=True)
    # GAPS: big average views but few videos
    gaps = [r for r in rows if 1 <= r["n"] <= 2 and " " in r["term"]]
    gaps.sort(key=lambda r: r["avg_vph"], reverse=True)
    return _dedupe(hot)[:12], _dedupe(gaps)[:10]


def _dedupe(rows):
    out, seen = [], []
    for r in rows:
        if any(r["term"] in s or s in r["term"] for s in seen):
            continue
        seen.append(r["term"]); out.append(r)
    return out


def autocomplete(seeds=AUTOCOMPLETE_SEEDS) -> dict[str, list[str]]:
    out = {}
    for s in seeds:
        try:
            r = requests.get("https://suggestqueries.google.com/complete/search", headers=UA, timeout=15,
                             params={"client": "firefox", "ds": "yt", "hl": "en", "gl": "us", "q": s})
            out[s] = r.json()[1][:8]
        except Exception:
            out[s] = []
    return out


def gemini_ideas(viral, hot, gaps, searches) -> str:
    if not os.getenv("GEMINI_API_KEY"):
        return ""
    try:
        from script_writer.gemini import Gemini
        g = Gemini()
        data = {"viral_now": [{k: v[k] for k in ("title", "channel", "views", "vph", "outlier")} for v in viral[:15]],
                "hot_topics": [{"term": r["term"], "videos": r["n"], "avg_views_per_hour": round(r["avg_vph"])} for r in hot],
                "gaps": [{"term": r["term"], "example": r["titles"][0], "avg_views_per_hour": round(r["avg_vph"])} for r in gaps],
                "search_demand": searches}
        prompt = (f"Today is {dt.date.today()}. Here is fresh YouTube data for English money/finance videos:\n"
                  f"{json.dumps(data, default=str)[:20000]}\n\n"
                  "You plan videos for 'The Detective Lex' (an animated lynx detective who investigates money cases for "
                  "a US/global English audience; follow-the-money, problem-solving, brand-safe, no fear-bait, no financial advice).\n"
                  "Write in English, markdown:\n"
                  "## What's winning right now (3-5 bullets: the patterns behind the top videos — topic, title style, emotion, format)\n"
                  "## 5 video ideas for Lex\nFor each: **Case title** (YouTube title under 60 chars), why it will work (cite the data above), "
                  "the angle competitors missed, the hook line (first 5 seconds), and thumbnail text (2-4 words).\n"
                  "## Avoid (2-3 bullets: oversaturated or risky topics)")
        return g.generate(prompt, temperature=0.7)
    except Exception as e:
        return f"_Idea generator skipped: {e}_"


def fmt(n):
    n = float(n or 0)
    return f"{n/1e6:.1f}M" if n >= 1e6 else f"{n/1e3:.1f}K" if n >= 1e3 else f"{n:.0f}"


def report(hours: int = 48) -> str:
    yt = YT()
    vids = collect(yt, hours)
    add_channel_context(yt, vids)
    viral = sorted(vids, key=lambda v: v["vph"], reverse=True)
    out_rank = sorted([v for v in vids if v.get("outlier")], key=lambda v: v["outlier"], reverse=True)
    rising = sorted([v for v in vids if v.get("views_per_sub") and (v.get("subs") or 0) < 100_000 and v["views"] > 20_000],
                    key=lambda v: v["views_per_sub"], reverse=True)
    hot, gaps = topics(vids)
    searches = autocomplete()
    ideas = gemini_ideas(out_rank or viral, hot, gaps, searches)

    L = [f"# 🔎 YouTube Research — {dt.date.today():%a, %b %d %Y}",
         f"_English money videos from the last {hours} hours · {len(vids)} videos analysed · ~{yt.units} quota units_", ""]
    if ideas:
        L += [ideas, ""]
    L.append("## 🚀 Viral right now (views per hour)")
    for i, v in enumerate(viral[:12], 1):
        o = f" · {v['outlier']:.1f}× their usual" if v.get("outlier") else ""
        L.append(f"{i}. **{v['title']}** — {v['channel']} · {fmt(v['views'])} views in {v['age_h']:.0f}h "
                 f"({fmt(v['vph'])}/h){o} · [watch]({v['url']})")
    L.append("\n## 🎯 Breakout videos (beat their own channel's normal)")
    for i, v in enumerate(out_rank[:10], 1):
        L.append(f"{i}. **{v['title']}** — {v['channel']} ({fmt(v.get('subs'))} subs) · **{v['outlier']:.1f}×** · "
                 f"{fmt(v['views'])} views · [watch]({v['url']})")
    L.append("\n## 🔥 Hot topics (many creators + big views)")
    for r in hot:
        L.append(f"- **{r['term']}** — {r['n']} videos, avg {fmt(r['avg_vph'])} views/h · e.g. _{r['titles'][0]}_")
    L.append("\n## 💎 Gaps (big views, few videos → best openings)")
    for r in gaps:
        L.append(f"- **{r['term']}** — {r['n']} video(s), avg {fmt(r['avg_vph'])} views/h · _{r['titles'][0]}_")
    L.append("\n## 🌱 Small channels punching above their weight (study the format)")
    for v in rising[:8]:
        L.append(f"- **{v['title']}** — {v['channel']} ({fmt(v['subs'])} subs) · {fmt(v['views'])} views · [watch]({v['url']})")
    L.append("\n## 🔍 What people type into YouTube search")
    for s, sug in searches.items():
        if sug:
            L.append(f"- _{s}…_ → " + " · ".join(sug[:6]))
    L.append("\n_Use this to pick the topic; then make it better: real sources, a sharper angle, Lex's case format. Never copy titles or scripts._")
    return "\n".join(L) + "\n"
