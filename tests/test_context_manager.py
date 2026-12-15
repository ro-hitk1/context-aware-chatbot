from langchain_core.messages import HumanMessage, AIMessage

from graph.nodes import context_manager


def configure_test_settings(monkeypatch):
    """Configure small context limits for predictable tests."""

    from config.settings import settings

    monkeypatch.setattr(settings, "RECENT_MESSAGE_COUNT", 2)
    monkeypatch.setattr(settings, "MAX_CONTEXT_TOKENS", 100)
    monkeypatch.setattr(settings, "SUMMARIZATION_THRESHOLD", 0.7)


def create_messages(count):
    """Create alternating user and assistant messages."""

    messages = []

    for index in range(count):
        if index % 2 == 0:
            messages.append(
                HumanMessage(content=f"User message {index}")
            )
        else:
            messages.append(
                AIMessage(content=f"Assistant message {index}")
            )

    return messages


def test_context_manager_skips_summarization_below_threshold(monkeypatch):
    """Verify summarization is skipped when context is within budget."""

    configure_test_settings(monkeypatch)

    monkeypatch.setattr(
        context_manager,
        "count_message_tokens",
        lambda messages: 40
    )

    def unexpected_summarization(**kwargs):
        raise AssertionError("Summarization should not run.")

    monkeypatch.setattr(
        context_manager,
        "summarize_conversation",
        unexpected_summarization
    )

    result = context_manager.manage_context({
        "messages": create_messages(5),
        "conversation_summary": "",
        "summarized_message_count": 0
    })

    assert result == {"context_tokens": 40}


def test_context_manager_summarizes_older_messages(monkeypatch):
    """Verify that only older messages are summarized."""

    configure_test_settings(monkeypatch)

    messages = create_messages(5)
    captured = {}

    def fake_count_tokens(value):
        if isinstance(value, list):
            return 1000 if len(value) == 5 else 20
        return 10

    def fake_summarizer(previous_summary, older_messages):
        captured["previous_summary"] = previous_summary
        captured["older_messages"] = older_messages
        return "Updated conversation summary."

    monkeypatch.setattr(
        context_manager,
        "count_message_tokens",
        fake_count_tokens
    )

    monkeypatch.setattr(
        context_manager,
        "summarize_conversation",
        fake_summarizer
    )

    result = context_manager.manage_context({
        "messages": messages,
        "conversation_summary": "Previous summary.",
        "summarized_message_count": 0
    })

    assert captured["previous_summary"] == "Previous summary."
    assert captured["older_messages"] == messages[:3]

    assert result["conversation_summary"] == (
        "Updated conversation summary."
    )
    assert result["summarized_message_count"] == 3
    assert result["context_tokens"] == 30


def test_context_manager_summarizes_only_new_older_messages(monkeypatch):
    """Verify previously summarized messages are not summarized again."""

    configure_test_settings(monkeypatch)

    messages = create_messages(5)
    captured = {}

    def fake_count_tokens(value):
        if isinstance(value, list):
            return 1000 if len(value) == 5 else 20
        return 10

    def fake_summarizer(previous_summary, older_messages):
        captured["older_messages"] = older_messages
        return "Updated summary."

    monkeypatch.setattr(
        context_manager,
        "count_message_tokens",
        fake_count_tokens
    )

    monkeypatch.setattr(
        context_manager,
        "summarize_conversation",
        fake_summarizer
    )

    result = context_manager.manage_context({
        "messages": messages,
        "conversation_summary": "Existing summary.",
        "summarized_message_count": 2
    })

    assert captured["older_messages"] == messages[2:3]
    assert result["summarized_message_count"] == 3
    assert result["conversation_summary"] == "Updated summary."


def test_context_manager_skips_when_no_new_older_messages(monkeypatch):
    """Verify no summarization occurs when all older messages are covered."""

    configure_test_settings(monkeypatch)

    messages = create_messages(5)

    monkeypatch.setattr(
        context_manager,
        "count_message_tokens",
        lambda value: 1000 if isinstance(value, list) else 10
    )

    def unexpected_summarization(**kwargs):
        raise AssertionError("No new messages should be summarized.")

    monkeypatch.setattr(
        context_manager,
        "summarize_conversation",
        unexpected_summarization
    )

    result = context_manager.manage_context({
        "messages": messages,
        "conversation_summary": "Existing summary.",
        "summarized_message_count": 3
    })

    assert result == {"context_tokens": 1000}