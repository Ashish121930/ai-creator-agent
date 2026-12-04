"""Topic Check: is the US audience really watching a topic, how much, regularly or once, and do those channels earn?
  python -m lex_tools.topic_check --out topic_check   (topics from lex_tools/topic_watchlist.txt, one per line)
Per topic:
- Search demand: YouTube autocomplete breadth (topic + a..z suggestions that contain the topic words).
- Supply + views: YouTube API search (all-time by views, and last 12 months), video stats, channel stats.
- Regular watching: every run saves a snapshot; next runs compute views gained per day for each video. Old videos that
  keep gaining views every day = steady search/evergreen demand; videos that only spike when new = feed-only interest.
- Money: sponsor/affiliate mentions in descriptions (sponsored by, use code, promo, affiliate links), channel size
  (1,000+ subs and long videos = likely in the YouTube Partner Program; YouTube does not publish monetization status).
Writes report.md + snapshot json (lex_tools/topic_snapshots/DATE.json, committed so deltas work day to day).
"""
from __future__ import annotations
import argparse, datetime as dt, glob, json, os, re, statistics as st, string
import requests
from .channel_analyzer import yt, dur

SPONSOR = re.compile(r"(sponsored by|sponsor(?:ed)? this video|thanks to ([A-Z][\w.]+) for sponsoring|use (?:my )?code|promo code|discount code|% off|affiliate|"
                     r"partnered with|in partnership with|bit\.ly/|go\.[a-z]+\.com|try ([A-Z][\w]+) (?:free|for free))", re.I)
BRAND = re.compile(r"(?:sponsored by|thanks to|partnered with|try|download|sign up (?:for|at)|go to)\s+([A-Z][A-Za-z0-9.&-]{2,20})")


def suggest(q):
    try:
        r = requests.get("https://suggestqueries.google.com/complete/search", params={"client": "firefox", "ds": "yt", "q": q}, timeout=15)
        return r.json()[1]
    except Exception:
        return []


def demand(topic):
    words = [w for w in re.findall(r"[a-z]+", topic.lower()) if len(w) > 3]
    out = set(suggest(topic))
    for ch in string.ascii_lowercase:
        for s in suggest(f"{topic} {ch}"):
            if all(w[:5] in s for w in words[:2]): out.add(s)
    return sorted(out)


def stats(ids):
    out = {}
    for i in range(0, len(ids), 50):
        for it in yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).get("items", []):
            sn, s = it["snippet"], it["statistics"]
            out[it["id"]] = {"id": it["id"], "title": sn["title"], "ch": sn["channelId"], "channel": sn["channelTitle"], "pub": sn["publishedAt"][:10],
                             "views": int(s.get("viewCount", 0) or 0), "comments": int(s.get("commentCount", 0) or 0),
                             "dur": dur(it.get("contentDetails", {}).get("duration", "")), "desc": sn.get("description", "")}
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="topic_check"); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    topics = [x.strip() for x in open("lex_tools/topic_watchlist.txt") if x.strip() and not x.startswith("#")]
    today = dt.date.today(); since = (today - dt.timedelta(days=365)).strftime("%Y-%m-%dT00:00:00Z")
    snaps = sorted(glob.glob("lex_tools/topic_snapshots/*.json")); prev = json.load(open(snaps[-1])) if snaps else {}
    prev_day = os.path.basename(snaps[-1])[:10] if snaps else None
    snap, md = {}, [f"# Topic Check — {today}", ""]
    for t in topics:
        sug = demand(t)
        ids = []
        for kw in ({"order": "viewCount"}, {"order": "viewCount", "publishedAfter": since}, {"order": "relevance"}):
            r = yt("search", part="snippet", q=t, type="video", maxResults=50, regionCode="US", relevanceLanguage="en", **kw)
            ids += [x["id"]["videoId"] for x in r.get("items", [])]
        V = {k: v for k, v in stats(list(dict.fromkeys(ids))).items() if v["dur"] >= 120}
        chs = list({v["ch"] for v in V.values()}); C = {}
        for i in range(0, len(chs), 50):
            for it in yt("channels", part="snippet,statistics", id=",".join(chs[i:i + 50])).get("items", []):
                C[it["id"]] = {"subs": int(it["statistics"].get("subscriberCount", 0) or 0), "created": it["snippet"]["publishedAt"][:10], "country": it["snippet"].get("country", "")}
        vl = sorted(V.values(), key=lambda v: -v["views"])
        for v in vl:
            v["age"] = max(1, (today - dt.date.fromisoformat(v["pub"])).days); v["subs"] = C.get(v["ch"], {}).get("subs", 0)
            v["sponsor"] = bool(SPONSOR.search(v["desc"])); m = BRAND.search(v["desc"]); v["brand"] = m.group(1) if (m and v["sponsor"]) else ""
            p = prev.get(t, {}).get(v["id"])
            v["gain_per_day"] = round((v["views"] - p) / max(1, (today - dt.date.fromisoformat(prev_day)).days)) if (p is not None and prev_day) else None
        snap[t] = {v["id"]: v["views"] for v in vl}
        views = [v["views"] for v in vl]; recent = [v for v in vl if v["age"] <= 365]; old = [v for v in vl if v["age"] > 365]
        big = [v for v in vl if v["subs"] >= 1000]; spons = [v for v in vl if v["sponsor"]]
        gains_old = [v["gain_per_day"] for v in old if v["gain_per_day"] is not None]
        md += [f"## {t}", f"- Autocomplete demand: {len(sug)} related searches → " + ", ".join(sug[:15]),
               f"- Videos found: {len(vl)} | median views {int(st.median(views)) if views else 0:,} | 1M+: {sum(x >= 1e6 for x in views)} | 100K+: {sum(x >= 1e5 for x in views)}",
               f"- Last 12 months: {len(recent)} videos, median {int(st.median([v['views'] for v in recent])) if recent else 0:,}, 100K+: {sum(v['views'] >= 1e5 for v in recent)}",
               f"- Older than 1 year: {len(old)} videos, median {int(st.median([v['views'] for v in old])) if old else 0:,}"
               + (f", still gaining median {int(st.median(gains_old)):,} views/day (steady demand)" if gains_old else " (daily gain known from next run)"),
               f"- Channels with 1,000+ subs (likely monetized): {len({v['ch'] for v in big})} of {len(C)} | videos with sponsor/affiliate mentions: {len(spons)} of {len(vl)}"
               + (" — brands: " + ", ".join(sorted({v['brand'] for v in spons if v['brand']})[:15]) if spons else ""),
               "", "| Views | Age (days) | Gain/day | Subs | Sponsor | Channel | Title |", "|---|---|---|---|---|---|---|"]
        md += [f"| {v['views']:,} | {v['age']} | {v['gain_per_day'] if v['gain_per_day'] is not None else '-'} | {v['subs']:,} | {'yes ' + v['brand'] if v['sponsor'] else ''} | {v['channel']} | {v['title'][:80]} |" for v in vl[:25]]
        md += [""]
        print(t, len(vl), "videos", flush=True)
    os.makedirs("lex_tools/topic_snapshots", exist_ok=True); json.dump(snap, open(f"lex_tools/topic_snapshots/{today}.json", "w"))
    open(f"{a.out}/report.md", "w").write("\n".join(md))


if __name__ == "__main__":
    main()
