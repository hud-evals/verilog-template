from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

from hud.tools.types import EvaluationResult, SubScore


ROOT_DIR = Path(__file__).resolve().parent
LOCAL_TASK_DIR = ROOT_DIR / "tasks" / "stream_arb_fifo_repair"
CONTAINER_WORKDIR = Path("/workdir/stream_arb_fifo_repair")
CONTAINER_HIDDEN_DIR = Path("/donotaccess/stream_arb_fifo_repair")


def _default_workdir() -> Path:
    return CONTAINER_WORKDIR if CONTAINER_WORKDIR.is_dir() else LOCAL_TASK_DIR


def _default_hidden_dir() -> Path:
    return CONTAINER_HIDDEN_DIR if CONTAINER_HIDDEN_DIR.is_dir() else LOCAL_TASK_DIR / "donotaccess"


def _load_grade_module(hidden_dir: Path):
    grade_path = hidden_dir / "grade.py"
    spec = importlib.util.spec_from_file_location("stream_arb_fifo_hidden_grade", grade_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import hidden grader at {grade_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def evaluate_stream_arb_fifo_repair(
    workdir: Path | None = None,
    hidden_dir: Path | None = None,
    rtl_override: Path | None = None,
) -> EvaluationResult:
    workdir = workdir or _default_workdir()
    hidden_dir = hidden_dir or _default_hidden_dir()
    grade_mod = _load_grade_module(hidden_dir)
    result: dict[str, Any] = grade_mod.grade(workdir, rtl_override, hidden_dir)

    subscores = []
    for name, data in result.get("subscores", {}).items():
        raw_value = data.get("raw_score")
        if raw_value is None and name == "synthesis":
            raw_value = float(data.get("weighted_score", 0.0)) / float(data.get("weight", 1.0))
        subscores.append(
            SubScore(
                name=name,
                weight=float(data.get("weight", 0.0)),
                value=max(0.0, min(1.0, float(raw_value or 0.0))),
                metadata=data.get("result"),
            )
        )

    weighted_sum = sum(subscore.weight * subscore.value for subscore in subscores)
    reward = float(result.get("reward", 0.0))
    if reward < weighted_sum:
        subscores.append(
            SubScore(
                name="hard_cap_penalty",
                weight=reward - weighted_sum,
                value=1.0,
                metadata={"hard_caps": result.get("hard_caps", [])},
            )
        )

    return EvaluationResult(
        reward=reward,
        done=True,
        content="stream_arb_fifo_repair graded",
        info={
            "task_id": "stream_arb_fifo_repair",
            "module": "stream_arb_fifo",
            "hard_caps": result.get("hard_caps", []),
            "workdir": str(workdir),
            "hidden_dir": str(hidden_dir),
        },
        subscores=subscores,
    )
