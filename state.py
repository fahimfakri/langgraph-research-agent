"""
state.py - The shared "memory" that every node in the graph reads and writes.

LangGraph passes this dictionary from node to node. Each node returns only the
keys it wants to change, and LangGraph merges them into the state.

Most keys are simply OVERWRITTEN each turn (e.g. `question`, `answer`).
`history` is different: it uses a *reducer* (operator.add), so new turns are
APPENDED to the list instead of replacing it. Together with the checkpointer
(see graph.py), this is how the agent remembers earlier turns.
"""

import operator
from typing import Annotated, TypedDict


class ResearchState(TypedDict, total=False):
    # --- input for this turn ---
    question: str            # what the user just asked

    # --- written by the planner ---
    topics: list[str]        # topics found in the question (kept for follow-ups)
    plan: list[str]          # which tools to call, e.g. ["search_documents", "web_search"]
    is_follow_up: bool       # True if we reused topics from the previous turn

    # --- written by the researcher ---
    results: list[dict]      # raw findings returned by the tools
    tool_errors: list[str]   # tools that failed this turn (handled gracefully)

    # --- written by the responder / error handler ---
    answer: str              # final text shown to the user
    sources: list[str]       # citations for the answer
    error: str               # set when the agent cannot answer

    # --- conversation memory (appended, never overwritten) ---
    history: Annotated[list[dict], operator.add]
