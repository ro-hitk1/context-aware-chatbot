import streamlit as st

from langchain_core.messages import HumanMessage

from ui.chat_history import render_chat_history


def render_chat_interface(graph, thread_id, user_id):
    """Render the chat interface and invoke the LangGraph workflow."""

    st.title("Context-Aware AI Chatbot")

    

    # Load existing messages
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    # Display conversation history
    render_chat_history(
        st.session_state.chat_messages
    )

    # Accept user input
    user_input = st.chat_input("Ask me anything...")

    if not user_input:
        return

    # Display user message immediately
    with st.chat_message("user"):
        st.markdown(user_input)

    config = {
        "configurable": {
            "thread_id": thread_id,
            "user_id": user_id
        }
    }

    try:
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):

                result = graph.invoke(
                    {
                        "messages": [
                            HumanMessage(content=user_input)
                        ]
                    },
                    config=config
                )

                messages = result.get("messages", [])

                st.session_state.chat_messages = messages

                # Display latest assistant response
                latest_response = next(
                    (
                        message
                        for message in reversed(messages)
                        if message.type == "ai"
                    ),
                    None
                )

                if latest_response:
                    st.markdown(latest_response.content)

    except Exception as error:
        st.error(
            f"Unable to generate a response: {error}"
        )