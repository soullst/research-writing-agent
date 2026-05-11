from __future__ import annotations

import re
from pathlib import Path

from .models import Document


SUPPORTED_SUFFIXES = {".txt", ".md", ".docx"}


def load_documents(root: Path) -> list[Document]:
    if not root.exists():
        raise FileNotFoundError(f"Knowledge directory does not exist: {root}")
    documents: list[Document] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_SUFFIXES:
            continue
        text = read_text(path).strip()
        if not text:
            continue
        metadata = _front_matter(text)
        text = _strip_front_matter(text)
        documents.append(
            Document(
                document_id=_safe_id(path.relative_to(root).as_posix()),
                title=metadata.get("title") or path.stem.replace("_", " "),
                path=path,
                text=text,
                metadata=metadata
                | {
                    "file_name": path.name,
                    "source_type": path.suffix.lower().lstrip("."),
                },
            )
        )
    return documents


def read_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8")
    if suffix == ".docx":
        try:
            from docx import Document as DocxDocument
        except ImportError as exc:
            raise RuntimeError("python-docx is required to read .docx files") from exc
        doc = DocxDocument(path)
        parts: list[str] = []
        for para in doc.paragraphs:
            if para.text.strip():
                parts.append(para.text.strip())
        for table in doc.tables:
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if cells:
                    parts.append(" | ".join(cells))
        return "\n".join(parts)
    raise ValueError(f"Unsupported document type: {path}")


def _front_matter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    end = text.find("---", 3)
    if end == -1:
        return {}
    metadata: dict[str, str] = {}
    for line in text[3:end].splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        metadata[key.strip()] = value.strip()
    return metadata


def _strip_front_matter(text: str) -> str:
    if not text.startswith("---"):
        return text
    end = text.find("---", 3)
    if end == -1:
        return text
    return text[end + 3 :].strip()


def _safe_id(value: str) -> str:
    value = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff]+", "-", value)
    return value.strip("-") or "document"

