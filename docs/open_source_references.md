# Open Source References

This project is not a fork of any existing project. It borrows architectural ideas from established open-source RAG and Agent systems while keeping a small local-first implementation.

## RAGFlow

Reference: https://github.com/infiniflow/ragflow

Useful ideas:

- RAG pipeline built around document understanding.
- Chunking and citation are first-class concerns.
- Good reference for complex document ingestion in future versions.

## Dify

Reference: https://github.com/langgenius/dify

Useful ideas:

- Workflow-driven LLM applications.
- Knowledge base management and retrieval testing.
- Useful reference for productizing the workflow as an internal app.

## LangGraph

Reference: https://github.com/langchain-ai/langgraph

Useful ideas:

- Stateful agent orchestration.
- Retry, persistence, human-in-the-loop and long-running workflows.
- Future replacement for the current small workflow state machine.

## Haystack

Reference: https://github.com/deepset-ai/haystack

Useful ideas:

- Production RAG pipeline components.
- Retriever, ranker and generator separation.
- Evaluation-oriented architecture.

## Design Decision

The MVP keeps retrieval and workflow code small so the project can be explained in interviews and run without external services. The code is intentionally modular so each internal component can later be replaced by one of the mature systems above.

