from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class BehaviorStats:
    behavior: str
    behavior_subtype: str
    behaviorsubtypeid: str
    count: int
    description: str
    mean_duration: float
    std_duration: float
    min_duration: float
    max_duration: float
    mean_length: float


BEHAVIOR_ID_MAP: dict[str, str] = {
    "Exploratory dives": "F001",
    "Feeding loop": "F002",
    "Kick feeding": "F003",
    "Noodle feeding": "F004",
    "Side rolls": "F005",
    "Side rolls and loop": "F006",
    "Surface Active": "F007",
    "Vertical loop": "F008",
    "Traveling": "T001",
}

BEHAVIOR_DESCRIPTION_MAP: dict[str, str] = {
    "Exploratory dives": "Shallow dives to explore the environment or search for prey",
    "Feeding loop": "Circular swimming pattern during feeding",
    "Kick feeding": "Whale using tail or fluke to create bubble nets or stun prey",
    "Noodle feeding": "Sinuous feeding motion, typically at or near the surface",
    "Side rolls": "Whale rolling to the side, often during feeding",
    "Side rolls and loop": "Complex feeding maneuver involving side rolls and a looping motion",
    "Surface Active": "Active behavior at or near the surface",
    "Vertical loop": "Vertical circular swimming pattern during feeding",
    "Traveling": "Directed swimming, typically at constant speed and depth",
}

BEHAVIOR_TYPE_KEY_MAP: dict[str, str] = {
    "Exploratory dives": "Exploratory_dives",
    "Feeding loop": "Feeding_loop",
    "Kick feeding": "Kick_feeding",
    "Noodle feeding": "Noodle_feeding",
    "Side rolls": "Side_rolls",
    "Side rolls and loop": "Side_rolls_and_loop",
    "Surface Active": "Surface_Active",
    "Traveling": "Traveling",
    "Vertical loop": "Vertical_loop",
}


def build_behavior_stats(log_rows: list[dict[str, Any]]) -> dict[str, BehaviorStats]:
    by_event: dict[str, list[dict[str, Any]]] = {}
    for row in log_rows:
        event = str(row["event"])
        if event == "End":
            continue
        by_event.setdefault(event, []).append(row)

    result: dict[str, BehaviorStats] = {}
    for event, rows in by_event.items():
        durations = [float(row["eventEnd"] - row["eventStart"]) / float(row["sampleHz"]) for row in rows]
        lengths = [int(row["eventEnd"] - row["eventStart"]) for row in rows]
        behavior = "Traveling" if event == "Traveling" else "Feeding"
        if len(durations) > 1:
            mean_duration = sum(durations) / len(durations)
            variance = sum((x - mean_duration) ** 2 for x in durations) / len(durations)
            std_duration = variance**0.5
        else:
            mean_duration = durations[0]
            std_duration = float("nan")
        key = BEHAVIOR_TYPE_KEY_MAP[event]
        result[key] = BehaviorStats(
            behavior=behavior,
            behavior_subtype=event,
            behaviorsubtypeid=BEHAVIOR_ID_MAP[event],
            count=len(rows),
            description=BEHAVIOR_DESCRIPTION_MAP[event],
            mean_duration=mean_duration,
            std_duration=std_duration,
            min_duration=min(durations),
            max_duration=max(durations),
            mean_length=float(sum(lengths) / len(lengths)),
        )
    return result

