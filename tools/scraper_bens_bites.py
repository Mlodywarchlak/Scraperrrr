"""
Scraper: Ben's Bites
Source: bensbites.com (HTML scrape of public archive)
"""
import re
import requests
from typing import Optional
from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta
from tools.hasher import make_id

BASE_URL = "https://bensbites.com"
SOURCE = "bens_bites"
SOURCE_LABEL = "Ben's Bites"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


def _parse_date_str(s: str) -> Optional[datetime]:
    """Try to parse common date string formats."""
    formats = [
        "%B %d, %Y",
        "%b %d, %Y",
        "%Y-%m-%d",
        "%d %B %Y",
    ]
    for fmt in formats:
        try:
            return datetime.strptime(s.strip(), fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def fetch() -> list[dict]:
    """Scrape Ben's Bites and return articles from last 24h."""
    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
    now_iso = datetime.now(timezone.utc).isoformat()
    articles = []

    try:
        resp = requests.get(BASE_URL, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")

        # Ben's Bites uses Beehiiv — look for article/post cards
        # Beehiiv typically renders posts as <article> or divs with post data
        post_links = set()

        # Strategy 1: Find all <a> tags whose href contains /p/ (Beehiiv post pattern)
        for a_tag in soup.find_all("a", href=re.compile(r"/p/")):
            href = a_tag.get("href", "")
            if href.startswith("/"):
                href = BASE_URL + href
            post_links.add(href)

        # Strategy 2: Look for article cards with time elements
        article_cards = soup.select("article, [class*='post'], [class*='card']")

        for card in article_cards:
            title_el = card.select_one("h1, h2, h3, [class*='title']")
            link_el = card.select_one("a[href]")
            time_el = card.select_one("time, [class*='date'], [class*='time']")

            if not (title_el and link_el):
                continue

            title = title_el.get_text(strip=True)
            url = link_el.get("href", "")
            if url.startswith("/"):
                url = BASE_URL + url

            # Try to parse date
            pub_dt = None
            if time_el:
                date_str = time_el.get("datetime", "") or time_el.get_text(strip=True)
                pub_dt = _parse_date_str(date_str)

            # If no date found, assume today (newsletters are published today)
            if pub_dt is None:
                pub_dt = datetime.now(timezone.utc)

            if pub_dt < cutoff:
                continue

            # Extract summary text
            summary_el = card.select_one("p, [class*='summary'], [class*='excerpt']")
            summary = summary_el.get_text(strip=True)[:300] if summary_el else ""

            # Try to find thumbnail
            img_el = card.select_one("img")
            thumbnail = img_el.get("src") if img_el else None

            if url and title and url not in [a["url"] for a in articles]:
                articles.append({
                    "id": make_id(url),
                    "source": SOURCE,
                    "source_label": SOURCE_LABEL,
                    "title": title,
                    "summary": summary,
                    "url": url,
                    "published_at": pub_dt.isoformat(),
                    "scraped_at": now_iso,
                    "tags": [],
                    "thumbnail": thumbnail,
                    "saved": False,
                })

        # If no articles found via article cards, try posting the raw /p/ links
        if not articles and post_links:
            for url in list(post_links)[:10]:
                articles.append({
                    "id": make_id(url),
                    "source": SOURCE,
                    "source_label": SOURCE_LABEL,
                    "title": url.split("/p/")[-1].replace("-", " ").title(),
                    "summary": "Read the full issue on Ben's Bites.",
                    "url": url,
                    "published_at": now_iso,
                    "scraped_at": now_iso,
                    "tags": [],
                    "thumbnail": None,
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
