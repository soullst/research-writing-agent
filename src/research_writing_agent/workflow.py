from __future__ import annotations

from pathlib import Path
from typing import Any

from .agents import FormatterAgent, PlannerAgent, RetrieverAgent, ReviewerAgent, WriterAgent
from .chunking import chunk_documents
from .config import DEFAULT_CONFIG, WorkflowConfig
from .document_io import load_documents
from .export import DocxExporter, MarkdownExporter, write_run_log
from .llm import LLMProvider, RuleBasedLLM
from .models import SectionDraft, WorkflowResult
from .retrieval import BM25Retriever
from .template import load_section_specs


class WritingWorkflow:
    def __init__(
        self,
        knowledge_dir: Path,
        template_path: Path,
        config: WorkflowConfig = DEFAULT_CONFIG,
        llm: LLMProvider | None = None,
    ):
        self.knowledge_dir = knowledge_dir
        self.template_path = template_path
        self.config = config
        self.llm = llm or RuleBasedLLM()
        self.run_log: list[dict[str, Any]] = []

        documents = load_documents(knowledge_dir)
        self._log("documents_loaded", {"count": len(documents)})
        chunks = chunk_documents(documents, chunk_size=config.chunk_size, overlap=config.chunk_overlap)
        self._log("chunks_created", {"count": len(chunks)})
        sections = load_section_specs(template_path)
        self._log("template_loaded", {"section_count": len(sections)})

        self.planner = PlannerAgent(sections)
        self.retriever = RetrieverAgent(BM25Retriever(chunks), top_k=config.top_k)
        self.writer = WriterAgent(self.llm)
        self.reviewer = ReviewerAgent()
        self.formatter = FormatterAgent(MarkdownExporter(), DocxExporter())

    def run(self, topic: str) -> WorkflowResult:
        plan = self.planner.plan(topic)
        self._log("plan_created", {"topic": topic, "sections": [s.name for s in plan.sections]})

        drafts: list[SectionDraft] = []
        for section in plan.sections:
            evidences = self.retriever.retrieve_for_section(topic, section)
            self._log(
                "section_retrieved",
                {"section_id": section.section_id, "section_name": section.name, "evidence_count": len(evidences)},
            )
            draft = self.writer.write(topic, section, evidences)
            drafts.append(draft)
            self._log("section_drafted", {"section_id": section.section_id, "chars": len(draft.content)})

        findings = self.reviewer.review(plan, drafts)
        self._log("review_finished", {"finding_count": len(findings)})

        for _ in range(self.config.max_review_rounds):
            actionable = [f for f in findings if f.severity in {"high", "medium"}]
            if not actionable:
                break
            for draft in drafts:
                self.writer.revise(draft, actionable)
            findings = self.reviewer.review(plan, drafts)
            self._log("revision_round_finished", {"finding_count": len(findings)})

        todo_items = self._collect_todo_items(plan.required_inputs, drafts, findings)
        return WorkflowResult(
            topic=topic,
            plan=plan,
            drafts=drafts,
            findings=findings,
            todo_items=todo_items,
            run_log=self.run_log,
        )

    def export(self, result: WorkflowResult, output_dir: Path) -> dict[str, Path]:
        paths = self.formatter.export(result, output_dir)
        paths["run_log"] = write_run_log(result, output_dir / "run_log.json")
        self._log("export_finished", {key: str(value) for key, value in paths.items()})
        return paths

    def _collect_todo_items(self, required_inputs: list[str], drafts: list[SectionDraft], findings) -> list[str]:
        items = [f"人工确认：{item}" for item in required_inputs]
        for draft in drafts:
            items.extend(draft.todo_items)
        for finding in findings:
            if finding.severity in {"high", "medium"}:
                items.append(f"{finding.message} 建议：{finding.suggestion}")
        return _dedupe(items)

    def _log(self, event: str, payload: dict[str, Any]) -> None:
        self.run_log.append({"event": event, "payload": payload})


def _dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        if item not in seen:
            out.append(item)
            seen.add(item)
    return out

