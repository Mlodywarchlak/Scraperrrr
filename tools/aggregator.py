"""
Aggregator: merges all scrapers, deduplicates by article id, sorts by date.
"""
from tools.scraper_ai_rundown import fetch as fetch_ai_rundown
from tools.scraper_bens_bites import fetch as fetch_bens_bites
from tools.scraper_reddit import fetch as fetch_reddit


def aggregate() -> list[dict]:
    """Run all scrapers, dedup by id, sort newest first."""
    all_articles = []
    seen_ids = set()

    for fetch_fn in [fetch_ai_rundown, fetch_bens_bites, fetch_reddit]:
        try:
            results = fetch_fn()
            for article in results:
                article_id = article.get("id")
                if article_id and article_id not in seen_ids:
                    all_articles.append(article)
                    seen_ids.add(article_id)
        except Exception as e:
            print(f"[aggregator] Error from scraper: {e}")

    # Sort by published_at descending (newest first)
    all_articles.sort(key=lambda a: a.get("published_at", ""), reverse=True)
    print(f"[aggregator] Total articles after dedup: {len(all_articles)}")
    return all_articles


if __name__ == "__main__":
    import json
    results = aggregate()
    print(json.dumps(results, indent=2))
