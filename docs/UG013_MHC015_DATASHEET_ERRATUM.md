# MHC-015 datasheet review — critical RTS reset correction

## Finding

The first MHC-015 logic model incorrectly assumed an external pull-down could make the SC16IS752 RTS output safe during reset. The NXP datasheet states that RTSA/RTSB are outputs and are set to logic HIGH after reset. A passive pull-down must not be treated as a reliable override of this driven output.

## Datasheet behavior

- SC16IS752 TSSOP-28: RTSA pin 1; RTSB pin 17; TXA pin 3; RXA pin 4; TXB pin 23; RXB pin 24; RESET pin 5; XTAL1 pin 6; XTAL2 pin 7; VDD pin 8; SPI-select pin 9; CS pin 10; SI pin 11; SO pin 12; SCLK pin 13; VSS pin 14; IRQ pin 15.
- SPI mode is selected by driving I2C/SPI pin 9 LOW. Pin 14 is VSS in SPI mode. IRQ is open-drain, active LOW; NXP specifies an external pull-up (1 kΩ for 3.3 V).
- After reset, RTS is HIGH. In automatic RS-485 RTS mode, EFCR[4]=1 lets the transmitter control RTS. With EFCR[5]=1 inversion enabled, RTS is HIGH during transmission and LOW during reception.
- MAX3485E SO-8: RO pin 1, /RE pin 2, DE pin 3, DI pin 4, GND pin 5, A pin 6, B pin 7, VCC pin 8.

## Required hardware correction

Do not connect raw SC16IS752 RTS directly to MAX3485E DE and /RE without reset interlocking. The proposed revision adds a hardware arm gate: `PORT_CTRL = RTS AND ARM`; PORT_CTRL drives both DE and /RE. ARM must be held LOW by hardware during power-up/reset. Firmware configures the SC16IS752 automatic RTS mode with inversion while ARM is LOW, verifies the UART is idle (RTS LOW), and only then asserts ARM. A supervisor reset/fault must deassert ARM. Use a suitable logic gate with verified power-up behavior and timing; the final schematic must include its exact part, decoupling, pinout and reset source.

Because all eight UART channels are distributed across four SC16IS752 devices, consider per-device ARM or a global ARM that is forced LOW whenever any bridge is reset or not configured. Firmware-only assumptions are insufficient for a hardware-safe reset state.

## Revised model

`simulations/ug013_mhc015_direction_control.py` now models raw RTS HIGH at reset and a separate hardware arm gate defaulting LOW. It tests configuration-before-arm, reset safety, transmit/receive behavior, disarm behavior and single-transmitter arbitration.

## Limitations

This is a logic-level safety concept, not a completed schematic or proof of electrical safety. Select a logic gate and supervisor architecture, check all power sequencing and fault states, then validate on hardware with an oscilloscope/logic analyzer before attaching a network.