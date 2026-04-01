from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class DiveDetectionParams:
    min_depth: float = 5.0
    min_duration_samples: int = 152
    smooth_window: int = 1
    sample_rate: float = 5.0


def _moving_average(values: np.ndarray, window: int) -> np.ndarray:
    if window <= 1:
        return values
    kernel = np.ones(window, dtype=np.float64) / float(window)
    return np.convolve(values, kernel, mode="same")


def detect_dives(depth_values: np.ndarray, params: DiveDetectionParams) -> np.ndarray:
    """
    Returns Nx3 matrix with [start_idx, max_idx, end_idx] using 1-based indices.
    """
    depth = _moving_average(depth_values.astype(np.float64), params.smooth_window)
    mask = depth > params.min_depth

    starts = np.where(np.diff(np.r_[0, mask.astype(np.int8)]) == 1)[0]
    ends = np.where(np.diff(np.r_[mask.astype(np.int8), 0]) == -1)[0] + 1

    dives: list[list[int]] = []
    for start, end in zip(starts, ends):
        if (end - start) < params.min_duration_samples:
            continue
        section = depth[start:end]
        max_offset = int(np.argmax(section))
        max_idx = start + max_offset
        # Convert to 1-based indexing for H5 compatibility.
        dives.append([start + 1, max_idx + 1, end])

    if not dives:
        return np.empty((0, 3), dtype=np.int64)
    return np.array(dives, dtype=np.int64)


def _phase_window(start_idx: int, max_idx: int, end_idx: int) -> tuple[int, int]:
    span = max(1, end_idx - start_idx)
    around_max = max(3, int(round(span * 0.08)))
    bottom_start = max(start_idx, max_idx - around_max)
    bottom_end = min(end_idx, max_idx + around_max)
    return bottom_start, bottom_end


def compute_dive_phase_metrics(
    depth_values: np.ndarray,
    dives_nx3: np.ndarray,
    sample_rate: float,
) -> dict[str, np.ndarray]:
    if dives_nx3.size == 0:
        empty = np.array([], dtype=np.float64)
        return {
            "descent_duration": empty,
            "descent_rate": empty,
            "bottom_duration": empty,
            "ascent_duration": empty,
            "ascent_rate": empty,
            "bottom_start_idx": np.array([], dtype=np.int64),
            "bottom_end_idx": np.array([], dtype=np.int64),
        }

    descent_duration: list[float] = []
    descent_rate: list[float] = []
    bottom_duration: list[float] = []
    ascent_duration: list[float] = []
    ascent_rate: list[float] = []
    bottom_start_idx: list[int] = []
    bottom_end_idx: list[int] = []

    for start_idx, max_idx, end_idx in dives_nx3.tolist():
        s0 = start_idx - 1
        m0 = max_idx - 1
        e0 = end_idx - 1

        max_depth = float(depth_values[m0])
        start_depth = float(depth_values[s0])
        end_depth = float(depth_values[e0])

        desc_samples = max(1, m0 - s0)
        ascent_samples = max(1, e0 - m0)

        desc_dur = desc_samples / sample_rate
        asc_dur = ascent_samples / sample_rate

        descent_duration.append(desc_dur)
        ascent_duration.append(asc_dur)
        descent_rate.append((max_depth - start_depth) / desc_dur if desc_dur > 0 else 0.0)
        ascent_rate.append((max_depth - end_depth) / asc_dur if asc_dur > 0 else 0.0)

        b_start, b_end = _phase_window(start_idx, max_idx, end_idx)
        bottom_start_idx.append(b_start)
        bottom_end_idx.append(b_end)
        bottom_duration.append(max(1, b_end - b_start) / sample_rate)

    return {
        "descent_duration": np.array(descent_duration, dtype=np.float64),
        "descent_rate": np.array(descent_rate, dtype=np.float64),
        "bottom_duration": np.array(bottom_duration, dtype=np.float64),
        "ascent_duration": np.array(ascent_duration, dtype=np.float64),
        "ascent_rate": np.array(ascent_rate, dtype=np.float64),
        "bottom_start_idx": np.array(bottom_start_idx, dtype=np.int64),
        "bottom_end_idx": np.array(bottom_end_idx, dtype=np.int64),
    }
