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
    # Money channel (The Detective Lex): 4 money sub-niches for a US audience
    "markets": {
        "youtube_queries": ["stock market news", "nvidia stock", "ai stocks"],
        "subreddits": ["stocks", "investing", "StockMarket"],
        "keywords": [
            "stock", "stocks", "share price", "market", "nasdaq", "dow", "s&p", "earnings", "ipo",
            "nvidia", "tesla", "apple", "microsoft", "amazon", "google", "alphabet", "meta", "openai",
            "invest", "investor", "trading", "crypto", "bitcoin", "etf", "dividend", "valuation",
            "trillion", "billion", "bubble", "crash", "rally", "chip", "semiconductor",
        ],
    },
    "billionaires": {
        "youtube_queries": ["elon musk money", "billionaire net worth"],
        "subreddits": ["Entrepreneur"],
        "keywords": [
            "billionaire", "millionaire", "net worth", "richest", "wealth", "fortune",
            "elon musk", "musk", "bezos", "zuckerberg", "jensen huang", "buffett", "warren buffett",
            "bill gates", "sam altman", "ceo", "pay package", "salary", "rich",
        ],
    },
    "personal_finance": {
        "youtube_queries": ["personal finance", "credit card debt", "money mistakes"],
        "subreddits": ["personalfinance", "povertyfinance", "FinancialPlanning"],
        "keywords": [
            "debt", "credit card", "credit score", "loan", "student loan", "mortgage", "rent",
            "savings", "budget", "paycheck", "401k", "401(k)", "ira", "retire", "retirement",
            "tax", "irs", "refund", "social security", "insurance", "bank", "fees", "scam",
            "side hustle", "frugal", "emergency fund", "money",
        ],
    },
    "economy": {
        "youtube_queries": ["economy news", "fed interest rates"],
        "subreddits": ["Economics"],
        "keywords": [
            "economy", "economic", "inflation", "recession", "federal reserve", "fed", "interest rate",
            "rate cut", "tariff", "jobs report", "unemployment", "layoffs", "gdp", "prices",
            "housing market", "gas prices", "grocery prices", "minimum wage", "dollar", "gold",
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
    "cryptosystem", "live", "livestream", "gta", "fortnite", "minecraft", "roblox", "free fire", "bgmi",
    # war / geopolitics / not-US (not brand-safe, not our audience)
    "iran", "israel", "gaza", "ukraine", "russia", "war", "missile", "regime", "military",
    "australia", "australian", "canada", "canadian", "uk", "britain", "pakistan",
    # partisan rage-bait words (advertisers avoid these)
    "blasts", "slams", "destroys", "backfires", "erupts", "meltdown", "humiliates", "owned",
    "democrat", "democrats", "republican", "republicans", "maga", "liberal", "liberals",
]
