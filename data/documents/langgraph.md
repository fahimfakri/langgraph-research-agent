# LangGraph overview

LangGraph is an open-source library from the LangChain team for building stateful, multi-step AI agents as graphs, where each node is a step and edges decide what runs next.

A LangGraph application shares one state object between all nodes; each node returns a partial update, and reducers control how updates are merged (for example, appending to a list instead of replacing it).

Conditional edges let the graph choose the next node at runtime based on the current state, which is how agents branch, retry, or stop.

Checkpointers save the state after each step under a thread ID, which gives agents memory across turns and makes it possible to resume or inspect a conversation.
