# Scraper SOP — Architecture Layer 1

## Purpose
Defines how each data source is scraped, what data is extracted, and how errors are handled.

---

## Sources

### 1. The AI Rundown
- **URL**: `https://rss.beehiiv.com/feeds/2R3C6Bt5wj.xml`
- **Method**: `feedparser` RSS parse
- **Filter**: `entry.published_parsed` → only include if within last 24h
- **Fields**: title, link, pubDate, description (HTML → strip → 300 chars)
- **Thumbnail**: from `media_thumbnail` or `enclosures` if present
- **Error**: Log and return empty list — never crash the server

### 2. Ben's Bites
- **URL**: `https://bensbites.com`
- **Method**: `requests` + `BeautifulSoup` HTML scrape
- **Strategy 1**: Find `<article>` or `[class*='post']` cards, extract title/link/date/summary
- **Strategy 2**: Fallback — find all `<a href*="/p/">` and surface them as minimal articles
- **Filter**: Parse date from `<time>` element or `datetime` attr; skip if > 24h old
- **Error**: Log and return empty list

### 3. Reddit
- **URLs**: `r/artificial/new.json`, `r/MachineLearning/new.json`
- **Method**: `requests` JSON API with custom User-Agent
- **Filter**: `created_utc > now - 86400`
- **Skip**: Stickied, pinned, or mod-distinguished posts
- **Thumbnail**: Prefer `preview.images[0].source.url`; skip "self"/"default"
- **Tags**: `link_flair_text` + `r/<subreddit>` name
- **Error**: Log per-subreddit, continue to next subreddit

---

## Deduplication
- `id` = SHA256(url)[:16]
- Aggregator deduplicates globally across all sources before returning

---

## Error Handling
- Each scraper wraps all logic in try/except
- On failure: log the error, return `[]`
- Aggregator catches per-scraper failures — other scrapers still run
