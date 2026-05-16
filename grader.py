from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

from hud.tools.types import EvaluationResult, SubScore

from task_catalog import TASK_SPECS_BY_ID


ROOT_DIR = Path(__file__).resolve().parent
LOCAL_TASK_ROOT = ROOT_DIR / "tasks"
CONTAINER_WORKDIR_ROOT = Path("/workdir")
CONTAINER_HIDDEN_ROOT = Path("/donotaccess")


def _default_workdir(task_id: str) -> Path:
    candidate = CONTAINER_WORKDIR_ROOT / task_id
    if candidate.is_dir():
        return candidate
    return LOCAL_TASK_ROOT / task_id


def _default_hidden_dir(task_id: str) -> Path:
    candidate = CONTAINER_HIDDEN_ROOT / task_id
    if candidate.is_dir():
        return candidate
    return LOCAL_TASK_ROOT / task_id / "donotaccess"


def _load_grade_module(task_id: str, hidden_dir: Path):
    grade_path = hidden_dir / "grade.py"
    spec = importlib.util.spec_from_file_location(f"{task_id}_hidden_grade", grade_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import hidden grader at {grade_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _subscores_from_result(result: dict[str, Any]) -> list[SubScore]:
    subscores = []
    for name, data in result.get("subscores", {}).items():
        raw_value = data.get("raw_score")
        if raw_value is None:
            weight = float(data.get("weight", 1.0))
            raw_value = float(data.get("weighted_score", 0.0)) / weight if weight else 0.0
        subscores.append(
            SubScore(
                name=name,
                weight=float(data.get("weight", 0.0)),
                value=max(0.0, min(1.0, float(raw_value or 0.0))),
                metadata=data.get("result"),
            )
        )
    return subscores


def evaluate_task(
    task_id: str,
    workdir: Path | None = None,
    hidden_dir: Path | None = None,
    rtl_override: Path | None = None,
) -> EvaluationResult:
    task_spec = TASK_SPECS_BY_ID[task_id]
    workdir = workdir or _default_workdir(task_id)
    hidden_dir = hidden_dir or _default_hidden_dir(task_id)
    grade_mod = _load_grade_module(task_id, hidden_dir)
    result: dict[str, Any] = grade_mod.grade(
        workdir,
        rtl_override=rtl_override,
        hidden_root=hidden_dir,
    )

    subscores = _subscores_from_result(result)
    weighted_sum = sum(subscore.weight * subscore.value for subscore in subscores)
    reward = float(result.get("reward", 0.0))
    if reward + 1e-9 < weighted_sum:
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
        content=f"{task_id} graded",
        info={
            "task_id": task_id,
            "module": task_spec.module,
            "track": task_spec.track,
            "hard_caps": result.get("hard_caps", []),
            "workdir": str(workdir),
            "hidden_dir": str(hidden_dir),
        },
        subscores=subscores,
    )


def evaluate_stream_arb_fifo_repair(
    workdir: Path | None = None,
    hidden_dir: Path | None = None,
    rtl_override: Path | None = None,
) -> EvaluationResult:
    return evaluate_task(
        "stream_arb_fifo_repair",
        workdir=workdir,
        hidden_dir=hidden_dir,
        rtl_override=rtl_override,
    )
