"""
Data sources. All are free & official:
  - YouTube Data API v3 (API key)
  - Reddit API (OAuth "script" app, application-only token)
  - Google Trends "Trending now" RSS feed (public, no key)
"""
from __future__ import annotations

import datetime as dt
import email.utils
import math
import re
import statistics
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from urllib.parse import quote_plus

import requests

from . import config
from .textutil import classify, clean_title, fmt_num, mostly_english, tokens

TIMEOUT = 20


def now_utc() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def hours_since(ts: dt.datetime) -> float:
    return max((now_utc() - ts).total_seconds() / 3600, 1.0)


def _request(method: str, url: str, **kw) -> requests.Response:
    last_exc = None
    for attempt in range(3):
        try:
            r = requests.request(method, url, timeout=TIMEOUT, **kw)
            if r.status_code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            return r
        except requests.RequestException as e:
            last_exc = e
            time.sleep(2 * (attempt + 1))
    raise last_exc  # type: ignore[misc]


@dataclass
class Candidate:
    title: str            # cleaned, human-readable
    niche: str
    source: str           # e.g. "YouTube Trending", "Reddit r/stocks", "Google Trends"
    family: str           # "youtube" | "reddit" | "trends"  (growth is ranked within family)
    url: str
    metric: str           # human-readable evidence, e.g. "1.2M views in 20h"
    velocity: float       # raw growth signal (per hour)
    extra: dict = field(default_factory=dict)


# ---------------------------------------------------------------------------
# YouTube
# ---------------------------------------------------------------------------
class QuotaExceeded(Exception):
    pass


class YouTube:
    BASE = "https://www.googleapis.com/youtube/v3/"

    def __init__(self, api_key: str):
        self.key = api_key
        self.units = 0
        self.quota_exhausted = False

    def _call(self, endpoint: str, cost: int, **params) -> dict:
        if self.quota_exhausted:
            raise QuotaExceeded("YouTube daily quota used up")
        params["key"] = self.key
        r = _request("GET", self.BASE + endpoint, params=params)
        self.units += cost
        if r.status_code == 403 and "quota" in r.text.lower():
            self.quota_exhausted = True
            raise QuotaExceeded("YouTube daily quota used up")
        if r.status_code >= 400:
            try:
                msg = r.json()["error"]["message"]
            except Exception:
                msg = r.text[:200]
            raise RuntimeError(f"YouTube {endpoint} HTTP {r.status_code}: {msg}")
        return r.json()

    def most_popular(self, category: str | None) -> list[dict]:
        params = dict(part="snippet,statistics", chart="mostPopular",
                      regionCode=config.REGION, maxResults=50)
        if category:
            params["videoCategoryId"] = category
        return self._call("videos", 1, **params).get("items", [])

    def search_ids(self, q: str, published_after: dt.datetime, max_results: int,
                   order: str = "viewCount") -> list[str]:
        data = self._call(
            "search", 100, part="snippet", q=q, type="video", order=order,
            regionCode=config.REGION, relevanceLanguage=config.LANGUAGE,
            publishedAfter=published_after.strftime("%Y-%m-%dT%H:%M:%SZ"),
            maxResults=max_results,
        )
        return [it["id"]["videoId"] for it in data.get("items", []) if it.get("id", {}).get("videoId")]

    def videos(self, ids: list[str]) -> list[dict]:
        out = []
        for i in range(0, len(ids), 50):
            chunk = ids[i:i + 50]
            if chunk:
                out += self._call("videos", 1, part="snippet,statistics",
                                  id=",".join(chunk)).get("items", [])
        return out


