"""Curiosity Census: what US/UK/EU audiences watch and search right now (curious / how-it-works / investigations).
  python -m lex_tools.curiosity_census --out curiosity [--nq 55 --days 30]
1. mostPopular chart (1 quota unit/page) for many regions x categories -> hundreds of trending videos.
2. Search (100 units each) in US/GB/DE/FR... English+local, last DAYS days, ordered by viewCount, over curiosity queries.
3. videos.list stats -> views/day, outlier vs. channel. Autocomplete suggestions (public suggest endpoint) = what people type.
4. Gemini (text only) clusters topics and ranks 3D-explainable candidates.  Writes report.md, videos.csv, suggest.json.
"""
from __future__ import annotations
import argparse, csv, datetime as dt, json, os, re, statistics as st, time, collections
import requests
from .channel_analyzer import yt, dur
from .style_scout import gem

REGIONS = ["US", "GB", "CA", "AU", "IE", "DE", "FR", "NL", "SE", "IT", "ES", "PL", "NO", "DK"]
CATS = {"0": "all", "27": "education", "28": "sci_tech", "25": "news", "29": "nonprofit", "24": "entertainment"}
QUERIES = [
 "how it works 3d animation", "why did it collapse", "investigation explained", "final report explained", "what really happened",
 "engineering failure explained", "how does it actually work", "hidden engineering", "disaster explained animation", "accident investigation animation",
 "NTSB report explained", "why did it fail", "how is it made", "the science of", "how a factory makes", "inside the machine",
 "how do planes work", "how do ships work", "how do bridges work", "how do trains work", "how do elevators work", "how do submarines work",
 "how skyscrapers stay up", "how dams work", "how power grid works", "blackout explained", "how nuclear reactor works", "how rockets work",
 "space explained", "how the internet works", "how gps works", "how batteries work", "how electric cars work", "how chips are made",
 "why is it so expensive explained", "supply chain explained", "how ports work", "how cargo ships work", "tunnel engineering", "megaproject",
 "mystery explained", "unsolved mystery science", "strange phenomenon explained", "deep sea explained", "ocean explained", "volcano explained",
 "how the human body works", "what happens if", "biggest engineering mistakes", "controversy explained", "trending science news explained",
 "ai data centers explained", "how ai chips work", "new technology explained", "satellite explained", "how airports work"]
SEEDS = ["how does", "why does", "why is", "what happens when", "how do", "what really happened", "why did", "how is", "explained", "is it true that"]


