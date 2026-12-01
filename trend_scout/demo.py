"""Fake sample data so you can preview the report with no API keys: python scout.py --demo"""
import hashlib

from .sources import Candidate

_SAMPLE = [
    # (title, niche, source, family, velocity, metric)
    ("Why your brain remembers embarrassing moments for years", "psychology", 'YouTube search "psychology facts"', "youtube", 41000, "820K views in 20h"),
    ("The spotlight effect: nobody is watching you as much as you think", "psychology", "Reddit r/socialskills", "reddit", 310, "4.1K upvotes, 600 comments in 15h"),
    ("Study finds loneliness affects health as much as smoking", "psychology", "Reddit r/psychology", "reddit", 260, "3.3K upvotes, 410 comments in 14h"),
    ("Loneliness as harmful as smoking, new study says", "psychology", 'YouTube search "human behavior explained"', "youtube", 9000, "190K views in 21h"),
    ("Dark psychology tricks people use to control conversations", "psychology", 'YouTube search "dark psychology"', "youtube", 15000, "300K views in 20h"),
    ("Why procrastination is an emotion problem, not a time problem", "psychology", "Reddit r/productivity", "reddit", 140, "1.9K upvotes, 220 comments in 16h"),
    ("Octopuses have three hearts and blue blood", "facts", "Reddit r/todayilearned", "reddit", 900, "18K upvotes, 1.1K comments in 20h"),
    ("NASA confirms asteroid will pass closer than the Moon this weekend", "facts", "Google Trends", "trends", 25000, '"asteroid" — 200K+ US searches, trending for 8h'),
    ("Asteroid passing closer than the Moon this weekend explained", "facts", 'YouTube search "mind blowing facts"', "youtube", 22000, "440K views in 20h"),
    ("Ancient Roman concrete heals its own cracks — scientists finally know why", "facts", "Reddit r/Damnthatsinteresting", "reddit", 520, "9.8K upvotes, 700 comments in 19h"),
    ("The Great Emu War: when Australia lost to birds", "facts", 'YouTube search "history facts"', "youtube", 6000, "130K views in 22h"),
    ("Honey found in Egyptian tombs is still edible after 3,000 years", "facts", "Reddit r/interestingasfuck", "reddit", 380, "7.2K upvotes, 300 comments in 20h"),
    ("Fed cuts interest rates again — what it means for mortgages", "finance", "Google Trends", "trends", 50000, '"fed rate cut" — 500K+ US searches, trending for 10h'),
    ("Fed rate cut explained: mortgages, savings and credit cards", "finance", 'YouTube search "stock market news"', "youtube", 30000, "610K views in 20h"),
    ("New 401k contribution limits for 2027 announced", "finance", "Reddit r/personalfinance", "reddit", 420, "6.5K upvotes, 900 comments in 18h"),
    ("Nvidia earnings beat expectations, stock jumps after hours", "finance", "Reddit r/stocks", "reddit", 350, "5.1K upvotes, 1.2K comments in 17h"),
    ("How the 50/30/20 budget actually works on a $50K salary", "finance", 'YouTube search "money tips"', "youtube", 7000, "150K views in 21h"),
    ("Holiday credit card debt hits record high", "finance", "YouTube Trending", "youtube", 18000, "390K views in 22h"),
]


def demo_candidates() -> list[Candidate]:
    return [Candidate(title=t, niche=n, source=s, family=f, url="https://example.com",
                      metric=m, velocity=v) for t, n, s, f, v, m in _SAMPLE]


def demo_competition(kws: list[str]) -> tuple[float, str]:
    h = int(hashlib.md5(" ".join(kws).encode()).hexdigest(), 16)
    n = h % 18
    comp = min(n / 15, 1) * 0.6 + (h % 7) / 7 * 0.4
    return comp, f"{n} similar video{'' if n == 1 else 's'} in last 7d"
