"""Topic -> researched, fact-checked, judged script + shot list for The Detective Lex."""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

from .gemini import Gemini, GeminiError, parse_json

ROOT = Path(__file__).resolve().parent.parent
PASS_SCORE = 8.0
MAX_REWRITES = 2


def style_guide() -> str:
    return (ROOT / "prompts" / "channel.md").read_text(encoding="utf-8")


def topic_from_report(n: int) -> str:
    rep = ROOT / "report.md"
    if not rep.exists():
        raise SystemExit("No report.md yet. Run Trend Scout first, or give a topic.")
    picks = re.findall(r"^\d+\.\s+\S+\s+\*\*(.+?)\*\*", rep.read_text(encoding="utf-8"), re.M)
    if not picks:
        raise SystemExit("Could not read topics from report.md. Give a topic instead.")
    return picks[min(max(n, 1), len(picks)) - 1]


# ---------------------------------------------------------------------------
# Step 1: research with Google Search
# ---------------------------------------------------------------------------
RESEARCH_PROMPT = """You are the research desk for a YouTube channel. Starting point (may be a trending video title): "{topic}"

Turn it into ONE strong video idea that solves a real, current problem for a US adult audience, in the channel's style.
Use Google Search. Then write a research brief with these headings:

## Angle
The case title (curiosity + benefit, e.g. "Why You ... (And How to ...)"), and in 2 sentences the angle nobody else tells.
## Real problem
What people actually struggle with right now (cite where you saw it: forums, surveys, news).
## The trap
What most people believe or do that doesn't work, and why.
## Verified facts
8-12 bullet points. Each: the fact, the exact source (study authors/organization, year), and its URL. ONLY facts you found in search results. No invented numbers.
## Mechanism
How it really works, step by step, in plain words.
## Practical fixes
4-6 things a viewer can do, each tied to a fact above.
## Uncertain / debated
What science is not sure about (so the script stays honest).
## Visual ideas
6-10 physical metaphors that would make this easy to show in flat 2D drawings.
"""


def research(g: Gemini, topic: str) -> tuple[str, list[dict], bool]:
    try:
        text, sources = g.generate(RESEARCH_PROMPT.format(topic=topic), system=style_guide(),
                                   search=True, temperature=0.4)
        return text, sources, True
    except GeminiError as e:
        print("   Search-grounded research failed, falling back to model knowledge:\n  " + str(e)[:800])
        text, _ = g.generate(RESEARCH_PROMPT.format(topic=topic) +
                             "\n(Search is unavailable: write from knowledge and mark every fact 'VERIFY'.)",
                             system=style_guide(), temperature=0.4)
        return text, [], False


# ---------------------------------------------------------------------------
# Step 2: write the script (JSON)
# ---------------------------------------------------------------------------
SCRIPT_SCHEMA = """Return ONLY JSON with this shape:
{
  "case_title": "...",
  "title_options": ["3 YouTube titles, under 60 chars, curiosity + benefit"],
  "thumbnail_text": ["3 options, 2-4 words each"],
  "thumbnail_prompt": "flat 2D image prompt for the thumbnail (dark, red+yellow, one strong emotion)",
  "second_character": "who appears with Lex in this case and why",
  "est_minutes": 9,
  "beats": [
    {
      "part": "COLD OPEN | THE CASE | THE TRAP | EXHIBIT A | ... | RE-HOOK | THE VERDICT | CLOSE + CTA",
      "narration": "what Lex says (1-4 sentences, spoken American English)",
      "sources": ["source names this beat relies on, if any"],
      "scenes": [
        {"seconds": 3.5, "caption": "2-3 WORD LABEL", "image_prompt": "what to draw (subject, action, setting, emotion)", "camera": "slow zoom in | pan left | push in | shake | static | whip"}
      ]
    }
  ],
  "shorts": [
    {"hook": "first line of a 30-45s short", "lines": "the beats/lines from the long video to cut into this short"}
  ],
  "description": "YouTube description: 2-line summary, chapters with timestamps estimate, then 'Sources:' list with name + URL",
  "tags": ["10 tags"]
}
Rules: scene seconds of a beat should add up to roughly how long the narration takes to say (~2.6 words per second).
One scene every ~3-4 seconds. Image prompts describe ONLY content; the global style is added later.
"""

