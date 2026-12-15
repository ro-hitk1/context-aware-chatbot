from langchain_core.messages import HumanMessage, AIMessage


def get_latest_user_message(messages):
    """Return the most recent user message."""

    return next(
        (
            message
            for message in reversed(messages)
            if isinstance(message, HumanMessage)
        ),
        None
    )


def get_latest_assistant_message(messages):
    """Return the most recent assistant message."""

    return next(
        (
            message
            for message in reversed(messages)
            if isinstance(message, AIMessage)
        ),
        None
    )


def get_recent_messages(messages, limit=15):
    """Return the most recent messages without modifying their content."""

    if limit <= 0:
        return []

    return messages[-limit:]


def get_messages_before_latest_user(messages):
    """Return conversation history preceding the latest user message."""

    latest_user_index = next(
        (
            index
            for index in range(len(messages) - 1, -1, -1)
            if isinstance(messages[index], HumanMessage)
        ),
        None
    )

    if latest_user_index is None:
        return messages

    return messages[:latest_user_index]