"""Topic -> researched (real sources), judged script + shot list for The Detective Lex."""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

from . import sources
from .gemini import Gemini, parse_json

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
# Step 1: plan the case, then research with FREE real sources (OpenAlex + Wikipedia)
# ---------------------------------------------------------------------------
PLAN_PROMPT = """Starting point (may be a trending video title): "{topic}"
Turn it into ONE strong video idea that solves a real, current problem for a US adult audience, in the channel's style.
Return ONLY JSON:
{{"case_title": "Why You ... (And How to ...)",
  "angle": "2 sentences: the angle nobody else tells",
  "news_queries": ["3-4 short news search queries (2-5 words) for the latest US news on this (companies, people, numbers)"],
  "study_queries": ["3-5 short academic search queries (3-6 words) for research on the money behavior/mechanism behind it"],
  "wiki_queries": ["2-3 Wikipedia search terms for the background mechanism or history"]}}"""

BRIEF_PROMPT = """Case idea: {plan}

Today's date: {today}.
Below are REAL sources: recent news HEADLINES (with outlet and date), research papers and Wikipedia. Write a research brief using ONLY these sources.
News items are headlines only: use them for what happened and when, and say "according to <outlet>, <date>". Do not add numbers that are not in the source text.
Cite every fact as [S#]. If no source supports something, leave it out. Never invent numbers, studies or quotes.
Ignore sources that are off-topic.

## Angle
## Real problem (who struggles with this and how it shows up in daily life)
## The trap (what most people believe or do that doesn't work)
## Verified facts (8-12 bullets: fact in plain words + who found it, year + [S#])
## Mechanism (step by step, plain words)
## Practical fixes (4-6, each tied to [S#])
## Uncertain / debated
## Visual ideas (6-10 physical metaphors for flat 2D drawings)

SOURCES:
{sources}"""


def research(g: Gemini, topic: str) -> tuple[str, list[dict], dict]:
    plan = parse_json(g.generate(PLAN_PROMPT.format(topic=topic), system=style_guide(),
                                 json_mode=True, temperature=0.7))
    print(f"   case idea: {plan.get('case_title')}", flush=True)
    srcs = sources.gather(plan.get("study_queries", []), plan.get("wiki_queries", []), plan.get("news_queries", []))
    print(f"   found {len(srcs)} real sources", flush=True)
    if not srcs:
        raise SystemExit("No sources found for this topic. Try a clearer topic.")
    brief = g.generate(BRIEF_PROMPT.format(plan=json.dumps(plan), sources=sources.as_text(srcs), today=dt.date.today().isoformat()),
                       system=style_guide(), temperature=0.3)
    brief += "\n\nSOURCE LIST:\n" + "\n".join(
        f"[{s['id']}] {s['title']} — {s['authors']} ({s['year']}) {s['url']}" for s in srcs)
    return brief, srcs, plan


# ---------------------------------------------------------------------------
# Step 2: write the script (JSON)
# ---------------------------------------------------------------------------
SCRIPT_SCHEMA = """Return ONLY JSON with this shape:
{
  "case_title": "...",
  "title_options": ["3 YouTube titles, under 60 chars, curiosity + benefit"],
  "thumbnail_text": ["3 options, 2-4 words each"],
  "thumbnail_prompt": "image prompt for the thumbnail (one strong emotion, contrast)",
  "second_character": "who appears with Lex in this case and why",
  "est_minutes": 9,
  "beats": [
    {
      "part": "COLD OPEN | THE CASE | THE TRAP | EXHIBIT A | ... | RE-HOOK | THE VERDICT | CLOSE + CTA",
      "narration": "what Lex says (1-4 sentences, spoken American English)",
      "sources": ["[S#] ids this beat relies on"],
      "scenes": [
        {"seconds": 3.5, "caption": "2-3 WORD LABEL", "image_prompt": "what to draw: subject, action, setting, emotion, and time of day/lighting (daylight for hope/solutions/everyday life, night/lamp light for problems/mystery)", "camera": "slow zoom in | pan left | push in | shake | static | whip"}
      ]
    }
  ],
  "shorts": [
    {"hook": "first line of a 30-45s short", "lines": "which lines from the long video to cut into this short"}
  ],
  "description": "YouTube description: 2-line summary + chapter list with estimated timestamps (sources are added automatically)",
  "tags": ["10 tags"]
}
Rules: the scene seconds in a beat add up to how long its narration takes to say (~2.6 words per second).
One scene every ~3-4 seconds. Image prompts describe ONLY content; the global art style is added later.
"""

