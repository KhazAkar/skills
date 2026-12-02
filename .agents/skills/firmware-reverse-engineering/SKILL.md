---
name: "firmware-reverse-engineering"
description: "Use this skill for firmware reverse-engineering work: inventory available hardware tools first, dump and back up target firmware before anything else, research datasheets/erratas (PDFs converted to markdown) to understand the hardware, and record it in lode/ as a specialized path on the lodestack-memory backbone."
version: "1.9.2"
author: "Damian Zaręba"
license: "MIT"
tags:
  - firmware
  - reverse-engineering
  - embedded
  - hardware
  - documentation
  - lode
---

# Skill: firmware-reverse-engineering

## Purpose
Reverse-engineer embedded/firmware targets safely and methodically. The two
pillars are, in strict order:

1. **Back up everything first.** Never mutate the only copy of a device, flash
   image, or dump. Create read-only backups of firmware, EEPROM, fuses, config,
   and device state before any read/analysis/write attempt.
2. **Research datasheets and errata.** Identify every silicon part (MCU, flash,
   PMIC, radio, sensor) and read the manufacturer datasheet and errata before
   interpreting the binary. Convert reference PDFs to markdown so they are
   greppable, then search them for registers, addresses, and errata notes.

**lodestack-memory is the backbone; this skill is a specialized path on it.**
Load it first and follow its cadence: an ADR the moment a non-obvious
decision is taken, the affected `lode/` files updated at the end of each
cycle (one user prompt/feature). This skill adds only firmware-specific file
names (see *Lode files* below).

## Minimum viable
When the model, the token budget, or the session is constrained, do not skip
steps, shrink the path. The minimum viable session is, in this order:

1. **Phase 0 inventory** - ask once which tools exist and record the answers
   in `lode/toolchain.md`. No tool, no method.
2. **Backup and verify** - dump every readable region, SHA-256 each image,
   verify against the device, log to `lode/backups.md`. Work only from copies
   from here on.
3. **Datasheet and errata loop for the main MCU** - at minimum identify the
   MCU, convert its datasheet and errata to markdown, and start
   `lode/silicon-map.md` and `lode/register-map.md`.
4. **Static triage on a copy** - `binwalk`, `strings`, `xxd`, then cross
   binutils if needed. Record what was found in the lode files.

Stop there if you must, but stop cleanly: the lode files above must reflect
what was actually done before the session ends. Dynamic interaction
(Phase 5) is never part of a minimum viable session; it needs the full
workflow and a verified backup.

## When to Load
- Planning which read/analysis methods are feasible given available hardware
- Dumping or analyzing firmware from a device
- Identifying unknown chips, register maps, or boot sequences
- Researching datasheets/erratas for parts on a target board
- Mapping a binary to its hardware peripherals
- Setting up toolchains (disassemblers, emulators, JTAG/SWD/UART)
- Onboarding a new target into an existing reversing effort

## Shared references
Shared content lives in `../shared/` and is used by
firmware-development too. Link to it, never copy it.

## Phase 0: Inventory available hardware (prerequisite)
Before touching the device, find out which physical tools are available.
Available hardware determines what is feasible: a JTAG/SWD adapter enables
on-chip debug dumps; a logic analyzer enables bus capture; an oscilloscope
verifies power/reset sequencing; a soldering station enables rework and
fly-wires. Ask the user once and record the answers in `lode/toolchain.md`.

Ask at minimum about:

- **Programmer / debug probe** — JTAG adapter (with model name), SWD adapter,
  UART adapter, ISP/SPI flasher, test clip / programming foot
- **Soldering station** — iron and/or hot-air rework (for lifting parts,
  attaching fly wires, reworking footprints)
- **Multimeter** — continuity, voltage rails, identifying pull-ups/pull-downs
- **Logic analyzer** — capture bus traffic (UART, SPI, I2C, SWD/SWJ)
- **Oscilloscope** — power sequencing, reset/BOOT timing, clock presence
- **Other** — standalone chip programmer, microscope, UV/EEPROM eraser, etc.

Then:

- Map each planned step to a tool that is actually available.
- If a needed method lacks its tool, either source the tool or choose the
  next-best **non-invasive** read path. Record the choice as an ADR
  (per the lodestack-memory ADR spec).
- Treat the inventory as a constraint on every later step: never assume a
  method is available without a tool to back it.

## Mandatory Workflow (in order)
Each phase below is summarized here; the full tool examples and command
reference live in `reference/`. Load the linked reference file when you actually
perform that phase.

### 1. Backup before all else
Before any operation that could read, write, or erase the target, create a
read-only, checksummed backup of every readable region (flash, EEPROM, fuses,
OTP, calibration). Preserve fuses/OTP/calibration separately; they are often
one-way writes. Confirm the backup is restorable before touching the live
device further. Work only from copies after this point.

See **[../shared/backup.md](../shared/backup.md)** for `flashrom` and `openocd`
dump/verify commands, the lowest-invasive-path selection, and the SHA-256
checksum step.

### 2. Research the hardware (datasheets & erratas)
Firmware only makes sense in the context of its silicon. For each part on the
board, identify it from markings, find the datasheet **and errata** from the
vendor, convert the PDFs to greppable markdown, then grep around for registers,
addresses, and errata notes. Build a register/address map from the datasheet
and cross-reference it against the binary. Never reason about a register
address without the matching datasheet entry.

See **[../shared/datasheets.md](../shared/datasheets.md)** for the `anydoc`
PDF→markdown flow, grep patterns, and the datasheet/errata research loop.

