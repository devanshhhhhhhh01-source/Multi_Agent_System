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
        print(f"  [requests error] {url}: {e}")
        return None


def scrape_with_playwright(url: str) -> Optional[str]:
    """
    Playwright fallback for JS-rendered pages.
    Requires: pip install playwright && playwright install chromium
    """
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url, timeout=15000)
            page.wait_for_load_state("networkidle")
            html = page.content()
            browser.close()
        soup = BeautifulSoup(html, "html.parser")
        return _clean_text(soup)
    except Exception as e:
        print(f"  [playwright error] {url}: {e}")
        return None


def scraper_agent_node(state: dict) -> dict:
    """
    Scrapes all URLs from state that don't already have rich content from Tavily.
    Enriches raw_content list with deeper scraped text.
    """
    urls = state.get("urls", [])
    existing = {r["url"] for r in state.get("raw_content", [])}
    new_content = []

    print(f"[SCRAPER AGENT] Scraping {len(urls)} URLs...")

    for url in urls:
        if _should_skip(url):
            print(f"  - Skipping: {url}")
            continue

        # Check if Tavily already gave us good content
        existing_entry = next(
            (r for r in state["raw_content"] if r["url"] == url), None
        )
        if existing_entry and len(existing_entry.get("content", "")) > 500:
            print(f"  ~ Already have content for: {url[:60]}")
            continue  # Tavily content is sufficient

        print(f"  Scraping: {url[:70]}")
        text = scrape_with_requests(url)

        if not text or len(text) < 200:
            # Fallback to Playwright for JS-heavy pages
            print(f"  -> Trying Playwright fallback...")
            text = scrape_with_playwright(url)

        if text and len(text) > 100:
            new_content.append({
                "url": url,
                "title": url,
                "content": text,
                "source": "scraper",
            })
            print(f"  + Scraped {len(text)} chars from {url[:50]}")
        else:
            print(f"  ! No content from {url[:50]}")

        time.sleep(0.5)  # polite delay

    print(f"[SCRAPER AGENT] Added {len(new_content)} newly scraped pages.\n")

    return {"raw_content": new_content}