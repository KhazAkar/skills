# Firmware lode files (shared)

Common `lode/` files used by both firmware-reverse-engineering and
firmware-development. Promoted here by the 2+ rule. Each firmware
SKILL.md keeps a one-line inline list plus a link to this file; keep
the two in sync.

- `silicon-map.md` - parts on the board, packages, datasheet + errata links
- `register-map.md` - peripheral bases, MMIO regions, registers touched, each cited to a datasheet section
- `memory-map.md` - flash/RAM regions, vector table, boot address; the single source for the linker script
- `boot-sequence.md` - reset path from entry point to first user code
- `backups.md` - what was dumped, from where, which command, checksum
- `toolchain.md` - programmer, disassembler, emulator, scripts, versions, and the Phase 0 hardware inventory

firmware-development adds `pinmux.md`, `build.md`, `testing.md`,
`recovery.md`, `clock-tree.md` (see its SKILL.md).
firmware-reverse-engineering adds none beyond the common set.

Rule: link, never copy. A third skill needing these extends this file.
