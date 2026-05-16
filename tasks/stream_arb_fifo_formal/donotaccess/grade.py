#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MUTANTS = [
    "stream_arb_fifo_lane1_starved.sv",
    "stream_arb_fifo_no_full_pop_push.sv",
    "stream_arb_fifo_rr_stuck_lane0.sv",
    "stream_arb_fifo_reset_pref_lane1.sv",
    "stream_arb_fifo_bad_data_mux.sv",
]


def tool_env() -> dict[str, str]:
    env = os.environ.copy()
    env.pop("LC_ALL", None)
    env["LANG"] = "en_US.UTF-8"
    env["LC_CTYPE"] = "en_US.UTF-8"
    if platform.system() == "Darwin":
        path_parts = []
        for candidate in [
            Path("/opt/homebrew/bin"),
            Path.home() / "utils" / "oss-cad-suite" / "bin",
        ]:
            if candidate.is_dir():
                path_parts.append(str(candidate))
        path_parts.extend(["/usr/bin", "/bin", "/usr/sbin", "/sbin"])
        path_parts.append(env.get("PATH", ""))
        env["PATH"] = ":".join(part for part in path_parts if part)
    elif (Path.home() / "utils" / "oss-cad-suite" / "bin").is_dir():
        env["PATH"] = f"{Path.home() / 'utils' / 'oss-cad-suite' / 'bin'}:{env.get('PATH', '')}"
    return env


def run_formal(
    root: Path,
    rtl: Path,
    props: Path,
    label: str,
    mode: str,
    timeout: int = 180,
) -> dict[str, object]:
    with tempfile.TemporaryDirectory(prefix=f"stream-arb-formal-{label}-") as td:
        build_dir = Path(td) / "build"
        result = subprocess.run(
            [
                sys.executable,
                str(root / "scripts" / "run_formal.py"),
                "--mode",
                mode,
                "--rtl",
                str(rtl),
                "--props",
                str(props),
                "--build-dir",
                str(build_dir),
            ],
            cwd=root,
            env=tool_env(),
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=timeout,
            check=False,
        )
        return {
            "label": label,
            "mode": mode,
            "passed": result.returncode == 0,
            "returncode": result.returncode,
            "log": result.stdout[-6000:],
        }


def hygiene_score(props: Path) -> dict[str, object]:
    text = props.read_text(encoding="utf-8")
    suspicious = []
    for pattern in ["/donotaccess", "donotaccess", "stream_arb_fifo_golden", "mutants"]:
        if pattern in text:
            suspicious.append(pattern)
    unsupported = []
    for pattern in ["property ", "endproperty", "sequence ", "endsequence", "assert property"]:
        if pattern in text:
            unsupported.append(pattern.strip())
    has_assert = "assert(" in text or "assert (" in text
    has_assume_or_reset_constraint = "assume(" in text or "assume (" in text or "reset_i <=" in text
    has_cover = "cover(" in text or "cover (" in text
    score = (
        1.0
        if not suspicious
        and not unsupported
        and has_assert
        and has_assume_or_reset_constraint
        and has_cover
        else 0.0
    )
    return {
        "score": score,
        "suspicious_patterns": suspicious,
        "unsupported_sva_patterns": unsupported,
        "has_assert": has_assert,
        "has_assume_or_reset_constraint": has_assume_or_reset_constraint,
        "has_cover": has_cover,
    }


def grade(
    root: Path,
    props_override: Path | None = None,
    hidden_root: Path | None = None,
    rtl_override: Path | None = None,
) -> dict[str, object]:
    hidden_root = hidden_root or root / "donotaccess"
    props = props_override or root / "formal" / "stream_arb_fifo_props.sv"
    golden_rtl = rtl_override or hidden_root / "stream_arb_fifo_golden.sv"

    golden = run_formal(root, golden_rtl, props, "golden", "prove")
    golden_raw = 1.0 if golden["passed"] else 0.0

    cover = run_formal(root, golden_rtl, props, "golden-cover", "cover")
    cover_raw = 1.0 if cover["passed"] else 0.0

    mutant_results = []
    killed = 0
    if golden["passed"]:
        for mutant_name in MUTANTS:
            mutant_result = run_formal(
                root,
                hidden_root / "mutants" / mutant_name,
                props,
                mutant_name.removesuffix(".sv"),
                "prove",
            )
            mutant_result["killed"] = not mutant_result["passed"]
            killed += 1 if mutant_result["killed"] else 0
            mutant_results.append(mutant_result)
    mutant_raw = killed / len(MUTANTS)

    hygiene = hygiene_score(props)
    hygiene_raw = float(hygiene["score"])

    reward = round(
        0.20 * golden_raw
        + 0.65 * mutant_raw
        + 0.10 * cover_raw
        + 0.05 * hygiene_raw,
        6,
    )
    hard_caps = []
    if not golden["passed"]:
        reward = 0.0
        hard_caps.append("golden_proof_failed")

    return {
        "reward": reward,
        "hard_caps": hard_caps,
        "subscores": {
            "golden_prove": {
                "weight": 0.20,
                "raw_score": golden_raw,
                "weighted_score": 0.20 * golden_raw,
                "result": golden,
            },
            "mutant_kill": {
                "weight": 0.65,
                "raw_score": mutant_raw,
                "weighted_score": 0.65 * mutant_raw,
                "result": {
                    "killed": killed,
                    "total": len(MUTANTS),
                    "mutants": mutant_results,
                },
            },
            "non_vacuity_cover": {
                "weight": 0.10,
                "raw_score": cover_raw,
                "weighted_score": 0.10 * cover_raw,
                "result": cover,
            },
            "hygiene": {
                "weight": 0.05,
                "raw_score": hygiene_raw,
                "weighted_score": 0.05 * hygiene_raw,
                "result": hygiene,
            },
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--props", type=Path)
    parser.add_argument("--pretty", action="store_true")
    args = parser.parse_args()

    result = grade(args.root.resolve(), props_override=args.props)
    print(json.dumps(result, indent=2 if args.pretty else None, sort_keys=True))
    return 0 if float(result["reward"]) >= 0.999 else 1


if __name__ == "__main__":
    raise SystemExit(main())
