"""Sample Judge: Gemini scores our samples one by one with the same strict rubric (fair before/after comparison).
  python -m lex_tools.sample_judge --out judge a.mp4 b.mp4 ...
"""
from __future__ import annotations
import argparse, os, time
from .style_scout import gem, upload

RUBRIC = """You are a strict senior motion-design director judging a short sample for a 2D animated US money/finance YouTube
channel whose narrator is a lynx detective called Lex. Judge ONLY what you see and hear. Compact markdown:
1. **Scores /10** — visual polish, animation smoothness, pacing, sound balance, clarity (is it instantly understandable?),
   hook strength (first 5 s), and OVERALL. Be strict: 10 = best channels on YouTube.
2. **Glitches** with timestamps (broken, jumpy, cut-off, overlapping, unreadable, cheap-looking).
3. **Best 3 moments** and why.
4. **Top 5 fixes**, most impactful first."""


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="judge"); ap.add_argument("files", nargs="+"); a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True); md = ["# Sample Judge"]
    for f in a.files:
        uri = upload(f)
        v = gem([{"file_data": {"file_uri": uri, "mime_type": "video/mp4"}}], RUBRIC, low=False) or "(not available)"
        md += [f"## {os.path.basename(f)}", v, ""]; print(md[-2][:1500], flush=True); time.sleep(10)
    open(f"{a.out}/report.md", "w").write("\n".join(md))


if __name__ == "__main__":
    main()
