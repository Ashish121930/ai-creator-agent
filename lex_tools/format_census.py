"""Format Census: which VISUAL FORMATS win in the money/finance niche (US), small vs big channels.
  python -m lex_tools.format_census --out format_census [--watch 24]
1) YouTube API: finance searches -> channels (5K-30M subs, US or unset) -> last 50 uploads (length, views, outliers).
2) Gemini watches the best video of channels in 3 size groups (small <100K, mid 100K-1M, big >1M) and splits screen time:
   real-world scenes vs motion graphics vs footage vs AI stills vs face, and WHEN motion graphics appear.
3) Joins visual format with performance and writes report.md + data.json.
"""
from __future__ import annotations
import argparse, collections, datetime as dt, json, os, re, statistics as st, time
from .channel_analyzer import yt, dur

Q = ["personal finance explained", "why you are broke", "how the rich get richer", "how banks make money", "credit card trap explained",
     "retirement mistakes", "social security explained", "inflation explained", "housing market explained", "car loan trap",
     "money explained animated", "economics explained", "stock market explained simply", "how money works", "money mistakes to avoid",
     "middle class trap", "billionaire tax loophole", "401k explained", "debt explained", "money documentary",
     "financial literacy animated", "why everything is so expensive", "how insurance companies make money", "paycheck to paycheck", "wealth gap explained"]
