"""Brand Census: US business / brand-story channels (AniMoney-style niche, English, US).
  python -m lex_tools.brand_census --out brand_census [--watch 12 --thumbs 30]
YouTube Data API: many searches for brand origin / rise-and-fall / rivalry / company documentary videos of the
last 12 months -> channels -> creation date, growth speed, last 50 uploads (length, cadence, outliers, title
patterns). Gemini then watches the first 2 min of top outlier videos (images vs AI video vs animation) and reads
top thumbnails (layout, words, colours). Writes report.md + data.json.
"""
from __future__ import annotations
import argparse, collections, datetime as dt, json, os, re, statistics as st, time
import requests
from .channel_analyzer import yt, dur

Q = ["rise and fall of company", "what happened to brand", "company documentary", "brand history explained", "business story animated",
     "how this company started", "origin story of brand", "rivalry coca cola pepsi", "nike vs adidas story", "mcdonalds vs burger king story",
     "why this company failed", "bankrupt company story", "the fall of", "how a poor man built a billion dollar company", "billionaire origin story",
     "business documentary", "brand collapse", "company downfall", "how this brand became a billion dollar company", "corporate rivalry story",
     "the untold story of company", "how founder built empire", "dark history of brand", "business case study", "why everyone stopped buying",
     "empire is collapsing", "what went wrong with", "rise of brand", "animated business history", "how they make money explained",
     "startup failure story", "brand war documentary", "secret history of company", "how walmart became", "amazon origin story",
     "how apple almost went bankrupt", "fast food chain history", "toy company story", "snack brand history", "restaurant chain collapse",
     "retail apocalypse store closing story", "how tesla", "ceo who destroyed company", "billion dollar mistake company", "family business empire story"]
ANIM_WORDS = re.compile(r"animat|cartoon|2d|illustrat|whiteboard|doodle", re.I)
WATCH = """You are a YouTube format analyst. Watch these first 2 minutes. Answer in compact English with these exact headings:
**VISUALS**: one of [AI-generated images with pans/zooms | AI video clips | 2D animation (puppet/cut-out) | frame-by-frame animation | stock footage/archive | product photos + charts/motion graphics | screen recordings | mixed] and % split if mixed.
**CHARACTER**: recurring mascot/narrator character? (yes/no, describe)
**SHOT PACE**: seconds per shot.
**TEXT/GRAPHICS**: numbers, maps, logos, captions?
**VOICE**: human or AI voice, tone.
**HOOK (first 15 s)**: exactly what is said/shown to hook.
**WHY IT WORKS**: 2 short reasons this video outperformed.
**AI USED?**: what looks AI-made, and any glitches.
Be short and specific."""
THUMB = """Describe this YouTube thumbnail in one compact line each:
LAYOUT (e.g. split before/after, single product, face + object, logo vs logo);
TEXT (exact words, word count);
COLOURS (main 2-3);
ELEMENTS (logos, products, arrows, money, faces/characters, real photo or illustration or AI image);
EMOTION/CURIOSITY trick used."""


