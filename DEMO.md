# Demo guide (about 3 minutes)

## Recording plan

1. **Show the graph (20 s).** Open `graph.py`: "Four nodes, two conditional edges, compiled with a MemorySaver checkpointer."
2. **Run `python demo.py` (2 min)** and point at the `-> [node]` lines as they print:
   - Q1 *"What is LangGraph and what are the latest updates?"* -> planner chooses **both tools**; answer has numbered sources.
   - Q2 *"Compare RAG and fine-tuning"* -> **multi-step query**: 2 topics x 2 tools = 4 tool calls, 10 results.
   - Q3 *"Any recent news on them?"* -> **state across turns**: planner prints *"follow-up, reused topics from memory"*; only `web_search` runs.
   - Q4 *"Tell me about quantum computing"* -> conditional edge goes to `handle_error`, no crash.
   - Q5 with web outage -> `web_search` fails, researcher **falls back** to documents, answer notes the failure.
   - The end prints the **saved history** for the thread, and shows a new thread starts empty.
3. **Optional live part (30 s):** `python main.py`, ask a question, ask a follow-up with "it", then type `/history`.

## Questions you may get (and short answers)

**Why LangGraph instead of a simple loop?**
The flow is explicit: nodes, edges and state are visible and testable, branching is declared with conditional edges, and persistence comes built-in through checkpointers.

**Where is the "decision" in your agent?**
Two routing functions in `nodes.py`: `route_after_planner` (topic found or not) and `route_after_research` (results or not). The planner also decides which tools to call.

**How does memory work?**
`MemorySaver` saves the state after every node, keyed by `thread_id`. Next call with the same `thread_id` loads it. `history` has an `operator.add` reducer so it appends; `topics` stays so follow-ups can reuse it.

**How is a tool called?**
The planner writes tool names into `plan`. The researcher calls `call_tool(name, topic)`, which looks the function up in the `TOOLS` dictionary.

**What error cases do you handle?**
Unknown topic (routed to `handle_error`), a tool raising an exception (caught, logged, fallback to documents), and all tools failing (routed to `handle_error`).

**Why no LLM?**
To run offline, free and deterministic for the demo and tests. Each node is a normal function, so the planner or responder can be replaced by an LLM call without touching the graph.

**How would you scale it?**
Real search API and vector store, Postgres checkpointer, parallel tool calls with `Send`, and an LLM planner with structured output.
