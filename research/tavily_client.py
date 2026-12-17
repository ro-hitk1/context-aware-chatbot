
from datetime import date
from typing import Any, Optional, Sequence

from tavily import TavilyClient

from config.settings import TAVILY_API_KEY, TAVILY_ENABLED


class TavilySearchClient:
    """Reusable client wrapper for Tavily web search."""

    VALID_TOPICS = {
        "general",
        "news",
        "finance",
    }

    VALID_SEARCH_DEPTHS = {
        "basic",
        "advanced",
    }

    VALID_TIME_RANGES = {
        "day",
        "week",
        "month",
        "year",
    }

    def __init__(self):
        """Initialize the Tavily client."""

        if not TAVILY_ENABLED or not TAVILY_API_KEY:
            raise ValueError(
                "TAVILY_API_KEY is missing. "
                "Please configure it in your .env file."
            )

        self.client = TavilyClient(
            api_key=TAVILY_API_KEY
        )

    @staticmethod
    def _validate_date(
        value: Optional[str],
        field_name: str,
    ) -> None:
        """Validate dates in YYYY-MM-DD format."""

        if value is None:
            return

        if not isinstance(value, str):
            raise ValueError(
                f"{field_name} must be a string in YYYY-MM-DD format."
            )

        try:
            date.fromisoformat(value)
        except ValueError as error:
            raise ValueError(
                f"{field_name} must use YYYY-MM-DD format."
            ) from error

    @staticmethod
    def _validate_domains(
        domains: Optional[Sequence[str]],
        field_name: str,
    ) -> None:
        """Validate domain filter lists."""

        if domains is None:
            return

        if isinstance(domains, str):
            raise ValueError(
                f"{field_name} must be a list of domain names."
            )

        if not isinstance(domains, (list, tuple)):
            raise ValueError(
                f"{field_name} must be a list or tuple."
            )

        for domain in domains:
            if not isinstance(domain, str) or not domain.strip():
                raise ValueError(
                    f"{field_name} contains an invalid domain."
                )

    def search(
        self,
        query: str,
        max_results: int = 5,
        search_depth: str = "basic",
        topic: str = "general",
        time_range: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        days: Optional[int] = None,
        include_domains: Optional[Sequence[str]] = None,
        exclude_domains: Optional[Sequence[str]] = None,
        country: Optional[str] = None,
    ) -> dict[str, Any]:
        """Search the web using Tavily with optional date filters."""

        # Validate query.
        if not isinstance(query, str) or not query.strip():
            raise ValueError(
                "Search query cannot be empty."
            )

        # Validate result count.
        if (
            not isinstance(max_results, int)
            or isinstance(max_results, bool)
            or not 1 <= max_results <= 20
        ):
            raise ValueError(
                "max_results must be an integer between 1 and 20."
            )

        # Validate search depth.
        if search_depth not in self.VALID_SEARCH_DEPTHS:
            raise ValueError(
                "search_depth must be 'basic' or 'advanced'."
            )

        # Validate topic.
        if topic not in self.VALID_TOPICS:
            raise ValueError(
                "topic must be 'general', 'news', or 'finance'."
            )

        # Validate time range.
        if (
            time_range is not None
            and time_range not in self.VALID_TIME_RANGES
        ):
            raise ValueError(
                "time_range must be day, week, month, or year."
            )

        # Validate dates.
        self._validate_date(
            start_date,
            "start_date",
        )

        self._validate_date(
            end_date,
            "end_date",
        )

        if start_date and end_date and start_date > end_date:
            raise ValueError(
                "start_date cannot be later than end_date."
            )

        # Validate days.
        if days is not None:
            if (
                not isinstance(days, int)
                or isinstance(days, bool)
                or days < 1
            ):
                raise ValueError(
                    "days must be a positive integer."
                )

        # Validate domain filters.
        self._validate_domains(
            include_domains,
            "include_domains",
        )

        self._validate_domains(
            exclude_domains,
            "exclude_domains",
        )

        # Country filtering is supported for general searches.
        if country is not None:
            if not isinstance(country, str) or not country.strip():
                raise ValueError(
                    "country must be a non-empty country name."
                )

            if topic != "general":
                raise ValueError(
                    "country filtering is supported only "
                    "for general searches."
                )

        # Construct Tavily search arguments.
        search_arguments = {
            "query": query.strip(),
            "search_depth": search_depth,
            "topic": topic,
            "max_results": max_results,
            "include_answer": True,
            "include_raw_content": False,
        }

        optional_arguments = {
            "time_range": time_range,
            "start_date": start_date,
            "end_date": end_date,
            "days": days,
            "include_domains": include_domains,
            "exclude_domains": exclude_domains,
            "country": country,
        }

        # Do not send optional arguments whose values are None.
        search_arguments.update({
            key: value
            for key, value in optional_arguments.items()
            if value is not None
        })

        # Execute Tavily search.
        response = self.client.search(
            **search_arguments
        )

        if not isinstance(response, dict):
            raise RuntimeError(
                "Tavily returned an invalid response."
            )

        return response
