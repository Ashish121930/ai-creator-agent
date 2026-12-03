"""Niche Census: numbers on hundreds of channels in our niche (YouTube Data API only, fast).
  python -m lex_tools.niche_census --out census [--watch 8]
Finds channels via many searches (personal finance + 2D animated explainers of any niche), keeps
10K-2M subscribers, pulls their last 50 uploads and computes: length, cadence, views, outliers, title
patterns. Optionally Gemini watches the top outlier videos of animated finance channels (visual notes).
"""
from __future__ import annotations
import argparse, collections, datetime as dt, json, os, re, statistics as st, time
from .channel_analyzer import yt, dur

FIN = ["personal finance explained", "money mistakes", "social security explained", "retirement mistakes", "credit card debt explained",
       "how banks make money", "economics explained", "why you are broke", "401k explained", "budgeting tips", "investing for beginners",
       "tax loopholes explained", "how the rich get richer", "inflation explained", "real estate explained", "side hustle reality",
       "money psychology", "financial literacy", "insurance scams", "car loan trap", "student loan explained", "medicare explained",
       "billionaire story", "company downfall story", "business case study animated", "economics of", "how much does a make",
       "money documentary", "stock market explained", "frugal living"]
ANIM = ["animated explainer", "2d animation story", "animated documentary", "animated history", "animated psychology",
        "whiteboard animation", "animated stories", "cartoon explainer", "animated business", "animated true story",
        "animated science explained", "animated biography", "motion graphics explainer", "animated money", "animated economics"]
ANIM_WORDS = re.compile(r"animat|cartoon|2d|illustrat|whiteboard|doodle", re.I)


