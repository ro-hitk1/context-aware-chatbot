
"""LangGraph node for conducting Tavily web research."""

from research.research_service import ResearchService


def conduct_web_research(state: dict) -> dict:
    """Retrieve and process web sources for the user's question."""

    query = state.get("research_query", "")

    if not isinstance(query, str) or not query.strip():
        return {
            "research_results": [],
            "research_sources": [],
            "research_summary": "",
            "research_context": "",
            "research_status": "no_query",
            "research_error": "",
        }

    query = query.strip()

    try:
        research_service = ResearchService()

        result = research_service.conduct_research(
            query=query,
            max_results=5,
            search_depth="basic",
            topic="general",
        )

        # DEBUG: Inspect Tavily research output
        print("\n========== WEB RESEARCH DEBUG ==========")
        print("Query:", query)
        print("Status:", result.get("research_status"))
        print("Summary:", result.get("research_summary"))

        print("\nRetrieved sources:")

        for source in result.get("research_sources", []):
            print("Title:", source.get("title"))
            print("URL:", source.get("url"))
            print("Date:", source.get("published_date"))
            print("Content:", source.get("content", "")[:500])
            print("---------------------------------------")

        print("========================================\n")

        return {
            "research_results": result.get("research_results", []),
            "research_sources": result.get("research_sources", []),
            "research_summary": result.get("research_summary", ""),
            "research_context": result.get("research_context", ""),
            "research_status": result.get(
                "research_status", "completed"
            ),
            "research_error": result.get("research_error", ""),
        }

    except Exception as error:
        print("\nWEB RESEARCH ERROR:", str(error))

        return {
            "research_results": [],
            "research_sources": [],
            "research_summary": "",
            "research_context": "",
            "research_status": "failed",
            "research_error": str(error),
        }
