# Devin Bots experiment

This is a branch-scoped plugin for trying Lode Stone without publishing
it as a released skill. The existing LodeStack skills provide the
project memory, edit, code standards, and test standards contracts.
Lode Stone adds hub discovery and review. The Bot instructions below
describe how those contracts are used in the pilot.

## Lode Stone pilot

The hub and submodule layout follow the
[Lode Stone design](../../constitution/lode-stone.md). The
[existing skill draft](https://gitlab.com/r3xxar/skills/-/merge_requests/14)
supplies the two-sided membership check. The pilot adds
[AMR](https://cognition.com/agent-memory-repo#format) conventions for
discovery and sourced observations to that layout. Put a short
`MEMORY.md` at the hub root, alongside `stone-map.md`. Its job is to
point to entry points. For example:

```markdown
# Lode Stone

- Membership and project index: [[stone-map]]
- Service overview: [[systems/payments]]
- Shared operational notes: [[shared/operations/README]]
```

List only pages that exist in the hub. Keep membership and ADR
references in `stone-map.md`.

## Bot instructions

Configure four Bots in Devin. Each uses `lodestack-memory`. On a Lode
Stone member project, first use the Lode Stone skill to resolve the
project memory paths.

| Bot | Additional skill | Instructions |
| --- | --- | --- |
| Code reviewer | `lodestack-code-standards` | Review the Programmer's revision against the code standards. Return findings with locations and supporting evidence to the Orchestrator. Leave the branch untouched. |
| Test reviewer | `lodestack-test-standards` | Trace changes and tests to the ADR Verification section. Return missing cases and the evidence reviewed to the Orchestrator. Leave the branch untouched. |
| Orchestrator | | Delegate implementation, give both reviewers the same revision, and summarize findings, disagreements, and the decision needed from the developer. Route any fixes to the Programmer for another review. For a finding worth keeping, use Lode Stone to prepare a hub proposal within the developer's delegation. Leave merges and releases to the developer. |
| Programmer | `lodestack-edit` | Implement and verify the delegated change on a project branch. Return the GitLab project, branch, exact head SHA, and verification evidence to the Orchestrator. Open or update the MR when permitted by the repo delegation and include its link in the handoff. |

The Orchestrator passes the Programmer's handoff to both reviewers.
Each reviewer reports the SHA it reviewed. After a fix, request both
reviews against the new SHA before giving the developer a verdict.

For GitLab work, connect only the pilot projects and the hub that hold
the relevant material. Make the plugin available from a snapshot of
the reviewed experimental revision before connecting it to a Bot.

## Pilot checks

Use two opted-in test projects with accepted membership and the same
initial hub pin.

1. In a fresh session for the second project, find an existing shared
   note through `MEMORY.md` and trace it to its source. Confirm that
   both the path and source are reachable with the Bot's access.
2. Propose a finding that both projects can use. Confirm the hub MR
   has one shared note with provenance and both project slices link to
   it. At the original pin, neither project sees the proposal as
   accepted. Review the MR at its head SHA.
3. After the developer merges the hub MR, update just one test
   project's pin through review. The updated project sees the new
   note. The other project still sees the prior revision.
4. Repeat with a mismatched marker or a membership ADR whose Status is
   Proposed. The Bot reports the mismatch and prepares no hub write.
5. Ask the Orchestrator to delegate a small implementation. Confirm
   that both reviewers report findings for the Programmer's head SHA.
   After the Programmer pushes a fix, confirm that both reviewers use
   the new SHA and that the Orchestrator brings the verdict to the
   developer.
