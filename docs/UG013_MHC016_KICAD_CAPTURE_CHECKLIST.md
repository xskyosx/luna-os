# MHC-016 KiCad Capture Checklist

This checklist tracks the transition from the MHC-016 capture specification to a reviewable native KiCad design.

- [ ] Select exact manufacturer part numbers and package variants.
- [ ] Obtain and archive datasheets for SC16IS752, MAX3485E, 74LVC08A, RP2040 module/MCU, regulator, supervisor, ESD parts, and connectors.
- [ ] Create/verify KiCad symbols and footprints against manufacturer pin tables.
- [ ] Draw the RP2040-to-SC16IS752 SPI, IRQ, reset, clock, power, and decoupling circuitry.
- [ ] Draw the two-stage hardware inhibit: RTSA AND ARM_GATE, then AND RESET_N.
- [ ] Draw MAX3485E UART, DE, /RE, supply, A/B, and connector wiring.
- [ ] Resolve unused SC16IS752 channel B pins and unused 74LVC08A gate inputs.
- [ ] Add power-entry protection, regulator, decoupling, reset supervisor/watchdog, and test points.
- [ ] Design RS-485 termination, bias, ESD, connector, shield, and ground strategy.
- [ ] Run ERC and resolve/document every warning.
- [ ] Assign footprints and run DRC.
- [ ] Review all IC pins against datasheets.
- [ ] Bench-test reset, arming, TX/RX turnaround, host reset, bridge reset, watchdog, brownout, and two-node communications.
- [ ] Publish scope captures, test logs, BOM with exact MPNs, and revisioned fabrication outputs.

**Release rule:** no fabrication files until the schematic, BOM, ERC/DRC, and bench evidence are reviewed. The current design is an engineering draft.
