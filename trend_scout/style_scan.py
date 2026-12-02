"""
Style Scan: find the best-performing ANIMATED / illustrated explainer videos in a niche and download
their thumbnail + 3 in-video frames (YouTube's own hq1/hq2/hq3 stills at ~25/50/75%) so the
visual style can be compared. Output: a folder of jpgs + style.json (no images committed).

  python -m trend_scout.style_scan --queries "a|b" --since 2025-12-01 --out style_out
"""
from __future__ import annotations
import argparse, json, os, requests
from .topic_scan import scan

ANIM = ("animat", "cartoon", "illustrat", "explained", "story", "how ", "why ", "what ", "the truth", "secret")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--queries", required=True)
    ap.add_argument("--since", required=True)
    ap.add_argument("--out", default="style_out")
    ap.add_argument("--top", type=int, default=36)
    a = ap.parse_args()
    vids, units = scan([q.strip() for q in a.queries.split("|") if q.strip()], a.since, max_per=50)
    vids = [v for v in vids if v["secs"] >= 240 and (not v["lang"] or v["lang"].startswith("en"))]
    for v in vids:
        v["score"] = min(v["outlier"], 50) * 2 + (v["views"] ** 0.5) / 30
    vids.sort(key=lambda v: -v["score"])
    os.makedirs(a.out, exist_ok=True)
    keep, seen = [], {}
    for v in vids:
        if seen.get(v["cid"], 0) >= 2:
            continue
        seen[v["cid"]] = seen.get(v["cid"], 0) + 1
        ok = 0
        for tag, name in (("maxresdefault", "thumb"), ("hq1", "f1"), ("hq2", "f2"), ("hq3", "f3")):
            r = requests.get(f"https://i.ytimg.com/vi/{v['id']}/{tag}.jpg", timeout=20)
            if r.status_code != 200 and tag == "maxresdefault":
                r = requests.get(f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg", timeout=20)
            if r.status_code == 200:
                open(f"{a.out}/{len(keep)+1:02d}_{name}.jpg", "wb").write(r.content); ok += 1
        if ok:
            v["n"] = len(keep) + 1
            keep.append(v)
        if len(keep) >= a.top:
            break
    json.dump(dict(units=units, videos=keep), open(f"{a.out}/style.json", "w"), indent=1)
    print("kept", len(keep), "units", units)


if __name__ == "__main__":
    main()
