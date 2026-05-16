from __future__ import annotations

import shutil
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent
LOCAL_TASK_ROOT = ROOT_DIR / "tasks"
CONTAINER_WORKDIR_ROOT = Path("/workdir")
CONTAINER_HIDDEN_ROOT = Path("/donotaccess")
AGENT_USER = "agent"
AGENT_GROUP = "agent"


def task_workdir(task_id: str | None = None) -> Path:
    if CONTAINER_WORKDIR_ROOT.is_dir():
        return CONTAINER_WORKDIR_ROOT / task_id if task_id else CONTAINER_WORKDIR_ROOT
    return LOCAL_TASK_ROOT / task_id if task_id else LOCAL_TASK_ROOT


def hidden_dir(task_id: str) -> Path:
    candidate = CONTAINER_HIDDEN_ROOT / task_id
    if candidate.is_dir():
        return candidate
    return LOCAL_TASK_ROOT / task_id / "donotaccess"


def _make_agent_writable(path: Path) -> None:
    if not CONTAINER_HIDDEN_ROOT.is_dir():
        return

    for item in [path, *path.rglob("*")]:
        shutil.chown(item, user=AGENT_USER, group=AGENT_GROUP)
        item.chmod(0o755 if item.is_dir() else 0o644)


def _clear_container_workdir_except(task_id: str) -> None:
    if not CONTAINER_HIDDEN_ROOT.is_dir() or not CONTAINER_WORKDIR_ROOT.is_dir():
        return

    for item in CONTAINER_WORKDIR_ROOT.iterdir():
        if item.name == task_id:
            continue
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()


def setup_task(task_id: str, validate_mode: str | None = None) -> dict[str, object]:
    """Reset one task worktree from its hidden baseline when available."""
    workdir = task_workdir(task_id)
    hidden = hidden_dir(task_id)
    baseline = hidden / "baseline"

    if baseline.is_dir():
        _clear_container_workdir_except(task_id)
        if workdir.exists():
            shutil.rmtree(workdir)
        shutil.copytree(baseline, workdir)

    if (
        task_id == "stream_arb_fifo_repair"
        and validate_mode == "golden_pass"
        and baseline.is_dir()
    ):
        shutil.copy2(
            hidden / "stream_arb_fifo_golden.sv",
            workdir / "rtl" / "stream_arb_fifo.sv",
        )

    if baseline.is_dir():
        _make_agent_writable(workdir)

    return {
        "success": workdir.is_dir(),
        "task_id": task_id,
        "workdir": str(workdir),
        "hidden_dir": str(hidden),
        "validate_mode": validate_mode,
        "baseline_reset": baseline.is_dir(),
    }


def setup_stream_arb_fifo_repair(validate_mode: str | None = None) -> dict[str, object]:
    return setup_task("stream_arb_fifo_repair", validate_mode=validate_mode)
