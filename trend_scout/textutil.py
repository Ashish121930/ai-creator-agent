"""Small text helpers: cleaning titles, keywords, niche matching."""
import html
import re

STOPWORDS = set("""
a about above after again against all am an and any are as at be because been before being
below between both but by can could did do does doing down during each few for from further
had has have having he her here hers him his how i if in into is it its itself just me more
most my no nor not now of off on once only or other our out over own same she should so some
such than that the their them then there these they this those through to too under until up
very was we were what when where which while who whom why will with you your yours youre
new video videos watch shorts short official full live today day week year years people
make makes made get gets got one two three way ways things thing really every ever still
til learned reddit oc us vs via says said why how what
""".split())

_TIL = re.compile(r"^(til|today i learned)\s*(that|about|of)?\s*[:,-]?\s*", re.I)


def clean_title(title: str) -> str:
    t = html.unescape(title or "")
    t = re.sub(r"#\w+", "", t)                         # hashtags
    t = re.sub(r"[\[\(【][^\]\)】]*[\]\)】]", "", t)    # [brackets] (parens)
    t = re.split(r"\s[|•]\s|\s\|\s?", t)[0]             # "Title | Channel"
    t = _TIL.sub("", t)
    t = re.sub(r"[^\w\s'’\-:,.!?$%&/]", "", t)          # emojis & symbols
    t = re.sub(r"\b[A-Z]{5,}\b", lambda m: m.group(0).capitalize(), t)  # SHOUTING -> Shouting (keeps NASA, IRS)
    t = re.sub(r"\s+", " ", t).strip(" -:|,.")
    if t:
        t = t[0].upper() + t[1:]
    return t


def short_topic(title: str, max_words: int = 12) -> str:
    words = title.split()
    if len(words) <= max_words:
        return title.rstrip(" .!?,:")
    return " ".join(words[:max_words]).rstrip(" .!?,:") + "…"


def tokens(text: str) -> list[str]:
    out, seen = [], set()
    for w in re.findall(r"[a-z0-9$&']+", text.lower()):
        w = w.strip("'")
        if len(w) > 2 and w not in STOPWORDS and w not in seen:
            seen.add(w)
            out.append(w)
    return out


def stem(w: str) -> str:
    """Very light stemming so 'rates'/'rate' and 'cuts'/'cut' match."""
    for suf in ("ing", "es", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3 and not w.endswith("ss"):
            return w[: -len(suf)]
    return w


def stems(text: str) -> set[str]:
    return {stem(w) for w in tokens(text)}


def similar(a: set, b: set) -> bool:
    """Same story? Either high overall overlap, or 3+ shared words covering half the shorter title."""
    if not a or not b:
        return False
    common = len(a & b)
    return jaccard(a, b) >= 0.45 or (common >= 3 and common / min(len(a), len(b)) >= 0.5)


def keywords(text: str, n: int = 5) -> list[str]:
    return tokens(text)[:n]


def jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def mostly_english(text: str) -> bool:
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return False
    return sum(c.isascii() for c in letters) / len(letters) >= 0.85


def classify(text: str, niches: dict, min_hits: int = 1) -> str | None:
    """Return the niche whose keywords match the text best, or None.
    min_hits: how many niche keywords must match (use 2 for general news feeds)."""
    text_l = text.lower()
    best, best_hits = None, min_hits - 1
    for niche, cfg in niches.items():
        hits = sum(1 for kw in cfg["keywords"]
                   if re.search(r"\b" + re.escape(kw) + (r"\b" if len(kw) <= 5 else ""), text_l))
        if hits > best_hits:
            best, best_hits = niche, hits
    return best


def fmt_num(n: float) -> str:
    n = float(n)
    for unit, div in (("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if abs(n) >= div:
            return f"{n / div:.1f}".rstrip("0").rstrip(".") + unit
    return str(int(n))
