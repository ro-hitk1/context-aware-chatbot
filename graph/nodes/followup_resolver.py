
from datetime import datetime

from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
)

from llm.model import get_chat_model
from llm.prompts import FOLLOWUP_RESOLVER_PROMPT
from config.settings import RECENT_MESSAGE_COUNT


def resolve_followup(state):
    """Rewrite context-dependent questions as standalone questions."""

    messages = state.get("messages", [])
    conversation_summary = state.get("conversation_summary", "")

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
        return {"standalone_question": ""}

    current_question = messages[latest_user_index].content

    if not isinstance(current_question, str):
        current_question = str(current_question)

    current_question = current_question.strip()

    if not current_question:
        return {"standalone_question": ""}

    # Use the current system date for relative-date resolution.
    current_date = datetime.now().astimezone().date()

    previous_messages = messages[:latest_user_index]

    # No previous context: preserve the original question.
    if not previous_messages and not conversation_summary:
        return {
            "standalone_question": current_question
        }

    prompt = [
        SystemMessage(
            content=(
                f"{FOLLOWUP_RESOLVER_PROMPT}\n\n"
                "ADDITIONAL RULES:\n"
                "1. The current date is "
                f"{current_date.isoformat()}.\n"
                "2. Resolve relative dates such as yesterday, "
                "today, and tomorrow using this current date.\n"
                "3. Do not use dates from old documents or previous "
                "news reports to resolve relative dates.\n"
                "4. If the latest question introduces a new topic, "
                "do not force it into the previous topic.\n"
                "5. Use previous conversation only when it is "
                "necessary to understand the latest question.\n"
                "6. Preserve the user's original intent and "
                "specific details.\n"
                "7. Do not invent missing facts or assumptions.\n"
                "8. Return only the standalone question. "
                "Do not explain your rewriting."
            )
        )
    ]

    if conversation_summary:
        prompt.append(
            SystemMessage(
                content=(
                    "Previous conversation summary "
                    "(use only when relevant):\n"
                    f"{conversation_summary}"
                )
            )
        )

    prompt.extend(
        previous_messages[-RECENT_MESSAGE_COUNT:]
    )

    prompt.append(
        HumanMessage(
            content=(
                "Rewrite this latest question as a standalone "
                "question. Resolve relative dates using the "
                "current date supplied above:\n"
                f"{current_question}"
            )
        )
    )

    llm = get_chat_model(temperature=0)

    response = llm.invoke(prompt)

    standalone_question = response.content.strip()

    if not standalone_question:
        standalone_question = current_question

    return {
        "standalone_question": standalone_question
    }
