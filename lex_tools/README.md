# 🕵️ Lex Tools — free helpers for The Detective Lex (YouTube + Instagram)

Run from the phone: **Actions → "Lex Tools (run any tool)" → Run workflow → pick a tool**.
Daily/weekly tools also run by themselves. Every tool is free (official APIs + public RSS + free Gemini key),
YouTube-policy safe (no scraping of Instagram/Facebook/X, no downloading other people's videos).

| Tool | What it does | Runs | Output |
|---|---|---|---|
| **News Hunter** | Money stories breaking now (18 Google News searches + BBC, NPR, MarketWatch + Google Trends), grouped, scored for "Lex case" fit, with title/hook/facts-to-verify | daily 11:41 UTC | `news/report.md` |
| **Niche Radar** | 100+ competitor channels: what goes viral, lengths, topics, sponsors | daily | `radar/report.md` |
| **Comment Assistant** | Every comment on our latest videos, sorted, reply drafts, topics viewers ask for | daily | `comments/report.md` |
| **Sponsor Radar** | Which brands sponsor money channels and the smallest channels they pay + our media kit | weekly | `sponsors/report.md`, `sponsors/media_kit.md` |
| **Packaging Lab** | Title checker (0-100) + 15 titles + 8 hooks + 5 thumbnail concepts with prompts | on demand | `packaging/latest.md` |
| **Fact Checker** | Every number/date/name in a script checked against Wikipedia + news, with source links | on demand | `factcheck/latest.md` |
| **Retention Linter** | Finds slow intros, missing re-hooks, long sentences; rewrites the first 20 s | on demand | `lint/latest.md` |
| **Upload Pack** | Description with chapters, tags, pinned comment, Shorts captions, IG caption, checklist | on demand | `upload/latest.md` |
| **Carousel Factory** | Instagram carousels 1080×1350 in Lex style (images never cropped) | on demand | `carousels/` |
| **Video QC** | Pre-upload check: size, loudness −14 LUFS, true peak, black/frozen frames, silence | local (ffmpeg) | `qc/` |

Keys (Settings → Secrets → Actions): `YOUTUBE_API_KEY`, `GEMINI_API_KEY`. Without Gemini quota the tools still run (rules only).
