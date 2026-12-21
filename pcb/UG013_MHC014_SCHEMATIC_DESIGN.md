# UG-013 MHC-014 — Schematic Design Freeze Draft

Status: **pin-level architecture draft; not yet a validated KiCad schematic or fabrication design.**

## 1. Purpose and boundary

This board is an eight-port RS-485 mesh gateway/controller demonstrator for testing the MHC-014 network concept. It does not implement magnetic-hole memory, an experimental CPU material stack, biological growth, or self-assembly. The RP2040 and UART bridges are conventional digital electronics used to test the network layer.

## 2. Selected architecture

- U1: Raspberry Pi Pico module (RP2040) as supervisor.
- U2–U5: four NXP SC16IS752IPW dual-UART bridges in TSSOP-28; eight independent UART channels total.
- U6–U13: eight Analog Devices MAX3485EESA+T half-duplex RS-485 transceivers in 8-pin SOIC, industrial temperature grade.
- Shared 3.3 V logic/transceiver rail from a dedicated regulator; final regulator selection follows measured/worst-case current and thermal calculations.
- One shared 14.7456 MHz external CMOS clock is a proposed timing source for all four SC16IS752 devices. The oscillator MPN, fanout/loading, and clock layout remain to be selected/verified. XTAL1 receives the clock; XTAL2 is left open when externally clocked, per NXP.
- Four separate chip-selects on one SPI bus; all four SC16IS752 IRQ outputs are open-drain, active-low and may share a wired-OR interrupt net with one pull-up. Separate IRQs remain an alternative if firmware debugging requires it.

### Why these parts

The SC16IS752 provides two UARTs, 64-byte TX/RX FIFOs, SPI up to 4 Mbit/s, up to eight GPIOs, and built-in RS-485 RTS direction control with polarity inversion. The TSSOP-28 package is selected for easier assembly than the leadless HVQFN option. The MAX3485E provides 3.3 V half-duplex RS-485, a -7 V to +12 V common-mode range, and enhanced ESD protection (±8 kV IEC contact, ±15 kV air-gap and HBM). The E suffix selected here is the -40 °C to +85 °C grade.

## 3. Pico GPIO allocation (proposed)

| Pico GPIO | Signal | Destination |
|---|---|---|
| GP16 | SPI0 RX / MISO | U2–U5 SO, shared |
| GP19 | SPI0 TX / MOSI | U2–U5 SI, shared |
| GP18 | SPI0 SCK | U2–U5 SCLK, shared |
| GP2 | CS_U2_N | U2 CS |
| GP3 | CS_U3_N | U3 CS |
| GP4 | CS_U4_N | U4 CS |
| GP5 | CS_U5_N | U5 CS |
| GP6 | UART_IRQ_N | U2–U5 IRQ, wired-OR; external pull-up to 3V3 |
| GP7 | UART_RESET_N | U2–U5 RESET, shared; defined pull-up/reset circuit |
| GP8 | STATUS_LED | Optional status indicator |
| GP9 | FAULT_LED | Optional fault indicator |

Use SPI mode 0 and keep the SC16IS752 SPI clock at or below its 4 Mbit/s maximum. Confirm Pico module physical pin numbers against the exact module revision before creating the schematic.

## 4. UART-to-RS-485 channel mapping

Each SC16IS752 has channels A and B. Each UART gets one MAX3485E.

| Mesh port | UART bridge | UART channel | RS-485 transceiver |
|---|---|---|---|
| P0 North | U2 | A | U6 |
| P1 North-East | U2 | B | U7 |
| P2 East | U3 | A | U8 |
| P3 South-East | U3 | B | U9 |
| P4 South | U4 | A | U10 |
| P5 South-West | U4 | B | U11 |
| P6 West | U5 | A | U12 |
| P7 North-West | U5 | B | U13 |

