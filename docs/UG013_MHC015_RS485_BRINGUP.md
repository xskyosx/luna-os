# UG-013 MHC-015 — RS-485 Single-Port Bring-Up Gate

Status: **test plan and logic-level model; no physical prototype has been tested.**

## Objective

Validate the proposed direction-control truth table on one SC16IS752 UART channel and one MAX3485E before connecting multiple mesh nodes. One UART RTS signal is proposed to drive both MAX3485E DE and active-low /RE.

## Required truth table

| Condition | RTS/control | DE | /RE | Expected behavior |
|---|---:|---:|---:|---|
| Reset/unconfigured | 0 (external pull-down) | 0 | 0 | Driver disabled; receiver enabled |
| Configured idle | 0 | 0 | 0 | Receive |
| Transmit active | 1 | 1 | 1 | Driver enabled; receiver disabled |
| End of transmit | 0 | 0 | 0 | Return to receive |

The SC16IS752 automatic RS-485 mode and RTS polarity inversion must be configured so observed pin levels match this table. Register values are intentionally not specified here; derive them from the exact datasheet revision and validate on the bench.

## Bench sequence

1. Populate one SC16IS752 channel, one MAX3485E, decoupling, clock source and one connector.
2. With power off, verify continuity from RTS to DE and /RE and verify the external pull-down.
3. Power up with the Pico held in reset. Measure RTS, DE and /RE; the driver must remain disabled.
4. Configure the UART bridge and confirm idle/receive levels.
5. Send a short UART frame. Observe DE and /RE with a logic analyzer; verify enable across the frame and disable after turnaround.
6. Connect a known-good peer using a short cable and common reference ground. Verify both directions.
7. Repeat reset, brownout/restart and rapid back-to-back frame tests. Check for unintended driver enable or contention.
8. Only after passing, duplicate the channel and test two-node arbitration.

## Measurements

- Supply voltage at bridge/transceiver during idle and transmit.
- RTS, DE and /RE timing relative to UART start, final stop bit and receiver-ready interval.
- Differential A-B waveform, common-mode voltage, overshoot/ringing and idle bias.
- UART framing/overrun errors, dropped frames and collisions.
- Reset and power-cycle behavior.

## Acceptance criteria

- Reset and unconfigured states always leave DE low and /RE low.
- Transmit state has DE high and /RE high.
- Receive state has DE low and /RE low.
- No two nodes drive the same point-to-point bus simultaneously.
- No framing errors or unintended driver overlap in the agreed bench test set.
- Measured voltage and timing remain within selected component datasheet limits.

## Software model

Run the dependency-free logic model with: `python3 simulations/ug013_mhc015_direction_control.py`.

The model checks the truth table, reset-safe default, legal transitions and single-transmitter arbitration. It has no analog behavior, propagation delay, UART register map, bus loading, reflection, noise or thermal model. Passing verifies software state logic only—not hardware.

## Open engineering items

- Confirm exact SC16IS752 register configuration for automatic RS-485 RTS mode and polarity inversion.
- Verify Pico module pin numbers and reset sequencing.
- Select and validate oscillator/fanout, regulator, TVS, connectors, termination and bias.
- Build native KiCad schematic after package pin mapping is checked against manufacturer drawings.
- Perform KiCad ERC/DRC and bench validation; neither has been performed by this test-plan commit.