def search_channels(q, pages=2):
    ids = set(); tok = None
    for _ in range(pages):
        r = yt("search", part="snippet", q=q, type="video", relevanceLanguage="en", order="viewCount", maxResults=50,
               publishedAfter=(dt.datetime.utcnow() - dt.timedelta(days=540)).strftime("%Y-%m-%dT%H:%M:%SZ"), **({"pageToken": tok} if tok else {}))
        for it in r.get("items", []):
            ids.add(it["snippet"]["channelId"])
        tok = r.get("nextPageToken")
        if not tok:
            break
    return ids


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="census"); ap.add_argument("--watch", type=int, default=8)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    groups = {}
    nq = int(os.environ.get("NQ", "99"))
    for q in FIN[:nq]:
        for c in search_channels(q, 1): groups.setdefault(c, set()).add("finance")
    for q in ANIM[:max(4, nq // 2)]:
        for c in search_channels(q, 1): groups.setdefault(c, set()).add("anim")
    ids = list(groups); chans = []
    for i in range(0, len(ids), 50):
        r = yt("channels", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))
        for c in r.get("items", []):
            s = c["statistics"]; subs = int(s.get("subscriberCount", 0) or 0)
            if 10000 <= subs <= 2000000:
                txt = c["snippet"]["title"] + " " + c["snippet"].get("description", "")
                chans.append({"id": c["id"], "title": c["snippet"]["title"], "subs": subs, "country": c["snippet"].get("country", ""),
                              "uploads": c["contentDetails"]["relatedPlaylists"]["uploads"], "groups": sorted(groups[c["id"]]),
                              "anim_hint": bool(ANIM_WORDS.search(txt))})
    print("channels in range:", len(chans), flush=True)
    cap = int(os.environ.get("CAP", "500"))
    chans.sort(key=lambda c: ("finance" not in c["groups"], -c["subs"]))
    chans = chans[:cap]
    vids_all = []
    for ch in chans:
        pl = yt("playlistItems", part="contentDetails", playlistId=ch["uploads"], maxResults=50)
        vids = [x["contentDetails"]["videoId"] for x in pl.get("items", [])]
        if not vids: continue
        v = yt("videos", part="snippet,statistics,contentDetails", id=",".join(vids))
        rows = []
        for it in v.get("items", []):
            d = dur(it.get("contentDetails", {}).get("duration", ""))
            rows.append({"id": it["id"], "t": it["snippet"]["title"], "views": int(it["statistics"].get("viewCount", 0) or 0), "dur": d,
                         "date": it["snippet"]["publishedAt"][:10], "anim": bool(ANIM_WORDS.search(it["snippet"]["title"] + " " + it["snippet"].get("description", "")[:300]))})
        longs = [x for x in rows if x["dur"] >= 240]
        if len(longs) < 5: continue
        med = st.median(x["views"] for x in longs)
        for x in longs: x["ratio"] = round(x["views"] / max(med, 1), 2); x["ch"] = ch["title"]; x["subs"] = ch["subs"]; x["cid"] = ch["id"]
        dates = sorted(dt.date.fromisoformat(x["date"]) for x in longs)
        ch.update({"n_long": len(longs), "median_views": med, "median_len": round(st.median(x["dur"] for x in longs) / 60, 1),
                   "per_week": round(len(longs) / max(1, (dates[-1] - dates[0]).days / 7), 2),
                   "anim": ch["anim_hint"] or sum(x["anim"] for x in longs) >= 3})
        vids_all += longs
    chans = [c for c in chans if c.get("n_long")]
    def stats(cs, vs, name):
        if not cs: return [f"### {name}: no data"]
        top = sorted(vs, key=lambda x: x["ratio"], reverse=True)[:15]
        L = [f"### {name} — {len(cs)} channels, {len(vs)} long videos",
             f"- median video length: **{st.median(c['median_len'] for c in cs)} min** (middle 50%: {sorted(c['median_len'] for c in cs)[len(cs)//4]}–{sorted(c['median_len'] for c in cs)[3*len(cs)//4]})",
             f"- median uploads per week: **{st.median(c['per_week'] for c in cs)}**",
             f"- median views per video: **{int(st.median(c['median_views'] for c in cs)):,}**"]
        # length buckets vs performance
        b = collections.defaultdict(list)
        for x in vs: b[min(x["dur"] // 300 * 5, 30)].append(x["ratio"])
        L.append("- views vs channel median by length: " + ", ".join(f"{k}-{k+5}m: x{round(st.median(v),2)} (n={len(v)})" for k, v in sorted(b.items()) if len(v) >= 10))
        # title patterns
        pats = {"number/$ in title": r"\d|\$", "question": r"\?", "why/how": r"^(why|how)\b|\b(why|how)\b", "you/your": r"\byou(r)?\b",
                "story/real": r"story|real|true", "secret/truth/never": r"secret|truth|never|nobody|no one", "mistake/trap/scam": r"mistake|trap|scam|lie"}
        for k, p in pats.items():
            yes = [x["ratio"] for x in vs if re.search(p, x["t"], re.I)]; no = [x["ratio"] for x in vs if not re.search(p, x["t"], re.I)]
            if len(yes) > 20 and len(no) > 20:
                L.append(f"- titles with {k}: {round(100*len(yes)/len(vs))}% of videos, performance x{round(st.median(yes),2)} vs x{round(st.median(no),2)} without")
        L.append("- top outlier videos (views ÷ channel median):")
        L += [f"  - x{x['ratio']} · {x['t'][:80]} · {x['ch']} ({x['subs']:,} subs, {x['dur']//60} min)" for x in top]
        return L
    fin = [c for c in chans if "finance" in c["groups"]]; anim = [c for c in chans if c["anim"]]; finanim = [c for c in fin if c["anim"]]
    vid = lambda cs: [x for x in vids_all if x["cid"] in {c["id"] for c in cs}]
    md = [f"# Niche Census — {dt.date.today()}", f"Total channels analysed: **{len(chans)}** (10K–2M subs, ≥5 long videos)", ""]
    md += stats(fin, vid(fin), "Money / finance channels") + [""] + stats(anim, vid(anim), "Animated / illustrated channels (any niche)") + [""] + stats(finanim, vid(finanim), "Animated FINANCE channels (closest to us)")
    notes = []
    if a.watch:
        from .style_scout import gem, WATCH
        pool = sorted(vid(finanim) or vid(anim), key=lambda x: x["ratio"] * (x["views"] > 50000), reverse=True)
        seen = set()
        for x in pool:
            if x["cid"] in seen: continue
            seen.add(x["cid"])
            t = gem([{"file_data": {"file_uri": f"https://www.youtube.com/watch?v={x['id']}"}, "videoMetadata": {"startOffset": "0s", "endOffset": "120s"}}], WATCH)
            if t: notes.append(f"### {x['ch']} — {x['t']} (x{x['ratio']}, {x['views']:,} views)\n{t}")
            if len(seen) >= a.watch: break
            time.sleep(8)
    md += ["", "## Visual notes on top outliers (Gemini, first 2 min)", *notes]
    open(f"{a.out}/report.md", "w").write("\n".join(md))
    json.dump({"channels": chans}, open(f"{a.out}/data.json", "w"))
    print("\n".join(md)[:6000])


if __name__ == "__main__":
    main()
