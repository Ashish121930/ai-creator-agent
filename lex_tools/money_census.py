"""Money Census: thousands of US money videos WITHOUT search quota.
Channels = seed handles + every channel found by Topic Check + (optional) channels.csv from a Viral Radar run.
For each channel: last 50 uploads (playlistItems, 1 unit) + stats (videos.list, 1 unit per 50).
Per video: views/day, outlier = views / channel median, long-form only (>= 4 min), English titles.
Topics: keyword buckets. Snapshot saved; when an earlier snapshot exists (hours old), we compute views GAINED PER HOUR
for videos older than 60 days = evergreen "people keep searching/re-watching this" signal.
YouTube autocomplete (free) = what Americans type for each topic.
  python -m lex_tools.money_census --out census [--radar_csv path] [--snapdir lex_tools/census_snapshots]
"""
from __future__ import annotations
import argparse, collections, csv, datetime as dt, glob, json, os, re, statistics as st, time
import requests
from .channel_analyzer import yt, dur
from .viral_radar import video_stats, chunks, english

TOPICS = {
    "credit cards": r"credit card|swipe fee|interchange|rewards card|cash ?back|\bapr\b|credit limit",
    "credit score/debt": r"credit score|\bdebt\b|collections?|bankrupt|minimum payment|payday loan",
    "banks": r"\bbanks?\b|checking account|savings account|overdraft|\bfdic\b",
    "bnpl/klarna": r"buy now,? pay later|\bbnpl\b|klarna|afterpay|affirm",
    "housing/mortgage/rent": r"housing|mortgage|\brent\b|renting|home ?buy|real estate|landlord|property tax|home insurance",
    "cars": r"\bcar\b|cars\b|dealership|auto loan|car loan|tesla|\bev\b",
    "insurance": r"insurance",
    "taxes/irs": r"\btax|irs\b",
    "retirement/social security": r"retire|401\(?k|\bira\b|social security|pension",
    "investing/stocks": r"stock|invest|index fund|s&p|etf|dividend|portfolio|market crash|nasdaq",
    "crypto/gold": r"crypto|bitcoin|gold|silver",
    "economy/inflation/tariffs": r"econom|inflation|recession|tariff|fed\b|federal reserve|interest rate|national debt|deficit|prices",
    "billionaires/celebrity money": r"billionaire|elon|musk|buffett|bezos|gates|zuckerberg|trump|net worth|richest",
    "company business models": r"makes? money|business model|how .* makes|economics of|empire|rise and fall|what happened to|went bankrupt",
    "groceries/food prices": r"grocer|food|fast food|mcdonald|walmart|costco|target|dollar (store|general|tree)",
    "jobs/income/side hustle": r"salary|paycheck|income|side hustle|\bjob|layoff|minimum wage|\bai\b",
    "budgeting/saving/frugal": r"budget|save money|saving|frugal|emergency fund|broke|paycheck to paycheck|middle class",
    "healthcare costs": r"health ?care|hospital|medical bill|insulin|drug price",
    "scams/traps/hidden fees": r"scam|trap|hidden fee|rip ?off|trick|subscription",
}
TOPIC_RE = {k: re.compile(v, re.I) for k, v in TOPICS.items()}
AC_SEEDS = ["credit card", "credit score", "bank", "buy now pay later", "mortgage", "rent", "car loan", "car insurance",
            "home insurance", "taxes", "social security", "401k", "retirement", "stock market", "invest", "bitcoin", "gold",
            "inflation", "recession", "tariffs", "billionaire", "warren buffett", "elon musk", "how does make money",
            "why is so expensive", "groceries", "costco", "walmart", "side hustle", "budget", "save money", "debt",
            "student loans", "medical bills", "scam", "hidden fees", "middle class", "paycheck to paycheck", "minimum wage", "layoffs"]


def topics_of(t):
    return [k for k, r in TOPIC_RE.items() if r.search(t)] or ["other"]


def autocomplete(seed, letters="abcdefghijklmnopqrstuvwxyz"):
    out = set()
    for suf in [""] + [" " + c for c in letters]:
        try:
            r = requests.get("https://suggestqueries.google.com/complete/search", timeout=15,
                             params={"client": "firefox", "ds": "yt", "hl": "en", "gl": "us", "q": seed + suf})
            for s in r.json()[1]: out.add(s.lower())
        except Exception:
            pass
        time.sleep(0.12)
    return sorted(out)


