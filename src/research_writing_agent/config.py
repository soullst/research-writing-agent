from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class WorkflowConfig:
    chunk_size: int = 700
    chunk_overlap: int = 80
    top_k: int = 5
    max_review_rounds: int = 1
    require_citation_for_claims: bool = True


DEFAULT_CONFIG = WorkflowConfig()

