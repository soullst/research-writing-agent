# Contributing

## Development

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
PYTHONPATH=src python3 -m research_writing_agent.cli demo
```

## Pull Request Checklist

- Keep generated claims traceable to evidence.
- Add or update tests for workflow, retrieval or formatter changes.
- Do not commit confidential project documents.
- If adding LLM providers, keep offline rule-based mode working.
- Keep DOCX template handling backward compatible.

