"""Sponsor Niches: which code-animatable niches actually get paid sponsorships (YouTube Data API only).
For each niche: search recent US/English long videos (last 120 days, by views), read their PUBLIC
descriptions, and detect sponsor reads (known brands, "sponsored by", promo codes, sponsor links).
Reports per niche: % of videos with a sponsor, median views, top brands, and the smallest channels
that still got a sponsor (= realistic first deals).
  python -m lex_tools.sponsor_niches --out spn
"""
import argparse, datetime as dt, json, os, re, statistics as st
from collections import Counter, defaultdict
from .channel_analyzer import yt, dur

NICHES = {
 "personal finance (animated)": ["personal finance explained animated", "money mistakes explained", "how credit cards make money"],
 "business case studies (animated)": ["how this company makes money", "business documentary animated", "why this company failed"],
 "economy / macro explainers": ["economy explained", "housing crisis explained", "inflation explained"],
 "history documentary (animated)": ["history documentary animated", "what did people actually do all day", "history explained animated"],
 "geography / geopolitics maps": ["geopolitics explained map", "why this country is so poor", "geography explained"],
 "science explainer (animated)": ["science explained animated", "what happens if you", "how it works animated"],
 "space / universe": ["space documentary animation", "universe explained", "black hole explained"],
 "psychology (animated)": ["psychology explained animated", "dark psychology explained", "why your brain"],
 "tech / AI explained": ["AI explained", "how the internet works", "tech explained animated"],
 "data viz / comparisons": ["data comparison video", "size comparison", "most popular comparison"],
 "simulation stories": ["I simulated", "simulation animation survival", "AI simulation experiment"],
 "math / puzzles / logic": ["math explained animated", "logic puzzle explained", "probability explained"],
}
BRANDS = ["nordvpn", "surfshark", "expressvpn", "incogni", "deleteme", "aura", "brilliant", "squarespace", "skillshare", "audible", "ground news", "raid shadow", "honey",
 "hellofresh", "factor", "rocket money", "betterhelp", "manscaped", "ag1", "athletic greens", "notion", "hostinger", "shopify", "babbel", "saily", "odoo", "opera gx", "masterclass",
 "curiositystream", "nebula", "kiwico", "displate", "blinkist", "speechify", "private internet access", "nordpass", "bilt", "chime", "mint mobile", "monarch", "public.com", "webull",
 "wealthfront", "sofi", "acorns", "moomoo", "kinsta", "bluehost", "wix", "grammarly", "fiverr", "upwork", "wispr", "zocdoc", "freecash", "hims", "ridge", "bandbox", "storyworth",
 "keeps", "magic spoon", "liquid i.v", "cozy earth", "quince", "boot.dev", "coursera", "datacamp", "codecademy", "jetbrains", "hubspot", "monday.com", "clickup", "cybershack", "ekster", "trade republic", "ziprecruiter", "indeed", "lingoland", "rosetta"]
PAT = re.compile(r"(sponsored by|thanks to ([A-Z][\w.]+) for sponsoring|today'?s sponsor|this video is sponsored|use (my )?code|promo code|with code [A-Z0-9]+|my link|go to \S+\.(com|io|app)/\w+|paid promotion)", re.I)


def main():
    global NICHES
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="spn"); ap.add_argument("--niches", default=""); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    if a.niches: NICHES = json.load(open(a.niches))
    after = (dt.datetime.utcnow() - dt.timedelta(days=120)).strftime("%Y-%m-%dT%H:%M:%SZ")
    md = ["# Sponsor Niches (US/en, last 120 days, long videos, public descriptions)", "", "| niche | videos | median views | % with sponsor | sponsored channels <100K subs | top brands |", "|---|---|---|---|---|---|"]
    detail = []; allrows = {}
    for niche, qs in NICHES.items():
        ids = []
        for q in qs:
            r = yt("search", part="id", q=q, type="video", order="viewCount", publishedAfter=after, regionCode="US", relevanceLanguage="en", videoDuration="medium", maxResults=25)
            ids += [x["id"]["videoId"] for x in r.get("items", []) if x.get("id", {}).get("videoId")]
            r = yt("search", part="id", q=q, type="video", order="viewCount", publishedAfter=after, regionCode="US", relevanceLanguage="en", videoDuration="long", maxResults=15)
            ids += [x["id"]["videoId"] for x in r.get("items", []) if x.get("id", {}).get("videoId")]
        ids = list(dict.fromkeys(ids)); vids = []
        for i in range(0, len(ids), 50):
            vids += yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).get("items", [])
        vids = [v for v in vids if dur(v["contentDetails"]["duration"]) >= 240]
        chs = list({v["snippet"]["channelId"] for v in vids}); subs = {}
        for i in range(0, len(chs), 50):
            for c in yt("channels", part="statistics", id=",".join(chs[i:i + 50])).get("items", []):
                subs[c["id"]] = int(c["statistics"].get("subscriberCount", 0) or 0)
        brands = Counter(); spons = []; views = []
        for v in vids:
            d = (v["snippet"].get("description") or ""); dl = d.lower(); vw = int(v["statistics"].get("viewCount", 0) or 0); views.append(vw)
            found = [b for b in BRANDS if b in dl]; pat = PAT.search(d)
            if found or pat:
                for b in set(found): brands[b] += 1
                spons.append((subs.get(v["snippet"]["channelId"], 0), vw, v["snippet"]["channelTitle"], v["snippet"]["title"][:70], ",".join(sorted(set(found))) or (pat.group(0)[:30] if pat else "")))
        n = len(vids); pct = 100 * len(spons) / n if n else 0; small = sorted({s[2] for s in spons if s[0] < 100000})
        md.append(f"| {niche} | {n} | {int(st.median(views)) if views else 0:,} | {pct:.0f}% | {len(small)} | {', '.join(f'{b} ({c})' for b, c in brands.most_common(6))} |")
        detail += [f"\n## {niche}", "| subs | views | channel | title | sponsor signal |", "|---|---|---|---|---|"] + [f"| {s:,} | {vw:,} | {ch} | {t} | {sig} |" for s, vw, ch, t, sig in sorted(spons)[:15]]
        allrows[niche] = {"n": n, "pct": pct, "median": int(st.median(views)) if views else 0, "brands": brands.most_common(15), "small": small}
        print(md[-1], flush=True)
    open(f"{a.out}/report.md", "w").write("\n".join(md + detail)); json.dump(allrows, open(f"{a.out}/data.json", "w"), indent=1)


if __name__ == "__main__":
    main()
