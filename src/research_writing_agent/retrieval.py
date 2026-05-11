from __future__ import annotations

import math
import re
from collections import Counter, defaultdict

from .models import Chunk, Evidence


TOKEN_RE = re.compile(r"[A-Za-z0-9_]+|[\u4e00-\u9fff]")
DOMAIN_TERMS = [
    "申报书",
    "结题",
    "技术报告",
    "研究内容",
    "技术路线",
    "创新点",
    "进度计划",
    "考核指标",
    "资料来源",
    "待确认",
    "边缘计算",
    "工程机器人",
    "智能写作",
    "Agent",
    "RAG",
    "DOCX",
    "profiling",
]


def tokenize(text: str) -> list[str]:
    tokens = [m.group(0).lower() for m in TOKEN_RE.finditer(text)]
    tokens.extend(term.lower() for term in DOMAIN_TERMS if term in text)
    return tokens


class BM25Retriever:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.term_freqs = [Counter(tokenize(_chunk_search_text(c))) for c in chunks]
        self.doc_lens = [sum(tf.values()) for tf in self.term_freqs]
        self.avg_len = sum(self.doc_lens) / max(len(self.doc_lens), 1)
        df: defaultdict[str, int] = defaultdict(int)
        for tf in self.term_freqs:
            for term in tf:
                df[term] += 1
        total = max(len(chunks), 1)
        self.idf = {term: math.log(1 + (total - freq + 0.5) / (freq + 0.5)) for term, freq in df.items()}

    def search(self, query: str, top_k: int = 5, filters: dict[str, str] | None = None) -> list[Evidence]:
        filters = {k: v for k, v in (filters or {}).items() if v}
        terms = tokenize(query)
        scored: list[tuple[float, Chunk, str]] = []
        for idx, chunk in enumerate(self.chunks):
            if not _match_filters(chunk, filters):
                continue
            score = self._score(terms, self.term_freqs[idx], self.doc_lens[idx])
            meta_overlap = set(terms).intersection(tokenize(" ".join(chunk.metadata.values())))
            if meta_overlap:
                score += 0.4 * len(meta_overlap)
            if score > 0:
                reason = "关键词/语义近似命中"
                if meta_overlap:
                    reason += "；元数据命中:" + ",".join(sorted(t for t in meta_overlap if len(t) > 1)[:5])
                scored.append((score, chunk, reason))
        scored.sort(key=lambda item: item[0], reverse=True)
        evidences: list[Evidence] = []
        for rank, (score, chunk, reason) in enumerate(scored[:top_k], start=1):
            evidences.append(Evidence(evidence_id=f"E{rank}", chunk=chunk, score=round(score, 4), reason=reason))
        return evidences

    def _score(self, terms: list[str], tf: Counter[str], doc_len: int) -> float:
        k1 = 1.5
        b = 0.75
        score = 0.0
        for term in terms:
            freq = tf.get(term, 0)
            if not freq:
                continue
            numerator = freq * (k1 + 1)
            denominator = freq + k1 * (1 - b + b * doc_len / max(self.avg_len, 1))
            score += self.idf.get(term, 0.0) * numerator / denominator
        return score


def _chunk_search_text(chunk: Chunk) -> str:
    return " ".join([chunk.title, chunk.text, " ".join(chunk.metadata.values())])


def _match_filters(chunk: Chunk, filters: dict[str, str]) -> bool:
    for key, value in filters.items():
        if value not in chunk.metadata.get(key, ""):
            return False
    return True

