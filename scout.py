#!/usr/bin/env python3
"""
Trend Scout — one command, one daily report.

    python scout.py           # real run (uses API keys from env vars or .env)
    python scout.py --demo    # preview with sample data, no keys needed
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
from pathlib import Path

from trend_scout import config, sources
from trend_scout.demo import demo_candidates, demo_competition
from trend_scout.hooks import add_hooks
from trend_scout.report import render
from trend_scout.scoring import merge, rank

ROOT = Path(__file__).resolve().parent


def load_dotenv(path: Path) -> None:
    """Tiny .env loader (only for running on your own computer)."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def gather() -> tuple[list, list[str], "sources.YouTube | None"]:
    cands, statuses = [], []
    yt = None

    key = os.getenv("YOUTUBE_API_KEY", "").strip()
    if key:
        yt = sources.YouTube(key)
        try:
            got = sources.fetch_youtube(yt)
            cands += got
            statuses.append(f"✅ YouTube: {len(got)} niche videos")
        except Exception as e:
            statuses.append(f"❌ YouTube failed: {e}")
    else:
        statuses.append("⏭️ YouTube skipped (no YOUTUBE_API_KEY)")

    cid, secret = os.getenv("REDDIT_CLIENT_ID", "").strip(), os.getenv("REDDIT_CLIENT_SECRET", "").strip()
    if cid and secret:
        ua = os.getenv("REDDIT_USER_AGENT", "").strip() or "python:trend-scout:v1.0 (personal use)"
        try:
            got = sources.fetch_reddit(cid, secret, ua)
            cands += got
            statuses.append(f"✅ Reddit: {len(got)} posts")
        except Exception as e:
            statuses.append(f"❌ Reddit failed: {e}")
    else:
        statuses.append("⏭️ Reddit skipped (no REDDIT_CLIENT_ID / REDDIT_CLIENT_SECRET)")

    try:
        got = sources.fetch_wikipedia_top()
        cands += got
        statuses.append(f"✅ Wikipedia most-viewed: {len(got)} money matches")
    except Exception as e:
        statuses.append(f"❌ Wikipedia failed: {e}")

    try:
        got = sources.fetch_google_trends()
        cands += got
        statuses.append(f"✅ Google Trends: {len(got)} niche matches")
    except Exception as e:
        statuses.append(f"❌ Google Trends failed: {e}")

    return cands, statuses, yt


def main() -> int:
    ap = argparse.ArgumentParser(description="Daily trend report for your niches.")
    ap.add_argument("--demo", action="store_true", help="use sample data (no API keys needed)")
    ap.add_argument("--out", default="report.md", help="output file (default: report.md)")
    args = ap.parse_args()

    load_dotenv(ROOT / ".env")

    if args.demo:
        cands, statuses, yt = demo_candidates(), ["🧪 Demo mode: sample data"], None
        comp_fn = demo_competition
    else:
        cands, statuses, yt = gather()
        comp_fn = (lambda kws: sources.youtube_competition(yt, kws)) if yt else None

    topics = merge(cands)
    top, warnings = rank(topics, comp_fn)
    for t in top:
        add_hooks(t)

    md = render(top, statuses, warnings, demo=args.demo, quota_used=yt.units if yt else None)
    if not args.demo and os.getenv("YOUTUBE_API_KEY", "").strip():
        try:
            from trend_scout import competitors
            picks, notes = competitors.radar()
            md += "\n" + competitors.to_markdown(picks, notes)
        except Exception as e:
            md += f"\n_Competitor radar failed: {e}_\n"

    out = ROOT / args.out
    out.write_text(md, encoding="utf-8")
    if not args.demo:
        archive = ROOT / "reports" / f"{dt.date.today():%Y-%m-%d}.md"
        archive.parent.mkdir(exist_ok=True)
        archive.write_text(md, encoding="utf-8")

    print(f"Wrote {out} with {len(top)} topics.")
    for s in statuses + warnings:
        print("  " + s)
    return 0 if top else 1


if __name__ == "__main__":
    sys.exit(main())
