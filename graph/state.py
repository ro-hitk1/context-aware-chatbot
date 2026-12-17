
from typing import Annotated, TypedDict, Any

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class ChatState(TypedDict, total=False):
    """Shared state for the context-aware chatbot."""

    # Conversation messages
    messages: Annotated[list[AnyMessage], add_messages]

    # Conversation context management
    conversation_summary: str
    summarized_message_count: int
    context_tokens: int

    # Long-term memory
    long_term_memories: list[str]

    # Follow-up resolution
    standalone_question: str

    # Response generation
    response: str

    # ==============================
    # WEB RESEARCH FIELDS
    # ==============================

    needs_web_search: bool
    research_query: str
    research_results: list[dict[str, Any]]
    research_sources: list[dict[str, Any]]
    research_summary: str
    research_context: str
    research_status: str
    research_error: str
