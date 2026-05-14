"""
Search Agent — uses Tavily to find URLs from multiple sites
"""

import os
from typing import List
from tavily import TavilyClient


def search_agent_node(state: dict) -> dict:
    """
    Searches using Tavily and collects URLs + snippets from multiple sources.
    Returns updated state with URLs and initial content snippets.
    """
    query = state["query"]
    print(f"[SEARCH AGENT] Searching for: '{query}'")

    client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])

    # Search with topic-level control — get 10 results from diverse domains
    response = client.search(
        query=query,
        search_depth="advanced",       # deeper crawl
        max_results=10,
        include_raw_content=True,      # pull raw text where available
        include_answer=False,
    )

    results = response.get("results", [])
    urls: List[str] = []
    raw_content = []

    for r in results:
        url = r.get("url", "")
        title = r.get("title", "")
        content = r.get("raw_content") or r.get("content", "")
        
        if url and content:
            urls.append(url)
            raw_content.append({
                "url": url,
                "title": title,
                "content": content[:4000],   # cap per-page chars
                "source": "tavily",
            })
            print(f"  + [{title[:50]}] {url[:60]}")

    print(f"[SEARCH AGENT] Found {len(urls)} sources.\n")

    return {
        "urls": urls,
        "raw_content": raw_content,
    }