"""Conditional routing functions for the LangGraph workflow."""


def should_extract_memories(state):
    """Decide whether the latest exchange contains memory candidates."""

    messages = state.get("messages", [])

    if len(messages) < 2:
        return "end"

    return "extract_memories"