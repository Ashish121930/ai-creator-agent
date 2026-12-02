"""Public info for one video and its channel's latest uploads (official API + RSS, no downloads).
  python -m trend_scout.video_info --video HpUcRhbC0B4 --out out/info.json"""
import argparse
import json
import os
import xml.etree.ElementTree as ET

import requests

from .research import YT, _parse_dur


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    yt = YT()
    v = yt.get("videos", 1, part="snippet,statistics,contentDetails", id=a.video)["items"][0]
    cid = v["snippet"]["channelId"]
    ch = yt.get("channels", 1, part="snippet,statistics", id=cid)["items"][0]
    feed = requests.get(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}", timeout=20).content
    ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
    ids = [e.find("yt:videoId", ns).text for e in ET.fromstring(feed).findall("a:entry", ns)]
    rec = yt.get("videos", 1, part="snippet,statistics,contentDetails", id=",".join(ids)).get("items", [])

    def slim(x):
        return dict(id=x["id"], title=x["snippet"]["title"], published=x["snippet"]["publishedAt"],
                    views=int(x["statistics"].get("viewCount", 0)), likes=int(x["statistics"].get("likeCount", 0)),
                    comments=int(x["statistics"].get("commentCount", 0)), secs=_parse_dur(x["contentDetails"]["duration"]),
                    description=x["snippet"].get("description", ""), tags=x["snippet"].get("tags", []))

    d = os.path.dirname(a.out) or "."
    os.makedirs(d, exist_ok=True)
    json.dump(dict(video=slim(v), channel=dict(id=cid, title=ch["snippet"]["title"], description=ch["snippet"].get("description", ""),
                                               country=ch["snippet"].get("country", ""), created=ch["snippet"]["publishedAt"], **ch["statistics"]),
                   recent=[slim(x) for x in rec]), open(a.out, "w"), indent=1, ensure_ascii=False)
    for vid in [a.video] + ids[:8]:
        r = requests.get(f"https://i.ytimg.com/vi/{vid}/maxresdefault.jpg", timeout=20)
        if r.status_code != 200:
            r = requests.get(f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg", timeout=20)
        for tag in ("", "1", "2", "3"):
            pass
        open(os.path.join(d, f"thumb_{vid}.jpg"), "wb").write(r.content)
    for k in ("1", "2", "3"):  # YouTube's own auto stills at ~25/50/75% of the main video
        r = requests.get(f"https://i.ytimg.com/vi/{a.video}/hq{k}.jpg", timeout=20)
        if r.status_code == 200:
            open(os.path.join(d, f"frame{k}_{a.video}.jpg"), "wb").write(r.content)
    print("ok", yt.units)


if __name__ == "__main__":
    main()
