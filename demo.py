"""
demo.py - Scripted demo for the video / live demo.

Shows, in order:
  1. a multi-step query (2 topics x 2 tools)
  2. state kept across turns (a follow-up that says "them")
  3. graceful error handling (unknown topic, then a simulated web outage)
  4. the stored conversation history

Run:  python demo.py
"""

import os

from graph import build_graph
from main import ask

QUESTIONS = [
    "What is LangGraph and what are the latest updates?",   # 1 topic, both tools
    "Compare RAG and fine-tuning",                            # multi-step: 2 topics x 2 tools
    "Any recent news on them?",                              # follow-up -> reuses topics, web only
    "Tell me about quantum computing",                        # error: unknown topic
]


def banner(text):
    print("\n" + "=" * 70 + f"\n{text}\n" + "=" * 70)


def main():
    graph = build_graph()
    thread_id = "demo-thread"
    config = {"configurable": {"thread_id": thread_id}}

    for q in QUESTIONS:
        banner(f"You: {q}")
        print(f"\nAgent:\n{ask(graph, q, thread_id)}")

    banner("You: Any recent news on prompt injection?   (web search outage simulated)")
    os.environ["SIMULATE_WEB_OUTAGE"] = "1"
    print(f"\nAgent:\n{ask(graph, 'Any recent news on prompt injection?', thread_id)}")
    os.environ.pop("SIMULATE_WEB_OUTAGE")

    banner("Saved state for this thread (persisted by the checkpointer)")
    for i, turn in enumerate(graph.get_state(config).values["history"], 1):
        print(f"  {i}. {turn['question']}  -> topics={turn['topics']} tools={turn['tools']}")

    banner("A different thread_id starts with empty memory")
    other = {"configurable": {"thread_id": "another-user"}}
    print(f"  history in 'another-user': {graph.get_state(other).values.get('history', [])}")


if __name__ == "__main__":
    main()
