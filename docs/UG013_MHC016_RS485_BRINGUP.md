# UG-013 MHC-016 — Single-Port RS-485 Bring-Up Design

**Status:** engineering draft / schematic-capture specification  
**Target:** one-port bench prototype, not fabrication release  
**Branch:** `ug013/mhc-016-kicad-single-port`

## 1. Purpose

MHC-016 is the first single-port electrical bring-up stage for the UG-013 mesh gateway. It tests a conventional RP2040 + SC16IS752 UART bridge + MAX3485E half-duplex RS-485 path. It is not the magnetic-hole cell, a biological CPU, or a self-assembling computer.

The central design correction carried forward from MHC-015 is that the SC16IS752 RTS output is HIGH after reset. A raw RTS-to-DE connection could therefore enable the RS-485 driver during reset. The design must keep the transceiver disabled until firmware has configured and verified the bridge.

## 2. Proposed architecture

- RP2040 host (Pico-compatible module or bare MCU implementation).
- NXP SC16IS752 dual UART/SPI bridge; use channel A only in this prototype.
- Analog Devices / Maxim MAX3485E 3.3 V half-duplex RS-485 transceiver.
- 74LVC08A quad 2-input AND gate as a candidate hardware inhibit.
- One isolated-by-design logical RS-485 port connector; actual galvanic isolation is not included.
- External clock source for the SC16IS752 is a design choice still to be finalized. If XTAL1 is externally driven, leave XTAL2 open as specified by the selected datasheet configuration.

## 3. Hardware transmit-enable inhibit

Define:

`PORT_CTRL = RTSA AND ARM_GATE AND RESET_N`

Implement with two cascaded AND gates:

1. Gate 1: `G1 = RTSA AND ARM_GATE`
2. Gate 2: `PORT_CTRL = G1 AND RESET_N`

Connect `PORT_CTRL` to both MAX3485E DE (active HIGH) and /RE (active LOW).

- PORT_CTRL LOW: driver disabled, receiver enabled.
- PORT_CTRL HIGH: driver enabled, receiver disabled.

Use a hardware pull-down on ARM_GATE so the default state is disarmed. RESET_N is the SC16IS752 reset net: low during reset, high only after reset is released. The pull-down and reset sequencing are proposed safeguards; verify actual power-up waveforms and all partial-power cases on the bench. Do not assume a logic-gate data-sheet truth table alone proves safe startup.

Firmware must not assert ARM_GATE until it has:
1. held ARM_GATE low;
2. reset and initialized the SC16IS752;
3. configured automatic RS-485 RTS mode (EFCR[4] = 1);
4. selected RTS polarity inversion (EFCR[5] = 1);
5. confirmed RTSA is LOW while idle / receiving;
6. confirmed bus ownership is granted by the mesh arbiter.

During transmit, the inverted automatic RTS behavior is expected to make RTSA HIGH; after transmission it should return LOW. On any fault, clear ARM_GATE first. A hardware watchdog or supervisor should force ARM_GATE LOW on host reset, brownout, or firmware failure. Exact supervisor part and reset topology remain to be selected.

## 4. Candidate pin mapping

### RP2040 host placeholders

| Signal | RP2040 GPIO | Notes |
|---|---:|---|
| SPI SCK | GP18 | SPI clock |
| SPI MOSI | GP19 | Host to bridge |
| SPI MISO | GP16 | Bridge to host |
| SPI CS | GP17 | Active-low chip select |
| IRQ | GP20 | Open-drain active-low; pull-up required |
| ARM_GATE | GP21 | External pull-down; default disarmed |
| BRIDGE_RESET_N | GP22 | Drives bridge RESET; confirm polarity and startup sequencing |

GPIO assignments are placeholders and must be checked against the chosen RP2040 module, boot/debug needs, and firmware pin mux.

### SC16IS752 relevant pins

| Signal | Pin | Connection / note |
|---|---:|---|
| RTSA | 1 | AND-gate input; never connect directly to DE |
| TXA | 3 | MAX3485E DI |
| RXA | 4 | MAX3485E RO |
| RESET | 5 | Active-low reset net; also used as RESET_N inhibit input |
| XTAL1 | 6 | Clock input; final clock implementation TBD |
| XTAL2 | 7 | Clock pin; leave open if XTAL1 is driven externally, per datasheet |
| VDD | 8 | 3.3 V supply; local decoupling required |
| I2C/SPI | 9 | LOW selects SPI |
| CS | 10 | RP2040 chip select |
| SI | 11 | SPI MOSI |
| SO | 12 | SPI MISO |
| SCLK | 13 | SPI clock |
| VSS | 14 | Ground |
| IRQ | 15 | Open-drain active-low; external pull-up required |
| RTSB | 17 | Unused channel B; configure and terminate safely per datasheet |
| TXB | 23 | Unused channel B |
| RXB | 24 | Unused channel B |