def iso(d): return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def suggest(q, hl="en", gl="US"):
    try:
        r = requests.get("https://suggestqueries.google.com/complete/search", params={"client": "firefox", "ds": "yt", "q": q, "hl": hl, "gl": gl}, timeout=15)
        return r.json()[1] if r.status_code == 200 else []
    except Exception:
        return []


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="curiosity"); ap.add_argument("--nq", type=int, default=55); ap.add_argument("--days", type=int, default=30)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    vids = {}

    def add(item, src):
        vid = item["id"] if isinstance(item["id"], str) else item["id"].get("videoId")
        if not vid: return
        v = vids.setdefault(vid, {"id": vid, "src": set()}); v["src"].add(src)

    # 1 trending charts
    for rg in REGIONS:
        for cat, name in CATS.items():
            tok = None
            for _ in range(4):
                p = dict(part="id", chart="mostPopular", regionCode=rg, maxResults=50)
                if cat != "0": p["videoCategoryId"] = cat
                if tok: p["pageToken"] = tok
                d = yt("videos", **p)
                for it in d.get("items", []): add(it, f"chart:{rg}:{name}")
                tok = d.get("nextPageToken")
                if not tok: break
    print("after charts", len(vids), flush=True)
    # 2 searches
    after = iso(dt.datetime.utcnow() - dt.timedelta(days=a.days))
    plan = []
    for q in QUERIES: plan += [(q, "US"), (q, "GB")]
    n = 0
    for q, rg in plan[: a.nq]:
        d = yt("search", part="id", type="video", q=q, regionCode=rg, relevanceLanguage="en", order="viewCount", publishedAfter=after, maxResults=50, videoDuration="medium")
        for it in d.get("items", []): add(it, f"search:{rg}:{q}")
        n += 1
    print("after search", len(vids), "queries", n, flush=True)
    # 3 stats
    ids = list(vids)
    rows = []
    chan = {}
    for i in range(0, len(ids), 50):
        d = yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i+50]))
        for it in d.get("items", []):
            s, sn = it.get("statistics", {}), it["snippet"]
            pub = dt.datetime.strptime(sn["publishedAt"][:19], "%Y-%m-%dT%H:%M:%S")
            age = max((dt.datetime.utcnow() - pub).total_seconds() / 86400, 0.5)
            views = int(s.get("viewCount", 0))
            rows.append(dict(id=it["id"], title=sn["title"], channel=sn["channelTitle"], channelId=sn["channelId"], cat=sn.get("categoryId"), lang=sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or "",
                             views=views, likes=int(s.get("likeCount", 0)), comments=int(s.get("commentCount", 0)), published=sn["publishedAt"][:10], age=round(age, 1), vpd=round(views / age),
                             dur=dur(it["contentDetails"]["duration"]), src=";".join(sorted(vids[it["id"]]["src"]))[:200]))
    print("videos with stats", len(rows), flush=True)
    rows.sort(key=lambda r: -r["vpd"])
    with open(f"{a.out}/videos.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    # 4 autocomplete
    sug = {}
    for gl, hl in (("US", "en"), ("GB", "en")):
        for sd in SEEDS:
            sug[f"{gl}:{sd}"] = suggest(sd, hl, gl)
        for ex in ("engineering", "disaster", "bridge", "plane", "ship", "train", "nuclear", "ai", "space", "ocean"):
            sug[f"{gl}:why did {ex}"] = suggest(f"why did {ex}", hl, gl); sug[f"{gl}:how does {ex}"] = suggest(f"how does {ex}", hl, gl)
    json.dump(sug, open(f"{a.out}/suggest.json", "w"), indent=1)
    # 5 gemini
    long_ = [r for r in rows if r["dur"] >= 240]
    top = rows[:250]
    blob = "\n".join(f"{i}|{r['title']}|{r['channel']}|{r['vpd']}/day|{r['views']}v|{r['dur']//60}m|{r['published']}|{r['src'].split(';')[0]}" for i, r in enumerate(top))
    sb = "\n".join(f"{k}: {', '.join(v[:8])}" for k, v in sug.items() if v)
    prompt = f"""You are a YouTube strategist. A new faceless channel makes 5-8 minute 3D-animated explainers/documentaries (mechanical/structural/engineering/science, investigation-report based, no gore, no real faces) for US/UK/EU viewers.
DATA 1: top {len(top)} videos by views/day from YouTube trending charts + searches (US, UK, EU), last {a.days} days. Format: idx|title|channel|views per day|views|length|date|source
{blob}
DATA 2: YouTube autocomplete (what people type):
{sb}
TASKS (be specific, cite idx numbers for evidence, no invented numbers):
1. Which topic clusters are hot right now (count videos per cluster, typical views/day)?
2. What do people most want to understand (from autocomplete)?
3. Give 12 candidate video topics that are (a) trending or evergreen-curious now, (b) explainable in 3D mechanically, (c) low-controversy for ads/monetization, (d) not already saturated by the biggest channels. For each: working title, hook question, 3D-ability 1-10, demand evidence (idx list), saturation risk, ad-safety risk, and what facts must be verified.
4. Rank the top 3 and say why. Mention mistakes competitors make.
Output plain markdown."""
    rep = gem([], prompt, low=True, temperature=0.3)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep[:3000])


if __name__ == "__main__":
    main()
