# Hardware inventory checklist (shared Phase 0)

Ask the user once, record the answers in `lode/toolchain.md`:

- Programmer / debug probe - model and firmware version (JTAG, SWD, UART, ISP/SPI, test clip)
- Soldering station - iron and/or hot-air rework
- Multimeter - continuity, voltage rails, pull-ups/pull-downs
- Logic analyzer - bus capture (UART, SPI, I2C, SWD/SWJ)
- Oscilloscope - power sequencing, reset/BOOT timing, clock presence
- Other - standalone chip programmer, microscope, UV/EEPROM eraser

Tools gate methods: never plan a step you lack the hardware for;
record the fallback as an ADR.