The NXP datasheet specifies SPI mode 0 and a maximum SPI clock of 4 Mbit/s. Confirm the exact datasheet revision and package before symbol/footprint assignment. The IRQ pull-up value must follow the selected datasheet and bus loading; the cited NXP guidance gives 1 kΩ for 3.3 V.

### MAX3485E relevant pins

| Signal | Pin | Connection |
|---|---:|---|
| RO | 1 | SC16IS752 RXA |
| /RE | 2 | PORT_CTRL |
| DE | 3 | PORT_CTRL |
| DI | 4 | SC16IS752 TXA |
| GND | 5 | Ground |
| A | 6 | RS-485 connector A |
| B | 7 | RS-485 connector B |
| VCC | 8 | 3.3 V supply; local decoupling required |

### 74LVC08A candidate SO-14 mapping

| Function | Pin |
|---|---:|
| 1A | 1 |
| 1B | 2 |
| 1Y | 3 |
| 2A | 4 |
| 2B | 5 |
| 2Y | 6 |
| GND | 7 |
| VCC | 14 |

Use gate 1 for RTSA AND ARM_GATE; gate 2 for G1 AND RESET_N. Tie all unused gate inputs to defined logic levels; do not leave CMOS inputs floating. Confirm the selected manufacturer's exact package pinout, supply range, input thresholds, power-off behavior, and output drive before finalizing the symbol and footprint.

## 5. Power, protection, and bus details still open

Do not release a fabrication design until these are resolved:

- Exact MPNs, package variants, footprints, and manufacturer datasheets for every IC and connector.
- RP2040 module versus bare MCU, USB/debug access, boot configuration, and regulator budget.
- SC16IS752 clock source, frequency, tolerance, startup, and decoupling.
- All SC16IS752 unused channel B pins and register configuration.
- Reset supervisor/watchdog implementation and behavior during partial power, brownout, and host reset.
- 74LVC08A power-up behavior, input protection, unused gates, and ARM_GATE pull-down sizing.
- RS-485 connector pin order, cable shield/chassis strategy, common-mode range, ESD/surge protection, and grounding.
- Termination strategy: 120 Ω only at physical bus ends, switch/jumper control, and bias network design. Do not fit arbitrary termination and bias resistors without calculating the network.
- Differential pair routing, return paths, creepage/clearance where relevant, thermal review, and enclosure constraints.
- KiCad ERC/DRC, datasheet pin-by-pin review, oscilloscope capture of reset/ARM/RTS/DE, and two-node bench tests.

## 6. Required bench validation

1. Power-on with ARM_GATE held LOW: measure DE LOW and /RE LOW.
2. Assert bridge reset and release it: verify PORT_CTRL remains LOW.
3. Initialize the bridge while disarmed; verify RTSA idle LOW.
4. Assert ARM_GATE only after configuration; verify idle remains receive-safe.
5. Transmit a known UART pattern; verify RTSA and PORT_CTRL timing, DE, /RE, and bus waveform.
6. Inject host reset, bridge reset, watchdog timeout, and brownout; verify driver disable occurs.
7. Verify receiver operation, turnaround timing, termination, and error rate with a second RS-485 node.
8. Capture all traces and record actual component revisions and firmware settings.

## 7. Evidence labels

- **Established component behavior:** pin functions and logic polarity as specified by the exact selected manufacturers' datasheets.
- **Design proposal:** the cascaded AND-gate inhibit and firmware arming sequence.
- **Unverified:** startup safety under all power/reset conditions, actual signal integrity, thermal performance, and reliable bus operation.
- **Not claimed:** fabrication readiness, validated fault tolerance, magnetic-hole computation, biological self-assembly, or a working self-growing CPU.

## 8. Release gate

MHC-016 remains a draft until the exact parts are selected, a fully wired KiCad schematic is captured, ERC/DRC is clean or every exception is documented, and bench validation passes. This document is a capture specification, not a substitute for the schematic or datasheets.
