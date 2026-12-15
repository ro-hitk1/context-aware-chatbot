from langchain_core.messages import HumanMessage, AIMessage

from llm.model import get_chat_model
from llm.prompts import MEMORY_EXTRACTION_PROMPT
from memory.long_term_memory import save_memory


def extract_memories(state, config):
    """Extract and save durable user information from the latest exchange."""

    messages = state.get("messages", [])

    # Find the latest user message
    latest_user_index = next(
        (
            index
            for index in range(len(messages) - 1, -1, -1)
            if isinstance(messages[index], HumanMessage)
        ),
        None
    )

    if latest_user_index is None:
        return {}

    user_message = messages[latest_user_index]

    # Find the assistant response following the latest user message
    assistant_response = next(
        (
            message
            for message in messages[latest_user_index + 1:]
            if isinstance(message, AIMessage)
            and not message.tool_calls
        ),
        None
    )

    if assistant_response is None:
        return {}

    # Get user ID from LangGraph configuration
    configurable = config.get("configurable", {})
    user_id = configurable.get("user_id")

    if not user_id:
        return {}

    extraction_prompt = f"""
{MEMORY_EXTRACTION_PROMPT}

Latest user message:
{user_message.content}

Assistant response:
{assistant_response.content}
"""

    # Extract memory candidates
    llm = get_chat_model(temperature=0)
    response = llm.invoke(extraction_prompt)

    extracted_memories = str(response.content).strip()

    if not extracted_memories or extracted_memories.upper() == "NONE":
        return {}

    # Save extracted memories
    for memory in extracted_memories.splitlines():
        memory = memory.strip().lstrip("-• ").strip()

        if memory:
            save_memory(
                user_id=user_id,
                memory=memory
            )

    return {}