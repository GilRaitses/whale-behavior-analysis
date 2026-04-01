from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import h5py
import numpy as np


@dataclass(frozen=True)
class ValidationResult:
    check_id: str
    status: str
    threshold: str
    observed: str


def _ok(check_id: str, threshold: str, observed: str) -> ValidationResult:
    return ValidationResult(check_id=check_id, status="PASS", threshold=threshold, observed=observed)


def _fail(check_id: str, threshold: str, observed: str) -> ValidationResult:
    return ValidationResult(check_id=check_id, status="FAIL", threshold=threshold, observed=observed)


def validate_structure(h5_path: Path, required_paths: list[str]) -> ValidationResult:
    with h5py.File(h5_path, "r") as h5:
        missing = [p for p in required_paths if p not in h5]
    if missing:
        return _fail("structure.required_paths", "all required paths present", f"missing={missing}")
    return _ok("structure.required_paths", "all required paths present", "all present")


def validate_exact_array(h5_path: Path, h5_dataset: str, expected: np.ndarray) -> ValidationResult:
    with h5py.File(h5_path, "r") as h5:
        actual = np.asarray(h5[h5_dataset][()])
    if actual.shape != expected.shape:
        return _fail(
            f"parity.exact.{h5_dataset}",
            f"shape={expected.shape}",
            f"shape={actual.shape}",
        )
    if np.array_equal(actual, expected):
        return _ok(f"parity.exact.{h5_dataset}", "exact equality", "exact equality")
    max_diff = float(np.max(np.abs(actual - expected)))
    return _fail(f"parity.exact.{h5_dataset}", "exact equality", f"max_abs_diff={max_diff}")


def validate_depth_tolerance(
    h5_path: Path,
    expected_depth: np.ndarray,
    mae_threshold: float = 0.2,
    corr_threshold: float = 0.999,
) -> ValidationResult:
    with h5py.File(h5_path, "r") as h5:
        actual = np.asarray(h5["/depth/values"][()])
    if actual.shape != expected_depth.shape:
        return _fail("derived.depth.shape", f"shape={expected_depth.shape}", f"shape={actual.shape}")
    mae = float(np.mean(np.abs(actual - expected_depth)))
    corr = float(np.corrcoef(actual, expected_depth)[0, 1])
    ok = mae <= mae_threshold and corr >= corr_threshold
    observed = f"mae={mae:.6f}, corr={corr:.9f}"
    threshold = f"mae<={mae_threshold} and corr>={corr_threshold}"
    return _ok("derived.depth.tolerance", threshold, observed) if ok else _fail(
        "derived.depth.tolerance", threshold, observed
    )


def validate_annotations_count(h5_path: Path, expected_count: int) -> ValidationResult:
    with h5py.File(h5_path, "r") as h5:
        if "/annotations" not in h5:
            return _fail("annotations.count", f"count={expected_count}", "annotations group missing")
        actual_count = len(h5["/annotations"].keys())
    if actual_count == expected_count:
        return _ok("annotations.count", f"count={expected_count}", f"count={actual_count}")
    return _fail("annotations.count", f"count={expected_count}", f"count={actual_count}")


def validate_registry_linkage(case_id: str, source_ids: list[str], transform_ids: list[str]) -> ValidationResult:
    if not case_id.strip():
        return _fail("governance.case_link", "non-empty case_id", "empty")
    if not source_ids:
        return _fail("governance.source_link", "non-empty source_ids", "empty")
    if not transform_ids:
        return _fail("governance.transform_link", "non-empty transform_ids", "empty")
    return _ok(
        "governance.registry_linkage",
        "case/source/transform links present",
        f"case={case_id},sources={len(source_ids)},transforms={len(transform_ids)}",
    )


def overall_status(results: list[ValidationResult]) -> str:
    return "PASS" if all(r.status == "PASS" for r in results) else "REJECTED"
