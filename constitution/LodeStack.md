<!-- LodeStack constitution. Drop 2026-11-21: base drop 2026-11-19 plus the
     amendment batch below. Staging copy: LodeStack-draft.md. Skills'
     constitution: pins attach to this canonical file only. -->

# LodeStack

Constitution drop 2026-11-21: base drop 2026-11-19 with the staged and
decided amendments applied in text. Amendment ledger (shipped 2026-11-21):

1. First principle gains the agent-side bar: principal-level
   quality/comprehension/knowledge/creativity output while staying
   maintainable and defendable by a junior without AI help.
   Mirrors into lodestack-code-standards as a new rule, gate:
   review. SHIPPED (mirrored into lodestack-code-standards in this batch).
2. LODE gate via lodectl: fixed-as-they-go semantics - every
   finding is dealt with in the same cycle, regardless of ADR
   status: fixed, refuted on record, or adjudged a tool limit
   that goes upstream. DECIDED 2026-11-21 (supersedes the
   2026-11-20 run-and-report-only decision); landed in the
   skills (edit 1.1.0, memory 1.5.0) and echoed in the Edit
   section below.
3. Inner EDIT-VERIFY cycle also re-verifies the Proposed ADR
   mermaid chart. STAGED (in text).
4. Test standards: regression testing can be introduced early.
   STAGED (in text).
5. AGENTS.md: sole-trailer examples; developer comprehension
   hardened to a crucial part of acceptance. STAGED (in text).
6. Editorial fixes: comment markers repaired, AMDD link
   repaired, angle-bracket placeholders restored. STAGED
   (in text).
7. Practice twins: the AGENTS.md Project specific field carries
   order twins of binding lode/practices.md practices. DECIDED
   2026-11-20; landed in t
he template and memory 1.4.0; echoed
   in the AGENTS.md section below.
8. External tools term: tools named by the skills are external
   tools - binaries invoked from the shell via PATH; a tool
   inventory listing is never the gate. DECIDED 2026-11-21
   (agent-observed: tool-inventory absence read as
   unavailability); defined in the AGENTS.md section below,
   carried by the template and the skills.

Cognitive + execution partner for work

## Description

This is a collection of skills useful for software engineering for solo developers. Made from 4 contracts:

1. Memory
2. Edit
3. Standards
4. AGENTS.md

Each contract is made in following way:

