import streamlit as st

from langchain_core.messages import HumanMessage, AIMessage


def render_chat_history(messages):
    """Render conversation messages in Streamlit chat format."""

    if not messages:
        st.info("No conversation history yet. Start chatting!")
        return

    for message in messages:

        if isinstance(message, HumanMessage):
            role = "user"

        elif isinstance(message, AIMessage):
            role = "assistant"

        else:
            continue

        with st.chat_message(role):
            content = message.content

            if isinstance(content, str):
                st.markdown(content)
            else:
                st.write(content)