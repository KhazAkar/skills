# lodestack-memory - Reference

Context, interpretations and mappings for the Memory contract.
Consumed during assembly: `constitution/LodeStack.md` @ `573391b`,
the 2026-11-14 assembly digest (sections 2, 6, 7, 8), and the v1
`lode-programming` skill (ported folklore per the per-rule review).

## Source of truth model

Three layers, each truthful at its own level:

| Layer | Truth | Question it answers |
|---|---|---|
| Code | Implementation | What does the system do? |
| ADR + Test + Code | System/integration package | What was decided, proven, built? |
| + Plan | Feature level | Where is the work going? |

If the lode contradicts the code, the code wins at its layer -
summarize the gap and ask before fixing the lode.

## ADR-first

ADR-first is real, not aspirational. The ADR is the model: written at
the decision, before the code it justifies. Iterating on a Proposed
ADR while its cycle is in flight is normal - that is the architecture
part of AMDD. The lode (status flip, linked artifacts, updated
lode-map) catches up at acceptance.

## OSMM mapping

The shared, canonical checklist lives at
[../shared/osmm-checklist.md](../shared/osmm-checklist.md) - one
checklist, not per-skill copies.

Memory's slice: the OSMM dimensions are satisfied BY the lode
composition. `summary.md` covers product identification,
`practices.md` covers setup/running/testing, `lode/` itself covers
documentation, git history covers versioning. The dated pass table
at `lode/osmm.md` is the presence-checkable artifact; the developer
judges its content.

## AMDD mapping

The shared mapping lives at
[../shared/amdd-mapping.md](../shared/amdd-mapping.md).

Memory's slice: ADR = the model (diagram/architecture), test = the
written executable specification derived from the ADR's Verification
block, code = the implementation satisfying the architecture. The
LodeStack distinction: **models are permanent** - an ADR is iterated
through its own implementation cycle and kept as decision memory
(Proposed -> Accepted -> Superseded), never thrown away after coding.

## Gates doctrine

The gate rules ship in [AGENTS.template.md](AGENTS.template.md):
the developer is the gate; gate the presence of judgment artifacts,
never their content; judge every option including the recommended
one; delegation is a scope-bound pre-approval recorded as one gate
decision.

## Scaffold templates (no-install fallback)

When the developer declines a lodectl install or upgrade offer, or
the upgraded binary still lacks the needed command, scaffold
the files byte-identically to what the tool would write. The
templates below are verbatim copies of lodectl's embedded assets.
Provenance (sync pointers - fetch only to check staleness, never as
the primary mechanism):

- https://gitlab.com/r3xxar/lodectl/-/raw/main/assets/adr.md
- https://gitlab.com/r3xxar/lodectl/-/raw/main/assets/plan.md
- https://gitlab.com/r3xxar/lodectl/-/raw/main/assets/tasklist.md

Procedure per file:

1. Pick the name. ADR/PLAN: `<prefix>-<YYYY-MM-DD>-<seq>.md` in the
   target directory - seq is zero-padded max-plus-one per day and
   per prefix (PLAN and BL sequences are independent even in the
   shared `lode/plan/`). TASKLIST: `TASKLIST-<adr-id>.md`; the name
   is fully derived from the bound ADR, which must exist. Never
   overwrite an existing file.
2. Compose: `# <name minus .md> - <title>`, one blank line, then
   the verbatim template body. TASKLIST mirrors the decision name
   from the bound ADR's own H1 instead of a free title.
3. Write into `lode/adr/`, `lode/plan/` or `lode/tasks/`.
4. ADR/PLAN only: insert the index line into `lode/lode-map.md`
   under `## ADRs` / `## Plans` (append the section at end of file
   when missing): `- [<name>](adr/<name>.md) - <title>` /
   `- [<name>](plan/<name>.md) - <title>`. TASKLISTs are not model
   files - no index line.

### ADR template body

````text
**Status**: Proposed

## What

<feature or fix, including the actor pain or context that motivates it>

## When

<Now or Backlog, with the reason>

## Model

```mermaid
flowchart LR
    a["<element>"] --> b["<element>"]
```

## Specification

- <the whole description of the feature, written as an executable
  specification; touched areas belong here>

## Verification

- GIVEN <context>, WHEN <action>, THEN <assertion>.

## Pick

- <the chosen technology or approach, with the reason the developer
  owns>

## Drop

- <a rejected option, with the rejection reason the developer owns>
````

### PLAN template body

````text
**Status**: Open

<one paragraph: what the plan builds, and why now>

## Phases

- [ ] 1. <phase title> - <what the phase builds>
- [ ] 2. <phase title> - <what the phase builds>

## Model

```mermaid
flowchart LR
    p1["<phase 1>"] --> p2["<phase 2>"]
```
````

### TASKLIST template body

````text
**Status**: Open

Work steps for the bound ADR, in order:

- [ ] 1. Judge the ADR; set Status + Pick/Drop
- [ ] 2. <next step>
- [ ] 3. VERIFY: run the repository verification gate
  (lode/practices.md)
````

## v1 -> v2 lode schema migration

For projects on the old (`lode-programming`) layout - pure renames
plus a few creates:

1. `lode/decisions/` -> `lode/adr/`; rename each `[number]-[name].md`
   to `ADR-<YYYY-MM-DD>-<seq>.md` (date = its git creation date).
2. `lode/plans/` -> `lode/plan/`; rename files to
   `PLAN-<YYYY-MM-DD>-<seq>.md`.
3. Create `lode/quirks-and-gotchas/README.md` (empty index is fine),
   `lode/architecture/` with `system.md`, and `lode/osmm.md` on the
   first pass.
4. Update `lode/lode-map.md` links; keep `lode/tmp/` as is.
5. Move `lode/adr/TASKLIST-*.md` to `lode/tasks/` (their home
   since the tasks/ split).
6. Old AGENTS.md stage names map: INTENT = REASON, IMPACT = ANALYZE,
   PROPAGATE absorbed into VERIFY.

Old repos may stay on v1 schema until touched; migrate a lode when
the next ADR in it lands.
