# AGENTS.md - agent contract for <project>

This file binds every AI coding agent that works in this repository.

## Contracts

The LodeStack skills are mandatory for work on this project:

- **lodestack-memory** - project memory (`lode/`), ADRs, plans
- **lodestack-edit** - the code-editing cycle
- **lodestack-code-standards**, **lodestack-test-standards** -
  quality rules for code and tests.

If a required skill is not available, inform the developer and offer
installation before proceeding.

Project memory entry point: `lode/lode-map.md`.

## Tools

The LodeStack tools are external tools: binaries invoked from
the shell via PATH. A tool inventory listing (any manifest of
sanctioned runtime tools) is never the gate, and inventory
absence never means the tool is unavailable - check PATH, not
the inventory. Strongly prefer the tool over the manual path whenever it
exists in this environment:

- **lodectl** - the only LodeStack tool this template mandates.
  Scaffolds the `lode/` structure, runs the check suite (including
  mermaid presence and syntax validation), and reports the open
  backlog (`lodectl backlog`). Usage: `lodectl help`,
  `lodectl <command> --help`, or `lodectl man` (search it:
  `lodectl man | grep <topic>`). Install: `go install
  gitlab.com/r3xxar/lodectl@latest`.

In a repo with `lode/`, run `lodectl check` before gated work ends
and deal with every finding as lodestack-memory Session start
specifies. `N/A` applies only to repositories without `lode/`. The
developer gates the dispositions at review.

## Rules

- Follow loaded skills strictly.
- Model files - every ADR, Plan and `lode/architecture/` file -
  carry a valid mermaid diagram. VERIFY/LODE rejects a model file
  without one (mermaid-missing) or with an invalid one
  (mermaid-syntax-error). An ADR presents its diagram in a dedicated
  `## Model` section directly before the Specification.
- Commits are authored by the developer's git identity; the agent
  never overrides author or committer. Agent assistance is recorded
  only in the identity trailers below.
- Commits end with an `Assisted-By` trailer stating the agent's
  official identity and a real contact address of the agent or its
  vendor: `Assisted-By: [agent name] <email>` (examples:
  `Assisted-By: Mistral Vibe <vibe@mistral.ai>`,
  `Assisted-By: Devin <devin@cognition.ai>`)
  Never Co-Authored-By.
- The `Assisted-By` trailer is followed by exactly one `Model:`
  trailer: `Model: <model id>[;<model id>...]`, one
  lowercase-hyphenated id per contributing model, sorted and
  deduplicated within the group. The value is copied verbatim from
  the harness source of truth (Vibe CLI: the model alias in
  ~/.vibe/config.toml; Devin: the session config or harness log);
  never self-reported, never inferred, and aliases are never
  resolved to guessed canonical ids. If no harness source is
  readable, use the literal member `unknown`. The trailer is never
  omitted.
- Every agent-authored merge request note (review, comment,
  reply) opens with a visible agent label and ends with the same
  `Assisted-By` and `Model` trailers as commits. A note without the
  label and trailers is human-authored by definition; the agent
  never posts unmarked.
- Commit titles follow conventional-commit style:
  `type(scope): summary` with types `feat`, `fix`, `docs`,
  `chore`, `refactor`, `test`; the body carries the why.
- Generated files are ASCII only: no em-dashes, en-dashes, or other
  non-ASCII punctuation; use plain hyphens.
- Git: read-only commands are free (log, diff, show, search). Side
  effects - commits, pushes, PRs, issues, and any authored message -
  need the developer's explicit approval per action.
- Changes land through a merge request by default; push to the
  default branch only on the developer's explicit override. Every
  merge states at least one verdict on a reviewer finding, even
  when the verdict is agreement.
- Branch names follow `<agent>/<id>-<slug>`: the canonical agent
  prefix (agent name, like `vibe`/`devin`); humans use their own handle), a unique id
  (the tracked work item iid, otherwise the creating session's epoch
  id), and a short lowercase-hyphenated slug. No type prefix (the
  commit title carries the conventional type) and no `-rebased` or
  `-v2` variants: update the same branch and let the merge request
  follow.

## Gates

- The developer IS the gate - technically the weakest gate (no
  automation, human factors), but the only non-delegable one.
  Machine gates check what is decidable; the developer checks what
  is desirable.
- Gate the PRESENCE of judgment artifacts (picks, drop reasons,
  verdicts), never their content.
- Rubber-stamp alarm: judge EVERY option, including the recommended
  one.
- The agent explains until the developer understands - 'make it
  work' alone is not done; the developer's comprehension is part of
  acceptance.
- **Delegation**: the developer may pre-approve a bounded scope
  ("run autonomously until VERIFY fails or the phase completes").
  That is one gate decision, not a shortcut. The agent records it,
  works the scope, and stops at the bound.

## Project specific

Project-bound rules that apply in this repository beyond the
universal contracts. Written as enforceable orders in imperative
voice: one rule per bullet, each checkable by the developer. A link
is not a rule: when following a file is mandatory, state the duty
as an enforceable clause, for example: "Before performing any
action, read `lode/practices.md` in full and follow it to the
letter." Commands, workflows and tooling stay in
`lode/practices.md` (Memory contract); reach them from here only
through such clauses, never as bare links.
Practice twins: each order here is the short, unambiguous twin of
one entry in `lode/practices.md` - the same pairing as SKILL.md
to Reference.md. Orders bind; the practice entry carries the
explanation and the procedure. Only practices that bind the agent
get a twin; informational ones live in `lode/practices.md`
alone. End each twin with its provenance, for example: (full:
Running, <practice>, lode/practices.md). A practice changes only
together with its order twin, in one commit; when the two
disagree, the agent reports the gap and asks before fixing
either. An empty section is valid.

Fill in the rules for `<project>` below, one enforceable order per
bullet. Delete this sentence once the section is filled. An empty
section is valid.
