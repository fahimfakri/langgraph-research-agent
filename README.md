# LangGraph Research Agent

A small research agent built with **LangGraph**. You give it a research question,
it plans which tools to use, collects information, and answers with numbered sources.
It remembers the conversation, so follow-up questions like *"Any recent news on them?"* work.

It runs fully offline (no API key needed): the web search is simulated with a fixed
dataset and documents are local Markdown files, so the demo always gives the same output.

## How it works

```
START -> planner --(has topic?)--> researcher --(got results?)--> responder -> END
             |  no                      |  no
             +------> handle_error <----+ -------------------------------> END
```

| Node | Job |
|------|-----|
| `planner` | Finds topics in the question (or reuses the previous topics for follow-ups) and picks tools: "latest/news" -> web search, "what is/explain" -> documents, otherwise both |
| `researcher` | Calls each planned tool for each topic. If a tool fails, it records the error and falls back to documents |
| `responder` | Writes the answer grouped by topic with `[1]`, `[2]` citations and a source list |
| `handle_error` | Friendly message when the topic is unknown or every tool failed |

**Tools:** `web_search` (simulated web) and `search_documents` (local document retrieval),
called by name through a small registry in `tools.py`.

**Memory:** the graph is compiled with LangGraph's `MemorySaver` checkpointer. Each
conversation has a `thread_id`; state (topics, history) is saved after every step and
loaded again on the next question in the same thread.

## Project structure

```
state.py        shared state (TypedDict); `history` appends instead of overwriting
tools.py        the two tools + tool registry + topic detection
nodes.py        planner, researcher, responder, handle_error + routing functions
graph.py        builds the StateGraph and compiles it with MemorySaver
main.py         interactive chat in the terminal
demo.py         scripted demo (multi-step query, follow-up, errors, saved history)
data/           documents/*.md and web_results.json (the offline "knowledge")
tests/          pytest tests
```

## Setup

Requires Python 3.10+.

```bash
python -m venv venv
# Windows: venv\Scripts\activate      macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python demo.py      # scripted demo, good for recording
python main.py      # chat with the agent yourself
pytest -q           # run the tests
```

In `main.py` you can type `/history`, `/state`, `/new` (fresh memory), `/graph`
(prints the graph as Mermaid) or `/quit`.

Try this conversation:

```
You: Compare RAG and fine-tuning          -> 2 topics x 2 tools
You: Any recent news on them?             -> follow-up, reuses topics from memory
You: Tell me about quantum computing      -> handled gracefully (unknown topic)
You: /history
```

To see the tool-failure handling, simulate a web search outage:

```bash
# macOS/Linux
SIMULATE_WEB_OUTAGE=1 python main.py
# Windows PowerShell
$env:SIMULATE_WEB_OUTAGE="1"; python main.py
```

## Known topics

LangGraph, RAG, fine-tuning, prompt injection. Add a new topic by adding a Markdown file in
`data/documents/`, entries in `data/web_results.json`, and its keywords in `KNOWN_TOPICS`
in `tools.py`.
