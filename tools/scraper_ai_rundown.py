"""
Scraper: The AI Rundown
Source: Beehiiv RSS feed
Feed: https://rss.beehiiv.com/feeds/2R3C6Bt5wj.xml
"""
import re
import feedparser
from datetime import datetime, timezone, timedelta
from tools.hasher import make_id

RSS_URL = "https://rss.beehiiv.com/feeds/2R3C6Bt5wj.xml"
SOURCE = "the_ai_rundown"
SOURCE_LABEL = "The AI Rundown"


def _strip_html(html: str) -> str:
    """Remove HTML tags and return plain text."""
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _parse_date(entry) -> str:
    """Return ISO 8601 string from feedparser entry."""
    if hasattr(entry, "published_parsed") and entry.published_parsed:
        dt = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
        return dt.isoformat()
    return datetime.now(timezone.utc).isoformat()


def fetch() -> list[dict]:
    """Fetch and parse The AI Rundown RSS feed. Returns articles from last 24h."""
    cutoff = datetime.now(timezone.utc) - timedelta(hours=48)
    now_iso = datetime.now(timezone.utc).isoformat()
    articles = []

    try:
        feed = feedparser.parse(RSS_URL)
        for entry in feed.entries:
            pub_str = _parse_date(entry)
            pub_dt = datetime.fromisoformat(pub_str)
            if pub_dt.tzinfo is None:
                pub_dt = pub_dt.replace(tzinfo=timezone.utc)

            if pub_dt < cutoff:
                continue

            url = entry.get("link", "")
            if not url:
                continue

            # Extract summary from description (strip HTML, truncate)
            raw_desc = entry.get("summary", entry.get("description", ""))
            summary = _strip_html(raw_desc)[:300]

            # Try to find thumbnail from media content or enclosures
            thumbnail = None
            if hasattr(entry, "media_thumbnail") and entry.media_thumbnail:
                thumbnail = entry.media_thumbnail[0].get("url")
            elif hasattr(entry, "enclosures") and entry.enclosures:
                for enc in entry.enclosures:
                    if enc.get("type", "").startswith("image/"):
                        thumbnail = enc.get("href")
                        break

            articles.append({
                "id": make_id(url),
                "source": SOURCE,
                "source_label": SOURCE_LABEL,
                "title": entry.get("title", "Untitled"),
                "summary": summary,
                "url": url,
                "published_at": pub_str,
                "scraped_at": now_iso,
                "tags": [],
                "thumbnail": thumbnail,
                "saved": False,
            })

    except Exception as e:
        print(f"[{SOURCE}] Error: {e}")

    print(f"[{SOURCE}] Fetched {len(articles)} articles")
    return articles


if __name__ == "__main__":
    import json
    results = fetch()
    print(json.dumps(results, indent=2))
