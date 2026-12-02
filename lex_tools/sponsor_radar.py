"""Sponsor Radar: which brands pay channels like ours, how small those channels are, and a media kit.

  python -m lex_tools.sponsor_radar --out sponsors --handle thedetectivelex

* Reads the Niche Radar's video list (radar/videos.csv), fetches those videos' PUBLIC descriptions with
  the official API (videos.list, 1 unit per 50 videos) and finds sponsor reads: known sponsor brands,
  "sponsored by / thanks to X", promo codes and sponsor links.
* For each brand: how many niche channels it sponsored, the SMALLEST channel it sponsored (= brands
  that work with small creators, the realistic first deals), latest date seen, and the link it uses.
* media_kit.md: our public channel numbers + audience + content pillars, ready to send to a brand
  (Ashish fills in the Instagram numbers and email before sending).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
from collections import defaultdict
from urllib.parse import urlparse

import requests

NOW = dt.datetime.now(dt.timezone.utc)
API = "https://www.googleapis.com/youtube/v3/"
KNOWN = """Monarch Money|Monarch;Brilliant;Mint Mobile;Raycon;Ground News;NetSuite;Storyblocks;Boldin;Squarespace;NordVPN;Surfshark;
ExpressVPN;Incogni;DeleteMe;Shopify;Skillshare;MasterClass;Audible;HelloFresh;Rocket Money;Hims;Ridge;Manscaped;
Rakuten;Public.com;Factor Meals;Webull;Moomoo;eToro;Wealthfront;Betterment;Acorns;SoFi;Robinhood;Fundrise;Masterworks;
Seeking Alpha;Morning Brew;The Daily Upside;Snowball Analytics;Credit Karma;Experian;YNAB;Copilot Money;Kinsta;
Wix;Hostinger;BetterHelp;Babbel;Blinkist;Curiosity Stream|CuriosityStream;Nebula;Ekster;Bellroy;Athletic Greens|AG1;
Liquid I.V.|Liquid IV;Magic Spoon;Brooklinen;Nord Pass|NordPass;Dashlane;1Password;Grammarly;Wispr Flow;Policygenius;
Haven Life;Lemonade;Gusto;Rippling;Brex;Vanta;Deel;Paramount+;Opera GX;Raid Shadow Legends;Hostinger;
Incogni;Bitdefender;Saily;Airalo;Cash App;Kalshi;Polymarket;Uphold;Kraken;Coinbase;Ledger""".replace("\n", "")
BRANDS = []
for b in KNOWN.split(";"):
    names = [x.strip() for x in b.split("|") if x.strip()]
    if names:
        BRANDS.append((names[0], re.compile(r"\b(" + "|".join(re.escape(n) for n in names) + r")\b")))
READ = re.compile(r"(?:[Ss]ponsored by|[Tt]hanks to|[Tt]hank you to|[Bb]rought to you by|[Pp]artnered with|[Tt]oday'?s sponsor[: ]+)\s+([A-Z][\w.&'-]+(?:\s[A-Z][\w&'-]+){0,2})")
CODE = re.compile(r"(?:code|promo)\s+[\"']?([A-Z0-9]{3,15})\b")
SKIP_DOM = ("youtube.", "youtu.be", "instagram.", "twitter.", "x.com", "facebook.", "tiktok.", "patreon.", "discord.", "linktr.ee",
            "amzn.", "amazon.", "spotify.", "apple.com", "threads.net", "linkedin.", "reddit.", "bit.ly", "geni.us", "wikipedia.")


def yt(ep, **p):
    p["key"] = os.environ["YOUTUBE_API_KEY"]
    r = requests.get(API + ep, params=p, timeout=30)
    return r.json() if r.status_code == 200 else {}


def scan(videos_csv, max_videos):
    rows = [r for r in csv.DictReader(open(videos_csv)) if r.get("cats") != "other"]
    rows.sort(key=lambda r: r["published"], reverse=True)
    rows = rows[:max_videos]
    meta = {r["id"]: r for r in rows}
    found = defaultdict(lambda: dict(channels={}, videos=0, last="", links=set(), codes=set()))
    ids = list(meta)
    for i in range(0, len(ids), 50):
        d = yt("videos", part="snippet", id=",".join(ids[i:i + 50]), maxResults=50)
        for it in d.get("items", []):
            desc = it["snippet"].get("description", "")
            r = meta[it["id"]]
            head = desc[:1500]                       # sponsor reads sit at the top of descriptions
            hits = {name for name, rx in BRANDS if rx.search(head)}
            for m in READ.finditer(head):
                b = m.group(1).strip(" .,:")
                if not re.match(r"(?i)(our|my|you|the|all|every|patreon|members?|viewers?|supporters?|today|this|god)\b", b) and not b.isupper():
                    hits.add(b)
            if not hits:
                continue
            links = {urlparse(u).netloc.lower() for u in re.findall(r"https?://[^\s)]+", head)}
            links = {l for l in links if l and not any(s in l for s in SKIP_DOM)}
            for h in hits:
                f = found[h]
                f["channels"][r["channel"]] = int(r["subs"] or 0)
                f["videos"] += 1
                f["last"] = max(f["last"], r["published"][:10])
                f["links"] |= {l for l in links if h.split()[0].lower()[:4] in l} or set(list(links)[:1])
                f["codes"] |= set(CODE.findall(head))
    return found, len(rows)


def media_kit(handle):
    d = yt("channels", part="snippet,statistics,brandingSettings", forHandle="@" + handle)
    it = (d.get("items") or [None])[0]
    if not it:
        return "channel not found"
    st, sn = it["statistics"], it["snippet"]
    up = yt("search", part="id", channelId=it["id"], order="date", type="video", maxResults=10)  # 100 units, once
    ids = [x["id"]["videoId"] for x in up.get("items", [])]
    vs = yt("videos", part="statistics,snippet,contentDetails", id=",".join(ids)).get("items", []) if ids else []
    views = [int(v["statistics"].get("viewCount", 0)) for v in vs]
    avg = int(sum(views) / len(views)) if views else 0
    L = [f"# The Detective Lex — Media Kit ({NOW:%B %Y})", "",
         "**Money stories, solved like detective cases.** We follow the money behind the biggest headlines — billionaire estates, "
         "company collapses, and the hidden costs that hit everyday families — and explain them in simple words, with every "
         "number sourced.", "",
         "## Audience", "- English-speaking viewers in the **US, UK and Europe**", "- Adults interested in personal finance, business stories, investing and the economy", "",
         "## Channel numbers (public, " + f"{NOW:%Y-%m-%d})",
         f"- YouTube: **{int(st.get('subscriberCount', 0)):,} subscribers**, {int(st.get('viewCount', 0)):,} total views, {st.get('videoCount')} videos",
         f"- Average views (last {len(views)} uploads): **{avg:,}**",
         "- Instagram @thedetectivelex: ___ followers, ___ avg reel views  ← fill in from Instagram Insights",
         "", "## Content pillars", "1. **Case files:** 12–18 min investigations (estates, company stories, money mysteries)",
         "2. **Shorts & Reels:** 30–60 s case clips, 3+ per week", "3. **Money lessons:** what each case means for a normal family's money",
         "", "## Sponsorship options", "- 60–90 s integrated read inside a case (Lex introduces the brand in his own voice)",
         "- Dedicated Short/Reel", "- Pinned comment + description link", "",
         "## Why us", "- Fact-checked, sourced scripts (brand-safe, YouTube-policy safe, no hype or 'get rich' claims)",
         "- A recognizable recurring character (Lex) and premium comic-noir visuals", "- Finance-literate audience that trusts sourced content",
         "", "## Contact", "Ashish Meshram — ______@gmail.com  ← fill in", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--videos-csv", default="radar/videos.csv")
    ap.add_argument("--max-videos", type=int, default=1500)
    ap.add_argument("--handle", default="thedetectivelex")
    ap.add_argument("--out", default="sponsors")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    found, n = scan(a.videos_csv, a.max_videos)
    rows = []
    for b, f in found.items():
        subs = sorted(f["channels"].values())
        rows.append(dict(brand=b, channels=len(f["channels"]), videos=f["videos"], smallest_subs=subs[0] if subs else 0,
                         median_subs=subs[len(subs) // 2] if subs else 0, last=f["last"], links=" ".join(sorted(f["links"]))[:120],
                         codes=" ".join(sorted(f["codes"]))[:60], who="; ".join(sorted(f["channels"])[:6])))
    rows = [r for r in rows if r["channels"] >= 1 and len(r["brand"]) > 2]
    rows.sort(key=lambda r: (r["channels"], -r["smallest_subs"]), reverse=True)
    with open(f"{a.out}/brands.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else ["brand"]); w.writeheader(); w.writerows(rows)
    small = sorted([r for r in rows if r["smallest_subs"] and r["smallest_subs"] < 300_000], key=lambda r: r["smallest_subs"])
    L = [f"# 💼 Sponsor Radar — {NOW:%Y-%m-%d}", f"Scanned {n} recent money-niche videos (public descriptions).", "",
         "## Brands sponsoring the most money channels"]
    L += [f"- **{r['brand']}** — {r['channels']} channels, {r['videos']} videos · smallest channel {r['smallest_subs']:,} subs · last {r['last']}"
          + (f" · {r['links']}" if r['links'] else "") + f"  \n  _{r['who']}_" for r in rows[:30]]
    L += ["", "## 🎯 Realistic first deals: brands that sponsor SMALL channels (<300K subs)"]
    L += [f"- **{r['brand']}** — sponsored a {r['smallest_subs']:,}-sub channel · {r['channels']} channels · last {r['last']}" for r in small[:25]]
    L += ["", "## How to use this", "1. Pick 5 brands from the 🎯 list that fit Lex (finance apps, news, learning, privacy).",
          "2. Find their creator / affiliate / partnerships page (search: \"<brand> creator program\" or \"<brand> affiliate\").",
          "3. Many start with an affiliate link (paid per signup) before paid integrations — accept those early to build a track record.",
          "4. Send the media kit (media_kit.md) once the channel has a few videos with steady views.",
          "5. Never promise results or give financial advice in a sponsor read (FTC: always say it's sponsored)."]
    open(f"{a.out}/report.md", "w").write("\n".join(L))
    try:
        open(f"{a.out}/media_kit.md", "w").write(media_kit(a.handle))
    except Exception as e:
        print("media kit:", e)
    print("\n".join(L[:50]))


if __name__ == "__main__":
    main()
