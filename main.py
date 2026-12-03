"""
main.py - Interactive command-line chat with the research agent.

Run:  python main.py

Commands:
  /history  show the turns stored in the agent's state
  /state    show the current topics and plan
  /new      start a new conversation (new thread_id = fresh memory)
  /graph    print the graph as a Mermaid diagram
  /quit     exit
"""

import uuid

from graph import build_graph


def ask(graph, question: str, thread_id: str) -> str:
    """Send one question to the agent and print which nodes ran."""
    config = {"configurable": {"thread_id": thread_id}}

    # stream_mode="updates" yields {node_name: what_that_node_returned}
    for step in graph.stream({"question": question}, config, stream_mode="updates"):
        for node, update in step.items():
            detail = ""
            if node == "planner" and update.get("plan"):
                detail = f"topics={update['topics']} tools={update['plan']}"
                if update.get("is_follow_up"):
                    detail += " (follow-up, reused topics from memory)"
            elif node == "researcher":
                detail = f"{len(update.get('results', []))} results"
                if update.get("tool_errors"):
                    detail += f", {len(update['tool_errors'])} tool error(s)"
            print(f"   -> [{node}] {detail}")

    return graph.get_state(config).values["answer"]


def main():
    graph = build_graph()
    thread_id = str(uuid.uuid4())
    print("Research agent ready. Ask about: LangGraph, RAG, fine-tuning, prompt injection.")
    print("Commands: /history /state /new /graph /quit\n")

    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not question:
            continue

        config = {"configurable": {"thread_id": thread_id}}
        if question == "/quit":
            break
        elif question == "/new":
            thread_id = str(uuid.uuid4())
            print("Started a new conversation (memory cleared).\n")
        elif question == "/history":
            history = graph.get_state(config).values.get("history", [])
            for i, turn in enumerate(history, 1):
                print(f"  {i}. {turn['question']}  -> topics={turn['topics']} tools={turn['tools']}")
            print()
        elif question == "/state":
            values = graph.get_state(config).values
            print(f"  topics={values.get('topics')} plan={values.get('plan')} "
                  f"turns={len(values.get('history', []))}\n")
        elif question == "/graph":
            print(graph.get_graph().draw_mermaid())
        else:
            print(f"\nAgent:\n{ask(graph, question, thread_id)}\n")


if __name__ == "__main__":
    main()
