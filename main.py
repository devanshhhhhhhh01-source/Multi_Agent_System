
import os
import json
from typing import TypedDict, List, Optional, Annotated
import operator

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.tools.tavily_search import TavilySearchResults
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

from agents.search_agent import search_agent_node
from agents.scraper_agent import scraper_agent_node
from agents.analysis_agent import analysis_agent_node
from agents.orchestrator import should_continue


# ── Shared State ────────────────────────────────────────────────────────────

class PipelineState(TypedDict):
    query: str                                        # original user query
    urls: Annotated[List[str], operator.add]          # accumulated URLs
    raw_content: Annotated[List[dict], operator.add]  # scraped pages
    analysis: Optional[str]                           # final Gemini analysis
    report: Optional[str]                             # final report
    error: Optional[str]


# ── Build Graph ──────────────────────────────────────────────────────────────

def build_pipeline() -> StateGraph:
    graph = StateGraph(PipelineState)

    graph.add_node("search",   search_agent_node)
    graph.add_node("scrape",   scraper_agent_node)
    graph.add_node("analyze",  analysis_agent_node)

    graph.set_entry_point("search")

    graph.add_edge("search", "scrape")
    graph.add_edge("scrape", "analyze")
    graph.add_edge("analyze", END)

    return graph.compile()


# ── Run ──────────────────────────────────────────────────────────────────────

def run_pipeline(query: str) -> dict:
    pipeline = build_pipeline()

    initial_state: PipelineState = {
        "query": query,
        "urls": [],
        "raw_content": [],
        "analysis": None,
        "report": None,
        "error": None,
    }

    print(f"\n{'='*60}")
    print(f"  MULTI-AGENT PIPELINE STARTED")
    print(f"  Query: {query}")
    print(f"{'='*60}\n")

    result = pipeline.invoke(initial_state)

    print(f"\n{'='*60}")
    print("  FINAL REPORT")
    print(f"{'='*60}")
    print(result.get("report", "No report generated."))

    return result


if __name__ == "__main__":
    query = input("Enter your research query: ").strip()
    if not query:
        query = "Latest developments in open source LLMs 2024"
    run_pipeline(query)