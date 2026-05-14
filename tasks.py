from __future__ import annotations

from env import stream_arb_fifo_repair
from task_catalog import TASK_SPECS


tasks = []

for spec in TASK_SPECS:
    task = stream_arb_fifo_repair.task(task_id=spec.task_id)
    task.slug = spec.slug
    task.agent_config = {
        "append_setup_output": spec.append_setup_output,
    }
    task.validation = None
    task.metadata["task_id"] = spec.task_id
    task.metadata["track"] = "design"
    task.metadata["variant"] = "repair_debug"
    task.metadata["language"] = "systemverilog"
    task.metadata["toolchain"] = "verilator+yosys"
    task.metadata["module"] = "stream_arb_fifo"
    tasks.append(task)