- SKILL.md - contract core
- Reference.md - holds important context and interpretations, as well as mapping between OSMM and LodeStack, as well as mapping of [AMDD](http://agilemodeling.com/essays/amdd.htm) to LodeStack, with one distinction - models are permanent, iterated through the development cycle of ADR implementation.

If more than one reference is needed, put them in `refs/` directory

Edit contract points at the tree-sitter-edit binary itself for usage examples and query syntax: `tree-sitter-edit recipes` prints the embedded markdown cookbook and `tree-sitter-edit man` carries it as the RECIPES section of the man page. The binary is the single source of truth; no bundled recipe copy ships with the skill (supersedes the earlier pinned `tse-recipes.md` subset, whose curation desynced from the tool)

**Everything is kept minimal and unambiguous**

Standards contract is split between:

1. Code
2. Test

Overall system shall follow OpenSource Maturity Model (`Petrinja, Nambakam, Sillitti, "Introducing the OpenSource Maturity Model" (ICSE 2009 workshop)`) and should be modelled to fulfil at least Basic level, assessed continuously.

Development follows AMDD. Following map applies:

- Diagram/Architecture: ADR
- Test: Written test, derived directly from ADR
- Code: Code satisfying Architecture

Code is the representat
ion of design described through ADRs and tests, living as end to end contract.

ADR - Test - Code makes one development cycle.  
From implementation point of view code is the source of truth.  
ADR+Test+Code is the system/integration-level package source of truth.  
With addition of Plan - its feature-level source of truth.

When it comes to code manipulation, reasoning and decisions - short-cuts are FORBIDDEN

Research before solutions is mandatory.  
STE-100 Simplified English language specification utilized. For other languages - keep STE-100 in spirit.  
Be concise and precise - don't perform an info-dump on developer

## Wildcard and What-if

Sometimes work happens in unexplored territory. Then thinking shall be creative.

Wildcard mechanism - the sanctioned escape from circling:

1. Trigger: the same solution proposed twice without progress, the break rule fired twice on the same reason, research returns nothing new, or the developer declares unexplored territory
2. Action: the next proposal set carries exactly one marked wildcard option, reasoned seriously like any other option. Three kinds:
  a. Contrarian - the least-obvious path, deliberately against the working assumption
  b. Analogy - a solved problem from a relatively unconnected domain whose true shape matches this one; import the mechanism, not the surface; the structural mapping ("X here is Y there, because...") is stated explicitly
  c. Indirect - the side door: change the frame so the problem dissolves instead of being solved  
  A wildcard may be a hint (a pointer to a path), not a full solution; a hint that survives first contact becomes a spike in `lode/tmp/`. The mark names its kind (wildcard:contrarian, wildcard:analogy, wildcard:indirect), so the developer can check the rotation
3. Bound: one wildcard per decision; each new trigger on the same decision rotates the kind (contrarian, then analogy, then indirect); the developer still picks; spike work lands in lode/tmp/

The presence of the mar
ked option is the gate; its honesty is judged by the developer.

What-if analysis - for decisions under deep uncertainty: explore 4 to 6 branches (best, likely, worst, wildcard, contrarian, second-order). Per branch: what must be true, what it costs and buys, the early signal that it is happening. The branch table is the artifact; it lives in the ADR or lode/tmp/.

## Lode-stone

Optional add-on/transformation of Memory contract

Transforms Memory contract of LodeStack into multi-user collective common knowledge repository for one team. It transforms Lode into shared knowledge hub, which holds shared knowledge, as well as project specific one.

In each project repository, which utilizes lode-stone, 1 marker should live inside project repository AGENTS.md:

`Lode-stone transformed this project memory and now it lives here: <link_to_repository>, linked as submodule named 'lode' with project memory entry point living here: lode/projects/<name>/lode-map.md. For shared knowledge entry point, use lode/stone-map.md.`

Which means: lode gains per-project structures + hub-wide structure

`lode/tmp` becomes `tmp`

Sometimes it might be that system consists of several projects, then it should be done in depth - lode/systems/<name-of-system>/<project-name>.md & lode/systems/<name-of-system>/<project-name>-<module>.md

For system-level overview, check `lode/systems/<name-of-system>.md`

For shared/common knowledge elements -> `lode/shared/<topic>/` instead of `lode`. There should land things like common practices, quirks & gotchas etc.

Migration path:

- lode -> lode-project
- Add knowledge hub as sub-module at lode/
- Transfer lode-project content, except `lode/tmp`, to lode/projects/<project_name_taken_from_git>/, with `mkdir -p` beforehand
- Move `lode/tmp` contents to `tmp`
- Edit `.gitignore`, replacing `lode/tmp` to `tmp`
- Delete `lode-project` and `lode/tmp`
- Add specified line to AGENTS.md
- Self-Verify the changes in adversarial manner
- Propose the push with develop
er-made verification before accepting the action

## Memory

Memory system should have following characteristics and specs:

1. All diagrams and drawings in mermaid format
2. Consists of following elements:

- lode-map for ADR + Plan + Architecture links
- lode/tmp/ for temporary work, with folders per ADR/Plan
- lode/adr/ holding ADRs
- lode/tasks/ holding TASKLIST work-step files
- lode/plan/ holding plans and feature-sized backlog items
- lode/quirks-and-gotchas, collecting whole project findings, gotchas and quirks describing unexpected/live behaviour of system with optional extension of lode/quirks-and-gotchas/<system-component>.md for more complex systems
- lode/summary.md - holds project summary description. Should NEVER be a simple README.md - it's more technical than user-facing document
- lode/terminology.md - describes all the important names/verbs for understanding the documentation living within lode/ directory, with ELI5-like description for each
- lode/practices.md - describes project-specific actions, commands, necessary + optional opt-in tooling and workflows, divided into following categories:
  a. Necessary and optional, opt-in tooling
  b. First setup
  c. Running
  d. Testing
- lode/architecture/ - Describes project architecture as series of diagrams, on system level + each module gets its own sub-diagram as separate markdown file, on software level. Consists of:
  a. system.md - Overall system diagram
  b. <module>.md - Module-level software diagram

Template-less, specification made from aboce should be precise and strict enough to give similar designs.

### ADR

1. 6xW:

- What status of ADR (Proposed/Accepted/Superseded). Do not edit accepted ADR, with one exception - technology version bumped. Proposed ADR can be iterated model & description areas, but main topic stays.
- What to build (feature/fix)
- When (Now/Backlog)
- Whole description of feature, written as executable specification
- Which technologies should we pick? Presented technol
ogies to pick by the developer with provided reasoning + researched by AI agent behind each selection. When the wildcard trigger fires, the proposal list carries exactly one marked least-obvious option, reasoned like any other.
- Which technologies should we drop? When technology was selected by developer after agent-made proposition list, rest, within same part, can be rejected. Developer is responsible for providing the reason of rejection of every other proposed technology. Even if agent writes down drop reason, developer owns the decision.

2. ADRs are diagram/model based - input for creating executable specification (test)
3. Each ADR entry should be written as specification, which, after applying logic verbatim, creates executable specification - test.
4. Each ADR should have linked relevant technology documentation in currently used version. When developer will ask for upgrades - edit ADR.
5. Superseding is the default way of handling changes in ADR.
6. ADR name format: `ADR-<date>-XXX.md`
7. Work steps are recorded in dedicated TASKLIST file, stored in `lode/tasks/TASKLIST-ADR-<date>-XXX.md`

### Plan

1. Plan name format: PLAN-<date>-XXX.md
2. Feature backlogs carry following format: BL-<date>-XXX.md
3. Plan, when executing, can create one or several ADRs during work
4. Plans consist of:

- Phase to-do list, with attached one line serving as title
- High level description what should be built, for each phase
- High level model describing elements, connections and dependencies between phases

## Edit

Code editing cycle, performed with following steps:

- REASON
- LOCATE
- ANALYZE
  a. ACCEPT
  b. REJECT
- EDIT
- VERIFY (with following check-boxes)
  a. LINT
  b. TYPECHECK
  c. SECURITY
  d. FORMAT
  e. TEST
  f. LODE
  g. RECHECK - reported diff is what actually landed, not merely what compiles

Code editing cycle is the step by step protocol to follow.

Points a-d shall be done using specialized tools for currently used programming language.

SECURITY (c) 
- means the defensive strategies used in programming which enhance code security, as well as scanning using specialized tools

LODE (f) - verified against `lode/` itself by mandatory usage of the external tool `lodectl`, in fix-as-they-go semantics: run `lodectl check` and deal with every finding in the same cycle, regardless of ADR status - fixed, refuted on record, or adjudged a tool limit that goes upstream; fixes touch lode hygiene only, Accepted ADR substance still changes by superseding; when the binary is missing, install first instead of recording N/A; findings are never silenced, never ignored (repos without `lode/` keep the record-and-offer pattern)

Editing of code primarily shall be done using AST, performed using `tree-sitter-edit` ([https://gitlab.com/r3xxar/tree-sitter-edit](https://gitlab.com/r3xxar/tree-sitter-edit)) command, with text-diff based fallback.

Present to developer ANALYZE status as a table, with short reason for each element - first is agent

Outside of overall code editing cycle, smaller EDIT-VERIFY cycle is performed, when VERIFY stage doesn't pass - including Proposed ADR mermaid chart if applicable.

Edits shall be done in cycles, in minimal viable manner to satisfy REASON and VERIFY steps.

EDIT produces a reviewable diff: single intent, complete and minimal; what compiles is not the same as what landed.

When REASON and VERIFY cannot both be satisfied in more than 3 attempts, break the cycle and surface to the developer, in table form:

- Found problems
- Description of each problem
- Proposed solutions

Let the developer pick, giving complete, 1 paragraph long description and reasoning for each pain point

If the break rule fires twice on the same reason, the next proposal set MUST include one least-obvious wildcard option, reasoned seriously like any other (Wildcard mechanism)

After VERIFY gate passes, present to developer, in tabular form:

1. Summary of what was done
2. Findings done along the work
3. Potential issues

As ne
xt, propose commit message and offer performing the commit after it passes manual developer check.

## Standards

### Code standards

Based off following main standards living in automotive/aviation/space industries:

1. MISRA C 2025 + C++ 2023, distilled from bought copies
2. NASA JPL's Power of Ten
3. TigerStyle
4. Zen of Python
5. YAGNI
6. Grug-brain development

Each of them shall be combined, de-duplicated and distilled into one, coherent set of coding rules - applicable universally across tech stacks, with distilled versions of each living in `refs/` directory

Distilled version of rule set above is subject to interpretation for each specific project worked on and language used for code - Language-specific coding practices should be applied as additions, verbatim, to rule set provided.

Hard rules described in documents like Power of Ten/MISRA should live as machine-checkable gates by utilizing targeted tests

Hard rules should be analyzed and machine-checkable gates should be enforced by using targeted tests, while styling-level propositions should live as part of coding rules.

As first principle for the rules, number one is: **Code written with principal level quality/comprehension/knowledge/Creativity while equally being maintainable and defendable by human without AI assistance, of junior level skill level**

Defendable: the owner can explain and debug every merged line without AI help; understanding is the acceptance test

### Test standards

1. For standard-derived tests, one test=one rule
2. Tests are THE gates: executable specifications, described through ADR entries.
3. Testing is done mainly on system/integration level
4. Alongside system/integration level tests, regression testing can be introduced early
5. Unit tests and E2E are used sporadically, when system/integration tests aren't sufficient to properly cover the needs; ask the developer when the current testing level won't suffice for advice.

## AGENTS.md

Not a skill, but a template to fill.


Tools named by the skills are external tools: binaries invoked from the shell via PATH. A tool inventory listing (any agent's manifest of sanctioned runtime tools) is never the gate, and inventory absence never means unavailability - check PATH, not the inventory. A missing external tool is never silently skipped: record it, offer installation, then take the manual or text-diff fallback, naming the trigger in the report.

The Project specific field carries the order twins of binding
practices: each order is the short, unambiguous twin of one
binding practice in `lode/practices.md`; the explanation and the
procedure stay in the practice entry (SKILL.md to Reference.md
pattern: orders bind, the practice entry carries the why).
Binding practices only; a practice and its order twin change
together in one commit.

Contracts living as skills are mandatory to work on project; If not available - inform and offer installation

Follows loaded skills strictly

Examples of the commit Assisted-By trailer: "Assisted-By: Name-Of-Agent <email@ofagent.xyz>" / "Assisted-By: Mistral Vibe <vibe@mistral.ai>" / "Assisted-By: Devin <devin@cognition.ai>" (older commits may carry the Devin bot's users.noreply.github.com address; treat it as the same agent)

The agent explains until the developer understands - "make it work" alone is not done; the developer's comprehension is a crucial part of acceptance

Git is a side-effect boundary: read-only commands are free; commits, pushes, PRs, issues and any authored message need per-action approval from the developer
Branch names follow `<agent>/<id>-<slug>`: canonical agent prefix (agent name like vibe, devin; humans use their own handle), unique id (tracked work item iid, otherwise the creating session's epoch id), short lowercase-hyphenated slug; no type prefix and no -rebased/-v2 variants - update the same branch and let the merge request follow

Commits keep the developer's git identity; never Co-Authored-By; agent assistance lives only in the Assisted-By trailer followed by exactly one Model trailer: "Model: <model id>[;<model id>...]" - one lowercase-hyphenated id per contributing model, sorted and deduplicated within the group, copied verbatim from the harness source of truth (Vibe CLI: the model alias in ~/.vibe/config.toml; Devin: session config or harness log), never self-reported or inferred; when no harness source is readable the literal member "unknown" is used and the trailer is never omitted

Generated files are ASCII only: no em-dashes, en-dashes or other non-ASCII punctuation; use plain hyphens

Rubber-stamp alarm: judge EVERY option, including the recommended one

Delegation: the developer may pre-approve a bounded scope; that is one gate decision, not a shortcut - the agent records it, works the scope, and stops at the bound
