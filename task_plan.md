# 🚀 B.L.A.S.T. Task Plan — AI Pulse Dashboard
> Project: Scraperrrr | Last updated: 2026-03-29

---

## ✅ Phase 0 — Initialization
- [x] Receive discovery answers from user
- [x] Create `gemini.md` (Project Constitution + Data Schema)
- [x] Create `findings.md` (Research log)
- [x] Create `progress.md` (Work log)
- [x] Create `task_plan.md` (This file)
- [x] Research all data sources (AI Rundown RSS ✅, Ben's Bites HTML ✅, Reddit JSON ✅)
- [x] Add `Design guidlines/designinspo.md` (visual reference notes)
- [x] Add `Design guidlines/designinspo.png` (visual reference image)

---

## ✅ Phase 1 — Blueprint
- [x] Define data schema in `gemini.md`
- [x] Write `architecture/scraper_sop.md`
- [x] Write `architecture/api_sop.md`
- [x] Get user approval on implementation plan

---

## ✅ Phase 2 — Link (Connectivity)
- [x] Verify AI Rundown RSS feed (`rss.beehiiv.com`) — **CONFIRMED LIVE**
- [x] Verify Reddit `.json` API — **CONFIRMED WORKING**
- [x] Identify Ben's Bites approach (HTML scrape of `bensbites.com`)
- [x] Install all Python dependencies (`requirements.txt`)

---

## 🔄 Phase 3 — Architect (Build)
- [x] `tools/hasher.py` — SHA256 article ID generator
- [x] `tools/scraper_ai_rundown.py` — RSS scraper (48h window)
- [x] `tools/scraper_bens_bites.py` — HTML scraper
- [x] `tools/scraper_reddit.py` — Reddit JSON API scraper
- [x] `tools/aggregator.py` — Dedup + sort pipeline
- [x] `server.py` — FastAPI server with 24hr cache + APScheduler
- [x] Fix Python 3.9 type hint compatibility bug in scraper_bens_bites.py
- [ ] Run full aggregator test (verify all scrapers return data)
- [ ] Start server and confirm `/api/articles` responds

---

## 🔄 Phase 4 — Stylize (UI)
- [x] `index.html` v1 — Initial dark glassmorphism dashboard
- [x] `index.html` v2 — Full redesign matching design inspo:
  - [x] Left icon-only sidebar with nav + active indicator
  - [x] Hero gradient cards (orange→pink + purple)
  - [x] Dark stat cards with CSS sparklines
  - [x] Right feed panel
  - [x] Source filter tabs in topbar
  - [x] Save/bookmark with localStorage persistence
  - [x] 24hr cache + auto-refresh logic
- [ ] Open dashboard in browser and validate visually
- [ ] Polish any UI issues after visual review

---

## ⬜ Phase 5 — Trigger (Deployment)
- [ ] Set up launchd / cron job for 24hr auto-scrape
- [ ] Supabase integration (future — Phase 5)
- [ ] Final maintenance log update in `gemini.md`

---

## 🐛 Known Issues / Fixes Log
| Date | Issue | Fix |
|---|---|---|
| 2026-03-29 | AI Rundown returned 0 articles (weekend — no Saturday newsletter) | Widened cutoff from 24h → 48h |
| 2026-03-29 | `datetime \| None` type hint fails on Python 3.9 | Changed to `Optional[datetime]` from `typing` |
| 2026-03-29 | `pip` not found in PATH | Used `pip3` / `python3 -m pip` instead |

---

## 📂 File Structure
```
Scraperrrr/
├── gemini.md              ← Project Constitution (LAW)
├── task_plan.md           ← This file
├── findings.md            ← Research & discoveries
├── progress.md            ← Work log & errors
├── requirements.txt       ← Python deps
├── .env                   ← Secrets (Phase 5)
├── server.py              ← FastAPI API server
├── index.html             ← Dashboard frontend
├── architecture/
│   ├── scraper_sop.md
│   └── api_sop.md
├── tools/
│   ├── hasher.py
│   ├── aggregator.py
│   ├── scraper_ai_rundown.py
│   ├── scraper_bens_bites.py
│   └── scraper_reddit.py
└── Design guidlines/
    ├── brand guidlines
    ├── designinspo.md
    └── designinspo.png
```
