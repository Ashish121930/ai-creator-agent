"""Competitor Radar (free, YouTube Data API): watch top English finance channels and find their
OUTLIER videos — the uploads that beat that channel's own typical views. Those reveal the topics,
titles and angles the audience wants right now. Costs ~3 quota units per channel (no search calls)."""
from __future__ import annotations

import datetime as dt
import os
import statistics

from . import config
from .sources import _request, now_utc

API = "https://www.googleapis.com/youtube/v3/"

# Big English money channels: face + faceless, US/UK. Edit freely.
CHANNELS = [
    # faceless / explainer
    "@HowMoneyWorks", "@EconomicsExplained", "@WallStreetMillennial", "@LogicallyAnswered",
    "@BloombergOriginals", "@CNBCMakeIt", "@ThePlainBagel", "@PatrickBoyleOnFinance", "@Coffeezilla",
    "@TheSwedishInvestor", "@MoonChannel",
    # creators with face
    "@GrahamStephan", "@AndreiJikh", "@MinorityMindset", "@HumphreyYang", "@CalebHammer",
    "@TheRamseyShowEpisodes", "@marktilbury", "@nischa", "@JosephCarlsonShow", "@BenFelixCSI",
    "@meetkevin", "@TwoCentsPBS", "@ModernMBA",
]


def _get(path, **params):
    params["key"] = os.getenv("YOUTUBE_API_KEY", "").strip()
    r = _request("GET", API + path, params=params)
    r.raise_for_status()
    return r.json()


def channel_info(handle: str) -> dict | None:
    d = _get("channels", part="snippet,contentDetails,statistics", forHandle=handle.lstrip("@"))
    it = (d.get("items") or [None])[0]
    if not it:
        return None
    return {"id": it["id"], "title": it["snippet"]["title"], "handle": handle,
            "subs": int(it["statistics"].get("subscriberCount", 0) or 0),
            "uploads": it["contentDetails"]["relatedPlaylists"]["uploads"]}


def recent_videos(ch: dict, n: int = 25) -> list[dict]:
    pl = _get("playlistItems", part="contentDetails", playlistId=ch["uploads"], maxResults=n)
    ids = [x["contentDetails"]["videoId"] for x in pl.get("items", [])]
    if not ids:
        return []
    v = _get("videos", part="snippet,statistics,contentDetails", id=",".join(ids))
    out = []
    for it in v.get("items", []):
        dur = it["contentDetails"].get("duration", "")
        if "M" not in dur and "H" not in dur:          # skip Shorts (< 1 min)
            continue
        pub = dt.datetime.fromisoformat(it["snippet"]["publishedAt"].replace("Z", "+00:00"))
        out.append({"id": it["id"], "title": it["snippet"]["title"], "published": pub,
                    "views": int(it["statistics"].get("viewCount", 0) or 0),
                    "channel": ch["title"], "subs": ch["subs"],
                    "url": f"https://www.youtube.com/watch?v={it['id']}"})
    return out


def radar(days: int = 30, top: int = 15) -> tuple[list[dict], list[str]]:
    status, picks = [], []
    for h in CHANNELS:
        try:
            ch = channel_info(h)
            if not ch:
                status.append(f"{h}: not found")
                continue
            vids = recent_videos(ch)
        except Exception as e:
            status.append(f"{h}: {e}")
            continue
        if len(vids) < 5:
            continue
        # compare each video with the channel's median, adjusted for age (views/day ** 0.5 blend)
        med = statistics.median(v["views"] for v in vids) or 1
        for v in vids:
            age = max((now_utc() - v["published"]).total_seconds() / 86400, 0.5)
            if age > days:
                continue
            v["outlier"] = v["views"] / med
            v["per_day"] = v["views"] / age
            picks.append(v)
    picks.sort(key=lambda v: v["outlier"], reverse=True)
    return picks[:top], status


def to_markdown(picks: list[dict], status: list[str]) -> str:
    L = ["## 🕵️ Competitor radar (last 30 days)",
         "_Videos that beat their own channel's typical views = topics the audience wants. Study the angle, don't copy._", ""]
    for i, v in enumerate(picks, 1):
        L.append(f"{i}. **{v['title']}** — {v['channel']} · {v['outlier']:.1f}× their median · "
                 f"{v['views']:,} views ({v['per_day']:,.0f}/day) · [watch]({v['url']})")
    if status:
        L.append("\n<details><summary>Radar notes</summary>\n\n" + "\n".join(f"- {s}" for s in status) + "\n</details>")
    return "\n".join(L) + "\n"
