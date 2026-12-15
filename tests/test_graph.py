from langchain_core.messages import HumanMessage, AIMessage

from graph.workflow import build_graph

from graph.nodes import (
    memory_retrieval,
    response_generator,
    memory_extractor,
)


class FakeResponse:
    def __init__(self, content):
        self.content = content


class FakeChatModel:
    def __init__(self, response):
        self.response = response

    def invoke(self, messages):
        return FakeResponse(self.response)


def test_graph_generates_response(monkeypatch):
    """Verify that the graph processes a question and returns an answer."""

    # Mock long-term memory retrieval
    monkeypatch.setattr(
        memory_retrieval,
        "retrieve_relevant_memories",
        lambda **kwargs: []
    )

    # Mock response generation
    monkeypatch.setattr(
        response_generator,
        "get_chat_model",
        lambda **kwargs: FakeChatModel(
            "Hello! How can I help you?"
        )
    )

    # Mock memory extraction
    monkeypatch.setattr(
        memory_extractor,
        "get_chat_model",
        lambda **kwargs: FakeChatModel("NONE")
    )

    graph = build_graph()

    result = graph.invoke(
        {
            "messages": [
                HumanMessage(content="Hello")
            ]
        },
        config={
            "configurable": {
                "thread_id": "test-thread",
                "user_id": "test-user"
            }
        }
    )

    messages = result["messages"]

    assert len(messages) == 2
    assert isinstance(messages[0], HumanMessage)
    assert isinstance(messages[-1], AIMessage)
    assert messages[-1].content == "Hello! How can I help you?"