WRITE_PROMPT = """Write a {minutes}-minute video script for this case, using ONLY the facts in the research brief.
Case number: {case_no}

RESEARCH BRIEF:
{brief}

{extra}
{schema}"""


def write(g: Gemini, brief: str, minutes: int, case_no: str, extra: str = "") -> dict:
    text, _ = g.generate(WRITE_PROMPT.format(minutes=minutes, case_no=case_no, brief=brief,
                                             extra=extra, schema=SCRIPT_SCHEMA),
                         system=style_guide(), json_mode=True, temperature=0.9)
    return parse_json(text)


# ---------------------------------------------------------------------------
# Step 3: quality judge
# ---------------------------------------------------------------------------
JUDGE_PROMPT = """You are a strict YouTube script editor. Score this script against the channel style guide and the research brief.

Score each 0-10:
- hook: first 3 seconds make a US viewer stop scrolling
- value: solves a real problem with practical, non-obvious fixes
- accuracy: every claim is backed by the brief; no invented studies/numbers; honest about uncertainty
- originality: angle and structure feel fresh, not a generic listicle
- retention: re-hooks, open loops, pacing
- language: natural spoken American English, simple words
- policy: YouTube-safe; health/money disclaimer in narration if needed; Lex never acts as doctor/advisor
- visuals: scenes are clear, concrete, ~3-4s each, captions present

Return ONLY JSON: {{"scores": {{...}}, "overall": 0-10, "fixes": ["specific, actionable fixes, most important first"], "invented_claims": ["claims not supported by the brief"]}}

RESEARCH BRIEF:
{brief}

SCRIPT JSON:
{script}"""


def judge(g: Gemini, brief: str, script: dict) -> dict:
    text, _ = g.generate(JUDGE_PROMPT.format(brief=brief, script=json.dumps(script)[:60000]),
                         system=style_guide(), json_mode=True, temperature=0.2)
    return parse_json(text)


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------
STYLE_SUFFIX = ("flat 2D illustration, bold clean outlines, flat colors, simple shading, dark moody palette "
                "with red and yellow accents, no 3D, no anime, no photorealism, no text in image, 16:9")


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60] or "script"


