
from typing import Any

from research.search_service import WebSearchService
from research.source_processor import SourceProcessor


class ResearchService:
    """Orchestrate web search, source processing, and research preparation."""

    def __init__(self):
        self.search_service = WebSearchService()
        self.source_processor = SourceProcessor()

    def conduct_research(
        self,
        query: str,
        max_results: int = 5,
        search_depth: str = "basic",
        topic: str = "general",
    ) -> dict[str, Any]:
        """Search the web and prepare structured research context."""

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Research query cannot be empty.")

        if (
            not isinstance(max_results, int)
            or isinstance(max_results, bool)
            or not 1 <= max_results <= 20
        ):
            raise ValueError("max_results must be between 1 and 20.")

        if search_depth not in {"basic", "advanced"}:
            raise ValueError(
                "search_depth must be 'basic' or 'advanced'."
            )

        if topic not in {"general", "news", "finance"}:
            raise ValueError(
                "topic must be 'general', 'news', or 'finance'."
            )

        query = query.strip()

        # Step 1: Execute Tavily searches.
        search_response = self.search_service.search_web(
            query=query,
            max_results=max_results,
            search_depth=search_depth,
            topic=topic,
        )

        raw_results = search_response.get("results", [])

        # Step 2: Classify sources against the actual user question.
        sources = self.source_processor.process_sources(
            results=raw_results,
            query=query,
        )

        # Step 3: Identify candidate result sources.
        candidate_sources = [
            source
            for source in sources
            if source.get("source_type")
            == "possible_completed_result"
        ]

        # Step 4: Determine research status.
        if candidate_sources:
            research_context = (
                self.source_processor.format_sources_for_llm(
                    candidate_sources
                )
            )

            # Candidate evidence found; not independently verified.
            research_status = "unverified"

        elif sources:
            research_context = (
                self.source_processor.format_sources_for_llm(
                    sources
                )
            )

            research_status = "unverified"

        else:
            research_context = (
                "No usable web sources were retrieved."
            )

            research_status = "no_results"

        # Step 5: Return structured research data.
        return {
            "query": query,
            "research_summary": "",
            "research_results": raw_results,
            "research_sources": sources,
            "research_context": research_context,
            "research_status": research_status,
            "research_error": "",
        }
