
from langgraph.graph import StateGraph, START, END

from graph.state import ChatState

# Existing nodes
from graph.nodes.memory_retrieval import retrieve_memories
from graph.nodes.context_manager import manage_context
from graph.nodes.followup_resolver import resolve_followup
from graph.nodes.response_generator import generate_response
from graph.nodes.memory_extractor import extract_memories

# Web research nodes
from graph.nodes.web_research_router import web_research_router
from graph.nodes.web_research import conduct_web_research

# Conditional routing
from graph.edges.routing import route_after_research_decision


def build_graph(checkpointer=None):
    """Build and compile the conversational chatbot workflow."""

    workflow = StateGraph(ChatState)

    # Register existing nodes
    workflow.add_node("memory_retrieval", retrieve_memories)
    workflow.add_node("context_manager", manage_context)
    workflow.add_node("followup_resolver", resolve_followup)

    # Register web research nodes
    workflow.add_node("web_research_router", web_research_router)
    workflow.add_node("web_research", conduct_web_research)

    # Register response and memory nodes
    workflow.add_node("response_generator", generate_response)
    workflow.add_node("memory_extractor", extract_memories)

    # Initial workflow
    workflow.add_edge(START, "memory_retrieval")
    workflow.add_edge("memory_retrieval", "context_manager")
    workflow.add_edge("context_manager", "followup_resolver")

    # Decide whether web research is required
    workflow.add_edge(
        "followup_resolver",
        "web_research_router"
    )

    # Route based on the research decision
    workflow.add_conditional_edges(
        "web_research_router",
        route_after_research_decision,
        {
            "research": "web_research",
            "no_research": "response_generator",
        }
    )

    # Research results flow into response generation
    workflow.add_edge(
        "web_research",
        "response_generator"
    )

    # Continue the existing workflow
    workflow.add_edge(
        "response_generator",
        "memory_extractor"
    )

    workflow.add_edge(
        "memory_extractor",
        END
    )

    # Compile graph with optional persistence
    graph = workflow.compile(
        checkpointer=checkpointer
    )

    return graph
