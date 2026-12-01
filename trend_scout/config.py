"""
Trend Scout settings. Edit this file to change niches, subreddits, or scoring.
You do NOT need to touch any other file.
"""

REGION = "US"          # Country for YouTube + Google Trends
LANGUAGE = "en"

# ---------------------------------------------------------------------------
# Your niches. For each one:
#   youtube_queries : what to search on YouTube (each search costs 100 quota units)
#   subreddits      : where to look on Reddit
#   keywords        : words that mark a trending item as belonging to this niche
#                     (used to filter YouTube "Trending" and Google Trends)
# ---------------------------------------------------------------------------
NICHES = {
    "psychology": {
        "youtube_queries": ["psychology of", "why you can't focus", "self improvement science"],
        "subreddits": ["psychology", "socialskills", "selfimprovement", "productivity"],
        "keywords": [
            "psycholog", "brain", "mindset", "narciss", "anxiety", "depress", "habit",
            "behavior", "behaviour", "dopamine", "trauma", "personality", "adhd",
            "introvert", "extrovert", "manipulat", "body language", "attachment",
            "emotion", "mental health", "therapy", "therapist", "cognitive", "bias",
            "relationship", "motivation", "stress", "loneli", "procrastinat",
            "self-esteem", "confidence", "toxic", "gaslight", "memory", "sleep",
        ],
    },
    "facts": {
        "youtube_queries": ["how does it work explained", "why do we", "science explained"],
        "subreddits": ["todayilearned", "Damnthatsinteresting", "interestingasfuck", "science"],
        "keywords": [
            "fact", "did you know", "history", "historic", "science", "scientist",
            "space", "nasa", "planet", "asteroid", "comet", "ocean", "animal",
            "species", "world record", "mystery", "discover", "ancient", "fossil",
            "dinosaur", "archaeolog", "universe", "galaxy", "eclipse", "volcano",
            "earthquake", "oldest", "largest", "smallest", "rarest", "weird",
        ],
    },
    "finance": {
        "youtube_queries": ["personal finance", "money mistakes", "credit card debt"],
        "subreddits": ["personalfinance", "investing", "stocks", "Economics"],
        "keywords": [
            "stock", "market", "invest", "money", "finance", "financial", "economy",
            "economic", "inflation", "fed", "federal reserve", "interest rate",
            "mortgage", "tax", "irs", "salary", "paycheck", "401k", "401(k)", "ira",
            "retire", "crypto", "bitcoin", "dow", "s&p", "nasdaq", "recession",
            "credit", "debt", "loan", "budget", "earnings", "rent", "housing",
            "social security", "tariff", "savings", "wealth", "dividend", "bank",
            "jobs report", "unemployment", "price", "gold", "millionaire", "billionaire",
        ],
    },
}

# ---------------------------------------------------------------------------
# Fetching
# ---------------------------------------------------------------------------
YOUTUBE_LOOKBACK_HOURS = 48        # niche searches only look at videos this new
YOUTUBE_RESULTS_PER_QUERY = 15
YOUTUBE_TRENDING_CATEGORIES = [None, "27", "28", "25"]  # all, Education, Sci&Tech, News
REDDIT_POSTS_PER_SUB = 15

# ---------------------------------------------------------------------------
# Competition check (YouTube search per topic, 100 quota units each)
# Daily free quota is 10,000 units. Default run uses roughly 2,500.
# ---------------------------------------------------------------------------
COMPETITION_CHECKS = 18            # how many top candidates get a competition check
COMPETITION_LOOKBACK_DAYS = 7

# ---------------------------------------------------------------------------
# Scoring (weights should add up to 1.0)
# ---------------------------------------------------------------------------
WEIGHTS = {
    "growth": 0.55,            # how fast it is taking off
    "low_competition": 0.35,   # how few strong recent videos already cover it
    "multi_source": 0.10,      # bonus if several platforms show the same topic
}
TOP_N = 10
MIN_PER_NICHE = 2              # guarantee each niche gets at least this many (if available)

# ---------------------------------------------------------------------------
# Filters: skip videos that are not for a US English audience, or off-niche
# ---------------------------------------------------------------------------
# Videos whose audio language is set and is NOT one of these are skipped
ALLOWED_AUDIO_LANGS = ("en",)
# Titles/channels containing any of these words are skipped (lowercase)
BLOCK_WORDS = [
    "hindi", "india", "indian", "telugu", "tamil", "bangla", "urdu", "marathi",
    "zee", "awaaz", "nifty", "sensex", "rupee",
    "gta", "fortnite", "minecraft", "roblox", "free fire", "bgmi",
]