WRITE_PROMPT = """Write a {minutes}-minute video script for this case.
LENGTH IS CRITICAL: the narration must total AT LEAST {words} spoken words (about 20-30 beats). A short script fails.
Fill the time with value, not padding: 4-6 exhibits, each with a mini-story of the second character, the mechanism, the named study, an everyday example and a "try it right now" moment.
Use ONLY facts from the research brief. When Lex mentions research, name it naturally ("a 2019 study from ...").
Case number: {case_no}

RESEARCH BRIEF:
{brief}

{extra}
{schema}"""


def write(g: Gemini, brief: str, minutes: int, case_no: str, extra: str = "") -> dict:
    text = g.generate(WRITE_PROMPT.format(minutes=minutes, words=minutes * 150, case_no=case_no, brief=brief,
                                          extra=extra, schema=SCRIPT_SCHEMA),
                      system=style_guide(), json_mode=True, temperature=0.9)
    return parse_json(text)


# ---------------------------------------------------------------------------
# Step 3: strict editor
# ---------------------------------------------------------------------------
JUDGE_PROMPT = """You are a strict YouTube script editor. Score this script against the channel style guide and the research brief.

Score each 0-10:
- hook: first 3 seconds make a US viewer stop scrolling
- value: solves a real problem with practical, non-obvious fixes
- accuracy: every claim is backed by the brief; no invented studies or numbers; honest about uncertainty
- originality: fresh angle and structure, not a generic listicle or a template; Lex never presented as a human expert or advisor
- retention: re-hooks, open loops, pacing
- language: natural spoken American English, simple words
- policy: YouTube-safe; health/money disclaimer in the narration when needed; Lex never acts as a doctor or advisor. Score 0-4 if ANY line tells viewers to borrow, take a loan, use leverage, buy/sell an asset, or copy a risky strategy — list such lines in invented_claims so they are removed
- visuals: scenes are clear, concrete, ~3-4s each, captions present
- length: spoken words close to the target ({words})

Return ONLY JSON: {{"scores": {{...}}, "overall": 0-10, "word_count": 0, "fixes": ["specific, actionable fixes, most important first"], "invented_claims": ["claims not supported by the brief"]}}

RESEARCH BRIEF:
{brief}

SCRIPT JSON:
{script}"""


def judge(g: Gemini, brief: str, script: dict, minutes: int) -> dict:
    text = g.generate(JUDGE_PROMPT.format(brief=brief, script=json.dumps(script)[:60000], words=minutes * 150),
                      system=style_guide(), json_mode=True, temperature=0.2)
    return parse_json(text)


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------
STYLE_SUFFIX = ("detailed 2D comic illustration, bold black outlines, rich colors with red, orange and yellow accents, "
                "main subject clearly lit, no 3D, no anime, no photorealism, no text in image, 16:9")


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60] or "script"


