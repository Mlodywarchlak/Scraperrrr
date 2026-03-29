# API SOP — Architecture Layer 1

## Purpose
Defines the API contract between the FastAPI backend and the HTML frontend.

---

## Endpoints

### GET /api/articles
Returns aggregated articles from all sources.

**Query Params:**
- `force=true` — bypass 24hr cache and force fresh scrape

**Response:**
```json
{
  "last_fetched": "2026-03-29T09:00:00+00:00",
  "count": 42,
  "articles": [
    {
      "id": "abc123",
      "source": "the_ai_rundown",
      "source_label": "The AI Rundown",
      "title": "...",
      "summary": "...",
      "url": "https://...",
      "published_at": "2026-03-29T08:00:00+00:00",
      "scraped_at": "2026-03-29T09:00:00+00:00",
      "tags": [],
      "thumbnail": null,
      "saved": false
    }
  ]
}
```

### GET /api/health
Returns server status and cache info.

---

## Caching Rules
- In-memory cache, refreshed on startup and every 24h via APScheduler
- `force=true` immediately re-runs all scrapers and resets the timer
- Cache is lost on server restart (Phase 5: persist to Supabase)

## CORS
- Open (`*`) for Phase 1 local development
- Restrict to dashboard domain in production

## Port
- Default: `8000`
- Run: `python server.py` or `uvicorn server:app --reload`
