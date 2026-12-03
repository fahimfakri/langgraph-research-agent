# LangGraph Research Agent: Design Write-up

**Author:** Muhammad Fahim bin Mohamad Fakri

## 1. Architecture

The agent is a LangGraph `StateGraph` with four nodes and two decision points (conditional edges). The graph is compiled with a `MemorySaver` checkpointer, so the state of each conversation (`thread_id`) is saved after every step.

```mermaid
flowchart LR
    START([START]) --> planner
    planner -->|topic found| researcher
    planner -->|no topic| handle_error
    researcher -->|has results| responder
    researcher -->|no results| handle_error
    responder --> END([END])
    handle_error --> END
    researcher -. calls .-> T1[(web_search<br/>simulated web)]
    researcher -. calls .-> T2[(search_documents<br/>local docs)]
    MS[(MemorySaver<br/>checkpointer)] -. saves state per thread_id .- planner
```

| Node | Responsibility |
|---|---|
| **planner** | Finds the topics in the question. If there are none but the question refers back ("them", "it", "more"), it reuses the topics saved from the last turn. It then picks tools: "latest/news" means web search, "what is/explain" means documents, otherwise both. |
| **researcher** | Calls every planned tool for every topic through a small tool registry (`call_tool(name, topic)`). A failing tool is caught, logged in `tool_errors`, and the researcher falls back to the documents. |
| **responder** | Groups findings by topic, numbers each unique source, and writes the answer with `[n]` citations and a source list. Appends the turn to `history`. |
| **handle_error** | Returns a friendly message (unknown topic, or all tools failed) and lists the topics it can research. |

**State** is a `TypedDict`. Most fields are overwritten each turn; `history` uses an `operator.add` reducer so turns are appended. Fields like `topics` survive between turns because of the checkpointer, which is what makes follow-up questions work.

## 2. Design decisions and trade-offs

- **Rule-based planner and responder instead of an LLM.** The project runs offline with no API key and always gives the same output, so it is easy to test and demo. The trade-off is that keyword rules understand far less language than an LLM. Each node is a plain function, so it can be swapped for an LLM call later without changing the graph.
- **Simulated web search.** A fixed dataset with real URLs keeps the demo reproducible and free. The trade-off is that the "latest" information is not actually live.
- **One researcher node that loops over tools, rather than one node per tool.** This keeps the graph small and easy to read; adding a tool means adding one function to the registry. The trade-off is that tools run one after another instead of in parallel.
- **Two separate decision points.** Checking for errors after planning and after researching keeps each node focused on one job, and every failure path ends in the same `handle_error` node.
- **In-memory checkpointer.** `MemorySaver` is the simplest way to show persistence across turns and separate threads. The trade-off is that memory is lost when the program stops.

## 3. What I would improve with more time

1. Use an LLM (with structured output) in the planner to understand any topic and decompose complex questions, and in the responder to write a real summary instead of listing findings.
2. Connect a real search API (e.g. Tavily) and a vector store for document retrieval.
3. Switch to a SQLite or Postgres checkpointer so conversations survive restarts.
4. Run tools in parallel with LangGraph's `Send` API, and add a "reflect" node that loops back to the researcher when results are too thin.
5. Treat tool output as untrusted data (prompt-injection defence) before an LLM ever reads it.

## 4. A challenge I faced and how I solved it

**Problem:** results from the previous question leaked into the next answer. Because the checkpointer saves the whole state, fields like `results` and `tool_errors` from turn 1 were still there in turn 2, so a follow-up answer could show old sources and old error notes.

**Solution:** I separated the state into two kinds of fields. *Per-turn* fields (`results`, `tool_errors`, `sources`, `error`) are reset by the planner at the start of every turn. *Memory* fields are kept on purpose: `topics` (overwritten only when a new topic is found) and `history` (appended through a reducer). A test (`test_follow_up_reuses_topics_from_memory`) checks that a follow-up reuses the topics while starting with fresh results.
