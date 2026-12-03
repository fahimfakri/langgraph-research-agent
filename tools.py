"""
tools.py - The two tools the agent can call, plus a tiny tool-calling mechanism.

Tool 1: web_search        -> simulated web search (reads data/web_results.json)
Tool 2: search_documents  -> document retrieval over local Markdown files
                             (reads data/documents/<topic>.md)

Both tools are deliberately offline so the project runs without API keys and
always gives the same output (easy to demo and to test).
"""

import json
import os
import re
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"

# Topics the agent knows about, and the words that identify each one.
KNOWN_TOPICS = {
    "langgraph": ["langgraph"],
    "rag": ["rag", "retrieval augmented", "retrieval-augmented"],
    "fine-tuning": ["fine-tuning", "fine tuning", "finetuning", "fine-tune", "fine tune"],
    "prompt-injection": ["prompt injection", "prompt-injection"],
    "api": ["api", "apis", "application programming interface"],
    "fahim": ["fahim", "the author", "who made", "who built", "your creator"],
}


# Pretty names used as headings in the answer.
TOPIC_TITLES = {
    "langgraph": "LangGraph",
    "rag": "RAG (Retrieval-Augmented Generation)",
    "fine-tuning": "Fine-tuning",
    "prompt-injection": "Prompt injection",
     "api": "API (Application Programming Interface)",
    "fahim": "Fahim (the author)",
}


def find_topics(text: str) -> list[str]:
    """Return every known topic mentioned in the text (whole-word match)."""
    text = text.lower()
    found = []
    for topic, keywords in KNOWN_TOPICS.items():
        if any(re.search(rf"\b{re.escape(k)}\b", text) for k in keywords):
            found.append(topic)
    return found


# --------------------------------------------------------------------------
# Tool 1: simulated web search
# --------------------------------------------------------------------------
def web_search(topic: str) -> list[dict]:
    """Pretend to search the web for up-to-date pages about a topic.

    Set the environment variable SIMULATE_WEB_OUTAGE=1 to make this tool fail,
    which lets us demonstrate graceful error handling.
    """
    if os.getenv("SIMULATE_WEB_OUTAGE") == "1":
        raise ConnectionError("web search service is unreachable (simulated outage)")

    with open(DATA_DIR / "web_results.json", encoding="utf-8") as f:
        all_results = json.load(f)

    return [
        {
            "tool": "web_search",
            "topic": topic,
            "title": item["title"],
            "content": item["snippet"],
            "source": item["url"],
        }
        for item in all_results.get(topic, [])
    ]


# --------------------------------------------------------------------------
# Tool 2: document retrieval
# --------------------------------------------------------------------------
def search_documents(topic: str) -> list[dict]:
    """Retrieve background paragraphs from the local document collection."""
    path = DATA_DIR / "documents" / f"{topic}.md"
    if not path.exists():
        return []

    text = path.read_text(encoding="utf-8")
    title = text.splitlines()[0].lstrip("# ").strip()
    # Every paragraph after the title becomes one retrieved "chunk".
    paragraphs = [p.strip() for p in text.split("\n\n")[1:] if p.strip()]

    return [
        {
            "tool": "search_documents",
            "topic": topic,
            "title": title,
            "content": paragraph,
            "source": f"data/documents/{topic}.md",
        }
        for paragraph in paragraphs
    ]


# --------------------------------------------------------------------------
# Tool-calling mechanism: the planner writes tool NAMES into the plan,
# and the researcher calls them through this registry.
# --------------------------------------------------------------------------
TOOLS = {
    "web_search": web_search,
    "search_documents": search_documents,
}


def call_tool(name: str, topic: str) -> list[dict]:
    """Look up a tool by name and run it."""
    if name not in TOOLS:
        raise ValueError(f"unknown tool '{name}'")
    return TOOLS[name](topic)