def channel_ids(radar_csv):
    ids = set()
    for f in glob.glob("lex_tools/topic_snapshots/*.json"):
        vids = [v for d in json.load(open(f)).values() for v in d]
        for c in chunks(vids, 50):
            for it in yt("videos", part="snippet", id=",".join(c)).get("items", []): ids.add(it["snippet"]["channelId"])
    for h in [x.strip() for x in open("lex_tools/radar_seeds.txt") if x.strip()]:
        it = yt("channels", part="id", forHandle=h).get("items")
        if it: ids.add(it[0]["id"])
    for rc in sorted(glob.glob(radar_csv or "reports/viral_radar_channels_*.csv")):
        for r in csv.DictReader(open(rc)):
            c = r.get("ch") or r.get("channel_id") or r.get("id")
            if c and c.startswith("UC"): ids.add(c)
    return ids


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="census"); ap.add_argument("--radar_csv", default="")
    ap.add_argument("--snapdir", default="lex_tools/census_snapshots"); ap.add_argument("--maxch", type=int, default=900)
    ap.add_argument("--skip_ac", action="store_true")
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); os.makedirs(a.snapdir, exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc)
    ids = list(channel_ids(a.radar_csv))[: a.maxch]; print("channels", len(ids), flush=True)
    chans = {}
    for c in chunks(ids, 50):
        for it in yt("channels", part="snippet,statistics,contentDetails", id=",".join(c)).get("items", []):
            chans[it["id"]] = {"title": it["snippet"]["title"], "country": it["snippet"].get("country", ""),
                               "created": it["snippet"]["publishedAt"][:10], "subs": int(it["statistics"].get("subscriberCount", 0) or 0),
                               "uploads": it["contentDetails"]["relatedPlaylists"]["uploads"]}
    vid_ids = []; fails = 0
    for i, (cid, c) in enumerate(chans.items()):
        r = yt("playlistItems", part="contentDetails", playlistId=c["uploads"], maxResults=50)
        fails = 0 if r else fails + 1
        if fails >= 8:
            print("too many API failures (quota?) at channel", i, flush=True); break
        vid_ids += [x["contentDetails"]["videoId"] for x in r.get("items", [])]
    print("videos to fetch", len(vid_ids), flush=True)
    V = video_stats(vid_ids)
    # channel medians over all fetched uploads
    per = collections.defaultdict(list)
    for v in V.values(): per[v["ch"]].append(v["views"])
    med = {c: st.median(x) for c, x in per.items() if x}
    rows = []
    for v in V.values():
        if v["dur"] < 240 or not english(v["title"]): continue
        age = max(1, (now.date() - dt.date.fromisoformat(v["pub"])).days)
        ch = chans.get(v["ch"], {})
        rows.append({**v, "age": age, "vpd": v["views"] / age, "outlier": v["views"] / max(1, med.get(v["ch"], 1)),
                     "subs": ch.get("subs", 0), "country": ch.get("country", ""), "ch_created": ch.get("created", ""),
                     "topics": topics_of(v["title"] + " " + v["desc"][:150])})
    # snapshot + gain per hour vs latest earlier snapshot
    snap = {"ts": now.isoformat(), "views": {r["id"]: r["views"] for r in rows}}
    prev_files = sorted(glob.glob(f"{a.snapdir}/*.json")); prev = json.load(open(prev_files[-1])) if prev_files else None
    json.dump(snap, open(f"{a.snapdir}/{now.strftime('%Y%m%dT%H%M')}.json", "w"))
    hours = None
    if prev:
        hours = (now - dt.datetime.fromisoformat(prev["ts"])).total_seconds() / 3600
        for r in rows:
            p = prev["views"].get(r["id"])
            r["gph"] = (r["views"] - p) / hours if (p is not None and hours > 0.5) else None
    # stats per topic
    recent = [r for r in rows if r["age"] <= 180]
    T = collections.defaultdict(list)
    for r in recent:
        for t in r["topics"]: T[t].append(r)
    ac = {}
    if not a.skip_ac:
        for s in AC_SEEDS:
            ac[s] = autocomplete(s); print("ac", s, len(ac[s]), flush=True)
    ac_topic = collections.Counter()
    for s, lst in ac.items():
        for q in lst:
            for t in topics_of(q): ac_topic[t] += 1
    L = [f"# Money Census — {now:%Y-%m-%d %H:%M} UTC", "",
         f"Channels: {len(chans)} | uploads scanned: {len(V)} | long-form English videos: {len(rows)} | last 180 days: {len(recent)}",
         f"Evergreen gain/hour: {'vs snapshot ' + prev['ts'][:16] + f' ({hours:.1f} h ago)' if prev else 'first snapshot (run again in a few hours)'}",
         f"Autocomplete suggestions collected: {sum(len(x) for x in ac.values())}", "",
         "## Topics (last 180 days, long-form)", "",
         "| Topic | videos | median views | median views/day | 3x+ outliers | small-channel (<100K) 100K+ hits | autocomplete |",
         "|---|---|---|---|---|---|---|"]
    def line(t, xs):
        o = sum(1 for r in xs if r["outlier"] >= 3); sm = sum(1 for r in xs if r["subs"] < 100000 and r["views"] >= 100000)
        return f"| {t} | {len(xs)} | {int(st.median([r['views'] for r in xs])):,} | {int(st.median([r['vpd'] for r in xs])):,} | {o} | {sm} | {ac_topic.get(t, 0)} |"
    for t, xs in sorted(T.items(), key=lambda kv: -st.median([r["vpd"] for r in kv[1]])):
        if len(xs) >= 5: L.append(line(t, xs))
    L += ["", "## Top 60 outliers (last 180 days, views >= 50K, sorted by outlier score)", "",
          "| outlier | views | views/day | subs | channel | topic | title |", "|---|---|---|---|---|---|---|"]
    for r in sorted([r for r in recent if r["views"] >= 50000], key=lambda r: -r["outlier"])[:60]:
        L.append(f"| {r['outlier']:.1f}x | {r['views']:,} | {int(r['vpd']):,} | {r['subs']:,} | {r['channel'][:22]} | {r['topics'][0]} | {r['title'][:80]} |")
    L += ["", "## Small channels (<100K subs) that broke out (last 180 days, 100K+ views)", "",
          "| views | subs | ch created | channel | title |", "|---|---|---|---|---|"]
    for r in sorted([r for r in recent if r["subs"] < 100000 and r["views"] >= 100000], key=lambda r: -r["views"])[:40]:
        L.append(f"| {r['views']:,} | {r['subs']:,} | {r['ch_created']} | {r['channel'][:22]} | {r['title'][:85]} |")
    if prev:
        ev = [r for r in rows if r.get("gph") is not None and r["age"] > 60]
        L += ["", f"## Evergreen: older than 60 days, most views gained per hour in the last {hours:.1f} h (people still search/re-watch)", "",
              "| views/hour | total views | age (d) | channel | topic | title |", "|---|---|---|---|---|---|"]
        for r in sorted(ev, key=lambda r: -r["gph"])[:50]:
            L.append(f"| {r['gph']:.0f} | {r['views']:,} | {r['age']} | {r['channel'][:22]} | {r['topics'][0]} | {r['title'][:80]} |")
        G = collections.defaultdict(list)
        for r in ev:
            for t in r["topics"]: G[t].append(r["gph"])
        L += ["", "### Evergreen by topic (sum of views/hour on 60+ day old videos)", "", "| topic | videos | views/hour total | median |", "|---|---|---|---|"]
        for t, g in sorted(G.items(), key=lambda kv: -sum(kv[1])):
            L.append(f"| {t} | {len(g)} | {int(sum(g)):,} | {st.median(g):.1f} |")
    L += ["", "## What Americans type into YouTube (autocomplete, a-z expanded)", ""]
    for s, lst in sorted(ac.items(), key=lambda kv: -len(kv[1])):
        L.append(f"- **{s}** ({len(lst)}): " + "; ".join(lst[:18]))
    open(f"{a.out}/report.md", "w").write("\n".join(L))
    with open(f"{a.out}/videos.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "channel", "subs", "views", "age", "vpd", "outlier", "gph", "topics", "title"])
        for r in rows: w.writerow([r["id"], r["channel"], r["subs"], r["views"], r["age"], round(r["vpd"], 1), round(r["outlier"], 2), r.get("gph"), "|".join(r["topics"]), r["title"]])
    json.dump(ac, open(f"{a.out}/autocomplete.json", "w"), indent=1)
    print("\n".join(L[:40]))


if __name__ == "__main__":
    main()
