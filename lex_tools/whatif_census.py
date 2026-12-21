"""English "What if YOU..." second-person hypothetical census (TOI-style format).
Finds every English channel posting this format in the last N days, how crowded it is, and who is new and winning.
  python -m lex_tools.whatif_census --out whatif --days 120
"""
from __future__ import annotations
import argparse, datetime as dt, os, re, statistics as st
from .channel_analyzer import yt, dur

Q = ["what if you could", "what if you had", "what if you were", "what if your", "what if you woke up", "what if you never",
     "what if you could choose", "imagine if you could", "in this city it is illegal", "in this city nobody", "in this world everyone",
     "you were born with", "what if you could stop time", "what if you could breathe underwater",
     "what if you could understand every language", "what if you could fly", "what if you", "what would happen if you",
     "what if everyone", "what if you lived"]
YOU = re.compile(r"\b(you|your|you're|yourself)\b", re.I)
HYPO = re.compile(r"\b(what if|imagine|in this (city|world|town|school|country)|you were born|you woke up)\b", re.I)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="whatif"); ap.add_argument("--days", type=int, default=120)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc); after = (now - dt.timedelta(days=a.days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    ids, qof = [], {}
    for q in Q:
        for d in ("medium", "long"):
            r = yt("search", part="id", q=q, type="video", publishedAfter=after, order="viewCount", maxResults=50,
                   relevanceLanguage="en", regionCode="US", videoDuration=d)
            for it in r.get("items", []):
                v = it["id"]["videoId"]
                if v not in qof: ids.append(v); qof[v] = q
    vids = []
    for i in range(0, len(ids), 50):
        for it in yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).get("items", []):
            sn = it["snippet"]; t = sn["title"]
            lang = (sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or "en")[:2]
            if lang != "en" or not HYPO.search(t): continue
            vids.append(dict(id=it["id"], title=t, ch=sn["channelId"], chname=sn["channelTitle"], pub=sn["publishedAt"][:10],
                             views=int(it["statistics"].get("viewCount", 0)), dur=dur(it["contentDetails"]["duration"]),
                             you=bool(YOU.search(t)), q=qof[it["id"]]))
    chs = {}
    cids = sorted({v["ch"] for v in vids})
    for i in range(0, len(cids), 50):
        for it in yt("channels", part="snippet,statistics", id=",".join(cids[i:i + 50])).get("items", []):
            chs[it["id"]] = dict(subs=int(it["statistics"].get("subscriberCount", 0) or 0), created=it["snippet"]["publishedAt"][:10],
                                 nvid=int(it["statistics"].get("videoCount", 0) or 0), country=it["snippet"].get("country", ""),
                                 handle=it["snippet"].get("customUrl", ""))
    agg = {}
    for v in vids:
        c = chs.get(v["ch"]);
        if not c: continue
        g = agg.setdefault(v["ch"], dict(name=v["chname"], **c, vids=[]))
        g["vids"].append(v)
    rows = []
    for cid, g in agg.items():
        vs = g["vids"]; views = [v["views"] for v in vs]
        ch_age_m = (now.date() - dt.date.fromisoformat(g["created"])).days // 30
        rows.append(dict(name=g["name"], handle=g["handle"], subs=g["subs"], created=g["created"], age_m=ch_age_m, country=g["country"],
                         n=len(vs), you=sum(v["you"] for v in vs), total=sum(views), median=int(st.median(views)), best=max(views),
                         best_title=max(vs, key=lambda v: v["views"])["title"], med_len=int(st.median([v["dur"] for v in vs]) // 60)))
    rows.sort(key=lambda r: -r["total"])
    allv = sorted(vids, key=lambda v: -v["views"])
    big = [v for v in allv if v["views"] >= 1_000_000]
    md = [f"# English 'What if YOU…' census — last {a.days} days, {now.date()}", "",
          f"Matching long videos (4+ min): {len(vids)} · channels: {len(rows)} · videos with 1M+ views: {len(big)} · second-person titles: {sum(v['you'] for v in vids)}", "",
          "## Channels (by total views of matching videos)", "",
          "| channel | handle | subs | created | age mo | country | n | 'you' titles | total views | median | best | med len | best title |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    md += [f"| {r['name']} | {r['handle']} | {r['subs']:,} | {r['created']} | {r['age_m']} | {r['country']} | {r['n']} | {r['you']} | {r['total']:,} | {r['median']:,} | {r['best']:,} | {r['med_len']}m | {r['best_title'][:70]} |" for r in rows[:80]]
    md += ["", "## Top 60 videos", "", "| views | len | date | channel | title |", "|---|---|---|---|---|"]
    md += [f"| {v['views']:,} | {v['dur']//60}m | {v['pub']} | {v['chname']} | {v['title'][:90]} |" for v in allv[:60]]
    open(f"{a.out}/report.md", "w").write("\n".join(md)); print("\n".join(md[:50]))


if __name__ == "__main__":
    main()
