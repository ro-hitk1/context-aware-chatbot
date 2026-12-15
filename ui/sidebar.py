import streamlit as st


def render_sidebar():
    """Render sidebar controls and application information."""

    with st.sidebar:
        st.header("Chatbot Settings")

        st.subheader("Conversation")

        if st.button(
            "Clear conversation",
            use_container_width=True
        ):
            st.session_state.clear_conversation = True
            st.rerun()

        st.divider()

        st.subheader("About")

        st.caption(
            "A context-aware conversational chatbot built with "
            "LangGraph, OpenAI, Python, SQLite, and Streamlit."
        )

        st.caption(
            "Conversation history is persisted using SQLite."
        )