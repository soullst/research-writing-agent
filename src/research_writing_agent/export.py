from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from .models import Evidence, ReviewFinding, SectionDraft, WorkflowResult


class MarkdownExporter:
    def export(self, result: WorkflowResult, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            f"# {result.topic} - 申报书初稿",
            "",
            "> 本文由工程科研资料智能写作与任务协同 Agent 生成。事实、指标、预算和成果承诺必须人工复核。",
            "",
            "## 目录",
            "",
        ]
        for draft in result.drafts:
            lines.append(f"- {draft.section.name}")
        lines.append("")
        for draft in result.drafts:
            lines.extend([f"## {draft.section.name}", "", draft.content, ""])
            lines.extend(["### 本节引用", ""])
            if draft.evidences:
                for evidence in draft.evidences:
                    lines.append(_format_evidence(evidence))
            else:
                lines.append("- 无")
            lines.append("")
        lines.extend(["## 全局审查发现", ""])
        for finding in result.findings:
            lines.append(f"- **{finding.severity}** [{finding.section_id}] {finding.message} 建议：{finding.suggestion}")
        lines.extend(["", "## 待人工确认项", ""])
        for item in result.todo_items:
            lines.append(f"- {item}")
        path.write_text("\n".join(lines), encoding="utf-8")
        return path


class DocxExporter:
    def export(self, result: WorkflowResult, path: Path) -> Path:
        from docx import Document

        path.parent.mkdir(parents=True, exist_ok=True)
        doc = Document()
        doc.add_heading(f"{result.topic} - 申报书初稿", level=0)
        doc.add_paragraph("本文由工程科研资料智能写作与任务协同 Agent 生成。事实、指标、预算和成果承诺必须人工复核。")
        for draft in result.drafts:
            doc.add_heading(draft.section.name, level=1)
            for paragraph in draft.content.split("\n"):
                if paragraph.strip():
                    doc.add_paragraph(paragraph.strip())
            doc.add_heading("本节引用", level=2)
            if draft.evidences:
                for evidence in draft.evidences:
                    doc.add_paragraph(_format_evidence(evidence), style="List Bullet")
            else:
                doc.add_paragraph("无", style="List Bullet")
        doc.add_heading("全局审查发现", level=1)
        for finding in result.findings:
            doc.add_paragraph(f"{finding.severity} [{finding.section_id}] {finding.message} 建议：{finding.suggestion}", style="List Bullet")
        doc.add_heading("待人工确认项", level=1)
        for item in result.todo_items:
            doc.add_paragraph(item, style="List Bullet")
        doc.save(path)
        return path


def write_run_log(result: WorkflowResult, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    serializable = {
        "topic": result.topic,
        "todo_items": result.todo_items,
        "findings": [_finding_to_dict(item) for item in result.findings],
        "run_log": result.run_log,
    }
    path.write_text(json.dumps(serializable, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def _format_evidence(evidence: Evidence) -> str:
    text = " ".join(evidence.chunk.text.split())
    if len(text) > 150:
        text = text[:149] + "…"
    return f"- [{evidence.evidence_id}] {evidence.source_label} score={evidence.score}：{text}"


def _finding_to_dict(finding: ReviewFinding) -> dict[str, Any]:
    return asdict(finding)


def draft_to_dict(draft: SectionDraft) -> dict[str, Any]:
    return {
        "section": asdict(draft.section),
        "content": draft.content,
        "evidences": [ev.evidence_id for ev in draft.evidences],
        "todo_items": draft.todo_items,
        "review_findings": draft.review_findings,
        "revision_round": draft.revision_round,
    }

