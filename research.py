#!/usr/bin/env python3
"""YouTube Research: what is viral, hot, missing and searched in our niche (free vidIQ-style)."""
import argparse
import datetime as dt
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from scout import load_dotenv  # noqa: E402
from trend_scout import research  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--hours", type=int, default=48)
a = ap.parse_args()
load_dotenv(ROOT / ".env")
md = research.report(a.hours)
(ROOT / "research.md").write_text(md, encoding="utf-8")
arc = ROOT / "research"
arc.mkdir(exist_ok=True)
(arc / f"{dt.date.today()}.md").write_text(md, encoding="utf-8")
print(md[:1500])
