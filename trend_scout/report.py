"""Render the daily report as phone-friendly Markdown."""
from __future__ import annotations

import datetime as dt

from . import config
from .scoring import Topic

NICHE_EMOJI = {"markets": "📈", "billionaires": "🤑", "personal_finance": "💳", "economy": "🏦",
               "psychology": "🧠", "facts": "🤯", "finance": "💰"}


def _comp_label(t: Topic) -> str:
    if t.competition is None:
        return "Unknown"
    if t.competition < 0.33:
        return "🟢 Low"
    if t.competition < 0.66:
        return "🟡 Medium"
    return "🔴 High"


def _growth_label(g: float) -> str:
    return "🚀 Very high" if g >= 0.85 else "📈 High" if g >= 0.6 else "↗️ Moderate"


def render(topics: list[Topic], statuses: list[str], warnings: list[str],
           demo: bool = False, quota_used: int | None = None) -> str:
    now = dt.datetime.now(dt.timezone.utc)
    L: list[str] = []
    L.append(f"# 🔭 Trend Scout — {now:%a, %b %d %Y}")
    L.append("")
    if demo:
        L.append("> ⚠️ **DEMO DATA** — this report uses made-up sample data to show the format.")
        L.append("")
    L.append(f"_{config.REGION} audience · niches: {', '.join(config.NICHES)} · "
             f"generated {now:%H:%M} UTC_")
    L.append("")

    if not topics:
        L.append("**No trending topics found today.** Check the source status below.")
    else:
        L.append("## Top picks")
        L.append("")
        for i, t in enumerate(topics, 1):
            L.append(f"{i}. {NICHE_EMOJI.get(t.niche, '')} **{t.title}** — {round(t.score * 100)}/100")
        L.append("")
        L.append("---")
        for i, t in enumerate(topics, 1):
            L.append("")
            L.append(f"## {i}. {t.title}")
            L.append("")
            L.append(f"{NICHE_EMOJI.get(t.niche, '')} **{t.niche.replace('_', ' ').title()}** · "
                     f"**Score {round(t.score * 100)}/100**")
            L.append("")
            L.append(f"- **Growth:** {_growth_label(t.growth)}")
            L.append(f"- **Competition:** {_comp_label(t)} ({t.comp_detail})")
            if len(t.platforms) > 1:
                L.append(f"- **Seen on {len(t.platforms)} platforms** ✅")
            L.append("")
            L.append(f"🎣 **Hook:** “{t.hook}”")
            L.append("")
            L.append(f"🔁 **Alt hook:** “{t.alt_hook}”")
            L.append("")
            L.append(f"🎬 **Angle:** {t.angle}")
            L.append("")
            L.append("**Why it's trending:**")
            for c in sorted(t.items, key=lambda c: -c.velocity)[:3]:
                L.append(f"- [{c.source}]({c.url}) — {c.metric}")
            L.append("")
            L.append("---")

    L.append("")
    L.append("## Source status")
    L.append("")
    for s in statuses:
        L.append(f"- {s}")
    for w in warnings:
        L.append(f"- ⚠️ {w}")
    if quota_used is not None:
        L.append(f"- YouTube quota used: ~{quota_used:,} / 10,000 units")
    L.append("")
    L.append("<details><summary>How the score works</summary>")
    L.append("")
    w = config.WEIGHTS
    L.append(f"- **Growth ({int(w['growth'] * 100)}%)** — views/upvotes/searches per hour, "
             "ranked against everything else found today on the same platform.")
    L.append(f"- **Low competition ({int(w['low_competition'] * 100)}%)** — how many similar YouTube "
             f"videos were posted in the last {config.COMPETITION_LOOKBACK_DAYS} days and how many views they got. "
             "Fewer/weaker = better for you.")
    L.append(f"- **Multi-platform bonus ({int(w['multi_source'] * 100)}%)** — same topic trending on 2+ platforms.")
    L.append("")
    L.append("</details>")
    L.append("")
    return "\n".join(L)