def to_markdown(topic: str, s: dict, review: dict, srcs: list[dict], model: str, rounds: int) -> str:
    words = sum(len(b.get("narration", "").split()) for b in s.get("beats", []))
    L = [f"# 🕵️ {s.get('case_title', topic)}", ""]
    L.append(f"_Starting topic: {topic} · model: {model} · editor score: {review.get('overall', '?')}/10 "
             f"after {rounds} rewrite(s) · {words} words ≈ {words / 150:.1f} min_")
    L.append("\n> ✅ Before recording: open the ✅ used sources and confirm each number. AI can still make mistakes.\n")

    L.append("## Titles")
    L += [f"- {t}" for t in s.get("title_options", [])]
    L.append("\n## Thumbnail")
    L += [f"- **{t}**" for t in s.get("thumbnail_text", [])]
    if s.get("thumbnail_prompt"):
        L.append(f"\nPrompt: `{s['thumbnail_prompt']}, {STYLE_SUFFIX}`")
    if s.get("second_character"):
        L.append(f"\n**Second character:** {s['second_character']}")

    L.append("\n## Script (Lex voice — paste into ElevenLabs)\n")
    for b in s.get("beats", []):
        L.append(f"**[{b.get('part', '')}]** {b.get('narration', '')}\n")

    L.append("## Scenes & image prompts\n")
    n, t = 0, 0.0
    for b in s.get("beats", []):
        L.append(f"### {b.get('part', '')}")
        for sc in b.get("scenes", []):
            n += 1
            try:
                sec = float(sc.get("seconds", 3.5) or 3.5)
            except (TypeError, ValueError):
                sec = 3.5
            L.append(f"{n}. `{t:5.1f}s` **{sc.get('caption', '')}** · _{sc.get('camera', '')}_  \n"
                     f"   {sc.get('image_prompt', '')}, {STYLE_SUFFIX}")
            t += sec
        L.append("")

    if s.get("shorts"):
        L.append("## Shorts / Reels from this video")
        for i, sh in enumerate(s["shorts"], 1):
            L.append(f"{i}. **Hook:** {sh.get('hook', '')}  \n   {sh.get('lines', '')}")

    used = {i for b in s.get("beats", []) for x in b.get("sources", []) for i in re.findall(r"S\d+", str(x))}
    L.append("\n## YouTube description\n")
    L.append(s.get("description", ""))
    L.append("\nSources:")
    L += [f"{src['title']} ({src['year']}) — {src['url']}" for src in srcs if src["id"] in used]
    if s.get("tags"):
        L.append("\n**Tags:** " + ", ".join(s["tags"]))

    if srcs:
        L.append("\n## All sources found (real papers/pages)")
        for src in srcs:
            mark = "✅ used" if src["id"] in used else "·"
            L.append(f"- {mark} [{src['id']}] [{src['title']}]({src['url']}) — {src['authors']} {src['year']}")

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
    print(f"Models (in order): {', '.join(g.models[:8])}", flush=True)
    print(f"1/3 Research: {topic}", flush=True)
    brief, srcs, plan = research(g, topic)

    print("2/3 Writing script", flush=True)
    script = write(g, brief, minutes, case_no or "next")
    review: dict = {}
    rounds = 0
    best = None  # (rank, script, review, round)
    for rounds in range(MAX_REWRITES + 1):
        print("3/3 Editor review" + (f" (after rewrite {rounds})" if rounds else ""), flush=True)
        review = judge(g, brief, script, minutes)
        score = float(review.get("overall", 0) or 0)
        words = sum(len(b.get("narration", "").split()) for b in script.get("beats", []))
        target = minutes * 150
        print(f"   score {score}/10 · {words} words (target {target})", flush=True)
        long_enough = words >= 0.85 * target
        too_long = words > 1.35 * target
        rank = (long_enough and not too_long, not review.get("invented_claims"), score)
        if best is None or rank > best[0]:
            best = (rank, script, review, rounds)
        good = score >= PASS_SCORE and not review.get("invented_claims") and long_enough and not too_long
        if good or rounds == MAX_REWRITES:
            break
        fixes = "\n".join(f"- {f}" for f in review.get("fixes", []))
        if not long_enough:
            fixes = (f"- TOO SHORT: only {words} words. Rewrite the FULL script to at least {target} words: "
                     f"add exhibits, second-character mini-stories, examples and try-it-now moments, "
                     f"all backed by the brief.\n") + fixes
        bad = "\n".join(f"- REMOVE or fix: {c}" for c in review.get("invented_claims", []))
        if too_long:
            fixes = f"- TOO LONG: {words} words. Tighten to about {target} words without losing facts or fixes.\n" + fixes
        prev = json.dumps(script)[:40000]
        script = write(g, brief, minutes, case_no or "next",
                       extra=f"Improve this previous draft:\n{prev}\n\nEditor fixes to apply:\n{fixes}\n{bad}")

    _, script, review, rounds = best
    day = dt.date.today().isoformat()
    name = f"{day}-{slugify(script.get('case_title', topic))}"
    out_dir = ROOT / "scripts"
    out_dir.mkdir(exist_ok=True)
    md_text = to_markdown(topic, script, review, srcs, g.model or "?", rounds)
    md = out_dir / f"{name}.md"
    md.write_text(md_text, encoding="utf-8")
    shot = {"topic": topic, "plan": plan, "style_suffix": STYLE_SUFFIX, "research_brief": brief,
            "sources": srcs, "review": review, **script}
    (out_dir / f"{name}.json").write_text(json.dumps(shot, indent=2, ensure_ascii=False), encoding="utf-8")
    (ROOT / "latest_script.md").write_text(md_text, encoding="utf-8")
    print(f"Done -> {md.relative_to(ROOT)}", flush=True)
    return md
