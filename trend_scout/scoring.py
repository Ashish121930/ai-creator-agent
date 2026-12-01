"""Merge duplicate topics, score growth vs competition, pick the top N."""
from __future__ import annotations

from dataclasses import dataclass, field

from . import config
from .sources import Candidate
from .textutil import keywords, similar, stems


@dataclass
class Topic:
    title: str
    niche: str
    items: list[Candidate] = field(default_factory=list)
    growth: float = 0.0
    competition: float | None = None   # None = not checked
    comp_detail: str = "not checked"
    score: float = 0.0
    hook: str = ""
    alt_hook: str = ""
    angle: str = ""

    @property
    def platforms(self) -> set[str]:
        return {c.family for c in self.items}

    @property
    def keywords(self) -> list[str]:
        return keywords(self.title, 5)


def merge(cands: list[Candidate]) -> list[Topic]:
    """Group near-duplicate titles (same story on several platforms) into one topic."""
    topics: list[Topic] = []
    toksets: list[set] = []
    for c in sorted(cands, key=lambda c: -c.velocity):
        ts = stems(c.title)
        for i, t in enumerate(topics):
            if t.niche == c.niche and similar(ts, toksets[i]):
                t.items.append(c)
                break
        else:
            topics.append(Topic(title=c.title, niche=c.niche, items=[c]))
            toksets.append(ts)
    return topics


def score_growth(topics: list[Topic]) -> None:
    """Growth = percentile rank of velocity within each source family (0..1)."""
    by_family: dict[str, list[Candidate]] = {}
    for t in topics:
        for c in t.items:
            by_family.setdefault(c.family, []).append(c)
    pct: dict[int, float] = {}
    for fam, cs in by_family.items():
        ranked = sorted(cs, key=lambda c: c.velocity)
        n = len(ranked)
        for i, c in enumerate(ranked):
            pct[id(c)] = (i + 1) / n
    for t in topics:
        t.growth = max(pct[id(c)] for c in t.items)


def _final(t: Topic) -> float:
    w = config.WEIGHTS
    comp = 0.5 if t.competition is None else t.competition
    multi = min((len(t.platforms) - 1) / 2, 1.0)
    return w["growth"] * t.growth + w["low_competition"] * (1 - comp) + w["multi_source"] * multi


def balanced_top(topics: list[Topic], n: int, min_per_niche: int) -> list[Topic]:
    ranked = sorted(topics, key=lambda t: -t.score)
    picked: list[Topic] = []
    for niche in config.NICHES:
        picked += [t for t in ranked if t.niche == niche][:min_per_niche]
    for t in ranked:
        if len(picked) >= n:
            break
        if t not in picked:
            picked.append(t)
    return sorted(picked[:n], key=lambda t: -t.score)


def rank(topics: list[Topic], competition_fn) -> tuple[list[Topic], list[str]]:
    """
    competition_fn(keywords) -> (competition 0..1, detail) or raises.
    Returns (top topics, warnings).
    """
    warnings: list[str] = []
    score_growth(topics)
    for t in topics:
        t.score = _final(t)

    # Only spend API quota checking competition on the most promising candidates
    shortlist = balanced_top(topics, config.COMPETITION_CHECKS,
                             max(config.MIN_PER_NICHE, config.COMPETITION_CHECKS // (3 * len(config.NICHES))))
    if competition_fn:
        for t in shortlist:
            if len(t.keywords) < 2:
                continue
            try:
                t.competition, t.comp_detail = competition_fn(t.keywords)
            except Exception as e:  # quota or network – keep going with neutral value
                warnings.append(f"Competition check stopped early: {e}")
                break
            t.score = _final(t)
    else:
        warnings.append("Competition not checked (no YouTube API key) — assumed medium for all topics.")

    return balanced_top(shortlist, config.TOP_N, config.MIN_PER_NICHE), warnings
