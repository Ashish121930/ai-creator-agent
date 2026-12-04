"""Gemini watches a list of YouTube videos (first 2 min) and reads their thumbnails.
  IDS=id1,id2 python -m lex_tools.watch_list --out watch_list
"""
from __future__ import annotations
import argparse, os, time, requests
from .channel_analyzer import yt, dur
from .brand_census import WATCH, THUMB
from .style_scout import gem
from . import ai


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="watch_list"); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    ids = [x.strip() for x in os.environ.get("IDS", "").split(",") if x.strip()]
    md = ["# Watch List report"]
    for i in range(0, len(ids), 50):
        for it in yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).get("items", []):
            sn = it["snippet"]; d = dur(it["contentDetails"]["duration"]); v = int(it["statistics"].get("viewCount", 0) or 0)
            end = "120s" if d > 120 else f"{max(d,5)}s"
            t = gem([{"file_data": {"file_uri": f"https://www.youtube.com/watch?v={it['id']}"}, "videoMetadata": {"startOffset": "0s", "endOffset": end}}], WATCH)
            th = sn.get("thumbnails", {}); u = (th.get("maxres") or th.get("high") or {}).get("url", "")
            tt = None
            if u:
                try: tt = ai.ask_image(requests.get(u, timeout=20).content, THUMB)
                except requests.RequestException: pass
            md += [f"## {sn['channelTitle']} — {sn['title']} ({v:,} views, {d//60}m{d%60}s, {sn['publishedAt'][:10]})", t or "(no watch result)", "**Thumbnail:** " + (tt or "n/a"), ""]
            print(md[-4], flush=True); time.sleep(6)
    open(f"{a.out}/report.md", "w").write("\n".join(md))


if __name__ == "__main__":
    main()
