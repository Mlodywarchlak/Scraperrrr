# 🔍 findings.md — Research & Discoveries

## Source Research (2026-03-29)

### ✅ The AI Rundown (therundown.ai)
- Platform: Beehiiv
- RSS Feed: `https://rss.beehiiv.com/feeds/2R3C6Bt5wj.xml` — **CONFIRMED WORKING**
- Feed returns: title, description (full HTML content), pubDate, link
- Content is rich: includes main story, bullet summaries, section headers
- No auth required. Public RSS feed.

### 🔲 Ben's Bites (bensbites.com)
- Platform: Beehiiv (bensbites.beehiiv.com)
- `/feed` endpoint returned 404 — need to discover correct RSS path
- Fallback: Scrape https://bensbites.com directly (public archive)
- Alternative: Try `https://www.bensbites.co/rss` or inspect page source for feed link

### ✅ Reddit
- `r/artificial` JSON: `https://www.reddit.com/r/artificial/.json`
- `r/MachineLearning` JSON: `https://www.reddit.com/r/MachineLearning/.json`
- Must set User-Agent header (Reddit blocks default library agents)
- Returns `data.children` array of posts with: title, url, score, created_utc, selftext, thumbnail
- Filter by `created_utc > now - 86400` for last 24 hours

## Architecture Decisions

### Why FastAPI backend?
- Browser JS cannot directly fetch cross-origin RSS/JSON (CORS restrictions)
- Python backend scrapes and serves a clean unified `/api/articles` endpoint
- Allows scheduling (APScheduler) for 24hr auto-scrape

### Why localStorage (not Supabase yet)?
- User wants Supabase in Phase 5 — localStorage bridges the gap cleanly
- Saved articles and article cache both persist in `ai_dashboard_articles` key
- When Supabase is added, migration is straightforward (dump localStorage to DB)

### Article ID Strategy
- SHA256 of article URL = deterministic, collision-resistant unique ID
- Allows deduplication across runs without a DB
