"""
graph.py - Wires the nodes together into a LangGraph StateGraph.

    START -> planner -> (decision) -> researcher -> (decision) -> responder -> END
                  |                             |
                  +-------> handle_error <------+  -> END

The MemorySaver checkpointer saves the state after every step, keyed by a
`thread_id`. Calling the graph again with the same thread_id continues the
same conversation, so topics and history survive between turns.
"""

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from nodes import (handle_error, planner, researcher, responder,
                   route_after_planner, route_after_research)
from state import ResearchState


def build_graph(checkpointer=None):
    builder = StateGraph(ResearchState)

    # 1) Nodes
    builder.add_node("planner", planner)
    builder.add_node("researcher", researcher)
    builder.add_node("responder", responder)
    builder.add_node("handle_error", handle_error)

    # 2) Edges
    builder.add_edge(START, "planner")
    builder.add_conditional_edges(
        "planner", route_after_planner,
        {"researcher": "researcher", "handle_error": "handle_error"},
    )
    builder.add_conditional_edges(
        "researcher", route_after_research,
        {"responder": "responder", "handle_error": "handle_error"},
    )
    builder.add_edge("responder", END)
    builder.add_edge("handle_error", END)

    # 3) Compile with a checkpointer -> state persists between calls
    return builder.compile(checkpointer=checkpointer or MemorySaver())
