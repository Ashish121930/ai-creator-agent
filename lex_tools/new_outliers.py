"""New-channel outliers: small/new English channels whose recent educational videos massively beat their size.
  python -m lex_tools.new_outliers --out newout --days 120
"""
from __future__ import annotations
import argparse, csv, datetime as dt, os, json
from .channel_analyzer import yt, dur

Q = ["why do", "why does", "how does it work", "the real reason why", "you never noticed", "hidden engineering", "how was it built",
     "what happens if", "why is it", "the truth about", "invention that changed", "history of everyday things", "how it works explained",
     "engineering explained", "mystery explained documentary", "why we still", "the problem with", "why nobody", "the strange reason",
     "how they did it", "the man who invented", "forgotten invention", "why are", "how do they", "science explained documentary",
     "physics explained everyday", "history explained documentary", "geography explained", "economics explained", "how planes",
     "how ships", "how trains", "how cities", "inside the", "what if", "the secret of", "the dark history of", "how the world"]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="newout"); ap.add_argument("--days", type=int, default=120); ap.add_argument("--nq", type=int, default=38)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc); after = (now - dt.timedelta(days=a.days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    ids, qof = [], {}
    for q in Q[:a.nq]:
        for d in ("medium", "long") if q in Q[:12] else ("medium",):
            r = yt("search", part="id", q=q, type="video", publishedAfter=after, order="viewCount", maxResults=50,
                   relevanceLanguage="en", regionCode="US", videoDuration=d)
            for it in r.get("items", []):
                v = it["id"]["videoId"]
                if v not in qof: ids.append(v); qof[v] = q
    vids = []
    for i in range(0, len(ids), 50):
        for it in yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).get("items", []):
            sn = it["snippet"]
            if sn.get("defaultAudioLanguage", "en")[:2] not in ("en",) and sn.get("defaultLanguage", "en")[:2] != "en": continue
            vids.append(dict(id=it["id"], title=sn["title"], ch=sn["channelId"], chname=sn["channelTitle"], pub=sn["publishedAt"][:10],
                             views=int(it["statistics"].get("viewCount", 0)), likes=int(it["statistics"].get("likeCount", 0) or 0),
                             comments=int(it["statistics"].get("commentCount", 0) or 0), dur=dur(it["contentDetails"]["duration"]), q=qof[it["id"]]))
    chs = {}
    cids = sorted({v["ch"] for v in vids})
    for i in range(0, len(cids), 50):
        for it in yt("channels", part="snippet,statistics", id=",".join(cids[i:i + 50])).get("items", []):
            chs[it["id"]] = dict(subs=int(it["statistics"].get("subscriberCount", 0) or 0), created=it["snippet"]["publishedAt"][:10],
                                 nvid=int(it["statistics"].get("videoCount", 0) or 0), country=it["snippet"].get("country", ""))
    rows = []
    for v in vids:
        c = chs.get(v["ch"]); 
        if not c: continue
        age_d = max(1, (now.date() - dt.date.fromisoformat(v["pub"])).days)
        ch_age = (now.date() - dt.date.fromisoformat(c["created"])).days
        v.update(c, vpd=v["views"] // age_d, ratio=round(v["views"] / max(c["subs"], 1), 1), ch_age_m=ch_age // 30)
        if v["views"] >= 100000 and v["dur"] >= 240 and (c["subs"] <= 250000 or ch_age <= 730) and v["ratio"] >= 2:
            rows.append(v)
    rows.sort(key=lambda r: -r["vpd"])
    with open(f"{a.out}/new_outliers.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["id"]); w.writeheader(); w.writerows(rows)
    md = [f"# New-channel outliers (last {a.days} days) — {len(rows)} of {len(vids)} videos", "", "| views/day | views | subs | ratio | ch age (mo) | len | channel | title | query |", "|---|---|---|---|---|---|---|---|---|"]
    md += [f"| {r['vpd']:,} | {r['views']:,} | {r['subs']:,} | {r['ratio']} | {r['ch_age_m']} | {r['dur']//60}m | {r['chname']} | {r['title']} | {r['q']} |" for r in rows[:200]]
    open(f"{a.out}/report.md", "w").write("\n".join(md)); print("\n".join(md[:60]))

if __name__ == "__main__":
    main()
