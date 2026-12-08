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
    h = os.environ.get("HANDLE", "").lstrip("@").strip()
    if h:  # channel mode: stats table of all uploads, then watch the top videos
        items = yt("channels", part="snippet,statistics,contentDetails", forHandle=h).get("items")
        if not items:  # not a handle: search channel by name
            cid = yt("search", part="snippet", q=h, type="channel", maxResults=1)["items"][0]["snippet"]["channelId"]
            items = yt("channels", part="snippet,statistics,contentDetails", id=cid)["items"]
        c = items[0]
        st = c["statistics"]; md += [f"## Channel {c['snippet']['title']} (@{h}) - {int(st.get('subscriberCount', 0)):,} subs, {st.get('videoCount')} videos, {int(st.get('viewCount', 0)):,} views, created {c['snippet']['publishedAt'][:10]}",
                                     c["snippet"].get("description", "")[:600], "", "| Date | Views | Length | Title |", "|---|---|---|---|"]
        pl = yt("playlistItems", part="contentDetails", playlistId=c["contentDetails"]["relatedPlaylists"]["uploads"], maxResults=50)
        vids = [x["contentDetails"]["videoId"] for x in pl.get("items", [])]
        rows = [(it["snippet"]["publishedAt"][:10], int(it["statistics"].get("viewCount", 0) or 0), dur(it["contentDetails"].get("duration", "PT0S")), it["snippet"]["title"], it["id"])
                for it in yt("videos", part="snippet,statistics,contentDetails", id=",".join(vids)).get("items", [])]
        md += [f"| {d} | {v:,} | {l // 60}m{l % 60:02d} | {t} |" for d, v, l, t, _ in sorted(rows, reverse=True)]
        longs = [r for r in rows if r[2] > 120]
        top = sorted(longs, key=lambda r: -r[1])[:int(os.environ.get("TOP", "4"))]
        newest = max(longs, key=lambda r: r[0]) if longs else None
        ids = [r[4] for r in top] + ([newest[4]] if newest and newest not in top else [])
        md.append("")
    for i in range(0, len(ids), 50):
        for it in yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).get("items", []):
            sn = it["snippet"]; d = dur(it["contentDetails"].get("duration", "PT0S")); v = int(it["statistics"].get("viewCount", 0) or 0)
            end = "120s" if d > 120 else f"{max(d,5)}s"
            full = os.environ.get("FULL") == "1"
            part = {"file_data": {"file_uri": f"https://www.youtube.com/watch?v={it['id']}"}}
            if not full: part["videoMetadata"] = {"startOffset": "0s", "endOffset": end}
            t = gem([part], os.environ.get("PROMPT") or WATCH)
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
