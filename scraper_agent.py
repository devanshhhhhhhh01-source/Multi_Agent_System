"""
Scraper Agent — scrapes additional content from URLs using BeautifulSoup.
Falls back to Playwright for JavaScript-heavy pages.
"""

import time
import requests
from bs4 import BeautifulSoup
from typing import Optional


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

SKIP_DOMAINS = [
    "youtube.com", "twitter.com", "x.com",
    "instagram.com", "facebook.com", "tiktok.com",
]


def _should_skip(url: str) -> bool:
    return any(d in url for d in SKIP_DOMAINS)


def _clean_text(soup: BeautifulSoup) -> str:
    """Extract readable text, remove boilerplate tags."""
    for tag in soup(["script", "style", "nav", "footer",
                     "header", "aside", "form", "noscript"]):
        tag.decompose()

    paragraphs = soup.find_all(["p", "article", "section", "li", "h1", "h2", "h3"])
    text = "\n".join(t.get_text(separator=" ", strip=True) for t in paragraphs)
    return text[:5000]   # cap per-page


def scrape_with_requests(url: str) -> Optional[str]:
    """Standard HTTP scrape."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        if resp.status_code != 200:
            return None
        soup = BeautifulSoup(resp.text, "html.parser")
        return _clean_text(soup)
    except Exception as e:
        print(f"  ! Failed to scrape {url}: {e}")
        return None


def scraper_agent_node(state: dict) -> dict:
    """
    Scrapes additional content from collected URLs.
    Updates raw_content with full page text.
    """
    urls = state.get("urls", [])
    existing_content = state.get("raw_content", [])

    if not urls:
        print("[SCRAPER AGENT] No URLs to scrape.")
        return {}

    print(f"[SCRAPER AGENT] Scraping {len(urls)} URLs...")

    updated_content = []
    for item in existing_content:
        updated_content.append(item)  # keep existing

    for url in urls:
        if _should_skip(url):
            print(f"  - Skipping {url} (social media)")
            continue

        # Check if already scraped
        if any(c["url"] == url for c in existing_content):
            continue

        print(f"  + Scraping {url}")
        content = scrape_with_requests(url)
        if content:
            updated_content.append({
                "url": url,
                "title": "",  # could extract from soup
                "content": content,
                "source": "requests",
            })
        time.sleep(1)  # polite delay

    print(f"[SCRAPER AGENT] Scraped {len(updated_content) - len(existing_content)} new pages.\n")

    return {"raw_content": updated_content}