from __future__ import annotations

import re

from .models import Chunk, Document


HEADING_RE = re.compile(r"^(#{1,6}\s+|[一二三四五六七八九十]+[、.．]|\\d+[.．、])(.+)$")


def chunk_documents(documents: list[Document], chunk_size: int = 700, overlap: int = 80) -> list[Chunk]:
    chunks: list[Chunk] = []
    for doc in documents:
        blocks = semantic_blocks(doc.text)
        current = ""
        current_section = ""
        doc_chunk_index = 1
        for block in blocks:
            heading = detect_heading(block)
            if heading:
                current_section = heading
            if not current:
                current = block
            elif len(current) + len(block) + 2 <= chunk_size:
                current = f"{current}\n{block}"
            else:
                emitted = _emit_chunks(doc, current, current_section, doc_chunk_index, chunk_size, overlap)
                chunks.extend(emitted)
                doc_chunk_index += len(emitted)
                current = block
        if current:
            chunks.extend(_emit_chunks(doc, current, current_section, doc_chunk_index, chunk_size, overlap))
    return chunks


def semantic_blocks(text: str) -> list[str]:
    normalized = text.replace("\r\n", "\n")
    blocks = [block.strip() for block in re.split(r"\n\s*\n", normalized) if block.strip()]
    if len(blocks) > 1:
        return blocks
    lines = [line.strip() for line in normalized.splitlines() if line.strip()]
    return lines if lines else [normalized.strip()]


def detect_heading(block: str) -> str:
    first = block.splitlines()[0].strip()
    match = HEADING_RE.match(first)
    if match and len(first) <= 80:
        return first.lstrip("#").strip()
    return ""


def _emit_chunks(doc: Document, text: str, section_title: str, start_index: int, chunk_size: int, overlap: int) -> list[Chunk]:
    pieces = hard_split(text, chunk_size, overlap)
    out: list[Chunk] = []
    for offset, piece in enumerate(pieces):
        out.append(
            Chunk(
                chunk_id=f"{doc.document_id}-c{start_index + offset:04d}",
                document_id=doc.document_id,
                title=doc.title,
                source_path=doc.path,
                text=piece,
                metadata=doc.metadata | {"section_title": section_title, "chunk_index": str(start_index + offset)},
            )
        )
    return out


def hard_split(text: str, chunk_size: int, overlap: int) -> list[str]:
    if len(text) <= chunk_size:
        return [text.strip()]
    sentences = re.split(r"(?<=[。！？；;.!?])", text)
    pieces: list[str] = []
    current = ""
    for sentence in sentences:
        if not sentence:
            continue
        if len(current) + len(sentence) <= chunk_size:
            current += sentence
        else:
            if current:
                pieces.append(current.strip())
            prefix = current[-overlap:] if overlap and current else ""
            current = prefix + sentence
    if current:
        pieces.append(current.strip())
    return pieces
