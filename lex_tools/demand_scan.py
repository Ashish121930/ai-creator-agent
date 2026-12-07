"""Demand Scan: which money topic FAMILIES do US viewers search and watch, and what do NEW channels in each family use visually.
  python -m lex_tools.demand_scan --since 2026-06-01 --watch 12 --out demand
1) YouTube autocomplete (US, English): what people actually type for each family's seeds (+ a-z expansion on key seeds).
2) Google Trends (YouTube search, US, 12 months) relative interest between families (best-effort; may be rate limited).
3) YouTube Data API: top videos per family since --since (US, English, by views) -> views, channel size, channel age, length.
4) Gemini watches the best videos from NEW channels (created in the last 18 months) and splits screen time by visual format.
"""
from __future__ import annotations
import argparse, datetime as dt, json, os, re, statistics as st, time, string
import requests
from .channel_analyzer import yt, dur

FAM = {
 "how_business_makes_money": {"q": ["how does costco make money", "how do car dealerships make money", "how airlines actually make money", "business model explained"],
                              "seeds": ["how does costco make money", "how do", "how does walmart", "how do casinos", "how do gyms make money", "how does dollar general"]},
 "small_business_owner_income": {"q": ["how much does a laundromat owner make", "small business owner income revealed", "how much do food trucks make"],
                                 "seeds": ["how much does a", "how much do food trucks make", "how much does a car wash", "small business that makes"]},
 "company_rise_fall_documentary": {"q": ["rise and fall of company documentary", "what happened to company", "why this company failed"],
                                   "seeds": ["what happened to", "rise and fall of", "why did", "the downfall of"]},
 "why_so_expensive_economy": {"q": ["why is everything so expensive", "why are houses so expensive", "economy explained 2026"],
                              "seeds": ["why is everything so expensive", "why is", "why are eggs", "why are cars so expensive"]},
 "trending_money_news": {"q": ["economy news this week", "tariffs explained", "stock market news today"],
                         "seeds": ["economy news", "tariffs", "stock market crash", "recession 2026"]},
 "billionaire_power_stories": {"q": ["how elon musk got rich", "billionaire documentary", "dark side of billionaires"],
                               "seeds": ["how did elon musk", "billionaire", "how rich people", "how the rich"]},
 "personal_finance_tips": {"q": ["how to save money fast", "budgeting for beginners", "how to build credit fast"],
                           "seeds": ["how to save money", "how to budget", "how to build credit", "how to get out of debt"]},
 "hidden_fees_traps_scams": {"q": ["hidden fees explained", "money traps to avoid", "scams explained"],
                             "seeds": ["hidden fees", "why you should never", "scam explained", "money trap"]},
 "how_much_people_earn": {"q": ["how much does a truck driver make", "salary reveal", "how much do pilots make"],
                          "seeds": ["how much does a", "how much do", "salary of"]},
}
AZ_SEEDS = ["how does", "how do", "why is", "how much does a", "what happened to"]
WATCH = """Watch the first 3 minutes of this video. Classify what is ON SCREEN over time:
REAL_SCENE = an illustrated/animated/3D or AI-made world with places, people, objects.
FOOTAGE = real camera/stock/archive video or real photos.
AI_STILL = single AI or illustrated still images with only pans/zooms (slideshow feel).
AI_VIDEO = AI-generated moving video clips (Veo/Kling/Flow look).
MOTION_GRAPHICS = charts, counters, numbers, text cards, maps, icons.
FACE = a real presenter on camera.
Answer in compact English:
**SPLIT**: % per bucket (sum 100).
**STYLE**: one line describing the look.
**CHARACTER**: recurring character/narrator? describe.
**VOICE**: human / AI-sounding?
**HOOK**: the first sentence spoken, and why it grabs.
**PREMIUM**: x/10 and the one thing that makes it look premium or cheap.
Finish with ONE line of pure JSON exactly like: {"real_scene":0,"footage":0,"ai_still":0,"ai_video":0,"motion_graphics":0,"face":0}"""


def suggest(q):
    try:
        r = requests.get("https://suggestqueries.google.com/complete/search", params={"client": "firefox", "ds": "yt", "hl": "en", "gl": "us", "q": q}, timeout=15)
        return r.json()[1]
    except Exception as e:
        print("suggest fail", q, e); return []


