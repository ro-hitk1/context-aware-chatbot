
import re
from datetime import datetime, timedelta
from typing import Any, Optional

from research.tavily_client import TavilySearchClient


class WebSearchService:
    """General-purpose, date-aware web search service."""

    NEWS_KEYWORDS = (
        "news",
        "headlines",
        "breaking",
        "latest updates",
        "current affairs",
        "politics",
        "political",
        "government",
        "election",
        "war",
        "conflict",
        "international relations",
        "sports news",
        "technology news",
        "business news",
        "entertainment news",
        "health news",
        "science news",
    )

    FINANCE_KEYWORDS = (
        "stock market",
        "stock price",
        "share price",
        "financial report",
        "financial results",
        "company earnings",
        "exchange rate",
        "forex",
        "cryptocurrency price",
        "market analysis",
        "investment market",
        "quarterly earnings",
    )

    SPORTS_KEYWORDS = (
        "cricket",
        "odi",
        "test match",
        "t20",
        "ipl",
        "football",
        "soccer",
        "basketball",
        "tennis",
        "hockey",
        "badminton",
        "rugby",
        "formula 1",
        "f1",
        "olympics",
        "match",
    )

    RESULT_KEYWORDS = (
        "who won",
        "who wins",
        "match result",
        "final result",
        "scorecard",
        "result of",
        "winner",
        "winning team",
        "final score",
    )

    RELATIVE_DATE_PATTERNS = {
        "today": 0,
        "yesterday": 1,
        "day before yesterday": 2,
    }

    def __init__(self):
        self.client = TavilySearchClient()

    @staticmethod
    def _current_date() -> datetime:
        """Get the current local date."""

        return datetime.now().astimezone().replace(
            hour=0,
            minute=0,
            second=0,
            microsecond=0,
        )

    @classmethod
    def _resolve_relative_date(
        cls,
        query: str,
    ) -> Optional[str]:
        """Convert relative date expressions into explicit dates."""

        normalized = query.lower()
        current_date = cls._current_date()

        for expression, days_ago in sorted(
            cls.RELATIVE_DATE_PATTERNS.items(),
            key=lambda item: len(item[0]),
            reverse=True,
        ):
            if re.search(
                rf"\b{re.escape(expression)}\b",
                normalized,
            ):
                resolved_date = current_date - timedelta(
                    days=days_ago
                )
                return resolved_date.strftime("%Y-%m-%d")

        last_week_match = re.search(
            r"\blast week\b",
            normalized,
        )

        if last_week_match:
            start = current_date - timedelta(days=7)
            return (
                f"{start.strftime('%Y-%m-%d')} to "
                f"{(current_date - timedelta(days=1)).strftime('%Y-%m-%d')}"
            )

        return None

    @staticmethod
    def _extract_explicit_date(
        query: str,
    ) -> Optional[str]:
        """Extract dates written as YYYY-MM-DD."""

        match = re.search(
            r"\b(\d{4}-\d{2}-\d{2})\b",
            query,
        )

        if match:
            return match.group(1)

        return None

    @classmethod
    def _is_sports_result_query(cls, query: str) -> bool:
        """Identify sports questions asking for match results."""

        normalized = query.lower()

        has_sports_term = any(
            keyword in normalized
            for keyword in cls.SPORTS_KEYWORDS
        )

        has_result_term = any(
            keyword in normalized
            for keyword in cls.RESULT_KEYWORDS
        )

        return has_sports_term and has_result_term

    @classmethod
    def _is_finance_query(cls, query: str) -> bool:
        """Identify financial and market-related queries."""

        normalized = query.lower()

        return any(
            keyword in normalized
            for keyword in cls.FINANCE_KEYWORDS
        )

    @classmethod
    def _is_news_query(cls, query: str) -> bool:
        """Identify requests for recent news."""

        normalized = query.lower()

        if cls._is_sports_result_query(query):
            return False

        return any(
            keyword in normalized
            for keyword in cls.NEWS_KEYWORDS
        )

    @classmethod
    def _select_topic(cls, query: str) -> str:
        """Select the Tavily search topic."""

        if cls._is_finance_query(query):
            return "finance"

        if cls._is_news_query(query):
            return "news"

        return "general"

    @staticmethod
    def _build_sports_queries(
        query: str,
    ) -> list[str]:
        """Build searches focused on completed match results."""

        return [
            f"{query} official match result",
            f"{query} full scorecard final result",
            f"{query} completed match result",
        ]

    @staticmethod
    def _build_news_queries(
        query: str,
        resolved_date: Optional[str] = None,
    ) -> list[str]:
        """Build searches for current or date-specific news."""

        if resolved_date:
            return [
                f"{query} news reported on {resolved_date}",
                f"{query} news headlines {resolved_date}",
                f"{query} developments {resolved_date}",
            ]

        return [
            f"{query} latest news",
            f"{query} recent developments",
            f"{query} verified news reports",
        ]

    @staticmethod
    def _build_finance_queries(query: str) -> list[str]:
        """Build focused financial research queries."""

        return [
            f"{query} financial information",
            f"{query} latest financial data",
        ]

    @staticmethod
    def _process_results(
        results: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Normalize results and remove duplicate URLs."""

        processed_results = []
        seen_urls = set()

        for result in results:
            if not isinstance(result, dict):
                continue

            url = (result.get("url") or "").strip()

            if not url:
                continue

            normalized_url = url.rstrip("/").lower()

            if normalized_url in seen_urls:
                continue

            seen_urls.add(normalized_url)

            processed_results.append({
                "title": result.get("title", ""),
                "url": url,
                "content": result.get("content", ""),
                "score": result.get("score", 0.0),
                "published_date": (
                    result.get("published_date")
                    or result.get("date")
                ),
            })

        processed_results.sort(
            key=lambda item: item.get("score", 0.0),
            reverse=True,
        )

        return processed_results

    def search_web(
        self,
        query: str,
        max_results: int = 5,
        search_depth: str = "basic",
        topic: str = "general",
        time_range: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        days: Optional[int] = None,
        include_domains: Optional[list[str]] = None,
        exclude_domains: Optional[list[str]] = None,
        country: Optional[str] = None,
    ) -> dict[str, Any]:
        """Execute category-aware and date-aware web searches."""

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Search query cannot be empty.")

        query = query.strip()

        if not isinstance(max_results, int) or isinstance(max_results, bool):
            raise ValueError("max_results must be an integer.")

        if not 1 <= max_results <= 20:
            raise ValueError("max_results must be between 1 and 20.")

        if topic not in {"general", "news", "finance"}:
            raise ValueError(
                "topic must be general, news, or finance."
            )

        # Resolve relative dates.
        resolved_date = self._resolve_relative_date(query)

        # Extract explicit dates.
        explicit_date = self._extract_explicit_date(query)

        # Determine the appropriate search topic.
        if topic == "general":
            effective_topic = self._select_topic(query)
        else:
            effective_topic = topic

        # Use explicit dates when present.
        effective_start_date = start_date
        effective_end_date = end_date
        effective_days = days
        effective_time_range = time_range

        if explicit_date:
            effective_start_date = explicit_date
            effective_end_date = explicit_date
            effective_days = None
            effective_time_range = None

        elif resolved_date:
            effective_start_date = resolved_date
            effective_end_date = resolved_date
            effective_days = None
            effective_time_range = None

        # Build category-specific searches.
        if self._is_sports_result_query(query):
            search_queries = self._build_sports_queries(query)

        elif effective_topic == "news":
            search_queries = self._build_news_queries(
                query,
                resolved_date or explicit_date,
            )

        elif effective_topic == "finance":
            search_queries = self._build_finance_queries(query)

        else:
            search_queries = [query]

        all_results = []
        answers = []
        successful_searches = []

        errors = []

        for search_query in search_queries:
            try:
                response = self.client.search(
                    query=search_query,
                    max_results=max_results,
                    search_depth=search_depth,
                    topic=effective_topic,
                    time_range=effective_time_range,
                    start_date=effective_start_date,
                    end_date=effective_end_date,
                    days=effective_days,
                    include_domains=include_domains,
                    exclude_domains=exclude_domains,
                    country=country,
                )

                successful_searches.append(search_query)

                all_results.extend(
                    response.get("results", [])
                )

                answer = response.get("answer", "")

                if answer:
                    answers.append(answer)

            except Exception as error:
                errors.append({
                    "query": search_query,
                    "error": str(error),
                })

                print(
                    f"Search failed for '{search_query}': {error}"
                )

        if not successful_searches:
            raise RuntimeError(
                f"All Tavily searches failed: {errors}"
            )

        processed_results = self._process_results(all_results)

        return {
            "query": query,
            "topic": effective_topic,
            "resolved_date": resolved_date or explicit_date,
            "search_queries": search_queries,
            "successful_searches": successful_searches,
            "failed_searches": errors,
            "answer": answers[0] if answers else "",
            "results": processed_results,
            "total_results": len(processed_results),
        }