WATCH = """Watch the first 3 minutes of this money/finance video. Classify what is ON SCREEN over time into these buckets:
REAL_SCENE = an illustrated/animated/3D or AI-made WORLD with places, people, objects (a bank, a family at a table, a city, stacks of money, a car dealership, a stock exchange floor).
FOOTAGE = real camera/stock/archive video or real photos.
AI_STILL = single AI or illustrated still images with only pans/zooms.
MOTION_GRAPHICS = charts, counters, numbers, text cards, maps, icons, data diagrams.
FACE = a real presenter on camera.
Answer in compact English:
**SPLIT**: % of time per bucket (sum 100).
**STYLE**: one line describing the look (e.g. 'flat 2D cartoon world with recurring narrator character', 'stock footage + kinetic text').
**WHEN MOTION GRAPHICS APPEAR**: list 4-8 moments (timestamp + what triggered it, e.g. '0:42 a percentage is spoken -> bar chart').
**WHEN REAL SCENES APPEAR**: list 4-8 moments (timestamp + what is shown and which words it matches).
**CHARACTER**: recurring character/narrator? describe.
**PREMIUM**: x/10 and the one thing that makes it look premium or cheap.
Finish with ONE line of pure JSON exactly like: {"real_scene":0,"footage":0,"ai_still":0,"motion_graphics":0,"face":0}"""


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="format_census"); ap.add_argument("--watch", type=int, default=24)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); nq = int(os.environ.get("NQ", "25"))
    hits = collections.Counter()
    for q in Q[:nq]:
        try:
            r = yt("search", part="snippet", q=q, type="video", regionCode="US", relevanceLanguage="en", order="viewCount", maxResults=50,
                   videoDuration="medium", publishedAfter=(dt.datetime.utcnow() - dt.timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%SZ"))
        except Exception as e:
            print("search stopped:", e, flush=True); break
        for it in r.get("items", []): hits[it["snippet"]["channelId"]] += 1
    ids = list(hits); chans = []; today = dt.date.today()
    for i in range(0, len(ids), 50):
        for c in yt("channels", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).get("items", []):
            s = c["statistics"]; subs = int(s.get("subscriberCount", 0) or 0); country = c["snippet"].get("country", "")
            if subs < 5000 or subs > 30_000_000 or country not in ("US", ""): continue
            chans.append({"id": c["id"], "title": c["snippet"]["title"], "subs": subs, "born": c["snippet"]["publishedAt"][:10], "hits": hits[c["id"]],
                          "uploads": c["contentDetails"]["relatedPlaylists"]["uploads"], "country": country or "?"})
    chans.sort(key=lambda c: (-c["hits"], -c["subs"])); chans = chans[:int(os.environ.get("CAP", "300"))]
    print("channels:", len(chans), flush=True)
    for ch in chans:
        try:
            pl = yt("playlistItems", part="contentDetails", playlistId=ch["uploads"], maxResults=50)
            vids = [x["contentDetails"]["videoId"] for x in pl.get("items", [])]
            v = yt("videos", part="snippet,statistics,contentDetails", id=",".join(vids)) if vids else {}
        except Exception as e:
            print("quota/err", e, flush=True); break
        rows = [{"id": it["id"], "t": it["snippet"]["title"], "views": int(it["statistics"].get("viewCount", 0) or 0),
                 "dur": dur(it.get("contentDetails", {}).get("duration", "")), "date": it["snippet"]["publishedAt"][:10]} for it in v.get("items", [])]
        longs = [x for x in rows if x["dur"] >= 240]
        if len(longs) < 5: continue
        med = st.median(x["views"] for x in longs)
        for x in longs: x["ratio"] = round(x["views"] / max(med, 1), 2)
        ch.update({"median_views": med, "views_per_sub": round(med / max(ch["subs"], 1), 3), "median_len": round(st.median(x["dur"] for x in longs) / 60, 1),
                   "best": max(longs, key=lambda x: x["views"]), "longs": longs[:50]})
    chans = [c for c in chans if c.get("median_views")]
    grp = lambda c: "small (<100K)" if c["subs"] < 100_000 else ("mid (100K-1M)" if c["subs"] < 1_000_000 else "big (>1M)")
    for c in chans: c["group"] = grp(c)
    from .style_scout import gem
    from . import ai
    per = max(1, a.watch // 3); notes = []
    for g in ["small (<100K)", "mid (100K-1M)", "big (>1M)"]:
        pool = sorted([c for c in chans if c["group"] == g], key=lambda c: (-c["hits"], -c["views_per_sub"]))[:per]
        for c in pool:
            b = c["best"]; print("watch", g, c["title"], b["t"][:50], flush=True)
            t = gem([{"file_data": {"file_uri": f"https://www.youtube.com/watch?v={b['id']}"}, "videoMetadata": {"startOffset": "0s", "endOffset": "180s"}}], WATCH)
            c["watch"] = t or ""
            m = re.findall(r"\{[^{}]*\"real_scene\"[^{}]*\}", t or "")
            if m:
                try: c["split"] = json.loads(m[-1])
                except Exception: pass
            notes.append(f"### [{g}] {c['title']} ({c['subs']:,} subs, born {c['born']}) — {b['t']} ({b['views']:,} views, {b['dur']//60} min)\n{t}")
            time.sleep(7)
    watched = [c for c in chans if c.get("split")]
    def dom(c):
        s = c["split"]; return max(s, key=s.get)
    L = [f"# Format Census (US money/finance) — {today}", f"Channels with data: **{len(chans)}** · watched by Gemini: **{len(watched)}**", "",
         "## Groups", "| Group | Channels | Median subs | Median views/video | Median length |", "|---|---|---|---|---|"]
    for g in ["small (<100K)", "mid (100K-1M)", "big (>1M)"]:
        cs = [c for c in chans if c["group"] == g]
        if cs: L.append(f"| {g} | {len(cs)} | {int(st.median(c['subs'] for c in cs)):,} | {int(st.median(c['median_views'] for c in cs)):,} | {st.median(c['median_len'] for c in cs)} min |")
    L += ["", "## Watched channels: screen-time split vs performance",
          "| Group | Channel | Subs | Real scene | Footage | AI still | Motion gfx | Face | Median views | Views/sub | Best video |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in sorted(watched, key=lambda c: c["subs"]):
        s = c["split"]; L.append(f"| {c['group']} | {c['title'][:26]} | {c['subs']:,} | {s.get('real_scene',0)}% | {s.get('footage',0)}% | {s.get('ai_still',0)}% | {s.get('motion_graphics',0)}% | {s.get('face',0)}% | {int(c['median_views']):,} | {c['views_per_sub']} | {c['best']['t'][:45]} ({c['best']['views']:,}) |")
    by = collections.defaultdict(list)
    for c in watched: by[dom(c)].append(c)
    L += ["", "## Dominant format vs performance (watched channels)"]
    for k, cs in by.items():
        L.append(f"- **{k}**: {len(cs)} channels · median views/video {int(st.median(c['median_views'] for c in cs)):,} · median views per subscriber {st.median(c['views_per_sub'] for c in cs)}")
    mg = [c for c in watched if c["split"].get("motion_graphics", 0) >= 60]
    L.append(f"- mostly motion graphics (≥60%): {len(mg)} channels" + (f" · median views/video {int(st.median(c['median_views'] for c in mg)):,}" if mg else ""))
    L += ["", "## Gemini notes per video", *notes]
    md = "\n".join(L)
    if ai.available():
        syn = ai.ask("You analyse YouTube money/finance channels for a new channel with a cartoon lynx detective narrator (Lex). From this census, answer "
                     "with evidence: 1) Do mostly-motion-graphics videos perform well or not, vs videos built on a real/illustrated world? "
                     "2) What do small vs big channels do differently visually? 3) Where exactly do the best channels use motion graphics "
                     "(which spoken triggers) and where real scenes? 4) A recommended screen-time split and rules for our videos. Only use the data.\n\n" + md[:60000])
        if syn: md = md.replace("## Gemini notes per video", "## Synthesis (Gemini, from the data)\n" + syn + "\n\n## Gemini notes per video")
    open(f"{a.out}/report.md", "w").write(md)
    json.dump({"channels": [{k: v for k, v in c.items() if k != "longs"} for c in chans]}, open(f"{a.out}/data.json", "w"), default=str)
    print(md[:4000])


if __name__ == "__main__":
    main()
