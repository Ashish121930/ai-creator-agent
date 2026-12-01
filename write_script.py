#!/usr/bin/env python3
"""
Script Writer — topic in, premium researched script out.

    python write_script.py --topic "why you wake up tired"
    python write_script.py --pick 2          # use topic #2 from today's report.md
    python write_script.py                   # use topic #1 from report.md
"""
import argparse
import sys

from scout import load_dotenv, ROOT
from script_writer.writer import run, topic_from_report


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", default="", help="your own topic or idea")
    ap.add_argument("--pick", type=int, default=1, help="topic number from report.md (if no --topic)")
    ap.add_argument("--minutes", type=int, default=9, help="video length in minutes (8+ allows mid-roll ads)")
    ap.add_argument("--case", default="", help="case number, e.g. 4")
    a = ap.parse_args()
    load_dotenv(ROOT / ".env")
    topic = a.topic.strip() or topic_from_report(a.pick)
    run(topic, a.minutes, a.case)
    return 0


if __name__ == "__main__":
    sys.exit(main())
