"""
nodes.py - The four nodes of the graph and the two routing functions.

    planner       -> decides WHAT to research and WHICH tools to use
    researcher    -> calls the tools and collects results
    responder     -> writes the answer with numbered sources
    handle_error  -> gives a friendly message when we cannot answer

Each node is a plain Python function: it receives the current state and
returns a dict with only the keys it wants to update.
"""

import re

from state import ResearchState
from tools import KNOWN_TOPICS, TOPIC_TITLES, call_tool, find_topics

# Words that suggest the user wants fresh information -> use web search.
RECENT_WORDS = ["latest", "recent", "news", "new", "update", "updates", "current", "today"]
# Words that suggest the user wants background knowledge -> use documents.
BACKGROUND_WORDS = ["what is", "what are", "explain", "define", "how does", "how do", "overview", "basics"]
# Words that point back to the previous turn ("tell me more about IT").
FOLLOW_UP_WORDS = ["it", "its", "they", "them", "their", "this", "that", "those", "these", "more"]


def _mentions(text: str, words: list[str]) -> bool:
    """True if any of the words/phrases appears as a whole word in text."""
    text = text.lower()
    return any(re.search(rf"\b{re.escape(w)}\b", text) for w in words)


# ==========================================================================
# Node 1: planner
# ==========================================================================
def planner(state: ResearchState) -> dict:
    question = state["question"]
    topics = find_topics(question)
    is_follow_up = False

    # No topic in this question? If it refers back ("it", "them", "more")
    # and we have topics from the previous turn, reuse them.
    # This is where the persisted state is actually USED.
    if not topics and state.get("topics") and _mentions(question, FOLLOW_UP_WORDS):
        topics = state["topics"]
        is_follow_up = True

    # Fresh values for this turn (so results from the last turn don't leak in).
    reset = {"results": [], "tool_errors": [], "sources": [], "error": ""}

    if not topics:
        return {
            **reset,
            "plan": [],
            "is_follow_up": False,
            "error": "I don't have sources on that topic yet.",
        }

    # Decide which tools to use.
    wants_recent = _mentions(question, RECENT_WORDS)
    wants_background = _mentions(question, BACKGROUND_WORDS)
    if wants_recent and not wants_background:
        plan = ["web_search"]
    elif wants_background and not wants_recent:
        plan = ["search_documents"]
    else:
        plan = ["search_documents", "web_search"]  # unclear or both -> use both

    return {**reset, "topics": topics, "plan": plan, "is_follow_up": is_follow_up}


# ==========================================================================
# Node 2: researcher
# ==========================================================================
def researcher(state: ResearchState) -> dict:
    results, tool_errors = [], []

    for topic in state["topics"]:
        for tool_name in state["plan"]:
            try:
                results.extend(call_tool(tool_name, topic))
            except Exception as exc:  # graceful error handling: never crash
                tool_errors.append(f"{tool_name} failed for '{topic}': {exc}")

        # Fallback: if every planned tool failed for this topic, try the
        # local documents so the user still gets something useful.
        got_topic = any(r["topic"] == topic for r in results)
        if not got_topic and "search_documents" not in state["plan"]:
            try:
                results.extend(call_tool("search_documents", topic))
            except Exception as exc:
                tool_errors.append(f"search_documents failed for '{topic}': {exc}")

    update = {"results": results, "tool_errors": tool_errors}
    if not results:
        update["error"] = "All research tools failed or returned nothing."
    return update


# ==========================================================================
# Node 3: responder
# ==========================================================================
def responder(state: ResearchState) -> dict:
    lines = []
    if state.get("is_follow_up"):
        lines.append(f"(Follow-up on your earlier topic: {', '.join(state['topics'])})\n")

    # Give every unique source a number, so the answer can cite [1], [2], ...
    source_numbers: dict[str, int] = {}
    for r in state["results"]:
        source_numbers.setdefault(r["source"], len(source_numbers) + 1)

    for topic in state["topics"]:
        lines.append(f"## {TOPIC_TITLES.get(topic, topic)}")
        for r in state["results"]:
            if r["topic"] == topic:
                lines.append(f"- {r['content']} [{source_numbers[r['source']]}]")
        lines.append("")

    if state.get("tool_errors"):
        lines.append("Note: some tools failed, so this answer uses the remaining sources:")
        lines += [f"  - {e}" for e in state["tool_errors"]]
        lines.append("")

    # Build the source list from the results (title + where it came from).
    titles = {r["source"]: (r["title"], r["tool"]) for r in state["results"]}
    sources = [f"[{n}] {titles[src][0]} - {src} ({titles[src][1]})"
               for src, n in source_numbers.items()]
    lines.append("Sources:")
    lines += sources
    answer = "\n".join(lines)

    turn = {"question": state["question"], "topics": state["topics"],
            "tools": state["plan"], "answer": answer}
    return {"answer": answer, "sources": sources, "history": [turn]}


# ==========================================================================
# Node 4: handle_error
# ==========================================================================
def handle_error(state: ResearchState) -> dict:
    known = ", ".join(KNOWN_TOPICS)
    answer = (f"Sorry, I couldn't answer that. {state.get('error', '')}\n"
              f"Topics I can research: {known}.")
    turn = {"question": state["question"], "topics": [], "tools": [], "answer": answer}
    return {"answer": answer, "sources": [], "history": [turn]}


# ==========================================================================
# Routing functions (used by the conditional edges in graph.py)
# ==========================================================================
def route_after_planner(state: ResearchState) -> str:
    """Planner found nothing to research -> error, otherwise -> researcher."""
    return "handle_error" if state.get("error") else "researcher"


def route_after_research(state: ResearchState) -> str:
    """We have results -> responder, otherwise -> error."""
    return "responder" if state.get("results") else "handle_error"
