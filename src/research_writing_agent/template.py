from __future__ import annotations

import json
from pathlib import Path

from .models import SectionSpec


def load_section_specs(path: Path) -> list[SectionSpec]:
    data = json.loads(path.read_text(encoding="utf-8"))
    sections = data.get("sections", [])
    specs: list[SectionSpec] = []
    for index, item in enumerate(sections, start=1):
        specs.append(
            SectionSpec(
                section_id=item.get("section_id") or f"S{index:02d}",
                name=item["name"],
                goal=item.get("goal", ""),
                keywords=item.get("keywords", []),
                required=item.get("required", True),
                output_style=item.get("output_style", "formal"),
            )
        )
    return specs

