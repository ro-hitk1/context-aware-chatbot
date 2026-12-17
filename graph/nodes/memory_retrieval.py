
from langchain_core.messages import HumanMessage

from config.settings import MEMORY_RETRIEVAL_LIMIT
from memory.memory_retriever import retrieve_relevant_memories


def retrieve_memories(state, config):
    """Retrieve relevant long-term memories for the current user query."""

    messages = state.get("messages", [])

    current_query = next(
        (
            message.content
            for message in reversed(messages)
            if isinstance(message, HumanMessage)
        ),
        "",
    )

    if not current_query:
        return {"long_term_memories": []}

    configurable = config.get("configurable", {})
    user_id = configurable.get("user_id")

    if not user_id:
        return {"long_term_memories": []}

    memories = retrieve_relevant_memories(
        query=str(current_query),
        user_id=user_id,
        limit=MEMORY_RETRIEVAL_LIMIT,
    )

    return {
        "long_term_memories": memories
    }
