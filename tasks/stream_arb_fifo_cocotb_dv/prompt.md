Repair the CocoTB verification environment for a BaseJump-backed two-input,
one-output ready/valid/yumi FIFO. Edit `dv/cocotb/test_stream_arb_fifo.py` so it
implements meaningful drivers/checks, an independent FIFO reference model,
coverage marking, and assertions for lane-1 traffic, round-robin contention,
full pop+push, reset restart, and pointer wraparound. Do not edit RTL, vendor
files, mutants, the Makefile, or helper scripts.
