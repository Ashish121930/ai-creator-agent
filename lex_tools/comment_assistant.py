"""Comment Assistant: read every public comment on our latest videos, sort them, draft replies,
and collect the topics viewers ask for.

  python -m lex_tools.comment_assistant --handle thedetectivelex --out comments

Uses the official YouTube Data API (public comments, 1 unit per call) with YOUTUBE_API_KEY.
It only DRAFTS replies. Posting happens after Ashish says yes (through Zernio or YouTube Studio).
Why it matters: replying fast in the first hours lifts engagement, and "what should Case #N be?"
comments tell us exactly what the audience wants next.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import xml.etree.ElementTree as ET

import requests

from . import ai

API = "https://www.googleapis.com/youtube/v3/"
NOW = dt.datetime.now(dt.timezone.utc)


def yt(ep, **p):
    p["key"] = os.environ["YOUTUBE_API_KEY"]
    r = requests.get(API + ep, params=p, timeout=30)
    if r.status_code != 200:
        print(f"   {ep} HTTP {r.status_code} {r.text[:150]}")
        return {}
    return r.json()


def channel_id(handle):
    d = yt("channels", part="id,snippet,statistics", forHandle="@" + handle.lstrip("@"))
    it = (d.get("items") or [None])[0]
    return (it["id"], it) if it else (None, None)


def latest_videos(cid, n=15):
    r = requests.get(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}", timeout=30)
    ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
    root = ET.fromstring(r.content)
    out = []
    for e in root.findall("a:entry", ns)[:n]:
        out.append(dict(id=e.findtext("yt:videoId", namespaces=ns), title=e.findtext("a:title", namespaces=ns),
                        published=e.findtext("a:published", namespaces=ns)))
    return out


def comments(vid, cap=200):
    out, tok = [], None
    while len(out) < cap:
        d = yt("commentThreads", part="snippet,replies", videoId=vid, maxResults=100, order="time",
               textFormat="plainText", **({"pageToken": tok} if tok else {}))
        for it in d.get("items", []):
            top = it["snippet"]["topLevelComment"]["snippet"]
            replied = any(r["snippet"].get("authorChannelId", {}).get("value") == top.get("channelId")
                          for r in it.get("replies", {}).get("comments", [])) if it.get("replies") else False
            if top.get("authorChannelId", {}).get("value") == top.get("channelId"):
                continue                      # our own comments (pinned questions etc.)
            out.append(dict(id=it["id"], author=top.get("authorDisplayName", ""), text=top.get("textDisplay", ""),
                            likes=top.get("likeCount", 0), date=top.get("publishedAt", ""),
                            replies=it["snippet"].get("totalReplyCount", 0), we_replied=replied))
        tok = d.get("nextPageToken")
        if not tok:
            break
    return out


SYS = """You manage comments for "The Detective Lex" (money stories as detective case files, US/UK/EU audience).
Replies: 1-2 short sentences, warm, specific to the comment, American English, Lex's calm detective voice, max one emoji.
Never give personal financial/legal advice (say "a licensed advisor can help with your exact case").
Never argue; thank corrections and say we'll check. Ignore spam/scams (mark them, no reply)."""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--handle", default="thedetectivelex")
    ap.add_argument("--videos", type=int, default=15)
    ap.add_argument("--out", default="comments")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cid, ch = channel_id(a.handle)
    if not cid:
        raise SystemExit("channel not found")
    vids = latest_videos(cid, a.videos)
    allc = []
    for v in vids:
        cs = comments(v["id"])
        for c in cs:
            c["video"] = v["title"]; c["vid"] = v["id"]
        allc += cs
        print(f"{len(cs):4d} comments  {v['title'][:70]}")
    todo = [c for c in allc if not c["we_replied"]]
    drafts = {}
    for i in range(0, len(todo), 40):
        batch = todo[i:i + 40]
        lst = "\n".join(f"{j}. [{c['video'][:50]}] {c['author']}: {c['text'][:400]}" for j, c in enumerate(batch))
        res = ai.ask("Classify each comment and draft a reply. Return JSON {\"items\": [{\"n\": int, \"type\": "
                     "\"question|topic_request|praise|correction|criticism|spam|other\", \"topic\": \"requested topic or ''\", "
                     "\"reply\": \"draft or ''\", \"priority\": 1-3}]}\n\n" + lst, system=SYS, json_mode=True, temperature=0.6)
        for it in (res or {}).get("items", []) if isinstance(res, dict) else []:
            try:
                drafts[batch[int(it["n"])]["id"]] = it
            except (KeyError, IndexError, ValueError, TypeError):
                pass
        ai.pace(5)
    topics = {}
    for c in allc:
        d = drafts.get(c["id"], {})
        if d.get("topic"):
            topics.setdefault(d["topic"].strip().lower(), []).append(c["text"][:120])
    st = ch.get("statistics", {})
    L = [f"# 💬 Comment Assistant — {NOW:%Y-%m-%d %H:%M} UTC",
         f"Channel: {ch['snippet']['title']} · {st.get('subscriberCount', '?')} subs · {len(vids)} recent videos · "
         f"{len(allc)} comments · **{len(todo)} without our reply**", ""]
    if topics:
        L += ["## 🎯 Topics viewers asked for"] + [f"- **{t}** ({len(v)}×) — e.g. \"{v[0]}\"" for t, v in
                                                     sorted(topics.items(), key=lambda kv: -len(kv[1]))[:20]] + [""]
    L += ["## ✍️ Reply drafts (most important first; approve before posting)"]
    for c in sorted(sorted(todo, key=lambda c: c["date"], reverse=True), key=lambda c: drafts.get(c["id"], {}).get("priority", 3))[:80]:
        d = drafts.get(c["id"], {})
        if d.get("type") == "spam":
            continue
        L.append(f"- on _{c['video'][:45]}_ ({d.get('type', '?')}, {c['date'][:10]}): \"{c['text'][:220]}\"")
        if d.get("reply"):
            L.append(f"  - ↪️ {d['reply']}")
    spam = [c for c in todo if drafts.get(c["id"], {}).get("type") == "spam"]
    if spam:
        L += ["", f"## 🚫 Likely spam ({len(spam)}) — hide or delete in Studio"] + [f"- {c['text'][:100]}" for c in spam[:20]]
    open(f"{a.out}/report.md", "w").write("\n".join(L))
    # the repo is public: no viewer names or raw comment dumps are saved, only the report above
    print("\n".join(L[:30]))


if __name__ == "__main__":
    main()
