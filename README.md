# 🤖 AI Creator Agent

**Part 1: Trend Scout** — daily trending topics (runs every morning).
**Part 2: Script Writer** — topic → researched, fact-checked, editor-scored script with scene-by-scene image prompts, shorts hooks and YouTube description.

### Write a script from your phone
Repo → **Actions** → **Write Script** → **Run workflow** → type a topic (or leave empty to use today's #1 trend) → **Run**.
After ~3–6 minutes, open **latest_script.md** (all scripts are saved in `scripts/`). Needs the `GEMINI_API_KEY` secret (free key from aistudio.google.com).
Edit **prompts/channel.md** to change the channel style.


Each day it finds what's trending in **psychology, facts and finance** for a US audience. It scores every topic by **growth vs. competition** and writes your **top 10, each with hook ideas**, to `report.md`. GitHub runs it every morning, and you read the report on your phone.

**Cost: $0.** Every source is free and official:

| Source | What it gives | Key needed? |
|---|---|---|
| YouTube Data API v3 | US trending videos + newest high-view videos for your niche searches + competition check | Yes (free) |
| Reddit API | Today's top posts in your niche subreddits | Yes (free) |
| Google Trends | Google's public "Trending now" feed for the US | No |

No Instagram, Facebook or X scraping.

> **Note on Google Trends:** Google has no open Trends API. Its official Trends API is invite-only. This uses Google's public **Trending Now RSS feed**: free, no key, and not scraping.

---

## Setup (about 15 minutes, one time)

### Step 1: Fork or copy this repo
Click **Fork** at the top of this page to get your own copy.

### Step 2: Get a YouTube API key (free)
1. Go to **console.cloud.google.com** and sign in with Google.
2. Top bar → **Select a project → New project** → name it `ai-creator-agent` → **Create**.
3. Search bar → **"YouTube Data API v3"** → **Enable**.
4. Left menu → **Credentials → + Create credentials → API key**. Copy the key.
5. (Recommended) Click the key → **API restrictions → Restrict key → YouTube Data API v3** → Save.

The free quota is 10,000 units a day. Trend Scout uses about 2,500–3,000 units per run. No credit card is needed.

### Step 3: Get Reddit API keys (free)
1. Log in to Reddit and open **reddit.com/prefs/apps**.
2. Click **"create another app…"**:
   - name: `trend-scout`
   - type: **script**
   - redirect uri: `http://localhost:8080`
3. Click **create app**. Copy:
   - the **client ID**: the short code under "personal use script"
   - the **secret**
> Reddit has been tightening API access. If it asks you to submit a request or accept terms first, do that. Personal, non-commercial use is free. **Reddit is optional:** if you skip it, the report still works with YouTube and Google Trends.

### Step 4: Add your keys to GitHub (kept secret)
In your repo: **Settings → Secrets and variables → Actions → New repository secret**. Add:

| Name | Value |
|---|---|
| `YOUTUBE_API_KEY` | your YouTube key |
| `REDDIT_CLIENT_ID` | your Reddit client ID |
| `REDDIT_CLIENT_SECRET` | your Reddit secret |
| `REDDIT_USER_AGENT` | *(optional)* `python:trend-scout:v1.0 (by u/YOUR_REDDIT_NAME)` |

### Step 5: Do a test run
Repo → **Actions** tab → enable workflows if asked → **Daily Trend Scout** → **Run workflow**.
After about a minute, `report.md` appears in your repo.

### Step 6: Read it on your phone
- Install the **GitHub app** (iOS/Android) → open your repo → tap **report.md**. Past days are saved in the **reports/** folder.
- **Want a daily notification?** Repo → Settings → Secrets and variables → Actions → **Variables** tab → New variable: `NOTIFY_ISSUE` = `true`. Each morning the report is posted as a GitHub Issue assigned to you, so the app sends a push notification. Yesterday's issue closes automatically.

It then runs automatically every day at about 6 AM US Eastern. To change the time, edit the `cron:` line in `.github/workflows/daily-trend-scout.yml`.

---

## Run it on your computer (optional)
```bash
pip install -r requirements.txt
python scout.py --demo        # preview with sample data, no keys needed
cp .env.example .env          # then paste your keys into .env
python scout.py               # real run → report.md
```

## Customize
Change everything in **`trend_scout/config.py`**:
- niches, YouTube search phrases, subreddits, niche keywords
- scoring weights, how many topics, minimum picks per niche

Hook templates are in **`trend_scout/hooks.py`**. Add your own phrasing; `{t}` is replaced by the topic.

## How scoring works
- **Growth (55%)**: views, upvotes or searches **per hour**, ranked against everything else found that day on the same platform.
- **Low competition (35%)**: Trend Scout searches YouTube for the topic over the last 7 days. It counts close-match videos and looks at their views. Fewer, weaker videos means a better opportunity.
- **Multi-platform bonus (10%)**: the same story is trending on 2–3 platforms.
- Each niche gets at least 2 of the 10 spots.

## Troubleshooting
- **"❌ YouTube failed … API key not valid"**: check the secret name is exactly `YOUTUBE_API_KEY` and that the API is enabled (Step 2.3).
- **"quota"**: you went over 10,000 units that day. Lower `COMPETITION_CHECKS` or remove some `youtube_queries` in `config.py`.
- **"Reddit login failed"**: check the client ID and secret, and that the app type is **script**.
- **Schedule stopped?** GitHub pauses schedules in repos with no activity for 60 days. The daily report commit normally prevents this. If it happens, click **Enable workflow** in the Actions tab.
