# UG-013 MHC-016A — Preliminary Exact-Part Selection

**Status:** candidate BOM baseline for schematic capture; not a procurement/fabrication release.  
**Branch:** `ug013/mhc-016-kicad-single-port`

## Selected baseline parts

| Ref | Candidate MPN / module | Package | Role | Selection basis |
|---|---|---|---|---|
| U1 | Raspberry Pi Pico (RP2040, non-wireless Pico 1) | 40-pin module | Host controller | Convenient known-good 3.3 V controller module with USB programming/debug access and exposed GPIO. |
| U2 | NXP SC16IS752IPW | TSSOP-28, SOT361-1 | SPI dual-UART bridge; channel A used | NXP ordering table lists this exact part/package. SC16IS752 SPI is Mode 0, up to 4 Mbit/s. |
| U3 | Analog Devices MAX3485EESA | 8-pin SO | 3.3 V half-duplex RS-485 transceiver | Datasheet ordering table lists this exact industrial-temperature part/package (-40 °C to +85 °C). |
| U4 | Texas Instruments SN74LVC08APW | TSSOP-14 (PW) | Two cascaded AND gates for transmit inhibit | TI lists active 1.65–3.6 V four-channel AND gate; TSSOP-14 variant. |
| Y1 | 1.8432 MHz crystal, exact MPN TBD | Through-hole or SMD per selected crystal | SC16IS752 reference clock | NXP provides a reference crystal circuit and baud-rate table at 1.8432 MHz. Choose exact crystal only after load capacitance, ESR, drive level, tolerance, and package review. |

## Required passives / interfaces (values are preliminary)

| Ref | Candidate value / type | Function | Status |
|---|---|---|---|
| R_IRQ | 1.0 kΩ to +3V3 | SC16IS752 open-drain active-low IRQ pull-up | NXP datasheet explicitly specifies 1 kΩ for 3.3 V. Verify IRQ sink current and board loading. |
| R_ARM | 10 kΩ to GND | Holds ARM_GATE LOW during host reset/startup | Proposed; verify leakage, noise immunity, and GPIO drive margin. |
| R_RESET | 10 kΩ to GND | Holds SC16IS752 RESET LOW while host GPIO is high-impedance | Proposed; verify host boot sequence and reset timing. |
| C_U2, C_U3, C_U4 | 100 nF ceramic, X7R, close to each VCC pin | Local high-frequency decoupling | Standard starting value; layout and datasheet recommendations govern final selection. |
| C_Y1A/C_Y1B | Start from NXP reference circuit (22 pF / 33 pF shown) | Crystal load network | Do not lock values until crystal CL, stray capacitance, and oscillator margin are checked. |
| J1 | 3-position field connector | A / B / signal reference (pinout to be finalized) | Connector MPN and cable/shield arrangement TBD. |
| D_ESD | RS-485-rated low-capacitance protection array | A/B transient protection | Exact MPN TBD after bus topology, IEC target, capacitance, and package are defined. |
| R_TERM | 120 Ω switchable only if this node is a physical bus end | Differential termination | Not automatically populated; calculate bus topology and total loading first. |
| R_BIAS | Fail-safe bias network, if required | Establish idle bus state | TBD; avoid duplicating bias networks on multiple nodes. |

## Pin and clock corrections

- SC16IS752IPW TSSOP-28 SPI pin map: RTSA 1, TXA 3, RXA 4, RESET 5, XTAL1 6, XTAL2 7, VDD 8, SPI-select 9, CS 10, SI 11, SO 12, SCLK 13, VSS 14, IRQ 15, RTSB 17, TXB 23, RXB 24, VSS 22.
- NXP Rev. 9.1 datasheet says XTAL1 accepts a crystal or external clock; XTAL2 is the crystal output and is left open only when XTAL1 is driven by an external clock. For the selected crystal option, connect the crystal between XTAL1 and XTAL2 and calculate its load network.
- NXP's crystal reference circuit depicts 1.8432 MHz with C1=22 pF and C2=33 pF. Those are reference values, not a universal prescription for any crystal.
- Raspberry Pi Pico pin mapping baseline: GP18=SCK, GP19=MOSI, GP16=MISO, GP17=CS, GP20=IRQ, GP21=ARM_GATE, GP22=SC16IS752 RESET_N. On the Pico pinout, GP16–GP19 are physical module pins 21, 22, 25, 24 respectively; GP20–GP22 are pins 26, 27, 29.
- TI SN74LVC08APW gate mapping: gate 1 pins 1A=1, 1B=2, 1Y=3; gate 2 pins 2A=4, 2B=5, 2Y=6; GND=7; VCC=14. Confirm against the exact package drawing during symbol/footprint review.
- MAX3485EESA SO pin map: RO 1, /RE 2, DE 3, DI 4, GND 5, A 6, B 7, VCC 8.

## Hardware safe-state proposal

`G1 = RTSA AND ARM_GATE`  
`PORT_CTRL = G1 AND RESET_N`

`PORT_CTRL` drives MAX3485E DE and /RE. LOW disables the driver and enables the receiver; HIGH enables the driver and disables the receiver.

Use external pull-downs on both ARM_GATE and RESET_N so the AND chain remains inhibited while RP2040 GPIOs are high-impedance. Firmware should keep ARM_GATE LOW through reset and configuration, then assert it only after verifying RTSA idle LOW and bus ownership. A supervisor/watchdog that independently forces ARM_GATE LOW remains a required design decision for stronger fault coverage.

## Important part-selection cautions

- TI lists SN74LVC08APW as ACTIVE, but its product page currently reports out-of-stock status. Confirm actual distributor availability or select a qualified pin-compatible alternative and repeat the datasheet review.
- MAX3485EESA is an 8-SO industrial-temperature ordering option in the Analog Devices datasheet; confirm current lifecycle and distributor stock before purchasing.
- The Pico module is a development-module baseline, not a bare RP2040 chip design. The module itself has its own power/clock/USB circuitry. Confirm how it is powered and do not back-feed its 3V3 rail.
- The RS-485 transceiver's integrated ESD ratings do not remove the need to assess external cable surge, connector exposure, chassis/shield strategy, and system-level IEC requirements.
- No final PCB, fabrication package, or electrical safety claim is made by this preliminary selection.

## Source documents

- NXP SC16IS752/SC16IS762 datasheet Rev. 9.1 (5 Feb 2025): https://www.nxp.com/docs/en/data-sheet/SC16IS752_SC16IS762.pdf
- TI SN74LVC08A product page and linked Rev. W datasheet: https://www.ti.com/product/SN74LVC08A/part-details/SN74LVC08APW
- Analog Devices MAX3483E/MAX3485E family datasheet: https://www.analog.com/media/en/technical-documentation/data-sheets/max3483e-max3491e.pdf
- Raspberry Pi Pico official pinout and documentation: https://www.raspberrypi.com/documentation/microcontrollers/pico-series.html
