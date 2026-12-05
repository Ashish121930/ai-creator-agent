"""Rubber-hose Scout: find YouTube channels that use a 1930s rubber-hose / vintage black-and-white cartoon look
(any niche, finance first), measure how their videos perform, and save thumbnails so the style can be judged by eye.
Uses only the YouTube Data API (search/videos/channels) and the official thumbnail URLs the API returns.

  python -m lex_tools.rh_scout --out rh
"""
from __future__ import annotations

import argparse, json, os, statistics as st, datetime as dt
import requests

from .channel_analyzer import yt, dur

NOW = dt.datetime.now(dt.timezone.utc)
QUERIES = [
    "rubber hose animation", "rubberhose cartoon", "1930s cartoon style animation", "1930s style cartoon explained",
    "vintage cartoon explained", "old cartoon style explainer", "cuphead style animation", "black and white cartoon animation story",
    "rubber hose finance", "vintage cartoon money explained", "1930s cartoon money", "retro cartoon finance explained",
    "credit card cartoon explained", "vintage animated documentary", "rubber hose style short film", "old timey cartoon history explained",
    "1930s animation style youtube channel", "classic cartoon style economics",
]


def ts(s): return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="rh"); a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "thumbs"), exist_ok=True)
    vids = {}
    for q in QUERIES:
        for order in ("relevance", "viewCount"):
            r = yt("search", part="snippet", q=q, type="video", maxResults=50, order=order,
                   publishedAfter=(NOW - dt.timedelta(days=730)).isoformat().replace("+00:00", "Z"), relevanceLanguage="en")
            for it in r.get("items", []):
                vids.setdefault(it["id"]["videoId"], {"q": q})
        print(q, len(vids), flush=True)
    ids = list(vids)
    for i in range(0, len(ids), 50):
        r = yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))
        for it in r.get("items", []):
            v = vids[it["id"]]; sn = it["snippet"]
            v.update(title=sn["title"], ch=sn["channelId"], chname=sn["channelTitle"], pub=sn["publishedAt"],
                     views=int(it.get("statistics", {}).get("viewCount", 0)), dur=dur(it.get("contentDetails", {}).get("duration")),
                     thumb=(sn.get("thumbnails", {}).get("medium") or {}).get("url"))
    vids = {k: v for k, v in vids.items() if "views" in v}
    chans = {}
    for v in vids.values(): chans.setdefault(v["ch"], []).append(v)
    cids = list(chans); info = {}
    for i in range(0, len(cids), 50):
        r = yt("channels", part="snippet,statistics,contentDetails", id=",".join(cids[i:i + 50]))
        for it in r.get("items", []):
            s = it["statistics"]
            info[it["id"]] = dict(name=it["snippet"]["title"], created=it["snippet"]["publishedAt"][:10], subs=int(s.get("subscriberCount", 0)),
                                  views=int(s.get("viewCount", 0)), n=int(s.get("videoCount", 0)), uploads=it["contentDetails"]["relatedPlaylists"]["uploads"],
                                  country=it["snippet"].get("country", ""))
    # recent uploads of the channels that showed up at least twice or with a 50K+ video -> median views
    keep = [c for c in cids if c in info and (len(chans[c]) >= 2 or max(v["views"] for v in chans[c]) >= 50000)]
    rows = []
    for c in keep:
        I = info[c]; pl = yt("playlistItems", part="contentDetails", playlistId=I["uploads"], maxResults=30)
        vid = [x["contentDetails"]["videoId"] for x in pl.get("items", [])]
        rv = yt("videos", part="snippet,statistics,contentDetails", id=",".join(vid)) if vid else {}
        recent = [(int(x.get("statistics", {}).get("viewCount", 0)), dur(x.get("contentDetails", {}).get("duration")), x["snippet"]["title"], x["id"],
                   (x["snippet"].get("thumbnails", {}).get("medium") or {}).get("url")) for x in rv.get("items", [])]
        longs = [r for r in recent if r[1] >= 180]; shorts = [r for r in recent if r[1] < 180]
        med = st.median([r[0] for r in longs]) if longs else 0; meds = st.median([r[0] for r in shorts]) if shorts else 0
        best = max(recent, key=lambda r: r[0]) if recent else None
        rows.append(dict(id=c, **{k: I[k] for k in ("name", "created", "subs", "views", "n", "country")}, long_med=med, short_med=meds,
                         n_long=len(longs), n_short=len(shorts), best=best, found=[(v["title"], v["views"], v["q"]) for v in chans[c]][:3]))
        if best and best[4]:
            try:
                open(os.path.join(a.out, "thumbs", f"{c}.jpg"), "wb").write(requests.get(best[4], timeout=20).content)
            except Exception: pass
    rows.sort(key=lambda r: -r["subs"])
    json.dump(rows, open(os.path.join(a.out, "channels.json"), "w"), indent=1)
    L = ["# Rubber-hose / vintage cartoon style scout", f"{len(vids)} videos from {len(QUERIES)} searches; {len(rows)} channels kept\n",
         "| channel | created | subs | videos | median long | median short | best video (views) | found via |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        b = f"{r['best'][2][:60]} ({r['best'][0]:,}) youtu.be/{r['best'][3]}" if r["best"] else ""
        L.append(f"| {r['name']} `{r['id']}` | {r['created']} | {r['subs']:,} | {r['n']} | {int(r['long_med']):,} ({r['n_long']}) | {int(r['short_med']):,} ({r['n_short']}) | {b} | {r['found'][0][2]} |")
    L += ["\n## Top 60 matching videos by views", "| views | channel | title | query |", "|---|---|---|---|"]
    for v in sorted(vids.values(), key=lambda v: -v["views"])[:60]:
        L.append(f"| {v['views']:,} | {v['chname']} | {v['title'][:80]} | {v['q']} |")
    open(os.path.join(a.out, "report.md"), "w").write("\n".join(L)); print("done", len(rows))


if __name__ == "__main__":
    main()
