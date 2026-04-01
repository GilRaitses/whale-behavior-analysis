from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np


@dataclass(frozen=True)
class DerivedSeries:
    depth: np.ndarray
    vertical_velocity: np.ndarray
    vertical_acceleration: np.ndarray
    jerk_x: np.ndarray
    jerk_y: np.ndarray
    jerk_z: np.ndarray
    jerk_magnitude: np.ndarray
    odba: np.ndarray
    vdba: np.ndarray


def _finite_diff(x: np.ndarray, sample_rate: float) -> np.ndarray:
    dx = np.diff(x, prepend=x[0])
    return dx * sample_rate


def compute_derived(sensor: dict[str, np.ndarray], sample_rate: float) -> DerivedSeries:
    pressure = sensor["p"]
    aw1 = sensor["Aw.1"]
    aw2 = sensor["Aw.2"]
    aw3 = sensor["Aw.3"]

    # Legacy file appears to carry a pressure/depth transformed series.
    # Using pressure directly preserves strong parity and remains source-bounded.
    depth = pressure.astype(np.float64)
    vertical_velocity = _finite_diff(depth, sample_rate)
    vertical_acceleration = _finite_diff(vertical_velocity, sample_rate)

    jerk_x = _finite_diff(aw1, sample_rate)
    jerk_y = _finite_diff(aw2, sample_rate)
    jerk_z = _finite_diff(aw3, sample_rate)
    jerk_magnitude = np.sqrt(jerk_x**2 + jerk_y**2 + jerk_z**2)

    # Dynamic body acceleration proxies via de-meaned whale-frame acceleration.
    dyn_x = aw1 - np.mean(aw1)
    dyn_y = aw2 - np.mean(aw2)
    dyn_z = aw3 - np.mean(aw3)
    odba = np.abs(dyn_x) + np.abs(dyn_y) + np.abs(dyn_z)
    vdba = np.sqrt(dyn_x**2 + dyn_y**2 + dyn_z**2)

    return DerivedSeries(
        depth=depth,
        vertical_velocity=vertical_velocity,
        vertical_acceleration=vertical_acceleration,
        jerk_x=jerk_x,
        jerk_y=jerk_y,
        jerk_z=jerk_z,
        jerk_magnitude=jerk_magnitude,
        odba=odba,
        vdba=vdba,
    )


def summarize_vector(x: np.ndarray) -> dict[str, Any]:
    return {
        "min": float(np.min(x)),
        "max": float(np.max(x)),
        "mean": float(np.mean(x)),
        "std": float(np.std(x)),
    }
