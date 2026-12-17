
import re
from typing import Any
from urllib.parse import urlparse


class SourceProcessor:
    """Clean, classify, and organize web research sources."""

    PREVIEW_TITLE_KEYWORDS = (
        "preview",
        "match prediction",
        "match predictions",
        "playing xi",
        "pitch report",
        "expert form guide",
    )

    LIVE_KEYWORDS = (
        "upcoming",
        "match yet to begin",
        "yet to begin",
        "live score",
        "live scoring",
        "scheduled",
        "tomorrow",
    )

    RESULT_KEYWORDS = (
        "won by",
        "beat ",
        "defeated ",
        "match result",
        "result:",
        "innings victory",
        "won the match",
        "won the odi",
        "won the test",
        "all out",
    )

    @staticmethod
    def _extract_fixture_details(
        query: str,
    ) -> tuple[list[str], str]:
        """Extract team names and date from a match question."""

        normalized = query.lower()

        match = re.search(
            r"\b(.+?)\s+(?:vs\.?|versus|against)\s+(.+)",
            normalized,
        )

        teams = []

        if match:
            left_team = match.group(1)
            right_team = match.group(2)

            left_team = re.sub(
                r"^(?:who won|who was the winner of|result of)\s+"
                r"(?:the\s+)?",
                "",
                left_team,
            )

            left_team = re.sub(
                r"\b(?:cricket|match)\b",
                "",
                left_team,
            ).strip()

            right_team = re.split(
                r"\b(?:cricket match|match|game|on)\b",
                right_team,
                maxsplit=1,
            )[0].strip()

            if left_team and right_team:
                teams = [left_team, right_team]

        date_match = re.search(
            r"\b(\d{1,2})\s+"
            r"(january|february|march|april|may|june|july|"
            r"august|september|october|november|december)\s+"
            r"(\d{4})\b",
            normalized,
        )

        requested_date = ""

        if date_match:
            day, month, year = date_match.groups()
            requested_date = f"{day} {month} {year}"

        return teams, requested_date

    @classmethod
    def classify_source(
        cls,
        title: str,
        content: str,
        query: str = "",
    ) -> str:
        """
        Classify a source against the requested match.

        Classification is heuristic and does not prove accuracy.
        """

        title_lower = title.lower()
        content_lower = content.lower()
        combined_text = f"{title_lower} {content_lower}"

        # Reject preview and prediction titles.
        if any(
            keyword in title_lower
            for keyword in cls.PREVIEW_TITLE_KEYWORDS
        ):
            return "preview_or_prediction"

        # Reject upcoming or incomplete live pages.
        if any(
            keyword in combined_text
            for keyword in cls.LIVE_KEYWORDS
        ):
            return "live_or_upcoming"

        # Check for result-related language.
        has_result_language = any(
            keyword in combined_text
            for keyword in cls.RESULT_KEYWORDS
        )

        if not has_result_language:
            return "unclassified"

        # Fixture matching requires a user query.
        if not query:
            return "unverified_match_context"

        teams, requested_date = cls._extract_fixture_details(query)

        if len(teams) != 2 or not requested_date:
            return "unverified_match_context"

        # Reject obvious A-team fixtures.
        if re.search(
            r"\b(?:india|sri lanka)\s+a\b",
            combined_text,
        ):
            return "unrelated_match"

        # Both requested teams must appear.
        if not all(team in combined_text for team in teams):
            return "unrelated_match"

        # The requested date must appear in the source.
        if requested_date not in combined_text:
            return "unrelated_match"

        return "possible_completed_result"

    @classmethod
    def process_sources(
        cls,
        results: list[dict[str, Any]],
        query: str = "",
    ) -> list[dict[str, Any]]:
        """Validate, classify, and deduplicate research sources."""

        processed_sources = []
        seen_urls = set()

        for result in results:
            url = (result.get("url") or "").strip()
            title = (result.get("title") or "").strip()
            content = (result.get("content") or "").strip()

            if not url or not content:
                continue

            parsed_url = urlparse(url)

            if (
                parsed_url.scheme not in {"http", "https"}
                or not parsed_url.netloc
            ):
                continue

            normalized_url = url.rstrip("/").lower()

            if normalized_url in seen_urls:
                continue

            seen_urls.add(normalized_url)

            source_type = cls.classify_source(
                title=title,
                content=content,
                query=query,
            )

            processed_sources.append({
                "title": title or parsed_url.netloc,
                "url": url,
                "content": content,
                "score": result.get("score", 0.0),
                "published_date": result.get("published_date"),
                "source_type": source_type,
            })

        return processed_sources

    @staticmethod
    def format_sources_for_llm(
        sources: list[dict[str, Any]],
    ) -> str:
        """Format classified sources for the response-generation LLM."""

        if not sources:
            return "No usable web sources were retrieved."

        formatted_sources = []

        for index, source in enumerate(sources, start=1):
            formatted_sources.append(
                f"""
Source {index}
Title: {source['title']}
URL: {source['url']}
Publication date: {source.get('published_date') or 'Not available'}
Source classification: {source.get('source_type', 'unclassified')}

IMPORTANT:
This classification is heuristic. It does not prove that the
source is accurate or that it supports the requested answer.

Content:
{source['content']}
"""
            )

        return "\n".join(formatted_sources)
