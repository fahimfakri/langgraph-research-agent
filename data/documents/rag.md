# Retrieval-Augmented Generation (RAG)

Retrieval-Augmented Generation (RAG) combines a language model with a retrieval step: relevant documents are fetched first and given to the model as context before it answers.

RAG keeps answers grounded in specific sources, so knowledge can be updated by changing the documents rather than retraining the model, and answers can cite where facts came from.

The main weaknesses of RAG are retrieval quality (wrong or missing chunks lead to wrong answers) and the extra latency and infrastructure of a search index.
