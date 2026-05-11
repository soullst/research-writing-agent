from __future__ import annotations

from typing import Protocol

from .models import Evidence, SectionSpec


class LLMProvider(Protocol):
    def draft_section(self, topic: str, section: SectionSpec, evidences: list[Evidence]) -> str:
        ...

    def revise_section(self, draft: str, review_messages: list[str]) -> str:
        ...


class RuleBasedLLM:
    """Offline generator used for demos and tests.

    Production deployments can replace this class with an OpenAI-compatible
    provider, a private LLM service, or a workflow platform node.
    """

    def draft_section(self, topic: str, section: SectionSpec, evidences: list[Evidence]) -> str:
        if not evidences:
            return (
                f"本节围绕“{topic}”的{section.name}展开。当前知识库缺少足够资料支撑正式表述，"
                "建议补充指南要求、历史项目案例、测试数据和成果证明后再生成正式版本。\n\n"
                "待人工确认：本节关键事实、指标数值、项目周期和成果承诺。"
            )
        refs = "、".join(ev.evidence_id for ev in evidences[:3])
        evidence_summary = "；".join(_compress(ev.chunk.text, 80) for ev in evidences[:3])
        keyword_text = "、".join(section.keywords[:5]) if section.keywords else "资料复用、事实核验、格式输出"
        return (
            f"本节围绕“{topic}”中的{section.name}进行说明，重点体现{keyword_text}。"
            f"根据检索资料 {refs}，已有材料显示：{evidence_summary}。"
            f"因此，本项目应以可检索、可追溯、可复核为原则，形成面向工程科研资料的协同写作能力，"
            f"并在正式提交前由项目负责人核对指标、周期、预算和成果承诺。\n\n"
            f"引用来源：{refs}\n"
            "待人工确认：量化指标、承担单位、项目周期、预算安排和最终成果形式。"
        )

    def revise_section(self, draft: str, review_messages: list[str]) -> str:
        if not review_messages:
            return draft
        additions = "\n".join(f"- {msg}" for msg in review_messages)
        return f"{draft}\n\n修订说明：已根据审查意见补充风险提示，仍需人工确认以下问题：\n{additions}"


def _compress(text: str, limit: int) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1] + "…"

