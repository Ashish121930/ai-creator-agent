"""Quick facts for channel IDs: subs, created, video count, median views of last 30 uploads.
  python -m lex_tools.chan_info --ids UC..,UC.. --out chaninfo
"""
import argparse, os, statistics as st, json
from .channel_analyzer import yt, dur
ap = argparse.ArgumentParser(); ap.add_argument("--ids"); ap.add_argument("--out", default="chaninfo"); a = ap.parse_args()
os.makedirs(a.out, exist_ok=True); rows = []
for cid in a.ids.split(","):
    cid = cid.strip(); kw = dict(forHandle="@"+cid.lstrip("@")) if not cid.startswith("UC") else dict(id=cid)
    c = yt("channels", part="snippet,statistics,contentDetails", **kw).get("items", [])
    if not c: continue
    c = c[0]; up = c["contentDetails"]["relatedPlaylists"]["uploads"]
    pl = yt("playlistItems", part="contentDetails", playlistId=up, maxResults=30).get("items", [])
    vids = ",".join(p["contentDetails"]["videoId"] for p in pl)
    vs = yt("videos", part="snippet,statistics,contentDetails", id=vids).get("items", []) if vids else []
    longv = [v for v in vs if dur(v["contentDetails"]["duration"]) >= 180]
    views = [int(v["statistics"].get("viewCount", 0)) for v in longv]
    rows.append(dict(id=cid, name=c["snippet"]["title"], created=c["snippet"]["publishedAt"][:10],
                     subs=int(c["statistics"].get("subscriberCount", 0) or 0), videos=int(c["statistics"].get("videoCount", 0)),
                     median_long=int(st.median(views)) if views else 0,
                     top=sorted([(int(v["statistics"].get("viewCount", 0)), v["snippet"]["title"], v["snippet"]["publishedAt"][:10], v["id"]) for v in longv], reverse=True)[:30]))
json.dump(rows, open(f"{a.out}/chaninfo.json", "w"), indent=1)
