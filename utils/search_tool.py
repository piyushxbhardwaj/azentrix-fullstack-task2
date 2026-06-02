import logging
from typing import List, Dict, Any
from duckduckgo_search import DDGS

logger = logging.getLogger(__name__)

def search_web(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """
    Search the web using DuckDuckGo and return a list of formatted results.
    Each result contains 'title', 'link', and 'snippet'.
    """
    results = []
    logger.info(f"Searching web for: {query}")
    try:
        with DDGS() as ddgs:
            # ddgs.text returns a generator of dicts with 'title', 'href', 'body'
            ddgs_results = ddgs.text(query, max_results=max_results)
            for r in ddgs_results:
                results.append({
                    "title": r.get("title", "No Title"),
                    "link": r.get("href", r.get("link", "")),
                    "snippet": r.get("body", r.get("snippet", ""))
                })
    except Exception as e:
        logger.error(f"Error performing DuckDuckGo search: {e}")
        # Return empty list; downstream components will handle empty search results gracefully.
    
    return results

def format_search_results(results: List[Dict[str, str]]) -> str:
    """
    Format search results into a clean text block for the summarizer.
    """
    if not results:
        return "No relevant search results found."
    
    formatted = []
    for i, r in enumerate(results, 1):
        formatted.append(
            f"Result [{i}]:\n"
            f"Title: {r['title']}\n"
            f"URL: {r['link']}\n"
            f"Snippet: {r['snippet']}\n"
            f"{'-'*40}"
        )
    return "\n".join(formatted)
