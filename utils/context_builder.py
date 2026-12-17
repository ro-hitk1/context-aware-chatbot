
from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
)

from config.settings import RECENT_MESSAGE_COUNT


def build_context(
    messages,
    conversation_summary="",
    long_term_memories=None,
    standalone_question=""
):
    """Build the LLM context from summary, memories, and recent messages."""

    long_term_memories = long_term_memories or []

    # Find the latest user message.
    latest_user_index = next(
        (
            index
            for index in range(len(messages) - 1, -1, -1)
            if isinstance(messages[index], HumanMessage)
        ),
        None,
    )

    if latest_user_index is None:
        return []

    # Separate earlier messages from the current user question.
    previous_messages = messages[:latest_user_index]
    current_question = messages[latest_user_index]

    # Keep only recent conversation history.
    recent_messages = previous_messages[-RECENT_MESSAGE_COUNT:]

    context = []

    if conversation_summary:
        context.append(
            SystemMessage(
                content=(
                    "Older conversation summary:\n"
                    f"{conversation_summary}"
                )
            )
        )

    if long_term_memories:
        memory_text = "\n".join(
            f"- {memory}" for memory in long_term_memories
        )

        context.append(
            SystemMessage(
                content=(
                    "Relevant long-term memories:\n"
                    f"{memory_text}"
                )
            )
        )

    context.extend(recent_messages)

    # Use the resolved question if available.
    context.append(
        HumanMessage(
            content=standalone_question or current_question.content
        )
    )

    return context
