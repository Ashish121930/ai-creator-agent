"""
Topic Scan: everything YouTube has published on ONE topic since a date.

  python -m trend_scout.topic_scan --queries "Warren Buffett|Buffett death|Buffett fortune" --since 2026-12-01 --out research/topic.md

For each video: channel, subscribers, views, views/hour, length, and an outlier score
(views vs the channel's average views per video). Then it groups by length bucket so you can
see which runtimes are winning, and lists the angles (title words) that repeat.
Uses the official YouTube Data API only (search.list 100 units per query).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import statistics
from collections import Counter

from .research import YT, _parse_dur

STOP = set("the a an of to in on and or is are was were for with his her their your you how why what who when "
           "warren buffett buffett's buffetts dies dead died death at 96 age from by about after this that it as be "
           "has have will new news just video full live update".split())


def fmt(n):
    return f"{n/1e6:.1f}M" if n >= 1e6 else f"{n/1e3:.1f}K" if n >= 1e3 else str(int(n))


def scan(queries, since, max_per=50):
    yt = YT()
    ids = {}
    for q in queries:
        for order in ("viewCount", "relevance"):
            r = yt.get("search", 100, part="snippet", q=q, type="video", order=order, maxResults=max_per,
                       publishedAfter=f"{since}T00:00:00Z", relevanceLanguage="en")
            for it in r.get("items", []):
                ids[it["id"]["videoId"]] = q
    vids = []
    idl = list(ids)
    for i in range(0, len(idl), 50):
        r = yt.get("videos", 1, part="snippet,statistics,contentDetails", id=",".join(idl[i:i + 50]))
        for v in r.get("items", []):
            sn, st = v["snippet"], v.get("statistics", {})
            pub = dt.datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))
            hrs = max((dt.datetime.now(dt.timezone.utc) - pub).total_seconds() / 3600, 1)
            vids.append(dict(id=v["id"], title=sn["title"], channel=sn["channelTitle"], cid=sn["channelId"],
                             lang=sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or "",
                             views=int(st.get("viewCount", 0)), likes=int(st.get("likeCount", 0)),
                             comments=int(st.get("commentCount", 0)), hours=hrs,
                             secs=_parse_dur(v["contentDetails"].get("duration")), published=sn["publishedAt"]))
    cids = list({v["cid"] for v in vids})
    ch = {}
    for i in range(0, len(cids), 50):
        r = yt.get("channels", 1, part="statistics,snippet", id=",".join(cids[i:i + 50]))
        for c in r.get("items", []):
            s = c["statistics"]
            n = max(int(s.get("videoCount", 1)), 1)
            ch[c["id"]] = dict(subs=int(s.get("subscriberCount", 0)), avg=int(s.get("viewCount", 0)) / n,
                               created=c["snippet"].get("publishedAt", "")[:10])
    for v in vids:
        c = ch.get(v["cid"], {})
        v["subs"], v["created"] = c.get("subs", 0), c.get("created", "")
        v["outlier"] = round(v["views"] / c["avg"], 1) if c.get("avg") else 0
        v["vph"] = v["views"] / v["hours"]
    return vids, yt.units


def bucket(s):
    if s <= 60: return "Shorts (≤60s)"
    if s < 4 * 60: return "1–4 min"
    if s < 8 * 60: return "4–8 min"
    if s < 12 * 60: return "8–12 min"
    if s < 20 * 60: return "12–20 min"
    return "20+ min"


def report(vids, units, queries, since):
    vids = [v for v in vids if not v["lang"] or v["lang"].startswith("en")]
    long_ = [v for v in vids if v["secs"] > 60]
    L = [f"# 🔎 Topic Scan — {queries[0]}", f"_Since {since} · {len(vids)} English videos · ~{units} API units · "
         f"generated {dt.datetime.utcnow():%Y-%m-%d %H:%M} UTC_", ""]
    L.append("## Top videos by views per hour")
    for v in sorted(vids, key=lambda x: -x["vph"])[:20]:
        L.append(f"- **{v['title']}** — {v['channel']} ({fmt(v['subs'])} subs) · {fmt(v['views'])} views · "
                 f"{fmt(v['vph'])}/h · {v['secs']//60}:{v['secs']%60:02d} · {v['outlier']}× channel avg · "
                 f"[watch](https://youtu.be/{v['id']})")
    L += ["", "## Breakouts (beat their own channel average)"]
    for v in sorted([x for x in vids if x["views"] > 5000], key=lambda x: -x["outlier"])[:12]:
        L.append(f"- **{v['outlier']}×** {v['title']} — {v['channel']} ({fmt(v['subs'])} subs) · "
                 f"{fmt(v['views'])} views · {v['secs']//60}:{v['secs']%60:02d}")
    L += ["", "## Which lengths are winning", "| Length | Videos | Median views | Median views/h | Best |",
          "|---|---|---|---|---|"]
    groups = {}
    for v in vids:
        groups.setdefault(bucket(v["secs"]), []).append(v)
    order = ["Shorts (≤60s)", "1–4 min", "4–8 min", "8–12 min", "12–20 min", "20+ min"]
    for b in order:
        g = groups.get(b, [])
        if not g: continue
        best = max(g, key=lambda x: x["views"])
        L.append(f"| {b} | {len(g)} | {fmt(statistics.median(x['views'] for x in g))} | "
                 f"{fmt(statistics.median(x['vph'] for x in g))} | {fmt(best['views'])} ({best['channel']}) |")
    L += ["", "## Small / new channels that broke through (<50K subs, 10K+ views)"]
    small = sorted([v for v in vids if v["subs"] < 50000 and v["views"] >= 10000], key=lambda x: -x["views"])[:12]
    for v in small:
        L.append(f"- {v['title']} — {v['channel']} ({fmt(v['subs'])} subs, created {v['created']}) · "
                 f"{fmt(v['views'])} views · {v['secs']//60}:{v['secs']%60:02d}")
    if not small: L.append("- none yet")
    words = Counter()
    for v in long_:
        for w in set(re.findall(r"[a-z$][a-z0-9$']+", v["title"].lower())):
            if w not in STOP and len(w) > 2:
                words[w] += 1
    L += ["", "## Angles everyone is using (title words across long videos)",
          ", ".join(f"{w} ({n})" for w, n in words.most_common(30)), ""]
    return "\n".join(L), vids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--queries", required=True)
    ap.add_argument("--since", required=True)
    ap.add_argument("--out", default="research/topic.md")
    a = ap.parse_args()
    qs = [q.strip() for q in a.queries.split("|") if q.strip()]
    vids, units = scan(qs, a.since)
    md, vids = report(vids, units, qs, a.since)
    open(a.out, "w").write(md)
    json.dump(vids, open(a.out.replace(".md", ".json"), "w"), indent=1)
    print(md)


if __name__ == "__main__":
    main()