For each channel: UART TX → MAX3485E DI; MAX3485E RO → UART RX. Connect the UART RTS output to both MAX3485E DE and active-low /RE. Configure the SC16IS752 automatic RS-485 RTS mode **with RTS polarity inversion enabled**: transmit state must be logic HIGH (DE=1, /RE=1), idle/receive state logic LOW (DE=0, /RE=0). Confirm the exact register sequence and turnaround timing in firmware tests before connecting multiple nodes. Do not rely on the default reset state as a safe operational mode; add hardware biasing so all drivers remain disabled during reset/boot.

## 5. External port interface

Each port is a separate point-to-point differential link, not eight taps on one common bus. Proposed 3-pin connector: GND reference, A, B. Add a separate chassis/shield pad option rather than silently bonding cable shield to signal ground. The board is non-isolated; use short bench cables and a shared reference ground during initial tests. The transceiver's common-mode rating is not galvanic isolation.

Each port receives:
- Optional 120 Ω termination, enabled only when this board is at a physical bus end.
- Optional bias network footprint; populate/enable only at one defined point per bus if required by the chosen transceiver mix and measured idle behavior.
- Footprint for an appropriately selected RS-485 TVS protection device close to the connector. The transceiver's integrated ESD rating does not replace a complete surge/lightning protection design.
- Test pads for A, B, RO, DI, DE, /RE, and local ground.

## 6. Power design gates

Input is provisionally 5 V. Use a dedicated 3.3 V regulator rather than assuming the Pico's onboard 3V3 output can supply all external loads. A 500 mA regulator capacity is only a preliminary design target, not a validated current budget. Calculate worst-case current for all eight transceivers driving their specified loads simultaneously, all four UART bridges, oscillator, indicators, and margin. Then check regulator efficiency, dissipation, copper area, connector rating, fuse, and USB input limits. Add local 100 nF decoupling at every IC and bulk capacitance at the rail entry and port clusters.

## 7. Schematic/netlist completion checklist

- [ ] Verify every Pico physical pin against the selected module and pinout.
- [ ] Confirm SC16IS752IPW TSSOP-28 pin numbers, SPI straps, clock, reset, IRQ pull-up, and local decoupling.
- [ ] Confirm MAX3485EESA+T pin numbers and UART/RTS wiring on the manufacturer drawing.
- [ ] Validate auto-RTS inversion and safe reset behavior on a single channel.
- [ ] Select and verify oscillator MPN and fanout; review clock routing.
- [ ] Select regulator, input protection, TVS parts, connector MPNs, termination and bias values.
- [ ] Produce native KiCad schematic and netlist; run ERC.
- [ ] Assign verified footprints; create PCB and run DRC.
- [ ] Review return paths, differential routing, connector edge placement, creepage/clearance, thermal behavior and EMC.
- [ ] Bench-test one port, then two-node links, then all eight ports.

## 8. Evidence and limitations

**Datasheet-backed:** SC16IS752 dual-UART capability, 64-byte FIFOs, SPI-mode-0 and 4 Mbit/s limit, TSSOP-28 ordering option, open-drain active-low IRQ, external clock input behavior, and automatic RTS direction/inversion; MAX3485E 3.3 V operation, half-duplex operation, common-mode range, ESD ratings and temperature grade.

**Design choices / not yet validated:** the Pico pin allocation, shared clock distribution, eight-port topology, regulator capacity target, protection/termination implementation, PCB dimensions and routing.

**Not claimed:** fabrication readiness, electrical rule check, PCB design rule check, signal-integrity validation, EMC compliance, surge immunity, or measured network performance.

## 9. Primary references

- NXP SC16IS752/SC16IS762 data sheet, Rev. 9.1 (5 Feb 2025): https://www.nxp.com/docs/en/data-sheet/SC16IS752_SC16IS762.pdf
- Analog Devices MAX3483E/MAX3485E/MAX3486E/MAX3488E/MAX3490E/MAX3491E data sheet: https://www.analog.com/media/en/technical-documentation/data-sheets/MAX3483E-MAX3491E.pdf
- Raspberry Pi RP2040 data sheet: https://datasheets.raspberrypi.org/rp2040/rp2040-datasheet.pdf
