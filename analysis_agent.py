"""
Analysis Agent — uses Gemini to analyze scraped content and generate a final report.
"""

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from typing import Optional


def analysis_agent_node(state: dict) -> dict:
    """
    Analyzes all scraped content using Gemini and generates a comprehensive report.
    """
    query = state["query"]
    raw_content = state.get("raw_content", [])

    if not raw_content:
        return {"report": "No content to analyze.", "error": "No scraped content available."}

    print(f"[ANALYSIS AGENT] Analyzing {len(raw_content)} sources for query: '{query}'")

    # Prepare content summary
    content_summary = "\n\n".join([
        f"Source: {item['url']}\nTitle: {item['title']}\nContent: {item['content'][:2000]}..."
        for item in raw_content
    ])

    # Gemini prompt
    prompt = ChatPromptTemplate.from_template("""
You are an expert research analyst. Based on the user's query and the scraped content from multiple sources, generate a comprehensive, well-structured report.

Query: {query}

Scraped Content:
{content_summary}

Provide:
1. A summary of key findings
2. Detailed analysis with citations to sources
3. Any limitations or conflicting information
4. Recommendations or conclusions

Keep the report concise but informative. Use markdown formatting.
""")

    llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0.3)
    chain = prompt | llm

    try:
        response = chain.invoke({"query": query, "content_summary": content_summary})
        report = response.content.strip()
        print("[ANALYSIS AGENT] Report generated successfully.\n")
        return {"analysis": report, "report": report}
    except Exception as e:
        error_msg = f"Analysis failed: {str(e)}"
        print(f"[ANALYSIS AGENT] Error: {error_msg}")
        return {"report": "Analysis failed.", "error": error_msg}