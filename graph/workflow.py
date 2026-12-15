from langgraph.graph import StateGraph, START, END

from graph.state import ChatState

from graph.nodes.memory_retrieval import retrieve_memories
from graph.nodes.context_manager import manage_context
from graph.nodes.followup_resolver import resolve_followup
from graph.nodes.response_generator import generate_response
from graph.nodes.memory_extractor import extract_memories


def build_graph(checkpointer=None):
    """Build and compile the conversational chatbot workflow."""

    workflow = StateGraph(ChatState)

    # Register graph nodes
    workflow.add_node("memory_retrieval", retrieve_memories)
    workflow.add_node("context_manager", manage_context)
    workflow.add_node("followup_resolver", resolve_followup)
    workflow.add_node("response_generator", generate_response)
    workflow.add_node("memory_extractor", extract_memories)

    # Define workflow edges
    workflow.add_edge(START, "memory_retrieval")
    workflow.add_edge("memory_retrieval", "context_manager")
    workflow.add_edge("context_manager", "followup_resolver")
    workflow.add_edge("followup_resolver", "response_generator")
    workflow.add_edge("response_generator", "memory_extractor")
    workflow.add_edge("memory_extractor", END)

    # Compile graph with optional persistence
    graph = workflow.compile(
        checkpointer=checkpointer
    )

    return graph