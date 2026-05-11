from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Document:
    document_id: str
    title: str
    path: Path
    text: str
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    document_id: str
    title: str
    source_path: Path
    text: str
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Evidence:
    evidence_id: str
    chunk: Chunk
    score: float
    reason: str

    @property
    def source_label(self) -> str:
        section = self.chunk.metadata.get("section_title", "")
        page = self.chunk.metadata.get("page_no", "")
        suffix = []
        if section:
            suffix.append(f"章节:{section}")
        if page:
            suffix.append(f"页码:{page}")
        detail = "，".join(suffix)
        return f"{self.chunk.source_path.name}" + (f"（{detail}）" if detail else "")


@dataclass(frozen=True)
class SectionSpec:
    section_id: str
    name: str
    goal: str
    keywords: list[str] = field(default_factory=list)
    required: bool = True
    output_style: str = "formal"


@dataclass
class SectionPlan:
    topic: str
    sections: list[SectionSpec]
    required_inputs: list[str] = field(default_factory=list)


@dataclass
class SectionDraft:
    section: SectionSpec
    content: str
    evidences: list[Evidence] = field(default_factory=list)
    todo_items: list[str] = field(default_factory=list)
    review_findings: list[str] = field(default_factory=list)
    revision_round: int = 0


@dataclass
class ReviewFinding:
    severity: str
    section_id: str
    message: str
    suggestion: str


@dataclass
class WorkflowResult:
    topic: str
    plan: SectionPlan
    drafts: list[SectionDraft]
    findings: list[ReviewFinding]
    todo_items: list[str]
    run_log: list[dict[str, Any]]

