"""Classify each channel's niche from its titles with Gemini, then aggregate: which single-topic niches work
(small channels too), news vs evergreen, which countries/languages.
  python -m lex_tools.channel_niches jobs/channel_titles.json out/
"""
import collections, json, os, statistics as st, sys
from . import ai

P = """For each YouTube channel below (name + recent titles), return ONLY a JSON list, one object per channel, keys:
"i" (number), "niche" (the ONE main topic in 2-4 words, e.g. "credit cards", "car buying", "housing market", "billionaire stories",
"how businesses make money", "economy crisis news", "investing/stocks", "side hustles", "retirement/social security", "frugal living",
"real estate investing", "tax tips", "crypto", "company history", "personal finance general"), "focus": "single" if 70%+ of titles are
the same niche else "mixed", "news": share 0-1 of titles about current news/trending events, "lang": main title language (en/hi/es/other),
"market": "US", "India", "UK", "other" or "global", "format": short style guess (talking head, animated explainer, documentary, podcast, AI voice slideshow, other).
Channels:
"""


def main(inp, out):
    os.makedirs(out, exist_ok=True)
    C = json.load(open(inp)); res = {}
    for b in range(0, len(C), 35):
        chunk = C[b:b + 35]
        txt = P + "\n".join(f'{b + k}. {c["channel"]} :: ' + " | ".join(t[:70] for t in c["titles"][:12]) for k, c in enumerate(chunk))
        r = ai.ask(txt, json_mode=True, temperature=0.1)
        try:
            for o in json.loads(r) if isinstance(r, str) else (r or []):
                res[int(o["i"])] = o
        except Exception as e:
            print("batch", b, "parse fail", e, str(r)[:200], flush=True)
        print("batch", b, len(res), flush=True)
    rows = []
    for i, c in enumerate(C):
        o = res.get(i)
        if not o: continue
        rows.append({**{k: c[k] for k in ("channel", "subs", "created", "n", "median_views", "median_recent")}, **{k: o.get(k) for k in ("niche", "focus", "news", "lang", "market", "format")}})
    json.dump(rows, open(f"{out}/channels_classified.json", "w"), indent=1)
    by = collections.defaultdict(list)
    for r in rows: by[(r["niche"] or "?").lower()].append(r)
    L = ["# Channel niches (Gemini-classified)", f"Channels classified: {len(rows)}", "",
         "| niche | channels | single-topic | median subs | median recent views | small (<50K subs) channels with recent median >= 20K | news share | markets |", "|---|---|---|---|---|---|---|---|"]
    for k, xs in sorted(by.items(), key=lambda kv: -len(kv[1])):
        if len(xs) < 3: continue
        rec = [x["median_recent"] for x in xs if x["median_recent"]]
        small = [x for x in xs if (x["subs"] or 0) < 50000 and (x["median_recent"] or 0) >= 20000]
        mk = collections.Counter(x["market"] for x in xs).most_common(3)
        L.append(f"| {k} | {len(xs)} | {sum(1 for x in xs if x['focus'] == 'single')} | {int(st.median([x['subs'] or 0 for x in xs])):,} | "
                 f"{int(st.median(rec)) if rec else 0:,} | {len(small)}: " + "; ".join(f"{x['channel'][:20]} ({x['subs']:,}/{x['median_recent']:,})" for x in small[:4])
                 + f" | {st.mean([float(x['news'] or 0) for x in xs]):.2f} | {mk} |")
    L += ["", "## Single-topic channels under 100K subs, best recent median views", "", "| channel | subs | created | niche | recent median | news | market | format |", "|---|---|---|---|---|---|---|---|"]
    for x in sorted([x for x in rows if x["focus"] == "single" and (x["subs"] or 0) < 100000 and x["median_recent"]], key=lambda x: -x["median_recent"])[:50]:
        L.append(f"| {x['channel'][:26]} | {x['subs']:,} | {x['created']} | {x['niche']} | {x['median_recent']:,} | {x['news']} | {x['market']} | {x['format']} |")
    L += ["", "## News-driven vs evergreen (channels under 100K subs)", ""]
    sm = [x for x in rows if (x["subs"] or 0) < 100000 and x["median_recent"]]
    news = [x["median_recent"] for x in sm if float(x["news"] or 0) >= 0.5]; ever = [x["median_recent"] for x in sm if float(x["news"] or 0) < 0.2]
    L.append(f"- News-heavy (>=50% news titles): {len(news)} channels, median recent views {int(st.median(news)) if news else 0:,}")
    L.append(f"- Evergreen (<20% news): {len(ever)} channels, median recent views {int(st.median(ever)) if ever else 0:,}")
    open(f"{out}/report.md", "w").write("\n".join(L)); print("\n".join(L)[:5000])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
