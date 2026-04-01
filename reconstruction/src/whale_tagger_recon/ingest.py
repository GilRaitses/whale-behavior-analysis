from __future__ import annotations

import csv
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np


@dataclass(frozen=True)
class SensorData:
    file_path: str
    columns: list[str]
    arrays: dict[str, np.ndarray]
    row_count: int
    sample_rate: float


@dataclass(frozen=True)
class AnnotationRecord:
    whaleID: str
    whaleName: str
    sampleHz: int
    eventStart: int
    eventEnd: int
    state: str
    event: str


def sha256_file(path: str | Path) -> str:
    hasher = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def _schema_fingerprint(columns: list[str], row_count: int) -> str:
    payload = {"columns": columns, "row_count": row_count}
    raw = json.dumps(payload, sort_keys=True).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def load_sensor_csv(path: str | Path) -> SensorData:
    path = str(path)
    with Path(path).open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("Sensor CSV has no header row")

        columns = list(reader.fieldnames)
        rows = list(reader)

    if not rows:
        raise ValueError("Sensor CSV has no data rows")

    arrays: dict[str, np.ndarray] = {}
    for col in columns:
        try:
            arrays[col] = np.array([float(r[col]) for r in rows], dtype=np.float64)
        except Exception as exc:  # noqa: BLE001
            raise ValueError(f"Failed to parse numeric column '{col}'") from exc

    if "fs" not in arrays:
        raise ValueError("Sensor CSV must include 'fs' column")

    fs_values = np.unique(arrays["fs"])
    if len(fs_values) != 1:
        raise ValueError("Sensor CSV fs must be constant for deterministic processing")

    return SensorData(
        file_path=path,
        columns=columns,
        arrays=arrays,
        row_count=len(rows),
        sample_rate=float(fs_values[0]),
    )


def load_log_csv(path: str | Path) -> list[AnnotationRecord]:
    path = str(path)
    with Path(path).open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("Log CSV has no header row")
        rows = list(reader)

    required = {"whaleID", "whaleName", "sampleHz", "eventStart", "eventEnd", "state", "event"}
    missing = required.difference(rows[0].keys() if rows else set())
    if missing:
        raise ValueError(f"Log CSV missing required columns: {sorted(missing)}")

    records: list[AnnotationRecord] = []
    for i, row in enumerate(rows):
        rec = AnnotationRecord(
            whaleID=str(row["whaleID"]),
            whaleName=str(row["whaleName"]),
            sampleHz=int(float(row["sampleHz"])),
            eventStart=int(float(row["eventStart"])),
            eventEnd=int(float(row["eventEnd"])),
            state=str(row["state"]),
            event=str(row["event"]),
        )
        if rec.eventEnd < rec.eventStart:
            raise ValueError(f"Invalid interval at row {i}: eventEnd < eventStart")
        records.append(rec)
    return records


def sensor_source_metadata(sensor: SensorData) -> dict[str, Any]:
    return {
        "file_path": sensor.file_path,
        "sha256": sha256_file(sensor.file_path),
        "schema_fingerprint": _schema_fingerprint(sensor.columns, sensor.row_count),
        "row_count": sensor.row_count,
    }


def log_source_metadata(log_path: str | Path, records: list[AnnotationRecord]) -> dict[str, Any]:
    fields = list(AnnotationRecord.__annotations__.keys())
    return {
        "file_path": str(log_path),
        "sha256": sha256_file(log_path),
        "schema_fingerprint": _schema_fingerprint(fields, len(records)),
        "row_count": len(records),
    }
