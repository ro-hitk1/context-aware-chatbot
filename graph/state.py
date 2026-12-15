from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class ChatState(TypedDict):
    """Shared state for the context-aware chatbot."""

    messages: Annotated[list[AnyMessage], add_messages]

    conversation_summary: str

    # Number of transcript messages already incorporated
    # into the conversation summary.
    summarized_message_count: int

    long_term_memories: list[str]

    standalone_question: str

    context_tokens: int