def to_markdown(topic: str, s: dict, review: dict, sources: list[dict], searched: bool, model: str,
                rounds: int) -> str:
    L = [f"# 🕵️ {s.get('case_title', topic)}", ""]
    L.append(f"_Starting topic: {topic} · model: {model} · quality score: {review.get('overall', '?')}/10 "
             f"after {rounds} rewrite(s) · ~{s.get('est_minutes', '?')} min_")
    if not searched:
        L.append("\n> ⚠️ Google Search was not available — every fact is marked VERIFY. Check them before recording.")
    L.append("\n> ✅ Before recording: open each source link and confirm the numbers. AI can still make mistakes.\n")

    L.append("## Titles")
    L += [f"- {t}" for t in s.get("title_options", [])]
    L.append("\n## Thumbnail")
    L += [f"- **{t}**" for t in s.get("thumbnail_text", [])]
    if s.get("thumbnail_prompt"):
        L.append(f"\nPrompt: `{s['thumbnail_prompt']}, {STYLE_SUFFIX}`")
    if s.get("second_character"):
        L.append(f"\n**Second character:** {s['second_character']}")

    L.append("\n## Script (Lex voice — paste into ElevenLabs)\n")
    voice = []
    for b in s.get("beats", []):
        L.append(f"**[{b.get('part', '')}]** {b.get('narration', '')}\n")
        voice.append(b.get("narration", ""))

    L.append("## Scenes & image prompts\n")
    n, t = 0, 0.0
    for b in s.get("beats", []):
        L.append(f"### {b.get('part', '')}")
        for sc in b.get("scenes", []):
            n += 1
            sec = float(sc.get("seconds", 3.5) or 3.5)
            L.append(f"{n}. `{t:5.1f}s` **{sc.get('caption', '')}** · _{sc.get('camera', '')}_  \n"
                     f"   {sc.get('image_prompt', '')}, {STYLE_SUFFIX}")
            t += sec
        L.append("")

    if s.get("shorts"):
        L.append("## Shorts / Reels from this video")
        for i, sh in enumerate(s["shorts"], 1):
            L.append(f"{i}. **Hook:** {sh.get('hook', '')}  \n   {sh.get('lines', '')}")

    L.append("\n## YouTube description\n")
    L.append(s.get("description", ""))
    if s.get("tags"):
        L.append("\n**Tags:** " + ", ".join(s["tags"]))

    if sources:
        L.append("\n## Sources found by Google Search (check these)")
        seen = set()
        for src in sources:
            if src["uri"] in seen:
                continue
            seen.add(src["uri"])
            L.append(f"- [{src.get('title') or 'source'}]({src['uri']})")

    L.append("\n## Editor review")
    for k, v in (review.get("scores") or {}).items():
        L.append(f"- {k}: {v}/10")
    if review.get("invented_claims"):
        L.append("\n⚠️ **Claims to double-check:**")
        L += [f"- {c}" for c in review["invented_claims"]]
    if review.get("fixes"):
        L.append("\nRemaining notes:")
        L += [f"- {f}" for f in review["fixes"][:5]]
    return "\n".join(L) + "\n"


def run(topic: str, minutes: int = 9, case_no: str = "") -> Path:
    g = Gemini()
    print(f"Models to try: {', '.join(g.models[:10])}")
    print(f"1/3 Researching: {topic}")
    brief, sources, searched = research(g, topic)
    print(f"   {len(sources)} web sources · model {g.model}")

    print("2/3 Writing script")
    script = write(g, brief, minutes, case_no or "next")
    review: dict = {}
    rounds = 0
    for rounds in range(MAX_REWRITES + 1):
        print("3/3 Editor review" + (f" (rewrite {rounds})" if rounds else ""))
        review = judge(g, brief, script)
        score = float(review.get("overall", 0) or 0)
        print(f"   score {score}/10")
        if score >= PASS_SCORE and not review.get("invented_claims") or rounds == MAX_REWRITES:
            break
        fixes = "\n".join(f"- {f}" for f in review.get("fixes", []))
        bad = "\n".join(f"- REMOVE or fix: {c}" for c in review.get("invented_claims", []))
        prev = json.dumps(script)[:40000]
        script = write(g, brief, minutes, case_no or "next",
                       extra=f"Improve this previous draft:\n{prev}\n\nEditor fixes to apply:\n{fixes}\n{bad}")

    day = dt.date.today().isoformat()
    name = f"{day}-{slugify(script.get('case_title', topic))}"
    out_dir = ROOT / "scripts"
    out_dir.mkdir(exist_ok=True)
    md = out_dir / f"{name}.md"
    md.write_text(to_markdown(topic, script, review, sources, searched, g.model or "?", rounds), encoding="utf-8")
    shot = {"topic": topic, "style_suffix": STYLE_SUFFIX, "research_brief": brief, "sources": sources,
            "review": review, **script}
    (out_dir / f"{name}.json").write_text(json.dumps(shot, indent=2, ensure_ascii=False), encoding="utf-8")
    (ROOT / "latest_script.md").write_text(md.read_text(encoding="utf-8"), encoding="utf-8")
    if g.log:
        print("Notes:\n  " + "\n  ".join(g.log[-5:]))
    print(f"Done -> {md.relative_to(ROOT)}")
    return md
