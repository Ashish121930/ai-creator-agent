"""Watch ONE public YouTube video with Gemini (official file_uri feature) and write a detailed
breakdown: every tool, technique, step, prompt and setting shown, with timestamps.
Usage: python -m lex_tools.watch_one --video <id or url> --out watch/
"""
import argparse, json, os, re, requests
from lex_tools import ai

PROMPT = """Watch this ENTIRE video carefully (visuals AND speech) and write a detailed, factual breakdown in English.
1. Title/creator/what the video teaches, in 3 lines.
2. Every tool, app, website, library, AI model, plugin or GitHub repo shown or named (exact names, URLs if visible, free or paid, which OS).
3. The complete step-by-step workflow exactly as demonstrated, with timestamps (mm:ss). Include every prompt, code snippet,
   command, setting, file name or menu click that is visible on screen (copy them exactly).
4. Animation/motion-graphics techniques shown (easing, timing, transitions, keyframes, text animation, camera moves, frame rate,
   resolution, export settings) with timestamps.
5. The finished examples shown: describe what they look like and how smooth/professional they are.
6. Limitations, costs, requirements or problems mentioned or visible.
7. Anything claimed that you could not actually see demonstrated (mark as CLAIM ONLY).
Do not invent anything; if something is unclear say UNCLEAR."""


def vid_id(v):
    m = re.search(r"(?:v=|youtu\.be/|shorts/)([A-Za-z0-9_-]{11})", v)
    return m.group(1) if m else v


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--video", required=True); ap.add_argument("--out", default="watch")
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); vid = vid_id(a.video)
    meta = {}
    k = os.environ.get("YOUTUBE_API_KEY")
    if k:
        r = requests.get("https://www.googleapis.com/youtube/v3/videos", timeout=30,
                         params={"part": "snippet,contentDetails,statistics", "id": vid, "key": k})
        if r.ok and r.json().get("items"):
            it = r.json()["items"][0]
            meta = {"title": it["snippet"]["title"], "channel": it["snippet"]["channelTitle"],
                    "published": it["snippet"]["publishedAt"], "duration": it["contentDetails"]["duration"],
                    "views": it["statistics"].get("viewCount"), "description": it["snippet"]["description"][:4000]}
    text = ai.ask_youtube(f"https://www.youtube.com/watch?v={vid}", PROMPT, temperature=0.2) or "WATCH FAILED"
    json.dump(meta, open(f"{a.out}/meta.json", "w"), indent=1)
    open(f"{a.out}/breakdown.md", "w").write(f"# {meta.get('title', vid)}\n\n{json.dumps(meta, indent=1)}\n\n{text}\n")
    print(text[:3000])
