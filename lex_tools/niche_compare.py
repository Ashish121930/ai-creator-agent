"""Niche Compare: which US niches give NEW / SMALL faceless channels views (YouTube Data API only).
For each niche, a few searches (last 90 days, US, English, order=viewCount) -> long videos (>=4 min) ->
channel subs + creation date. Reports per niche: median views of top videos, breakouts by small (<50K subs)
and new (<12 months) channels, and examples.
  python -m lex_tools.niche_compare --out ncmp
"""
import argparse, datetime as dt, json, os, statistics as st
from .channel_analyzer import yt, dur

NICHES = {
 "personal finance / money traps": ["credit card trap explained", "money mistakes americans make", "how banks make money from you"],
 "economy / macro crisis": ["economy collapse explained", "housing market crash 2026", "national debt explained"],
 "cars / car buying": ["car dealership tricks", "car loan trap", "car insurance explained"],
 "insurance / healthcare costs": ["health insurance explained", "why medical bills are so expensive", "home insurance crisis"],
 "real estate / housing": ["real estate investing explained", "why homes are unaffordable", "rent vs buy explained"],
 "tech / AI business": ["AI explained documentary", "tech company business model", "how AI companies make money"],
 "business case studies": ["how this company makes money", "rise and fall of company", "business documentary"],
 "legal / scams / consumer rights": ["scam explained documentary", "consumer rights explained", "lawsuit explained"],
 "true crime / mystery": ["true crime documentary", "unsolved mystery explained", "heist documentary"],
 "history documentary": ["history documentary animated", "ancient history explained", "cold war explained"],
 "science / space": ["space documentary", "science explained animated", "how it works engineering"],
 "psychology / self improvement": ["psychology explained", "dark psychology", "self improvement documentary"],
 "geopolitics / countries": ["geopolitics explained", "why this country is poor", "map explained documentary"],
 "health / body (risky)": ["what happens to your body", "health explained animated", "nutrition myths explained"],
 "careers / jobs / side hustles": ["side hustle explained", "highest paying jobs", "job market 2026"],
}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="ncmp"); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    after = (dt.datetime.utcnow() - dt.timedelta(days=90)).strftime("%Y-%m-%dT%H:%M:%SZ")
    now = dt.datetime.now(dt.timezone.utc); vids = {}
    only = [x.strip() for x in os.environ.get("ONLY", "").split(",") if x.strip()]
    global NICHES
    nf = os.environ.get("NICHES_FILE", "")
    if nf: NICHES = json.load(open(nf))
    region = os.environ.get("REGION", "US") or "US"; lang = os.environ.get("LANG_CODE", "en") or "en"
    for niche, qs in NICHES.items():
        if only and not any(o in niche for o in only): continue
        for q in qs:
            r = yt("search", part="snippet", q=q, type="video", regionCode=region, relevanceLanguage=lang, order="viewCount",
                   maxResults=50, publishedAfter=after)
            if not r: print("search failed (quota?)", q); continue
            for it in r.get("items", []):
                vids.setdefault(it["id"]["videoId"], {"niche": niche, "ch": it["snippet"]["channelId"]})
        print(niche, len(vids))
    ids = list(vids)
    for i in range(0, len(ids), 50):
        for it in yt("videos", part="statistics,contentDetails,snippet", id=",".join(ids[i:i+50])).get("items", []):
            v = vids[it["id"]]; v["views"] = int(it["statistics"].get("viewCount", 0)); v["dur"] = dur(it.get("contentDetails", {}).get("duration", ""))
            v["title"] = it["snippet"]["title"]; v["chname"] = it["snippet"]["channelTitle"]; v["pub"] = it["snippet"]["publishedAt"]
    chs = list({v["ch"] for v in vids.values()}); cinfo = {}
    for i in range(0, len(chs), 50):
        for it in yt("channels", part="statistics,snippet", id=",".join(chs[i:i+50])).get("items", []):
            cinfo[it["id"]] = {"subs": int(it["statistics"].get("subscriberCount", 0) or 0), "created": it["snippet"]["publishedAt"][:10],
                               "country": it["snippet"].get("country", "")}
    rows = []
    for k, v in vids.items():
        if "views" not in v or v["dur"] < 240: continue
        c = cinfo.get(v["ch"], {}); v.update(c); v["id"] = k
        v["age_ch_days"] = (now - dt.datetime.fromisoformat(c.get("created", "2000-01-01") + "T00:00:00+00:00")).days
        rows.append(v)
    json.dump(rows, open(f"{a.out}/videos.json", "w"))
    L = [f"# Niche Compare ({region}/{lang}, last 90 days, long videos)", "",
         "| niche | videos | median views | small-ch (<50K) videos >=100K | NEW-ch (<12 mo) videos >=100K | distinct new channels winning |", "|---|---|---|---|---|---|"]
    ex = []
    for n in NICHES:
        R = [r for r in rows if r["niche"] == n]
        if not R: continue
        small = [r for r in R if r.get("subs", 0) < 50000 and r["views"] >= 100000]
        new = [r for r in R if r["age_ch_days"] < 365 and r["views"] >= 100000]
        L.append(f"| {n} | {len(R)} | {int(st.median([r['views'] for r in R])):,} | {len(small)} | {len(new)} | {len({r['ch'] for r in new})} |")
        for r in sorted(new, key=lambda r: -r["views"])[:5]:
            ex.append(f"| {n} | {r['chname'][:24]} | {r.get('subs',0):,} | {r.get('created','')} | {r['views']:,} | {r['dur']//60}m | {r['title'][:70]} |")
    B = [("0-6 mo", 0, 183), ("6-12 mo", 183, 365), ("1-2 yr", 365, 730), ("2+ yr", 730, 10**6)]
    L += ["", "## Channel age vs views (videos from last 90 days, all niches)", "| channel age | videos | median views | videos >=100K | videos >=500K | median subs |", "|---|---|---|---|---|---|"]
    for nm, lo, hi in B:
        R = [r for r in rows if lo <= r["age_ch_days"] < hi]
        if R: L.append(f"| {nm} | {len(R)} | {int(st.median([r['views'] for r in R])):,} | {len([r for r in R if r['views'] >= 100000])} | {len([r for r in R if r['views'] >= 500000])} | {int(st.median([r.get('subs', 0) for r in R])):,} |")
    L += ["", "## Per niche: views from small channels (<100K subs) by age", "| niche | small ch 0-12mo videos>=100K | small ch 1-2yr videos>=100K | small ch 2yr+ videos>=100K |", "|---|---|---|---|"]
    for n in NICHES:
        R = [r for r in rows if r["niche"] == n and r.get("subs", 0) < 100000 and r["views"] >= 100000]
        if R: L.append(f"| {n} | {len([r for r in R if r['age_ch_days'] < 365])} | {len([r for r in R if 365 <= r['age_ch_days'] < 730])} | {len([r for r in R if r['age_ch_days'] >= 730])} |")
    old = sorted([r for r in rows if r["age_ch_days"] >= 365 and r.get("subs", 0) < 100000 and r["views"] >= 100000], key=lambda r: -r["views"])[:25]
    L += ["", "## Older small channels (1yr+, <100K subs) still getting 100K+ views", "| niche | channel | subs | created | views | len | title |", "|---|---|---|---|---|---|---|"]
    L += [f"| {r['niche']} | {r['chname'][:24]} | {r.get('subs',0):,} | {r.get('created','')} | {r['views']:,} | {r['dur']//60}m | {r['title'][:70]} |" for r in old]
    L += ["", "## New channels (<12 months) with 100K+ views videos", "| niche | channel | subs | created | views | len | title |", "|---|---|---|---|---|---|---|"] + ex
    open(f"{a.out}/report.md", "w").write("\n".join(L)); print("\n".join(L))


if __name__ == "__main__":
    main()
