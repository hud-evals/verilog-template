from __future__ import annotations

import json
from pathlib import Path

from task_catalog import TASK_SPECS, TASK_SPECS_BY_ID


ROOT = Path(__file__).resolve().parents[1]


def test_tasks_json_matches_catalog() -> None:
    tasks_json = json.loads((ROOT / "tasks.json").read_text(encoding="utf-8"))
    json_ids = {task["id"] for task in tasks_json}
    catalog_ids = {spec.task_id for spec in TASK_SPECS}

    assert json_ids == catalog_ids
    assert set(TASK_SPECS_BY_ID) == catalog_ids


def test_task_files_exist() -> None:
    tasks_json = json.loads((ROOT / "tasks.json").read_text(encoding="utf-8"))

    for task in tasks_json:
        assert (ROOT / task["prompt_file"]).is_file()
        rubric = task["metadata"]["rubric"]
        assert (ROOT / rubric).is_file()
