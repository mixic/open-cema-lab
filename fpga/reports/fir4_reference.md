# Four-tap FIR Reference Report

## Design under test

`fpga/vhdl/fir4_stream.vhd` is a signed, four-tap streaming FIR. Its default
coefficients are `(1, 2, 2, 1)`, with 16-bit signed samples and 8-bit signed
coefficients. The full-width output is 26 bits. Coefficients and widths can be
overridden through VHDL generics; each coefficient must fit in the selected
signed coefficient width.

The filter accepts a sample when `sample_valid` is high at a rising clock edge.
It advances the delay line only for accepted samples, asserts
`sample_out_valid` for that result, and holds the output data when no sample is
accepted. Reset is synchronous and clears the delay line, output data, and
output-valid flag.

## Cycle-level properties

| Property | RTL contract |
|---|---|
| Initiation interval | 1 accepted sample per clock edge |
| Result availability | Registered result on the accepting rising edge |
| Arithmetic | Signed multiply-accumulate, full-width output; no rounding or saturation |
| FIR group delay | 1.5 input-sample periods for the default symmetric four-tap response |
| Default impulse response | `1, 2, 2, 1` |

These are architectural properties, not measured device timing. The current
combinational path includes four multiplications and an accumulation before
the output register. Its maximum clock frequency depends on synthesis,
placement, target FPGA, and tool settings.

## Verification

The cocotb test compares accepted outputs to a deterministic integer reference
for an impulse, signed extrema, invalid-sample gaps, seeded random samples, and
reset/restart behavior. Run it from the repository root after installing
GHDL and the test dependency:

```powershell
python -m pip install -r fpga/requirements-test.txt
python fpga/tb/run.py
```

No simulator, FPGA part, synthesis tool, or board constraints were available
when this report was prepared. Consequently, simulation status, timing closure,
resource utilization, and board-level behavior are **not measured** here.
There is no timing-closure or resource-usage claim.
