from langchain_core.messages import HumanMessage, SystemMessage

from llm.model import get_chat_model
from llm.prompts import SUMMARIZATION_PROMPT


def summarize_conversation(previous_summary: str, older_messages: list):
    """Incrementally summarize older conversation messages."""

    if not older_messages:
        return previous_summary

    conversation_text = "\n".join(
        f"{message.type}: {message.content}"
        for message in older_messages
    )

    prompt = [
        SystemMessage(content=SUMMARIZATION_PROMPT),
        HumanMessage(
            content=f"""
            Previous conversation summary:
            {previous_summary or "No previous summary."}

            New older conversation messages:
            {conversation_text}

            Produce an updated summary incorporating both sources.
            Do not repeat information unnecessarily.
            """
        )
    ]

    llm = get_chat_model(temperature=0)

    response = llm.invoke(prompt)

    return str(response.content).strip()