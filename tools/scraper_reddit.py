"""
Scraper: Reddit
Sources: r/artificial, r/MachineLearning
Method: Reddit's public .json API (no auth required for public subreddits)
"""
import requests
from datetime import datetime, timezone, timedelta
from tools.hasher import make_id

SUBREDDITS = ["artificial", "MachineLearning"]
SOURCE = "reddit"
SOURCE_LABEL = "Reddit"

HEADERS = {
    # Reddit blocks requests with default library user-agents
    "User-Agent": "AI-News-Dashboard/1.0 (personal project; contact: dashboard@localhost)",
    "Accept": "application/json",
}


def _fetch_subreddit(subreddit: str, cutoff: datetime) -> list[dict]:
    """Fetch top/new posts from a subreddit, filtered to last 24h."""
    url = f"https://www.reddit.com/r/{subreddit}/new.json?limit=50"
    now_iso = datetime.now(timezone.utc).isoformat()
    articles = []

    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        posts = data.get("data", {}).get("children", [])

        for post in posts:
            d = post.get("data", {})
            created_utc = d.get("created_utc", 0)
            pub_dt = datetime.fromtimestamp(created_utc, tz=timezone.utc)

            if pub_dt < cutoff:
                continue

            # Use external URL if available, else the Reddit post URL
            url_link = d.get("url", "")
            permalink = "https://www.reddit.com" + d.get("permalink", "")

            # Skip stickied/pinned posts and mod posts
            if d.get("stickied") or d.get("distinguished"):
                continue

            # Build summary from selftext or fallback to score/comment info
            selftext = d.get("selftext", "").strip()
            if selftext and len(selftext) > 20:
                summary = selftext[:300]
            else:
                score = d.get("score", 0)
                num_comments = d.get("num_comments", 0)
                summary = f"↑ {score} points · {num_comments} comments · r/{subreddit}"

            # Thumbnail (Reddit provides "thumbnail" but often "self" or "default")
            thumbnail = d.get("thumbnail", "")
            if thumbnail in ("self", "default", "nsfw", "spoiler", "", None):
                # Try preview images
                preview = d.get("preview", {})
                images = preview.get("images", [])
                if images:
                    thumbnail = images[0].get("source", {}).get("url", "").replace("&amp;", "&")
                else:
                    thumbnail = None

            # Tags from flair
            flair = d.get("link_flair_text") or d.get("author_flair_text") or ""
            tags = [flair] if flair else []
            tags.append(f"r/{subreddit}")

            articles.append({
                "id": make_id(url_link or permalink),
                "source": SOURCE,
                "source_label": SOURCE_LABEL,
                "title": d.get("title", "Untitled"),
                "summary": summary,
                "url": url_link if url_link and not url_link.startswith("https://www.reddit.com") else permalink,
                "published_at": pub_dt.isoformat(),
                "scraped_at": now_iso,
                "tags": tags,
                "thumbnail": thumbnail,
                "saved": False,
                # Extra: keep Reddit permalink for reading comments
                "reddit_permalink": permalink,
            })

    except Exception as e:
        print(f"[reddit/r/{subreddit}] Error: {e}")

    return articles


def fetch() -> list[dict]:
    """Fetch from all configured subreddits, deduplicated."""
    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
    all_articles = []
    seen_ids = set()

    for subreddit in SUBREDDITS:
        posts = _fetch_subreddit(subreddit, cutoff)
        for post in posts:
            if post["id"] not in seen_ids:
                all_articles.append(post)
                seen_ids.add(post["id"])

    print(f"[reddit] Fetched {len(all_articles)} articles total")
    return all_articles


if __name__ == "__main__":
    import json
    results = fetch()
    print(json.dumps(results, indent=2))
