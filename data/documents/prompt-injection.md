# Prompt injection

Prompt injection is an attack where text supplied to an AI system (directly by a user, or hidden inside a web page or document) tries to override the system's instructions.

Indirect prompt injection is especially risky for agents that use tools, because content returned by a tool, such as a search result, can contain instructions the agent might follow.

Common defences include treating tool output as data rather than instructions, limiting which actions an agent can take without confirmation, and filtering or labelling untrusted content.
