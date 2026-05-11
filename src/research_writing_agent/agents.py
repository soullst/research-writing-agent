from __future__ import annotations

from .llm import LLMProvider
from .models import Evidence, ReviewFinding, SectionDraft, SectionPlan, SectionSpec
from .retrieval import BM25Retriever


class PlannerAgent:
    def __init__(self, sections: list[SectionSpec]):
        self.sections = sections

    def plan(self, topic: str) -> SectionPlan:
        required_inputs = [
            "项目周期",
            "承担单位",
            "预算口径",
            "可量化考核指标",
            "专利/论文/软件著作权成果清单",
        ]
        return SectionPlan(topic=topic, sections=self.sections, required_inputs=required_inputs)


class RetrieverAgent:
    def __init__(self, retriever: BM25Retriever, top_k: int):
        self.retriever = retriever
        self.top_k = top_k

    def retrieve_for_section(self, topic: str, section: SectionSpec) -> list[Evidence]:
        query = " ".join([topic, section.name, section.goal, *section.keywords])
        return self.retriever.search(query, top_k=self.top_k)


class WriterAgent:
    def __init__(self, llm: LLMProvider):
        self.llm = llm

    def write(self, topic: str, section: SectionSpec, evidences: list[Evidence]) -> SectionDraft:
        content = self.llm.draft_section(topic, section, evidences)
        todo_items = []
        if "待人工确认" in content:
            todo_items.append(f"《{section.name}》存在待人工确认项。")
        if not evidences:
            todo_items.append(f"《{section.name}》未检索到证据，需要补充资料。")
        return SectionDraft(section=section, content=content, evidences=evidences, todo_items=todo_items)

    def revise(self, draft: SectionDraft, findings: list[ReviewFinding]) -> SectionDraft:
        messages = [finding.message for finding in findings if finding.section_id == draft.section.section_id]
        if not messages:
            return draft
        draft.content = self.llm.revise_section(draft.content, messages)
        draft.review_findings.extend(messages)
        draft.revision_round += 1
        return draft


class ReviewerAgent:
    KPI_TERMS = ["指标", "提升", "%", "ms", "万元", "专利", "论文", "软件著作权"]

    def review(self, plan: SectionPlan, drafts: list[SectionDraft]) -> list[ReviewFinding]:
        findings: list[ReviewFinding] = []
        by_section = {draft.section.section_id: draft for draft in drafts}
        for section in plan.sections:
            draft = by_section.get(section.section_id)
            if not draft:
                findings.append(
                    ReviewFinding(
                        severity="high",
                        section_id=section.section_id,
                        message=f"缺少必需章节《{section.name}》。",
                        suggestion="重新运行 Planner 或补齐模板章节。",
                    )
                )
                continue
            if section.required and not draft.content.strip():
                findings.append(
                    ReviewFinding(
                        severity="high",
                        section_id=section.section_id,
                        message=f"章节《{section.name}》为空。",
                        suggestion="补充资料后重新生成。",
                    )
                )
            if not draft.evidences:
                findings.append(
                    ReviewFinding(
                        severity="medium",
                        section_id=section.section_id,
                        message=f"章节《{section.name}》没有可追溯引用。",
                        suggestion="补充指南、历史材料或技术报告作为证据。",
                    )
                )
            if any(term in draft.content for term in self.KPI_TERMS) and "待人工确认" not in draft.content:
                findings.append(
                    ReviewFinding(
                        severity="medium",
                        section_id=section.section_id,
                        message=f"章节《{section.name}》包含指标或成果承诺，但未标记人工确认。",
                        suggestion="将指标、预算、成果数量加入待确认项。",
                    )
                )
            if "引用来源" not in draft.content and draft.evidences:
                findings.append(
                    ReviewFinding(
                        severity="low",
                        section_id=section.section_id,
                        message=f"章节《{section.name}》有证据但正文未显式列出引用来源。",
                        suggestion="在章节末尾列出引用编号。",
                    )
                )
        findings.extend(self._cross_section_checks(drafts))
        if not findings:
            findings.append(
                ReviewFinding(
                    severity="info",
                    section_id="GLOBAL",
                    message="未发现结构性问题，仍需人工核对项目周期、预算和成果承诺。",
                    suggestion="进入人工复核。",
                )
            )
        return findings

    def _cross_section_checks(self, drafts: list[SectionDraft]) -> list[ReviewFinding]:
        findings: list[ReviewFinding] = []
        project_names = set()
        for draft in drafts:
            for marker in ["项目名称：", "项目名："]:
                if marker in draft.content:
                    value = draft.content.split(marker, 1)[1].splitlines()[0].strip()
                    if value:
                        project_names.add(value)
        if len(project_names) > 1:
            findings.append(
                ReviewFinding(
                    severity="high",
                    section_id="GLOBAL",
                    message="检测到多个项目名称口径。",
                    suggestion="建立全局事实表并统一项目名称。",
                )
            )
        return findings


class FormatterAgent:
    def __init__(self, markdown_exporter, docx_exporter):
        self.markdown_exporter = markdown_exporter
        self.docx_exporter = docx_exporter

    def export(self, result, output_dir):
        markdown_path = self.markdown_exporter.export(result, output_dir / "申报书初稿.md")
        docx_path = self.docx_exporter.export(result, output_dir / "申报书初稿.docx")
        return {"markdown": markdown_path, "docx": docx_path}