def search(q):
    ids = collections.Counter()
    r = yt("search", part="snippet", q=q, type="video", regionCode="US", relevanceLanguage="en", order="viewCount", maxResults=50,
           publishedAfter=(dt.datetime.utcnow() - dt.timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%SZ"))
    for it in r.get("items", []):
        ids[it["snippet"]["channelId"]] += 1
    return ids


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="brand_census")
    ap.add_argument("--watch", type=int, default=12); ap.add_argument("--thumbs", type=int, default=30)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    nq = int(os.environ.get("NQ", "45")); cap = int(os.environ.get("CAP", "500"))
    hits = collections.Counter(); qs = collections.defaultdict(set)
    for q in Q[:nq]:
        try:
            for c, n in search(q).items(): hits[c] += n; qs[c].add(q)
        except Exception as e:
            print("search stopped:", e, flush=True); break
    print("candidate channels:", len(hits), flush=True)
    ids = list(hits); chans = []; today = dt.date.today()
    for i in range(0, len(ids), 50):
        r = yt("channels", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))
        for c in r.get("items", []):
            s = c["statistics"]; subs = int(s.get("subscriberCount", 0) or 0)
            country = c["snippet"].get("country", "")
            if subs < 1000 or country not in ("US", ""):
                continue
            born = dt.date.fromisoformat(c["snippet"]["publishedAt"][:10])
            chans.append({"id": c["id"], "title": c["snippet"]["title"], "handle": c["snippet"].get("customUrl", ""), "subs": subs,
                          "views": int(s.get("viewCount", 0) or 0), "videos": int(s.get("videoCount", 0) or 0), "country": country or "?",
                          "born": str(born), "age_days": (today - born).days, "hits": hits[c["id"]],
                          "uploads": c["contentDetails"]["relatedPlaylists"]["uploads"],
                          "anim_hint": bool(ANIM_WORDS.search(c["snippet"]["title"] + " " + c["snippet"].get("description", "")))})
    chans.sort(key=lambda c: (-c["hits"], -c["subs"])); chans = chans[:cap]
    print("channels kept:", len(chans), flush=True)
    vids_all = []
    for ch in chans:
        try:
            pl = yt("playlistItems", part="contentDetails", playlistId=ch["uploads"], maxResults=50)
            vids = [x["contentDetails"]["videoId"] for x in pl.get("items", [])]
            if not vids: continue
            v = yt("videos", part="snippet,statistics,contentDetails", id=",".join(vids))
        except Exception as e:
            print("quota/err at", ch["title"], e, flush=True); break
        rows = []
        for it in v.get("items", []):
            d = dur(it.get("contentDetails", {}).get("duration", ""))
            th = it["snippet"].get("thumbnails", {})
            rows.append({"id": it["id"], "t": it["snippet"]["title"], "views": int(it["statistics"].get("viewCount", 0) or 0), "dur": d,
                         "date": it["snippet"]["publishedAt"][:10], "thumb": (th.get("maxres") or th.get("high") or th.get("medium") or {}).get("url", "")})
        longs = [x for x in rows if x["dur"] >= 240]; shorts = [x for x in rows if x["dur"] < 61]
        ch["n_short"] = len(shorts); ch["n_long"] = len(longs)
        base = longs if len(longs) >= 3 else rows
        if len(base) < 3: continue
        med = st.median(x["views"] for x in base)
        for x in base: x["ratio"] = round(x["views"] / max(med, 1), 2); x["ch"] = ch["title"]; x["subs"] = ch["subs"]; x["cid"] = ch["id"]; x["born"] = ch["born"]
        dates = sorted(dt.date.fromisoformat(x["date"]) for x in base)
        ch.update({"median_views": med, "median_len": round(st.median(x["dur"] for x in base) / 60, 1),
                   "per_week": round(len(base) / max(1, (dates[-1] - dates[0]).days / 7), 2), "first_upload": str(dates[0]),
                   "subs_per_day": round(ch["subs"] / max(ch["age_days"], 1)), "best": max(base, key=lambda x: x["views"])})
        vids_all += base
    chans = [c for c in chans if c.get("median_views") is not None]
    vid = lambda cs: [x for x in vids_all if x["cid"] in {c["id"] for c in cs}]
    new = [c for c in chans if c["born"] >= "2025-01-01"]
    fast = sorted(new, key=lambda c: c["subs_per_day"], reverse=True)

    def table(cs, n=40):
        L = ["| # | Channel | Subs | Born | Videos | Subs/day | Med views | Len | /wk | Best video |", "|---|---|---|---|---|---|---|---|---|---|"]
        for i, c in enumerate(cs[:n], 1):
            b = c["best"]
            L.append(f"| {i} | {c['title'][:28]} {c['handle']} | {c['subs']:,} | {c['born']} | {c['videos']} | {c['subs_per_day']:,} | {int(c['median_views']):,} | {c['median_len']}m | {c['per_week']} | {b['t'][:55]} ({b['views']:,}) |")
        return L

    def patterns(vs):
        L = []
        pats = {"number/$": r"\d|\$", "question ?": r"\?", "why/how": r"\b(why|how)\b", "what happened": r"what happened", "rise/fall/collapse/died": r"\b(rise|fall|collaps|died|death|dying|downfall|bankrupt)",
                "vs / rivalry": r"\bvs\.?\b|versus|war\b", "story/untold/secret": r"story|untold|secret|truth|dark", "billion/million": r"billion|million"}
        for k, p in pats.items():
            yes = [x["ratio"] for x in vs if re.search(p, x["t"], re.I)]; no = [x["ratio"] for x in vs if not re.search(p, x["t"], re.I)]
            if len(yes) >= 15 and len(no) >= 15:
                L.append(f"- {k}: {round(100*len(yes)/len(vs))}% of titles, performance x{round(st.median(yes),2)} vs x{round(st.median(no),2)} without")
        b = collections.defaultdict(list)
        for x in vs: b[min(x["dur"] // 300 * 5, 30)].append(x["ratio"])
        L.append("- views vs channel median by length: " + ", ".join(f"{k}-{k+5}m x{round(st.median(v),2)} (n={len(v)})" for k, v in sorted(b.items()) if len(v) >= 10))
        return L

    vs = vid(chans)
    born_years = collections.Counter(c["born"][:4] for c in chans)
    md = [f"# Brand Census (US business / brand-story channels) — {today}",
          f"Channels analysed: **{len(chans)}** (country US or not set, ≥1K subs) · videos analysed: **{len(vs)}**",
          f"Channels created per year: " + ", ".join(f"{y}: {n}" for y, n in sorted(born_years.items())),
          f"New channels (born 2025-2026): **{len(new)}** · median subs {int(st.median([c['subs'] for c in new])) if new else 0:,}",
          f"Median length (all): **{st.median(c['median_len'] for c in chans) if chans else 0} min** · median uploads/week: **{st.median(c['per_week'] for c in chans) if chans else 0}**",
          f"Channels with mostly Shorts: {sum(1 for c in chans if c['n_short'] > c['n_long'])}", "",
          "## Fastest-growing NEW channels (born 2025+), by subs per day", *table(fast, 40), "",
          "## Biggest channels in the niche", *table(sorted(chans, key=lambda c: -c["subs"]), 30), "",
          "## Title patterns (all videos)", *patterns(vs), "",
          "## Title patterns (new channels only)", *patterns(vid(new)), "",
          "## Top outlier videos (views ÷ channel median, ≥50K views)"]
    outl = sorted([x for x in vs if x["views"] >= 50000], key=lambda x: x["ratio"], reverse=True)
    md += [f"- x{x['ratio']} · {x['t'][:90]} · {x['ch']} (born {x['born']}, {x['subs']:,} subs, {x['dur']//60}m, {x['views']:,} views)" for x in outl[:40]]
    json.dump({"channels": chans}, open(f"{a.out}/data.json", "w"), default=str)
    open(f"{a.out}/report.md", "w").write("\n".join(md))

    # Gemini: watch top outliers (prefer new fast channels), read thumbnails
    from .style_scout import gem
    from . import ai
    notes, tnotes, seen = [], [], set()
    newids = {c["id"] for c in fast[:25]}
    pool = sorted(outl, key=lambda x: (x["cid"] not in newids, -x["ratio"]))
    for x in pool:
        if len(seen) >= a.watch: break
        if x["cid"] in seen or x["dur"] < 120: continue
        seen.add(x["cid"])
        t = gem([{"file_data": {"file_uri": f"https://www.youtube.com/watch?v={x['id']}"}, "videoMetadata": {"startOffset": "0s", "endOffset": "120s"}}], WATCH)
        if t: notes.append(f"### {x['ch']} (born {x['born']}) — {x['t']} ({x['views']:,} views, x{x['ratio']})\n{t}")
        time.sleep(6)
    for x in pool[:a.thumbs]:
        if not x.get("thumb"): continue
        try:
            img = requests.get(x["thumb"], timeout=20).content
        except requests.RequestException:
            continue
        t = ai.ask_image(img, THUMB)
        if t: tnotes.append(f"- **{x['t'][:70]}** ({x['views']:,}): {' / '.join(l.strip() for l in t.strip().splitlines() if l.strip())}")
        time.sleep(2)
    md += ["", "## How the top videos are made (Gemini watched first 2 min)", *notes, "", "## Thumbnails of top outliers (Gemini)", *tnotes]
    summ = ai.ask("Here is a census of US business/brand-story YouTube channels. Write a sharp synthesis: 1) which topics win, "
                  "2) title formulas (with examples from the data), 3) thumbnail formula, 4) visual production methods and their share, "
                  "5) how the new channels grew so fast (concrete evidence), 6) gaps/opportunity for a new channel with a cartoon detective "
                  "mascot (Lex) telling US brand stories. Only use facts in the data.\n\n" + "\n".join(md)[:60000]) if ai.available() else None
    if summ: md += ["", "## Synthesis (Gemini, from the data above)", summ]
    open(f"{a.out}/report.md", "w").write("\n".join(md))
    print("\n".join(md)[:5000])


if __name__ == "__main__":
    main()
