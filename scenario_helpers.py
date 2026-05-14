from __future__ import annotations

import shutil
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent
LOCAL_TASK_DIR = ROOT_DIR / "tasks" / "stream_arb_fifo_repair"
CONTAINER_WORKDIR = Path("/workdir/stream_arb_fifo_repair")
CONTAINER_HIDDEN_DIR = Path("/donotaccess/stream_arb_fifo_repair")
AGENT_USER = "agent"
AGENT_GROUP = "agent"


def task_workdir() -> Path:
    return CONTAINER_WORKDIR if CONTAINER_WORKDIR.is_dir() else LOCAL_TASK_DIR


def hidden_dir() -> Path:
    return CONTAINER_HIDDEN_DIR if CONTAINER_HIDDEN_DIR.is_dir() else LOCAL_TASK_DIR / "donotaccess"


def _make_agent_writable(path: Path) -> None:
    if not CONTAINER_HIDDEN_DIR.is_dir():
        return

    for item in [path, *path.rglob("*")]:
        shutil.chown(item, user=AGENT_USER, group=AGENT_GROUP)
        item.chmod(0o755 if item.is_dir() else 0o644)


def setup_stream_arb_fifo_repair(validate_mode: str | None = None) -> dict[str, object]:
    """Reset the agent worktree.

    In the container, `/donotaccess/stream_arb_fifo_repair/baseline` is the immutable
    source for agent-visible files. Locally, this is intentionally non-destructive
    unless that baseline directory exists.
    """
    workdir = task_workdir()
    hidden = hidden_dir()
    baseline = hidden / "baseline"

    if baseline.is_dir():
        if workdir.exists():
            shutil.rmtree(workdir)
        shutil.copytree(baseline, workdir)

    if validate_mode == "golden_pass" and baseline.is_dir():
        shutil.copy2(
            hidden / "stream_arb_fifo_golden.sv",
            workdir / "rtl" / "stream_arb_fifo.sv",
        )

    if baseline.is_dir():
        _make_agent_writable(workdir)

    return {
        "success": workdir.is_dir(),
        "workdir": str(workdir),
        "hidden_dir": str(hidden),
        "validate_mode": validate_mode,
        "baseline_reset": baseline.is_dir(),
    }
