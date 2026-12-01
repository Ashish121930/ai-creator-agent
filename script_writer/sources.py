"""Free, keyless research sources: OpenAlex (250M+ research papers) and Wikipedia.
These give REAL studies with real links, so the script never has to invent a source."""
from __future__ import annotations

import email.utils
import xml.etree.ElementTree as ET

import requests

UA = {"User-Agent": "ai-creator-agent/1.0 (https://github.com/Ashish121930/ai-creator-agent)"}


def _abstract(inv: dict | None, limit: int = 900) -> str:
    if not inv:
        return ""
    pos = sorted((p, w) for w, ps in inv.items() for p in ps)
    return " ".join(w for _, w in pos)[:limit]


def openalex(query: str, n: int = 5) -> list[dict]:
    try:
        r = requests.get("https://api.openalex.org/works", headers=UA, timeout=30, params={
            "search": query, "per-page": n, "sort": "relevance_score:desc",
            "filter": "has_abstract:true,language:en,cited_by_count:>4,from_publication_date:2000-01-01,type:article|review",
        })
        r.raise_for_status()
    except Exception as e:
        print(f"   OpenAlex failed for '{query}': {e}")
        return []
    out = []
    for w in r.json().get("results", []):
        authors = [a["author"]["display_name"] for a in w.get("authorships", [])[:3] if a.get("author")]
        venue = ((w.get("primary_location") or {}).get("source") or {}).get("display_name", "")
        out.append({
            "kind": "study",
            "title": w.get("title") or "",
            "authors": ", ".join(authors) + (" et al." if len(w.get("authorships", [])) > 3 else ""),
            "year": w.get("publication_year"),
            "venue": venue,
            "cited_by": w.get("cited_by_count", 0),
            "url": w.get("doi") or w.get("id"),
            "text": _abstract(w.get("abstract_inverted_index")),
        })
    return out


def wikipedia(query: str, n: int = 2) -> list[dict]:
    try:
        r = requests.get("https://en.wikipedia.org/w/api.php", headers=UA, timeout=30, params={
            "action": "query", "list": "search", "srsearch": query, "srlimit": n, "format": "json"})
        titles = [h["title"] for h in r.json().get("query", {}).get("search", [])]
        if not titles:
            return []
        r = requests.get("https://en.wikipedia.org/w/api.php", headers=UA, timeout=30, params={
            "action": "query", "prop": "extracts", "exintro": 1, "explaintext": 1,
            "titles": "|".join(titles), "format": "json"})
        pages = r.json().get("query", {}).get("pages", {}).values()
    except Exception as e:
        print(f"   Wikipedia failed for '{query}': {e}")
        return []
    return [{"kind": "encyclopedia", "title": p.get("title", ""), "authors": "Wikipedia", "year": "",
             "venue": "Wikipedia", "cited_by": "",
             "url": "https://en.wikipedia.org/wiki/" + p.get("title", "").replace(" ", "_"),
             "text": (p.get("extract") or "")[:900]} for p in pages if p.get("extract")]


def google_news(query: str, n: int = 6, days: int = 14) -> list[dict]:
    """Recent US news headlines (public Google News RSS). Headline + outlet + date + link only."""
    try:
        r = requests.get("https://news.google.com/rss/search", headers=UA, timeout=30, params={
            "q": f"{query} when:{days}d", "hl": "en-US", "gl": "US", "ceid": "US:en"})
        r.raise_for_status()
        root = ET.fromstring(r.content)
    except Exception as e:
        print(f"   Google News failed for '{query}': {e}")
        return []
    out = []
    for it in list(root.iter("item"))[:n]:
        title = (it.findtext("title") or "").strip()
        outlet = (it.findtext("source") or "").strip()
        if outlet and title.endswith(" - " + outlet):
            title = title[: -len(" - " + outlet)]
        try:
            date = email.utils.parsedate_to_datetime(it.findtext("pubDate") or "").date().isoformat()
        except Exception:
            date = ""
        out.append({"kind": "news", "title": title, "authors": outlet or "news", "year": date,
                    "venue": outlet, "cited_by": "", "url": (it.findtext("link") or "").strip(),
                    "text": f"Headline ({date}, {outlet}): {title}"})
    return out


def gdelt_news(query: str, n: int = 6) -> list[dict]:
    """GDELT DOC API (free, no key): recent English-language news articles worldwide."""
    try:
        r = requests.get("https://api.gdeltproject.org/api/v2/doc/doc", headers=UA, timeout=30, params={
            "query": f"{query} sourcelang:english", "mode": "ArtList", "format": "json",
            "maxrecords": n, "timespan": "14d", "sort": "HybridRel"})
        arts = r.json().get("articles", [])
    except Exception as e:
        print(f"   GDELT failed for '{query}': {e}")
        return []
    out = []
    for a in arts:
        d = a.get("seendate", "")[:8]
        date = f"{d[:4]}-{d[4:6]}-{d[6:]}" if len(d) == 8 else ""
        out.append({"kind": "news", "title": a.get("title", ""), "authors": a.get("domain", "news"),
                    "year": date, "venue": a.get("domain", ""), "cited_by": "", "url": a.get("url", ""),
                    "text": f"Headline ({date}, {a.get('domain', '')}): {a.get('title', '')}"})
    return out


def gather(study_queries: list[str], wiki_queries: list[str], news_queries: list[str] | None = None) -> list[dict]:
    seen, out = set(), []
    for q in (news_queries or [])[:4]:
        found = google_news(q) or gdelt_news(q)
        for s in found:
            if s["url"] not in seen and s["title"]:
                seen.add(s["url"]); out.append(s)
    for q in study_queries[:6]:
        for s in openalex(q):
            if s["url"] not in seen and s["text"]:
                seen.add(s["url"]); out.append(s)
    for q in wiki_queries[:3]:
        for s in wikipedia(q):
            if s["url"] not in seen:
                seen.add(s["url"]); out.append(s)
    try:
        from .econdata import snapshot
        out += snapshot()
    except Exception as e:
        print(f"   official data skipped: {e}")
    for i, s in enumerate(out, 1):
        s["id"] = f"S{i}"
    return out


def as_text(sources: list[dict]) -> str:
    lines = []
    for s in sources:
        head = f"[{s['id']}] {s['title']} — {s['authors']} ({s['year']}), {s['venue']}"
        if s.get("cited_by"):
            head += f", cited {s['cited_by']}x"
        lines.append(f"{head}\nURL: {s['url']}\n{s['text']}\n")
    return "\n".join(lines)