def trends(terms):
    try:
        from pytrends.request import TrendReq
        tr = TrendReq(hl="en-US", tz=300); tr.build_payload(terms[:5], timeframe="today 12-m", geo="US", gprop="youtube")
        df = tr.interest_over_time(); return {t: round(float(df[t].mean()), 1) for t in terms[:5] if t in df}
    except Exception as e:
        print("trends fail", e); return None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--since", default="2026-06-01"); ap.add_argument("--watch", type=int, default=12); ap.add_argument("--out", default="demand")
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); R = {"autocomplete": {}, "az": {}, "trends": None, "fam": {}}
    for f, d in FAM.items():
        R["autocomplete"][f] = {s: suggest(s) for s in d["seeds"]}; time.sleep(.3)
    for s in AZ_SEEDS:
        R["az"][s] = sorted({x for c in string.ascii_lowercase for x in suggest(f"{s} {c}")}); time.sleep(.3)
    R["trends"] = trends(["how does costco make money", "why is everything so expensive", "how to save money", "rise and fall of", "stock market news"])
    since = a.since + "T00:00:00Z"; newcut = (dt.datetime.utcnow() - dt.timedelta(days=548)).isoformat() + "Z"
    allv = {}
    for f, d in FAM.items():
        ids = []
        for q in d["q"]:
            r = yt("search", part="snippet", q=q, type="video", order="viewCount", publishedAfter=since, regionCode="US", relevanceLanguage="en", maxResults=25, videoDuration="medium")
            r2 = yt("search", part="snippet", q=q, type="video", order="viewCount", publishedAfter=since, regionCode="US", relevanceLanguage="en", maxResults=15, videoDuration="long")
            ids += [i["id"]["videoId"] for i in (r.get("items", []) + r2.get("items", []))]
        ids = list(dict.fromkeys(ids)); vids = []
        for i in range(0, len(ids), 50):
            vids += yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).get("items", [])
        chs = list({v["snippet"]["channelId"] for v in vids}); cmap = {}
        for i in range(0, len(chs), 50):
            for c in yt("channels", part="snippet,statistics", id=",".join(chs[i:i + 50])).get("items", []):
                cmap[c["id"]] = {"subs": int(c["statistics"].get("subscriberCount", 0) or 0), "created": c["snippet"]["publishedAt"], "name": c["snippet"]["title"], "country": c["snippet"].get("country", "")}
        rows = []
        for v in vids:
            c = cmap.get(v["snippet"]["channelId"], {}); views = int(v["statistics"].get("viewCount", 0))
            rows.append({"id": v["id"], "title": v["snippet"]["title"], "ch": c.get("name", "?"), "subs": c.get("subs", 0), "created": c.get("created", ""), "country": c.get("country", ""),
                         "new": c.get("created", "9") >= newcut, "views": views, "min": round(dur(v["contentDetails"]["duration"]) / 60, 1), "pub": v["snippet"]["publishedAt"][:10]})
            allv[v["id"]] = rows[-1] | {"fam": f}
        rows.sort(key=lambda x: -x["views"]); top = rows[:30]
        R["fam"][f] = {"n": len(rows), "median_top30": int(st.median([x["views"] for x in top])) if top else 0, "sum_top30": sum(x["views"] for x in top),
                      "new_share_top30": round(sum(x["new"] for x in top) / max(1, len(top)), 2), "small_share_top30": round(sum(x["subs"] < 100000 for x in top) / max(1, len(top)), 2),
                      "median_min": st.median([x["min"] for x in top]) if top else 0, "top": top[:12]}
    # Gemini watches best new-channel videos across families (max 2 per family)
    from .style_scout import gem
    picks = []
    for f in FAM:
        nv = [x for x in R["fam"][f]["top"] if x["new"]][:2]; picks += [(f, x) for x in nv]
    picks = sorted(picks, key=lambda p: -p[1]["views"])[:a.watch]; R["watched"] = []
    for f, x in picks:
        try:
            t = gem([{"file_data": {"file_uri": f"https://www.youtube.com/watch?v={x['id']}"}, "videoMetadata": {"startOffset": "0s", "endOffset": "180s"}}], WATCH)
        except Exception as e:
            t = f"watch fail {e}"
        R["watched"].append({"fam": f, **x, "analysis": t}); time.sleep(4)
    json.dump(R, open(f"{a.out}/data.json", "w"), indent=1)
    L = [f"# Demand Scan (US money topics) — {dt.date.today()} · videos since {a.since}", "", "## Families: views of top 30 videos since " + a.since, "| Family | Videos | Median views (top30) | Total views (top30) | New-channel share | <100K-sub share | Median min |", "|---|---|---|---|---|---|---|"]
    for f, d in sorted(R["fam"].items(), key=lambda kv: -kv[1]["median_top30"]):
        L.append(f"| {f} | {d['n']} | {d['median_top30']:,} | {d['sum_top30']:,} | {d['new_share_top30']:.0%} | {d['small_share_top30']:.0%} | {d['median_min']} |")
    L += ["", "## Google Trends (YouTube search, US, 12 mo, mean interest)", "", str(R["trends"]), "", "## Top videos per family"]
    for f, d in R["fam"].items():
        L += ["", f"### {f}"] + [f"- {x['views']:,} · {x['title'][:80]} — {x['ch']} ({x['subs']:,} subs, ch since {x['created'][:7]}{', NEW' if x['new'] else ''}) · {x['min']} min · {x['pub']}" for x in d["top"][:10]]
    L += ["", "## Autocomplete (what US viewers type on YouTube)"]
    for f, d in R["autocomplete"].items():
        L += ["", f"### {f}"] + [f"- **{s}** → {' | '.join(v[:10])}" for s, v in d.items()]
    L += ["", "## A-Z expansions"] + [f"- **{s}**: {' | '.join(v[:60])}" for s, v in R["az"].items()]
    L += ["", "## New channels: what they use (Gemini watched)"]
    for w in R["watched"]:
        L += ["", f"### {w['title'][:90]} — {w['ch']} ({w['subs']:,} subs, since {w['created'][:7]}) · {w['views']:,} views · {w['fam']}", w["analysis"]]
    open(f"{a.out}/report.md", "w").write("\n".join(L)); print("done")


if __name__ == "__main__":
    main()
