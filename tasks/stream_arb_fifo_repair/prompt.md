You are working on a SystemVerilog RTL repair task.

The project is in `/workdir/stream_arb_fifo_repair`. Fix the two-lane stream FIFO
implementation in `/workdir/stream_arb_fifo_repair/rtl/stream_arb_fifo.sv`.

The FIFO must satisfy the specification in `README.md`. Pay particular
attention to:

- ready/valid/yumi handshake behavior,
- lane 0 vs lane 1 arbitration under contention,
- same-cycle output consume plus input accept when the FIFO is full,
- synchronous reset behavior for all state,
- latch-free arbitration/debug logic,
- synthesizability under Yosys and lint cleanliness under Verilator.

You may run:

```sh
make test
make synth
make lint
```
