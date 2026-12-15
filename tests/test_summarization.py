from langchain_core.messages import HumanMessage, AIMessage

from memory import summarizer


class FakeResponse:
    def __init__(self, content):
        self.content = content


class FakeChatModel:
    def __init__(self, response):
        self.response = response
        self.received_prompt = None

    def invoke(self, prompt):
        self.received_prompt = prompt
        return FakeResponse(self.response)


def test_summarize_conversation(monkeypatch):
    """Verify that older messages are summarized."""

    fake_model = FakeChatModel(
        "User is building a Python chatbot."
    )

    monkeypatch.setattr(
        summarizer,
        "get_chat_model",
        lambda **kwargs: fake_model
    )

    messages = [
        HumanMessage(content="I am building a chatbot."),
        AIMessage(content="Which framework are you using?"),
        HumanMessage(content="I am using LangGraph.")
    ]

    result = summarizer.summarize_conversation(
        previous_summary="User is learning Python.",
        older_messages=messages
    )

    assert result == "User is building a Python chatbot."
    assert fake_model.received_prompt is not None

    prompt_text = "\n".join(
        str(message.content)
        for message in fake_model.received_prompt
    )

    assert "User is learning Python." in prompt_text
    assert "I am using LangGraph." in prompt_text


def test_summarize_without_messages():
    """Verify that an empty message list preserves the previous summary."""

    previous_summary = "User is learning Python."

    result = summarizer.summarize_conversation(
        previous_summary=previous_summary,
        older_messages=[]
    )

    assert result == previous_summary


def test_summarize_without_previous_summary(monkeypatch):
    """Verify summarization works without an existing summary."""

    fake_model = FakeChatModel(
        "User is learning LangGraph."
    )

    monkeypatch.setattr(
        summarizer,
        "get_chat_model",
        lambda **kwargs: fake_model
    )

    messages = [
        HumanMessage(content="I am learning LangGraph.")
    ]

    result = summarizer.summarize_conversation(
        previous_summary="",
        older_messages=messages
    )

    assert result == "User is learning LangGraph."