# Verilog Template

This template expects the open source Verilog tools to be installed on your
machine and available on `PATH`.

## Reference Tasks

The first reference task is [`tasks/stream_arb_fifo_repair`](tasks/stream_arb_fifo_repair).
It implements a two-lane stream FIFO repair example:

- Design track
- Repair/debug variant
- Verilator hidden simulation
- Yosys synthesis and latch detection
- Verilator lint
- Weighted functional/synthesis/lint rubric

The second reference task is
[`tasks/stream_arb_fifo_cocotb_dv`](tasks/stream_arb_fifo_cocotb_dv). It reuses
the same FIFO domain with a BaseJump-backed DUT wrapper, and evaluates the
Verification track:

- Verification track
- Repair/debug variant
- Agent edits a CocoTB Python testbench
- DUT wrapper composes a vendored subset of BaseJump STL
- Golden DUT plus hidden mutant DUTs
- Weighted golden-pass / mutant-kill / coverage / hygiene rubric

The deployed image includes the Python DV stack: `cocotb`, `cocotb-bus`,
`cocotb-coverage`, `pyuvm`, and `hypothesis`.

The BaseJump-backed DV task vendors the minimum required files under
`tasks/stream_arb_fifo_cocotb_dv/vendor/basejump_stl`. Runtime tasks do not
fetch third-party HDL libraries from the internet.

Third-party HDL notices are listed in
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md). The vendored BaseJump STL
subset is licensed under the Solderpad Hardware License, Version 0.51, with the
upstream license preserved at
[`tasks/stream_arb_fifo_cocotb_dv/vendor/basejump_stl/LICENSE`](tasks/stream_arb_fifo_cocotb_dv/vendor/basejump_stl/LICENSE).

Run the calibration matrix:

```sh
cd tasks/stream_arb_fifo_repair
python3 scripts/check_calibration.py
```

Expected scores:

```text
buggy_baseline: reward=0.000
golden_reference: reward=1.000
functional_fixed_latch_remaining: reward=0.700
```

Run the CocoTB DV calibration matrix:

```sh
cd tasks/stream_arb_fifo_cocotb_dv
uv run python scripts/check_calibration.py
```

Expected scores:

```text
starter_testbench: reward=0.407143
reference_solution: reward=1.000000
```

Run the hidden grader against the current agent-facing RTL:

```sh
python3 donotaccess/grade.py --root . --pretty
```

In a deployed HUD environment, `donotaccess/` should be copied to a protected
root-owned path and hidden from the agent. It remains checked in here so vendors
can inspect the reference grader structure.

Build the example container layout:

```sh
docker build -t verilog-template:stream-fifo .
```

The container copies agent-facing files to `/workdir/stream_arb_fifo_repair`, hidden
grader files to `/donotaccess/stream_arb_fifo_repair`, and starts a native HUD v5
environment with only `bash` and `edit` registered as agent tools.

Local HUD wrapper checks:

```sh
uv venv --python 3.12
uv pip install -e /Users/rose/dev/hud/hud-python -e .
VERILOG_TEMPLATE_LOCAL_TOOLS=1 uv run python env.py
```

The tool list should be exactly:

```text
['bash', 'edit']
```

## macOS Toolchain Setup

Use OSS CAD Suite for local macOS development. It includes the tools normally
needed for Verilog/SystemVerilog labs and FPGA workflows, including:

- `verilator`
- `iverilog`
- `gtkwave`
- `yosys`
- `nextpnr`
- `iceprog` / Project IceStorm tools

Download the latest macOS archive from:

https://github.com/YosysHQ/oss-cad-suite-build/releases

Choose the archive for your Mac:

- Apple Silicon: `darwin-arm64`
- Intel: `darwin-x64`

Then extract it and add its `bin` directory to your shell path:

```sh
tar -xzf oss-cad-suite-*.tgz
xattr -dr com.apple.quarantine oss-cad-suite
echo 'export PATH="$HOME/oss-cad-suite/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

If you extracted it somewhere other than `$HOME/oss-cad-suite`, use that path
in the `export PATH=...` line.

Verify the install:

```sh
verilator --version
iverilog -V
gtkwave --version
yosys -V
```

## Python Dependencies

Keep Python dependencies in `pyproject.toml` if this template adds Python
tests or helper scripts later. Do not use `pyproject.toml` as the main way to
install Verilator: the Python package exposes `verilator-cli`, while standard
Verilog build scripts usually expect the executable to be named `verilator`.
