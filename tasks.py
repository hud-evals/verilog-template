from __future__ import annotations

from env import verilog_task
from task_catalog import TASK_SPECS


tasks = []

for spec in TASK_SPECS:
    task = verilog_task.task(task_id=spec.task_id)
    task.slug = spec.slug
    task.agent_config = {
        "append_setup_output": spec.append_setup_output,
    }
    task.validation = None
    task.metadata["task_id"] = spec.task_id
    task.metadata["track"] = spec.track
    task.metadata["variant"] = spec.variant
    task.metadata["language"] = spec.language
    task.metadata["toolchain"] = spec.toolchain
    task.metadata["module"] = spec.module
    tasks.append(task)