def _parse_iso(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def _blocked(text: str) -> bool:
    t = text.lower()
    return any(re.search(r"\b" + re.escape(w) + r"\b", t) for w in config.BLOCK_WORDS)


def _video_to_candidate(v: dict, niche: str, source: str) -> Candidate | None:
    sn, st = v.get("snippet", {}), v.get("statistics", {})
    raw = sn.get("title", "")
    if not mostly_english(raw):
        return None
    lang = (sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or "").lower()
    if lang and not lang.startswith(config.ALLOWED_AUDIO_LANGS):
        return None
    if _blocked(raw + " " + sn.get("channelTitle", "")):
        return None
    title = clean_title(raw)
    if len(tokens(title)) < 2:
        return None
    views = int(st.get("viewCount", 0) or 0)
    hrs = hours_since(_parse_iso(sn["publishedAt"]))
    return Candidate(
        title=title, niche=niche, source=source, family="youtube",
        url=f"https://www.youtube.com/watch?v={v['id']}",
        metric=f"{fmt_num(views)} views in {int(hrs)}h ({sn.get('channelTitle', '')})",
        velocity=views / hrs,
        extra={"views": views, "hours": hrs},
    )


def fetch_youtube(yt: YouTube) -> list[Candidate]:
    cands: list[Candidate] = []
    seen: set[str] = set()

    # 1) Trending ("most popular") in the US, filtered to your niches
    for cat in config.YOUTUBE_TRENDING_CATEGORIES:
        try:
            items = yt.most_popular(cat)
        except QuotaExceeded:
            raise
        except Exception:
            continue  # some categories have no chart in some regions
        for v in items:
            if v["id"] in seen:
                continue
            text = v["snippet"].get("title", "") + " " + " ".join(v["snippet"].get("tags", [])[:15])
            niche = classify(text, config.NICHES, min_hits=2)
            if not niche:
                continue
            c = _video_to_candidate(v, niche, "YouTube Trending")
            if c:
                seen.add(v["id"])
                cands.append(c)

    # 2) Niche searches: newest videos getting the most views
    after = now_utc() - dt.timedelta(hours=config.YOUTUBE_LOOKBACK_HOURS)
    for niche, ncfg in config.NICHES.items():
        for q in ncfg["youtube_queries"]:
            ids = [i for i in yt.search_ids(q, after, config.YOUTUBE_RESULTS_PER_QUERY) if i not in seen]
            for v in yt.videos(ids):
                # trust the title over the search query if it clearly fits another niche
                real_niche = classify(v["snippet"].get("title", ""), config.NICHES) or niche
                c = _video_to_candidate(v, real_niche, f'YouTube search "{q}"')
                if c:
                    seen.add(v["id"])
                    cands.append(c)
    return cands


def youtube_competition(yt: YouTube, kws: list[str]) -> tuple[float, str]:
    """
    How crowded is this topic on YouTube right now?
    Searches the topic's keywords over the last N days and counts videos whose
    titles closely match, plus how many views those videos have.
    Returns (competition 0..1, human-readable detail).
    """
    q = " ".join(kws[:5])
    after = now_utc() - dt.timedelta(days=config.COMPETITION_LOOKBACK_DAYS)
    ids = yt.search_ids(q, after, 25, order="relevance")
    vids = yt.videos(ids)
    kwset = set(kws[:5])
    need = max(2, math.ceil(len(kwset) / 2))
    direct = [v for v in vids if len(kwset & set(tokens(v["snippet"]["title"]))) >= need]
    pool = direct or vids[:5]
    views = [int(v.get("statistics", {}).get("viewCount", 0) or 0) for v in pool]
    med = statistics.median(views) if views else 0
    crowd = min(len(direct) / 15, 1.0)                         # 15+ similar videos = saturated
    strength = min(max(math.log10(med + 1) - 3, 0) / 3, 1.0)   # 1K views -> 0, 1M+ -> 1
    comp = 0.6 * crowd + 0.4 * strength
    detail = f"{len(direct)} similar video{'' if len(direct) == 1 else 's'} in last {config.COMPETITION_LOOKBACK_DAYS}d"
    if views:
        detail += f", median {fmt_num(med)} views"
    return comp, detail


# ---------------------------------------------------------------------------
# Reddit
# ---------------------------------------------------------------------------
def fetch_reddit(client_id: str, client_secret: str, user_agent: str) -> list[Candidate]:
    tok = _request(
        "POST", "https://www.reddit.com/api/v1/access_token",
        auth=(client_id, client_secret), data={"grant_type": "client_credentials"},
        headers={"User-Agent": user_agent},
    )
    if tok.status_code != 200 or "access_token" not in tok.text:
        raise RuntimeError(f"Reddit login failed (HTTP {tok.status_code}). Check REDDIT_CLIENT_ID / SECRET.")
    headers = {"Authorization": f"bearer {tok.json()['access_token']}", "User-Agent": user_agent}

    cands: list[Candidate] = []
    for niche, ncfg in config.NICHES.items():
        for sub in ncfg["subreddits"]:
            r = _request("GET", f"https://oauth.reddit.com/r/{sub}/top",
                         params={"t": "day", "limit": config.REDDIT_POSTS_PER_SUB, "raw_json": 1},
                         headers=headers)
            if r.status_code != 200:
                continue
            for child in r.json().get("data", {}).get("children", []):
                d = child.get("data", {})
                if d.get("stickied") or d.get("over_18"):
                    continue
                title = clean_title(d.get("title", ""))
                if len(tokens(title)) < 3 or not mostly_english(title) or _blocked(title):
                    continue
                created = dt.datetime.fromtimestamp(d.get("created_utc", 0), dt.timezone.utc)
                hrs = hours_since(created)
                score, comments = d.get("score", 0), d.get("num_comments", 0)
                cands.append(Candidate(
                    title=title, niche=niche, source=f"Reddit r/{sub}", family="reddit",
                    url="https://www.reddit.com" + d.get("permalink", ""),
                    metric=f"{fmt_num(score)} upvotes, {fmt_num(comments)} comments in {int(hrs)}h",
                    velocity=(score + 2 * comments) / hrs,
                ))
            time.sleep(0.7)  # stay well under Reddit's free rate limit
    return cands


# ---------------------------------------------------------------------------
# Google Trends (official public RSS feed of "Trending now")
# ---------------------------------------------------------------------------
def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _parse_traffic(s: str) -> int:
    s = (s or "").replace(",", "").replace("+", "").strip().upper()
    m = re.match(r"([\d.]+)\s*([KM]?)", s)
    if not m:
        return 0
    return int(float(m.group(1)) * {"": 1, "K": 1_000, "M": 1_000_000}[m.group(2)])


def fetch_google_trends() -> list[Candidate]:
    r = _request("GET", "https://trends.google.com/trending/rss", params={"geo": config.REGION},
                 headers={"User-Agent": "trend-scout/1.0"})
    r.raise_for_status()
    root = ET.fromstring(r.content)
    cands: list[Candidate] = []
    for item in root.iter("item"):
        fields: dict[str, str] = {}
        news: list[tuple[str, str]] = []
        for child in item:
            name = _local(child.tag)
            if name == "news_item":
                nt = nu = ""
                for sub in child:
                    if _local(sub.tag) == "news_item_title":
                        nt = sub.text or ""
                    elif _local(sub.tag) == "news_item_url":
                        nu = sub.text or ""
                if nt:
                    news.append((clean_title(nt), nu))
            else:
                fields[name] = (child.text or "").strip()
        query = fields.get("title", "")
        if not query:
            continue
        niche = classify(query + " " + " ".join(n for n, _ in news), config.NICHES, min_hits=2)
        if not niche:
            continue
        traffic = _parse_traffic(fields.get("approx_traffic", ""))
        try:
            pub = email.utils.parsedate_to_datetime(fields.get("pubDate", ""))
            hrs = hours_since(pub)
        except Exception:
            hrs = 12.0
        headline = news[0][0] if news else query
        url = news[0][1] if news and news[0][1] else \
            f"https://trends.google.com/trends/explore?geo={config.REGION}&q={quote_plus(query)}"
        cands.append(Candidate(
            title=headline, niche=niche, source="Google Trends", family="trends", url=url,
            metric=f'"{query}" — {fmt_num(traffic)}+ US searches, trending for {int(hrs)}h',
            velocity=traffic / hrs, extra={"query": query},
        ))
    return cands


# ---------------------------------------------------------------------------
# Wikipedia most-viewed articles (official Wikimedia API, no key)
# ---------------------------------------------------------------------------
def fetch_wikipedia_top() -> list[Candidate]:
    day = now_utc() - dt.timedelta(days=1)
    url = (f"https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia.org/all-access/"
           f"{day:%Y/%m/%d}")
    r = _request("GET", url, headers={"User-Agent": "trend-scout/1.0 (github.com/Ashish121930/ai-creator-agent)"})
    r.raise_for_status()
    arts = r.json()["items"][0]["articles"][:300]
    cands = []
    for a in arts:
        title = a["article"].replace("_", " ")
        if title.startswith(("Special:", "Main Page", "Wikipedia:", "File:", "Portal:")):
            continue
        niche = classify(title, config.NICHES)
        if not niche or _blocked(title):
            continue
        cands.append(Candidate(
            title=title, niche=niche, source="Wikipedia most-viewed", family="wiki",
            url="https://en.wikipedia.org/wiki/" + a["article"],
            metric=f"{fmt_num(a['views'])} Wikipedia views yesterday (#{a['rank']})",
            velocity=a["views"] / 24,
        ))
    return cands
