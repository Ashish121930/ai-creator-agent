"""Topic check: for each topic query -> top YouTube videos (views, age, length, channel subs) + autocomplete.
  python -m lex_tools.topic_check --topics "q1|q2" --out topiccheck
"""
import argparse, os, json, requests, datetime as dt
from .channel_analyzer import yt, dur
ap = argparse.ArgumentParser(); ap.add_argument("--topics"); ap.add_argument("--out", default="topiccheck"); a = ap.parse_args()
os.makedirs(a.out, exist_ok=True); res = {}
now = dt.datetime.utcnow()
for q in a.topics.split("|"):
    q = q.strip(); out = {"videos": [], "suggest": []}
    try:
        s = requests.get("https://suggestqueries.google.com/complete/search", params={"client": "firefox", "ds": "yt", "q": q[:40]}, timeout=15).json()
        out["suggest"] = s[1][:10]
    except Exception as e: out["suggest"] = [str(e)]
    items = yt("search", part="snippet", q=q, type="video", maxResults=25, regionCode="US", relevanceLanguage="en").get("items", [])
    ids = ",".join(i["id"]["videoId"] for i in items)
    vs = yt("videos", part="snippet,statistics,contentDetails", id=ids).get("items", []) if ids else []
    chs = ",".join(sorted({v["snippet"]["channelId"] for v in vs}))
    subs = {c["id"]: int(c["statistics"].get("subscriberCount", 0) or 0) for c in yt("channels", part="statistics", id=chs).get("items", [])} if chs else {}
    for v in vs:
        d = dur(v["contentDetails"]["duration"])
        if d < 120: continue
        pub = v["snippet"]["publishedAt"][:10]
        out["videos"].append(dict(title=v["snippet"]["title"], channel=v["snippet"]["channelTitle"], subs=subs.get(v["snippet"]["channelId"], 0),
            views=int(v["statistics"].get("viewCount", 0)), pub=pub, min=round(d/60, 1), id=v["id"]))
    out["videos"].sort(key=lambda x: -x["views"]); res[q] = out
json.dump(res, open(f"{a.out}/topiccheck.json", "w"), indent=1)
