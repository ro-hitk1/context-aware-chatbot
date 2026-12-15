from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
)

from llm.model import get_chat_model
from llm.prompts import FOLLOWUP_RESOLVER_PROMPT
from config.settings import settings


def resolve_followup(state):
    """Rewrite context-dependent questions as standalone questions."""

    messages = state.get("messages", [])
    conversation_summary = state.get("conversation_summary", "")

    # Find the latest user message and its position
    latest_user_index = next(
        (
            index
            for index in range(len(messages) - 1, -1, -1)
            if isinstance(messages[index], HumanMessage)
        ),
        None
    )

    if latest_user_index is None:
        return {"standalone_question": ""}

    current_question = messages[latest_user_index].content

    if not isinstance(current_question, str):
        current_question = str(current_question)

    # Extract previous conversation without the current question
    previous_messages = messages[:latest_user_index]

    # No previous context available
    if not previous_messages and not conversation_summary:
        return {
            "standalone_question": current_question
        }

    prompt = [
        SystemMessage(content=FOLLOWUP_RESOLVER_PROMPT)
    ]

    if conversation_summary:
        prompt.append(
            SystemMessage(
                content=(
                    "Previous conversation summary:\n"
                    f"{conversation_summary}"
                )
            )
        )

    prompt.extend(
        previous_messages[-settings.RECENT_MESSAGE_COUNT:]
    )

    prompt.append(
        HumanMessage(
            content=(
                "Rewrite this latest question as a standalone question:\n"
                f"{current_question}"
            )
        )
    )

    llm = get_chat_model(temperature=0)

    response = llm.invoke(prompt)

    return {
        "standalone_question": response.content.strip()
    }