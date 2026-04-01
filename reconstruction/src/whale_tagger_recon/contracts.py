from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Any


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _require(value: Any, name: str) -> None:
    if value is None:
        raise ValueError(f"{name} is required")
    if isinstance(value, str) and not value.strip():
        raise ValueError(f"{name} cannot be blank")


@dataclass(frozen=True)
class SourceRecord:
    source_id: str
    file_path: str
    sha256: str
    schema_fingerprint: str
    row_count: int
    registered_at: str = field(default_factory=utc_now_iso)

    def validate(self) -> None:
        _require(self.source_id, "source_id")
        _require(self.file_path, "file_path")
        _require(self.sha256, "sha256")
        _require(self.schema_fingerprint, "schema_fingerprint")
        if self.row_count <= 0:
            raise ValueError("row_count must be > 0")

    def to_dict(self) -> dict[str, Any]:
        self.validate()
        return asdict(self)


@dataclass(frozen=True)
class TransformRecord:
    transform_id: str
    name: str
    version: str
    formula_id: str
    code_ref: str
    inputs: list[str]
    outputs: list[str]
    registered_at: str = field(default_factory=utc_now_iso)

    def validate(self) -> None:
        _require(self.transform_id, "transform_id")
        _require(self.name, "name")
        _require(self.version, "version")
        _require(self.formula_id, "formula_id")
        _require(self.code_ref, "code_ref")
        if not self.inputs:
            raise ValueError("inputs cannot be empty")
        if not self.outputs:
            raise ValueError("outputs cannot be empty")

    def to_dict(self) -> dict[str, Any]:
        self.validate()
        return asdict(self)


@dataclass(frozen=True)
class ValidationRecord:
    validation_id: str
    run_id: str
    check_id: str
    threshold: str
    observed: str
    status: str
    registered_at: str = field(default_factory=utc_now_iso)

    def validate(self) -> None:
        _require(self.validation_id, "validation_id")
        _require(self.run_id, "run_id")
        _require(self.check_id, "check_id")
        _require(self.threshold, "threshold")
        _require(self.observed, "observed")
        if self.status not in {"PASS", "FAIL"}:
            raise ValueError("status must be PASS or FAIL")

    def to_dict(self) -> dict[str, Any]:
        self.validate()
        return asdict(self)


@dataclass(frozen=True)
class RunRecord:
    run_id: str
    case_id: str
    source_ids: list[str]
    transform_ids: list[str]
    output_path: str
    output_sha256: str
    validator_set: list[str]
    status: str
    registered_at: str = field(default_factory=utc_now_iso)

    def validate(self) -> None:
        _require(self.run_id, "run_id")
        _require(self.case_id, "case_id")
        if not self.source_ids:
            raise ValueError("source_ids cannot be empty")
        if not self.transform_ids:
            raise ValueError("transform_ids cannot be empty")
        _require(self.output_path, "output_path")
        _require(self.output_sha256, "output_sha256")
        if not self.validator_set:
            raise ValueError("validator_set cannot be empty")
        if self.status not in {"PASS", "REJECTED"}:
            raise ValueError("status must be PASS or REJECTED")

    def to_dict(self) -> dict[str, Any]:
        self.validate()
        return asdict(self)


@dataclass(frozen=True)
class CaseRecord:
    case_id: str
    objective: str
    selection_rationale: str
    scope: str
    risk_tier: str
    owner: str
    required_validators: list[str]
    approval: str
    registered_at: str = field(default_factory=utc_now_iso)

    def validate(self) -> None:
        _require(self.case_id, "case_id")
        _require(self.objective, "objective")
        _require(self.selection_rationale, "selection_rationale")
        _require(self.scope, "scope")
        _require(self.risk_tier, "risk_tier")
        _require(self.owner, "owner")
        if not self.required_validators:
            raise ValueError("required_validators cannot be empty")
        if self.approval not in {"APPROVED", "PENDING", "REJECTED"}:
            raise ValueError("approval must be APPROVED, PENDING, or REJECTED")

    def to_dict(self) -> dict[str, Any]:
        self.validate()
        return asdict(self)
