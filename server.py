"""
FastAPI Server — AI News Dashboard Backend
Serves /api/articles with 24hr in-memory cache.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pathlib import Path
from datetime import datetime, timezone, timedelta
from contextlib import asynccontextmanager
from apscheduler.schedulers.background import BackgroundScheduler
from tools.aggregator import aggregate

# ─── Cache ───────────────────────────────────────────────────────────────────
_cache: dict = {"articles": [], "last_fetched": None}


def _refresh_cache():
    global _cache
    print("[server] Refreshing article cache...")
    articles = aggregate()
    _cache = {
        "articles": articles,
        "last_fetched": datetime.now(timezone.utc).isoformat(),
    }
    print(f"[server] Cache updated: {len(articles)} articles")


# ─── Scheduler ───────────────────────────────────────────────────────────────
scheduler = BackgroundScheduler()
scheduler.add_job(_refresh_cache, "interval", hours=24, id="auto_refresh")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initial fetch on startup
    _refresh_cache()
    scheduler.start()
    yield
    scheduler.shutdown()


# ─── App ─────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="AI News Dashboard API",
    description="Aggregates articles from The AI Rundown, Ben's Bites, and Reddit.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Open for local dev; restrict in production
    allow_methods=["GET"],
    allow_headers=["*"],
)


# ─── Routes ──────────────────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
def serve_dashboard():
    """Serve the dashboard frontend."""
    html_path = Path(__file__).parent / "index.html"
    return HTMLResponse(content=html_path.read_text(encoding="utf-8"))


@app.get("/api/articles")
def get_articles(force: bool = Query(default=False)):
    """
    Returns the unified article list.
    - If force=true, bypasses cache and re-fetches all sources.
    - Otherwise, uses in-memory cache (refreshed every 24hrs automatically).
    """
    if force:
        _refresh_cache()

    return {
        "last_fetched": _cache.get("last_fetched"),
        "count": len(_cache.get("articles", [])),
        "articles": _cache.get("articles", []),
    }


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "cached_articles": len(_cache.get("articles", [])),
        "last_fetched": _cache.get("last_fetched"),
    }


# ─── Entry Point ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
