from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .contracts import (
    CaseRecord,
    RunRecord,
    SourceRecord,
    TransformRecord,
    ValidationRecord,
)


REGISTRY_FILES = {
    "source": "source_registry.jsonl",
    "transform": "transform_registry.jsonl",
    "validation": "validation_registry.jsonl",
    "run": "run_registry.jsonl",
    "case": "case_registry.jsonl",
}


class RegistryManager:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)
        for fname in REGISTRY_FILES.values():
            p = self.root / fname
            if not p.exists():
                p.write_text("", encoding="utf-8")

    def _append(self, registry_key: str, payload: dict[str, Any]) -> None:
        target = self.root / REGISTRY_FILES[registry_key]
        with target.open("a", encoding="utf-8") as f:
            f.write(json.dumps(payload, ensure_ascii=False) + "\n")

    def append_source(self, record: SourceRecord) -> None:
        self._append("source", record.to_dict())

    def append_transform(self, record: TransformRecord) -> None:
        self._append("transform", record.to_dict())

    def append_validation(self, record: ValidationRecord) -> None:
        self._append("validation", record.to_dict())

    def append_run(self, record: RunRecord) -> None:
        self._append("run", record.to_dict())

    def append_case(self, record: CaseRecord) -> None:
        self._append("case", record.to_dict())

    def case_exists(self, case_id: str) -> bool:
        target = self.root / REGISTRY_FILES["case"]
        if not target.exists():
            return False
        with target.open(encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                payload = json.loads(line)
                if payload.get("case_id") == case_id:
                    return True
        return False
