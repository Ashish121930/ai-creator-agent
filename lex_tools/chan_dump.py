"""All uploads of given channels with stats. python -m lex_tools.chan_dump --handles a,b --out dump"""
import argparse, csv, os
from .channel_analyzer import yt, dur
ap = argparse.ArgumentParser(); ap.add_argument("--handles"); ap.add_argument("--out", default="dump"); ap.add_argument("--max", type=int, default=2500); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
rows = []; info = []
for h in a.handles.split(","):
    try:
        k = dict(id=h) if h.startswith("UC") else dict(forHandle=h.strip("@ "))
        it = yt("channels", part="snippet,statistics,contentDetails", **k).get("items") or []
        if not it: print("NOT FOUND", h); continue
        c = it[0]; s = c["statistics"]; info.append(f"{h}|{c['snippet']['title']}|{c['snippet'].get('country')}|created {c['snippet']['publishedAt'][:10]}|subs {s.get('subscriberCount')}|videos {s.get('videoCount')}|views {s.get('viewCount')}|{c['snippet'].get('description','')[:300]!r}"); print(info[-1])
        pl = c["contentDetails"]["relatedPlaylists"]["uploads"]; tok = None; ids = []
        while len(ids) < a.max:
            d = yt("playlistItems", part="contentDetails", playlistId=pl, maxResults=50, **({"pageToken": tok} if tok else {})); ids += [x["contentDetails"]["videoId"] for x in d.get("items", [])]; tok = d.get("nextPageToken")
            if not tok: break
        for i in range(0, len(ids), 50):
            for v in yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i+50])).get("items", []): rows.append(dict(ch=c["snippet"]["title"], id=v["id"], pub=v["snippet"]["publishedAt"][:10], dur=dur(v["contentDetails"].get("duration", "PT0S")), views=int(v["statistics"].get("viewCount", 0)), title=v["snippet"]["title"]))
    except Exception as e: print("ERR", h, str(e)[:200])
open(f"{a.out}/info.txt", "w").write("\n".join(info))
if rows: w = csv.DictWriter(open(f"{a.out}/videos.csv", "w", newline=""), fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows))
