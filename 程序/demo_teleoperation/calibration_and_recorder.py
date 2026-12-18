"""Leader-Arm Zero/Sign Calibration & LeRobot Demonstration Dataset Exporter for ELO (v1.3.0)."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Sequence


@dataclass
class JointCalibration:
    zero_offsets_deg: List[float]
    signs: List[float]
    keyboard_j5_default_deg: float = 0.0

    def apply(self, raw_leader_deg: Sequence[float], j5_override_deg: float | None = None) -> List[float]:
        """Map 4-ch (or 5-ch) raw AS5600 leader angles into calibrated 5-DOF follower angles."""
        if len(raw_leader_deg) not in (4, 5):
            raise ValueError("Expected 4 or 5 leader joint readings")
        out: List[float] = []
        for idx, raw in enumerate(raw_leader_deg):
            off = self.zero_offsets_deg[idx] if idx < len(self.zero_offsets_deg) else 0.0
            sgn = self.signs[idx] if idx < len(self.signs) else 1.0
            out.append(round((float(raw) - off) * sgn, 3))
        if len(out) == 4:
            j5 = self.keyboard_j5_default_deg if j5_override_deg is None else float(j5_override_deg)
            out.append(round(j5, 3))
        return out

    def save(self, path: str | Path) -> Path:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(asdict(self), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return p

    @classmethod
    def load(cls, path: str | Path) -> "JointCalibration":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(**data)


class DemonstrationRecorder:
    """Records synchronized leader/follower teleoperation frames to JSONL & exports LeRobot v2 metadata."""

    def __init__(self, fps: int = 50) -> None:
        self.fps = fps
        self.frames: List[Dict[str, object]] = []

    def record_step(self, timestamp_s: float, observation_deg: Sequence[float], action_deg: Sequence[float]) -> None:
        self.frames.append(
            {
                "frame_index": len(self.frames),
                "timestamp": round(float(timestamp_s), 4),
                "observation.state": [round(float(x), 3) for x in observation_deg],
                "action": [round(float(x), 3) for x in action_deg],
            }
        )

    def export_lerobot_bundle(self, out_dir: str | Path, task_description: str = "tabletop_manipulation") -> Path:
        root = Path(out_dir)
        (root / "meta").mkdir(parents=True, exist_ok=True)
        (root / "data" / "chunk-000").mkdir(parents=True, exist_ok=True)

        ep_file = root / "data" / "chunk-000" / "episode_000000.jsonl"
        with ep_file.open("w", encoding="utf-8") as fh:
            for row in self.frames:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

        info = {
            "codebase_version": "v2.0",
            "robot_type": "elo_5dof_arm",
            "fps": self.fps,
            "total_episodes": 1,
            "total_frames": len(self.frames),
            "features": {
                "observation.state": {"dtype": "float32", "shape": [5]},
                "action": {"dtype": "float32", "shape": [5]},
            },
        }
        (root / "meta" / "info.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
        (root / "meta" / "episodes.jsonl").write_text(
            json.dumps({"episode_index": 0, "tasks": [task_description], "length": len(self.frames)}) + "\n",
            encoding="utf-8",
        )
        return root