### 3. Lode files
Structure, ADR format and update cadence come from **lodestack-memory**.
Firmware reverse-engineering adds these files (shared with
firmware-development where the name matches):

- `silicon-map.md` — parts on the board, their packages, and datasheet links.
- `register-map.md` — peripheral bases, MMIO regions, and known registers.
- `memory-map.md` — flash regions, RAM, EEPROM/fuses, vector/boot addresses.
- `boot-sequence.md` — reset path from entry point to first user code.
- `backups.md` — what was dumped, from where, with which command + checksum.
- `toolchain.md` — programmer, disassembler, emulator, scripts, versions, and
  the Phase 0 hardware inventory.

Decisions that get an ADR when taken: tool choice, read voltage, assumed
reset vector, identification of a part from a partial marking, a Phase 0
method chosen because the ideal tool was unavailable.

### 4. Analyze the dump (static)
Once a verified copy exists, never touch the original backup for analysis —
work on a copy. Trips the binary with cheap, deterministic tools before
reaching for a disassembler/emulator: `binwalk` finds *structure*, `strings`
finds *meaning*, `xxd` confirms *exactly* what bytes live where. For deeper
work, cross binutils (`objdump`/`readelf`/`nm`) for fast disassembly/symbol
triage, and Ghidra for non-trivial decompilation.

See **[reference/static-analysis.md](reference/static-analysis.md)** for
`binwalk`/`xxd`/`strings`/cross-binutils/Ghidra commands and the headless
analyzer flow.

### 5. Interact with the device (dynamic)
Static analysis tells you what the firmware *can* do; dynamic observation tells
you what it *does*. Always run dynamic steps against the backed-up image or a
spare chip; never mutate the only good copy. Drive the core over JTAG/SWD with
`openocd`, capture a UART console for the cheapest live signal, attach `gdb` to
the openocd server for source-level stepping, and run/step suspect code off
the hardware with QEMU.

See **[../shared/dynamic-debugging.md](../shared/dynamic-debugging.md)** for
the `openocd` session examples (halt/reg/mem/breakpoints/flash/RTT), UART
console setup, `gdb`-over-`openocd`, and QEMU user/system mode.

If the target speaks USB, Ethernet, or CAN, also see the protocol-specific
references for descriptors/framing, transfer/frame types, and capture with
Wireshark:
- **[../shared/usb.md](../shared/usb.md)** — USB descriptors, transfer types,
  device/interface/endpoint layout, class codes, enumeration, and capture.
- **[../shared/ethernet.md](../shared/ethernet.md)** — Ethernet framing, MAC,
  VLAN, ARP, and live capture with tcpdump/Wireshark.
- **[../shared/can.md](../shared/can.md)** — CAN CC/FD/XL frames, IDs, arbitration,
  and capture with `can-utils`/`ip`/Wireshark (SocketCAN).

Record every dynamic session (commands issued, register/memory state, UART,
USB, Ethernet, and CAN output) in the matching lode file so the next session
starts from current truth, not memory.

## Safety Rules
- **Read before write.** Never write to a device you have not fully backed up.
- **Lowest safe voltage** for reads; document the voltage used.
- **Verify every dump** against the device immediately after reading.
- **Fuses/OTP/calibration are one-way** — back them up first and never re-flash
  without a known-good image.
- **Don't trust markings** as the sole identifier; cross-check package, pinout,
  and at least one datasheet register against the binary.
- **Errata change behavior.** Always read the errata, not just the datasheet.
- **Tools gate methods.** Don't plan a read/analysis method you lack the
  hardware to perform; fall back to a non-invasive path or source the tool.

## Datasheet/Errata Research Loop
The loop lives in
[../shared/datasheets.md](../shared/datasheets.md) — link, do not restate.

## Commands (Natural Language)
- *"Inventory my hardware"* → run Phase 0, record answers in
  `lode/toolchain.md`.
- *"Back up this device"* → dump every readable region, checksum, verify, log to
  `lode/backups.md`.
- *"Research <part>"* → fetch datasheet+errata, `anydoc` to markdown, grep for
  registers/errata, update `lode/silicon-map.md` and `lode/register-map.md`.
- *"What does the lode say about <peripheral>?"* → search lode files.
- *"Create ADR for <decision>"* → per the lodestack-memory ADR spec.

## Dependencies
- **lodestack-memory** — the backbone: `lode/` structure, ADRs and update
  cadence. Loaded first.
- **lodestack-edit** and **lodestack-code-standards** — load them when the work turns into
  code: patches, emulator harnesses, extraction tools.
- **anydoc** (or equivalent PDF→markdown converter) — to make datasheets/erratas
  greppable.
- **Backup tools** — `flashrom` for external flash; `openocd` for on-chip
  flash over JTAG/SWD (adapter depends on Phase 0 inventory).
- **Static analysis** — `binwalk`/`strings`/`xxd`, cross binutils
  (`objdump`/`readelf`/`nm`), and Ghidra. See `reference/static-analysis.md`.
- **Dynamic debugging** — `openocd`, cross `gdb`, UART terminal (`picocom`/
  `screen`), and QEMU. See `../shared/dynamic-debugging.md`.
- **USB** — `lsusb`, `usbmon`, Wireshark. See `../shared/usb.md`.
- **Ethernet** — `tcpdump`, Wireshark. See `../shared/ethernet.md`.
- **CAN** — `can-utils`, `ip` (SocketCAN), Wireshark. See `../shared/can.md`.
