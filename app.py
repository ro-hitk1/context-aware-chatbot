import uuid
import streamlit as st

from database.schema import initialize_schema
from database.checkpoint_manager import create_checkpointer

from graph.workflow import build_graph

from ui.sidebar import render_sidebar
from ui.chat_interface import render_chat_interface


@st.cache_resource
def initialize_app():
    """Initialize shared database and graph resources."""

    initialize_schema()

    checkpointer = create_checkpointer()

    graph = build_graph(
        checkpointer=checkpointer
    )

    return graph, checkpointer


def initialize_session():
    """Initialize Streamlit session variables."""

    if "user_id" not in st.session_state:
        st.session_state.user_id = str(uuid.uuid4())

    if "thread_id" not in st.session_state:
        st.session_state.thread_id = str(uuid.uuid4())

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []


def main():
    """Run the Streamlit chatbot application."""

    st.set_page_config(
        page_title="Context-Aware AI Chatbot",
        page_icon="💬",
        layout="centered"
    )

    initialize_session()

    graph, _ = initialize_app()

    render_sidebar()

    # Handle conversation reset
    if st.session_state.get("clear_conversation", False):
        st.session_state.thread_id = str(uuid.uuid4())
        st.session_state.chat_messages = []
        st.session_state.clear_conversation = False

    # Load persisted conversation
    config = {
        "configurable": {
            "thread_id": st.session_state.thread_id,
            "user_id": st.session_state.user_id
        }
    }

    saved_state = graph.get_state(config)

    if saved_state and saved_state.values:
        st.session_state.chat_messages = (
            saved_state.values.get("messages", [])
        )

    # Render chat interface
    render_chat_interface(
        graph=graph,
        thread_id=st.session_state.thread_id,
        user_id=st.session_state.user_id
    )


if __name__ == "__main__":
    main()