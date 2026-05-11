# Architecture

## Goal

The project implements a local-first writing agent for engineering research documents. It keeps facts traceable to source documents and treats generated content as a draft requiring human confirmation.

## Layers

1. Document ingestion: read TXT, Markdown and DOCX.
2. Chunking: preserve headings, semantic blocks and source metadata.
3. Retrieval: BM25 baseline with future vector/reranker extension points.
4. Planning: convert a proposal template into section tasks.
5. Writing: generate section drafts from evidence.
6. Reviewing: check citation gaps, required sections and confirmation items.
7. Formatting: export Markdown, DOCX and run logs.

## Agent Flow

```text
User topic
  -> Planner
  -> Retriever
  -> Writer
  -> Reviewer
  -> Writer revision
  -> Formatter
  -> Human confirmation
```

## Production Extension Points

- Replace `RuleBasedLLM` with a private LLM provider.
- Replace `BM25Retriever` with hybrid retrieval: BM25 + embedding + reranker.
- Move `WritingWorkflow` to LangGraph for persistence, retry and human-in-the-loop.
- Use RAGFlow/Docling/MinerU for complex PDF and table parsing.
- Add FastAPI endpoints and a web review workspace.

