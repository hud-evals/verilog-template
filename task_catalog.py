from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent
TASK_DIR = ROOT_DIR / "tasks" / "stream_arb_fifo_repair"


@dataclass(frozen=True)
class TaskSpec:
    task_id: str
    slug: str
    prompt: str
    append_setup_output: bool = False


STREAM_ARB_FIFO_REPAIR = TaskSpec(
    task_id="stream_arb_fifo_repair",
    slug="stream-arb-fifo-repair",
    prompt=(TASK_DIR / "prompt.md").read_text(encoding="utf-8"),
)

TASK_SPECS = [STREAM_ARB_FIFO_REPAIR]
TASK_SPECS_BY_ID = {spec.task_id: spec for spec in TASK_SPECS}
