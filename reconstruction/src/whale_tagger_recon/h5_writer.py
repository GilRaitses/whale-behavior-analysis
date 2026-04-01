from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import h5py
import numpy as np


def _ensure_group(file: h5py.File, path: str) -> h5py.Group:
    if path == "/":
        return file["/"]
    group = file.require_group(path)
    return group


def _write_dataset(file: h5py.File, path: str, data: Any) -> h5py.Dataset:
    parent = str(Path(path).parent).replace("\\", "/")
    if parent == ".":
        parent = "/"
    _ensure_group(file, parent)
    if path in file:
        del file[path]
    return file.create_dataset(path, data=data)


@dataclass(frozen=True)
class WriteContext:
    case_id: str
    run_id: str
    source_ids: list[str]
    transform_ids: list[str]


def write_reconstructed_h5(
    output_path: Path,
    source_data: dict[str, np.ndarray],
    derived_data: dict[str, np.ndarray],
    dive_data: dict[str, np.ndarray],
    annotation_data: dict[str, Any],
    context: WriteContext,
    metrics: dict[str, float],
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with h5py.File(output_path, "w") as hf:
        # Root groups
        for grp in [
            "/analysis",
            "/analysis/animal_frame_metrics",
            "/analysis/derived_metrics",
            "/analysis/metadata",
            "/annotations",
            "/behaviors",
            "/behaviors/types",
            "/data",
            "/depth",
            "/dives",
            "/dives/metrics",
            "/dives/segments",
            "/eti",
            "/dr",
        ]:
            _ensure_group(hf, grp)

        # Core direct source fields
        _write_dataset(hf, "/eti/values", source_data["eti"])
        _write_dataset(hf, "/data/Aw.1", source_data["Aw.1"])
        _write_dataset(hf, "/data/Aw.2", source_data["Aw.2"])
        _write_dataset(hf, "/data/Aw.3", source_data["Aw.3"])
        _write_dataset(hf, "/data/pitch", source_data["pitch"])
        _write_dataset(hf, "/data/roll", source_data["roll"])
        _write_dataset(hf, "/data/head", source_data["head"])
        _write_dataset(hf, "/data/pressure", source_data["p"])

        # Additional raw channels if available
        for key in ["A.1", "A.2", "A.3", "M.1", "M.2", "M.3", "Mw.1", "Mw.2", "Mw.3", "tempr"]:
            if key in source_data:
                _write_dataset(hf, f"/data/{key}", source_data[key])

        _write_dataset(hf, "/depth/values", derived_data["depth"])
        _write_dataset(hf, "/analysis/derived_metrics/depth", derived_data["depth"])
        _write_dataset(hf, "/analysis/derived_metrics/vertical_velocity", derived_data["vertical_velocity"])
        _write_dataset(hf, "/analysis/derived_metrics/vertical_acceleration", derived_data["vertical_acceleration"])

        _write_dataset(hf, "/analysis/animal_frame_metrics/jerk_magnitude", derived_data["jerk_magnitude"])
        _write_dataset(hf, "/analysis/animal_frame_metrics/odba", derived_data["odba"])
        _write_dataset(hf, "/analysis/animal_frame_metrics/vdba", derived_data["vdba"])
        _write_dataset(hf, "/analysis/animal_frame_metrics/acceleration_magnitude", derived_data["acceleration_magnitude"])

        _write_dataset(hf, "/dives/dive_indices", dive_data["dive_indices"])
        for name in [
            "descent_duration",
            "descent_rate",
            "bottom_duration",
            "ascent_duration",
            "ascent_rate",
            "odba",
            "vdba",
            "max_depth",
            "duration",
            "descent_vertical_velocity_mean",
            "bottom_vertical_velocity_mean",
            "ascent_vertical_velocity_mean",
        ]:
            if name in dive_data:
                _write_dataset(hf, f"/dives/metrics/{name}", dive_data[name])

        # Per-dive segment attrs
        starts = dive_data["dive_indices"][:, 0].astype(int)
        maxes = dive_data["dive_indices"][:, 1].astype(int)
        ends = dive_data["dive_indices"][:, 2].astype(int)
        bottom_starts = dive_data["bottom_start_idx"].astype(int)
        bottom_ends = dive_data["bottom_end_idx"].astype(int)
        for idx in range(len(starts)):
            g = _ensure_group(hf, f"/dives/segments/dive_{idx+1:03d}")
            g.attrs["dive_id"] = idx + 1
            g.attrs["start_idx"] = starts[idx]
            g.attrs["max_idx"] = maxes[idx]
            g.attrs["end_idx"] = ends[idx]
            g.attrs["bottom_start_idx"] = bottom_starts[idx]
            g.attrs["bottom_end_idx"] = bottom_ends[idx]
            g.attrs["descent_duration"] = float(dive_data["descent_duration"][idx])
            g.attrs["descent_rate"] = float(dive_data["descent_rate"][idx])
            g.attrs["bottom_duration"] = float(dive_data["bottom_duration"][idx])
            g.attrs["ascent_duration"] = float(dive_data["ascent_duration"][idx])
            g.attrs["ascent_rate"] = float(dive_data["ascent_rate"][idx])

        # Metadata
        _write_dataset(hf, "/analysis/metadata/sample_rate", np.asarray(source_data["sample_rate"]))
        meta = hf["/analysis/metadata"]
        meta.attrs["description"] = "Metadata about the dataset"
        meta.attrs["data_source"] = str(source_data["source_csv_path"])
        meta.attrs["whale_id"] = annotation_data["whale_id"]
        meta.attrs["whale_name"] = annotation_data["whale_name"]
        meta.attrs["reconstruction_case_id"] = context.case_id
        meta.attrs["reconstruction_run_id"] = context.run_id

        # Dive detection parameters
        dd = _ensure_group(hf, "/analysis/metadata/dive_detection_parameters")
        dd.attrs["min_depth"] = float(dive_data["config"]["min_depth"])
        dd.attrs["min_duration"] = int(dive_data["config"]["min_duration"])
        dd.attrs["sample_rate"] = float(source_data["sample_rate"])
        dd.attrs["smooth_window"] = int(dive_data["config"]["smooth_window"])

        # Derivation rules
        dr = hf["/dr"]
        dr.attrs["description"] = "Derivation rules for time and depth"
        dr.attrs["time_from_samples"] = "time = sample_index / sample_rate"
        dr.attrs["depth_from_pressure"] = "depth ~= pressure (source-bounded, no hidden transform)"
        dr.attrs["jerk_magnitude"] = "jerk_magnitude = ||d(Aw)/dt||"
        dr.attrs["odba_calculation"] = "ODBA = |Aw1 - smooth(Aw1)| + |Aw2 - smooth(Aw2)| + |Aw3 - smooth(Aw3)|"
        dr.attrs["vdba_calculation"] = "VDBA = sqrt((Aw1 - smooth(Aw1))^2 + (Aw2 - smooth(Aw2))^2 + (Aw3 - smooth(Aw3))^2)"

        # Annotations
        for i, row in enumerate(annotation_data["rows"]):
            g = _ensure_group(hf, f"/annotations/annotation_{i:03d}")
            for k, v in row.items():
                g.attrs[k] = v

        # Behavior types
        for behavior_name, stats in annotation_data["behavior_stats"].items():
            g = _ensure_group(hf, f"/behaviors/types/{behavior_name}")
            for k, v in stats.items():
                g.attrs[k] = v

        # Reconstruction summary
        recon = _ensure_group(hf, "/analysis/reconstruction")
        recon.attrs["case_id"] = context.case_id
        recon.attrs["run_id"] = context.run_id
        recon.attrs["source_ids"] = ",".join(context.source_ids)
        recon.attrs["transform_ids"] = ",".join(context.transform_ids)
        for k, v in metrics.items():
            recon.attrs[k] = float(v)

    return output_path
