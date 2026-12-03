"""Simple tests for the research agent. Run with:  pytest -q"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from graph import build_graph  # noqa: E402


def run(graph, question, thread="t1"):
    config = {"configurable": {"thread_id": thread}}
    graph.invoke({"question": question}, config)
    return graph.get_state(config).values


def test_answer_has_sources_from_both_tools():
    state = run(build_graph(), "Compare RAG and fine-tuning")
    assert state["topics"] == ["rag", "fine-tuning"]
    assert state["plan"] == ["search_documents", "web_search"]
    assert "Sources:" in state["answer"]
    tools_used = {r["tool"] for r in state["results"]}
    assert tools_used == {"search_documents", "web_search"}


def test_follow_up_reuses_topics_from_memory():
    graph = build_graph()
    run(graph, "Compare RAG and fine-tuning")
    state = run(graph, "Any recent news on them?")
    assert state["is_follow_up"] is True
    assert state["topics"] == ["rag", "fine-tuning"]
    assert state["plan"] == ["web_search"]
    assert len(state["history"]) == 2          # both turns remembered


def test_threads_are_separate():
    graph = build_graph()
    run(graph, "What is LangGraph?", thread="a")
    state = run(graph, "Tell me more about it", thread="b")   # no memory in thread b
    assert "couldn't answer" in state["answer"]


def test_unknown_topic_is_handled_gracefully():
    state = run(build_graph(), "Tell me about quantum computing")
    assert "couldn't answer" in state["answer"]
    assert state["sources"] == []


def test_web_outage_falls_back_to_documents(monkeypatch):
    monkeypatch.setenv("SIMULATE_WEB_OUTAGE", "1")
    state = run(build_graph(), "Any recent news on prompt injection?")
    assert state["tool_errors"]                                  # failure recorded
    assert all(r["tool"] == "search_documents" for r in state["results"])
    assert "some tools failed" in state["answer"]
