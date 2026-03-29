# 🧠 gemini.md — Project Constitution
## AI News Dashboard | Scraperrrr

> This file is LAW. Only update when a schema changes, a rule is added, or architecture is modified.

---

## 📐 Data Schema

### Article (Canonical Payload Shape)
```json
{
  "id": "string (SHA256 of url)",
  "source": "string (enum: 'the_ai_rundown' | 'bens_bites' | 'reddit')",
  "source_label": "string (display name, e.g. 'The AI Rundown')",
  "title": "string",
  "summary": "string (first 300 chars of content, or description)",
  "url": "string (canonical link to article)",
  "published_at": "ISO 8601 datetime string",
  "scraped_at": "ISO 8601 datetime string",
  "tags": ["string"],
  "thumbnail": "string | null (image URL if available)",
  "saved": false
}
```

### Data Store (localStorage key: `ai_dashboard_articles`)
```json
{
  "last_fetched": "ISO 8601 datetime string",
  "articles": [Article],
  "saved_ids": ["string (article id)"]
}
```

---

## 🏗️ Architecture Invariants

1. **24-hour cache rule**: Do not re-fetch if `last_fetched` is < 24 hours ago (unless forced).
2. **Deduplication**: Articles are deduplicated by `id` (SHA256 of URL). Never store duplicates.
3. **Save persistence**: `saved_ids` list persists across sessions in localStorage. Never clear on refresh.
4. **Source of Truth**: The website itself is the SoT. No external DB yet (Supabase = Phase 5).
5. **No API keys required** for Phase 1 scraping (all sources are public).
6. **CORS Proxy**: Browser cannot directly fetch cross-origin RSS/JSON. A local Python FastAPI server acts as the data bridge.

---

## 🔌 Integrations

| Service | URL | Method | Status |
|---|---|---|---|
| The AI Rundown | `https://rss.beehiiv.com/feeds/2R3C6Bt5wj.xml` | RSS/XML | ✅ Verified |
| Ben's Bites | `https://bensbites.com` | HTML scrape | 🔲 To verify |
| Reddit r/artificial | `https://www.reddit.com/r/artificial/.json` | JSON API | 🔲 To verify |
| Reddit r/MachineLearning | `https://www.reddit.com/r/MachineLearning/.json` | JSON API | 🔲 To verify |
| Supabase | TBD | REST API | 🔲 Phase 5 |

---

## 📐 Behavioral Rules

- **24hr refresh**: Auto-refresh data once per 24 hours. Manual refresh button available.
- **Show only if new**: If no new articles since last fetch, show cached data silently (no error).
- **Save articles**: User can bookmark/save articles. Saved state persists via localStorage.
- **Do NOT**: Clear saved articles on refresh. Never show duplicate articles.
- **Do NOT**: Require login or external auth for Phase 1.

---

## 🔧 Maintenance Log

| Date | Change | Who |
|---|---|---|
| 2026-03-29 | Initial constitution created | System Pilot |
