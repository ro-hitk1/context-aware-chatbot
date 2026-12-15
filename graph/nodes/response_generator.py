from langchain_core.messages import AIMessage, SystemMessage

from llm.model import get_chat_model
from llm.prompts import SYSTEM_PROMPT
from utils.context_builder import build_context


def generate_response(state):
    """Generate a response using managed conversation context."""

    messages = state.get("messages", [])

    if not messages:
        return {}

    # Build context without duplicating the current question
    prompt = build_context(
        messages=messages,
        conversation_summary=state.get(
            "conversation_summary", ""
        ),
        long_term_memories=state.get(
            "long_term_memories", []
        ),
        standalone_question=state.get(
            "standalone_question", ""
        )
    )

    if not prompt:
        return {}

    # Add system instructions
    prompt.insert(
        0,
        SystemMessage(content=SYSTEM_PROMPT)
    )

    # Initialize the centralized LLM
    llm = get_chat_model()

    # Generate response
    response = llm.invoke(prompt)

    return {
        "messages": [
            AIMessage(content=str(response.content))
        ]
    }