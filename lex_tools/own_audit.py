"""Audit our own channel's public metadata + let Gemini watch our latest videos like a strict YouTube strategist.
  python -m lex_tools.own_audit --handle thedetectivelex --out audit
"""
import argparse, json, os
from .channel_analyzer import yt, dur
from . import ai

WATCH = """You are a strict senior YouTube strategist for US personal-finance channels. Watch this whole video.
Answer in compact English with these headings:
1. FIRST 30 SECONDS: exactly what is said and shown second by second; would a US viewer who clicked stay? why/why not.
2. CLARITY: is the promise of the title paid off? is the topic clear in the first 10 s?
3. VISUALS: style, quality 1-10, shot length, what looks cheap/AI-generic, any text errors.
4. VOICE & AUDIO: human or AI, naturalness 1-10, pacing, music level.
5. STRUCTURE & RETENTION: where viewers would likely leave and why.
6. SEARCH/DISCOVERY: would anyone search for this? which searchable title would fit?
7. POLICY RISK: anything that could look like inauthentic/repetitive AI content or misleading claims.
8. TOP 5 FIXES ranked by impact, and an overall score out of 10."""


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--handle", default="thedetectivelex"); ap.add_argument("--out", default="audit")
    ap.add_argument("--watch", type=int, default=2)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    ch = yt("channels", part="snippet,statistics,contentDetails,brandingSettings,status,topicDetails", forHandle=a.handle)["items"][0]
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [x["contentDetails"]["videoId"] for x in yt("playlistItems", part="contentDetails", playlistId=up, maxResults=50).get("items", [])]
    vids = yt("videos", part="snippet,statistics,contentDetails,status,topicDetails", id=",".join(ids)).get("items", []) if ids else []
    rep = {"channel": {"title": ch["snippet"]["title"], "description": ch["snippet"].get("description", ""), "country": ch["snippet"].get("country"),
                       "created": ch["snippet"]["publishedAt"], "stats": ch["statistics"], "keywords": ch.get("brandingSettings", {}).get("channel", {}).get("keywords"),
                       "defaultLanguage": ch["snippet"].get("defaultLanguage"), "madeForKids": ch.get("status", {}).get("madeForKids"),
                       "topics": ch.get("topicDetails", {}).get("topicCategories")},
           "videos": []}
    for v in vids:
        sn, stt = v["snippet"], v["status"]
        rep["videos"].append({"id": v["id"], "title": sn["title"], "published": sn["publishedAt"], "duration_s": dur(v["contentDetails"]["duration"]),
                              "views": v["statistics"].get("viewCount"), "description": sn.get("description", "")[:1500], "tags": sn.get("tags"),
                              "categoryId": sn.get("categoryId"), "defaultAudioLanguage": sn.get("defaultAudioLanguage"), "defaultLanguage": sn.get("defaultLanguage"),
                              "privacy": stt.get("privacyStatus"), "madeForKids": stt.get("madeForKids"), "selfDeclaredMadeForKids": stt.get("selfDeclaredMadeForKids"),
                              "embeddable": stt.get("embeddable"), "license": stt.get("license"), "containsSyntheticMedia": stt.get("containsSyntheticMedia"),
                              "caption": v["contentDetails"].get("caption"), "definition": v["contentDetails"].get("definition"),
                              "thumb": (sn.get("thumbnails", {}).get("maxres") or sn.get("thumbnails", {}).get("high") or {}).get("url")})
    json.dump(rep, open(f"{a.out}/metadata.json", "w"), indent=1)
    out = [f"# Own channel audit: {rep['channel']['title']}", "```json", json.dumps(rep, indent=1)[:12000], "```"]
    for v in rep["videos"][: a.watch]:
        txt = ai.ask_youtube(f"https://www.youtube.com/watch?v={v['id']}", WATCH, temperature=0.2) or "WATCH FAILED"
        out += [f"\n## Gemini watch: {v['title']}\n", txt]
    open(f"{a.out}/report.md", "w").write("\n".join(out)); print("\n".join(out)[:6000])


if __name__ == "__main__":
    main()
