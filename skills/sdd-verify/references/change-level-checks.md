---
name: change-level-checks
description: The five whole-change checks sdd-verify runs at the orchestrator in Phase 4. Loaded by SKILL.md Phase 4 on both paths.
---

# Change-Level Checks

Run these at the orchestrator, on the single-agent and the parallel path alike.
Subagents do not run them.

## Enumerate Write-Sites (orchestrator only)

Cross-cutting search work — runs at the orchestrator regardless of single-agent vs. parallel path.
Subagents do not enumerate write-sites; they consume the enumeration as a dispatch input.

For each **ADDED or MODIFIED universal SHALL** in scope, produce a list of **contract-relevant write-sites** — code locations that produce or modify the value the SHALL is over.
See `references/sdd-change-formats.md` § 3.1 for the definition and heuristic.

Procedure:

1. Identify the contract-asserted value(s) named in the requirement (a persisted field, a response shape, an emitted event, etc.).
2. Search the codebase for every code location that writes or modifies that value — use Grep, the structural graph if available (e.g., `code-review-graph` `query_graph_tool`), or repeated reads.
3. **Scope rule.**
   For ADDED requirements, every located write-site is in scope (all are new behavior).
   For MODIFIED requirements, in scope is the union of (a) write-sites touched by the change diff and (b) pre-existing write-sites the modified contract now applies to — even if the change diff didn't touch them.
   Untouched legacy code is exactly where this rule earns its keep; do not narrow enumeration to the diff.
4. Filter out non-contract-relevant locations per the heuristic (internal helpers that don't produce contract-asserted state, pure transformations consumed by exactly one canonical writer, instrumentation-only calls).
5. Record the enumeration as `requirement → [write-site path:line, …]`.

The enumeration is the orchestrator's responsibility because:

- It is cross-cutting (often spans files outside the change diff for MODIFIED).
- It needs full tooling (Grep, graph search, repeated reads) that the per-requirement subagent context shouldn't carry.
- Centralizing avoids subagents re-running the same search and improvising scope.

The enumeration feeds Phase 5 step 4 directly, and on the parallel path it is passed verbatim to subagents in the dispatch prompt under **Implementation write-sites in scope**.

If a SHALL is not universal (narrow shape, no input-space partitions) skip enumeration — single-site requirements don't need this check.

## Check Scope (Unspecified Changes)

This is the inverse of Phase 4 (Completeness): for each meaningful code change, check whether a delta spec requirement covers it.
It runs at the orchestrator regardless of single-agent vs. parallel path — subagents do not run this phase.

1. **Get the code diff** for this change:

   - Run `git diff <base-branch>...HEAD` (or `git diff HEAD~1..HEAD` if a single commit), capturing meaningful changes only.
     Verify judges committed code, so uncommitted changes are out of scope; a run with them is `-dirty` and advisory (Phase 2).
   - If no git context is available, enumerate all files touched by the change from `tasks.md` references or the user.

2. **Identify meaningful changes** — changes that alter observable behavior:

   - New functions, methods, classes, endpoints, or public APIs.
   - Modified control flow, conditionals, or return values.
   - Removed or renamed public interfaces.
   - Schema or data model changes not already caught by Phase 3.
   - Skip: formatting-only edits, comment edits, variable renames with no behavioral effect, and test file changes (test coverage is a separate concern).

3. **Classify each meaningful change** into one of three categories:

   - **In scope** — a delta spec requirement explicitly covers the behavior the change introduces or modifies.
   - **Related** — no delta spec requirement covers it, but it touches behavior governed by a baseline spec requirement; the change is adjacent to the spec'd work but wasn't pulled into scope.
   - **Unspecified** — no spec coverage at all, neither delta nor baseline; the change introduces or modifies behavior the spec system has no record of.

4. **Flag related and unspecified changes by severity**:

   - **CRITICAL**: unspecified change introduces or modifies a public API, external contract, or persisted schema.
   - **WARNING**: related change (silently modifies baseline-governed behavior without a delta requirement) or unspecified change that alters internal logic, control flow, or error handling.
   - **SUGGESTION**: related or unspecified minor defensive change, refactor, or cleanup that is low-risk.

   In-scope changes require no finding — omit them from the report.

5. Record the scope map — which changes are covered and by which requirement — so Phase 9 can include it in the report.
   A change that is fully covered need not be mentioned; only unspecified changes appear in the report.

6. If no git diff is available and file enumeration is also impossible, note this as a WARNING and skip the scope check.

## Check Value Alignment (story ceiling)

This is the value-side of the scope check.
SDD's other dimensions confirm _contract_ conformance but never _value_ conformance, so over-engineering that satisfies a contract no user needs passes silently.
This check is the counterweight.
It runs at the orchestrator, is change-diff-scoped (never baseline-wide), and its findings are **WARNING** by default — advisory, non-blocking.

Graceful degradation: if `.specs/changes/<name>/proposal.md` has no `## User Stories` section, or `.specs/NORTH-STAR.md` is absent, note this in the report and skip the check — there is no value referent to check against.

1. Read the proposal's user stories and `.specs/NORTH-STAR.md`.
2. **Orphan requirements.**
   For each in-scope delta requirement, check for a `Serves:` backlink to a declared story.
   A requirement that serves no story is suspected over-engineering — flag **WARNING: requirement `<name>` serves no user story (possible gold-plating) — confirm it advances product value or cut it.**
3. **Orphan implementation.**
   For each meaningful code change the scope check classified _unspecified_, additionally note when it also traces to no story — the implementation-side of the same smell.
4. **Story laddering.**
   Check that each declared story ladders to the product north star.
   A story with no connection to `NORTH-STAR.md` is drift from product intent — flag **WARNING: story `<slug>` does not ladder to the north star.**

These are WARNING-level findings, not gates: a requirement may legitimately serve product value diffusely (shared infrastructure), so the finding prompts a confirmation rather than blocking.

## Check MODIFIED Delta Integrity (pre-sync safety)

`sdd-sync` replaces each MODIFIED requirement wholesale, so any baseline scenario or sub-clause the delta block omits is silently deleted at sync.
This check is the gate that catches that loss before sync; it runs at the orchestrator regardless of single-agent vs. parallel path.

For each MODIFIED requirement in the delta specs:

1. Load the matching baseline requirement from `.specs/specs/<capability>/spec.md` (same capability directory, same requirement name).
2. Compare the baseline's scenarios and sub-clauses against the MODIFIED delta block.
3. If the delta omits a baseline scenario or sub-clause **and** the change does not deliberately remove it (no rationale in `design.md`), flag **WARNING: MODIFIED `<name>` delta drops baseline scenario `<scenario>` — `sdd-sync` will delete it from the baseline.**
   **Restore the full post-change requirement (`references/sdd-spec-formats.md` § 4) or document the removal in `design.md`.**

A delta requirement with no matching baseline requirement is ADDED or RENAMED, not MODIFIED — out of scope for this check.

For a deterministic backstop on the **scenario** part of this check, run `scripts/check_modified_completeness.py <specs-root> --change <name>` — scoped to the change under verification, matching the `sdd-sync` guard so an unrelated active change cannot fail this one.
Omit `--change` to scan every active change, e.g. as a repo-wide pre-commit/CI gate that runs without an agent.
It compares scenario names only and exits non-zero when the MODIFIED delta drops a baseline scenario; sub-clause and body-text loss (step 2) still needs a human read.
Intentional drops are marked with a `<!-- modified-removes: ScenarioName -->` comment in the delta block.

## Check Spec Changes (spec-drift check)

Specs may change during implementation only with the record `references/sdd-change-formats.md` § 5 requires.
This check finds spec edits that lack that record.
It runs at the orchestrator.

Run the spec-drift check in § 5.5: diff the delta specs from the proposal commit to the working tree, and classify each hunk as a scenario change or a requirement change.

- A scenario change with no `design.md` § Spec Changes entry, or with `Approved by user: pending` → **CRITICAL: scenario change `<capability>: <scenario>` has no recorded user approval.**
- A requirement change with no `design.md` Decision entry or no dated Resolved Questions line → **CRITICAL: requirement change `<capability>: <requirement>` was not approved by the user.**
  A rebase onto another change's synced text instead needs a § Spec Changes entry whose **Source** names that change, with a dated `Approved by user` line (`references/sdd-change-formats.md` § 5.5).
- A scenario change that narrows what its requirement guarantees but is recorded only as a scenario change → **CRITICAL: `<capability>: <scenario>` narrows its requirement and needs approval as a requirement change.**
- A requirement change that narrows its requirement, whose Decision entry does not state the behavior the narrowing gives up (`references/sdd-change-formats.md` § 5.2) → **CRITICAL: `<capability>: <requirement>` narrows its requirement without stating the behavior it gives up.**
- A § Spec Changes entry whose rationale is only that the code behaves this way → **WARNING: `<capability>: <scenario>` is supported only by the code it describes.**
- A hunk whose only change replaces one internal method, symbol, or span name with another → **WARNING: `<capability>: <requirement>` pins a call path; state the outcome instead (`references/sdd-spec-formats.md` § 1.4).**

If no proposal commit exists, flag **WARNING: no proposal commit; the spec-drift check could not run** and do not report a clean pass.

## Common mistakes

- Skipping write-site enumeration (the orchestrator step within Phase 4) for ADDED or MODIFIED universal SHALL claims — a passing test on the canonical path is not evidence for a deduplication shortcut, retry branch, or composition step that writes the same contract-asserted value.
- Narrowing write-site enumeration to the change diff for MODIFIED requirements — pre-existing legacy write-sites the modified contract now applies to are exactly the ones least likely to appear in the diff, and they need coverage too.
- Pushing write-site enumeration into subagents — subagents operate per-requirement; cross-cutting search is orchestrator work and belongs in Phase 4's enumeration step.
  Subagents consume the enumeration as a dispatch input.
- Skipping the scope check (the step within Phase 4) — completeness alone is not sufficient; the inverse direction (code → spec) is equally important and catches scope creep and accidental behavioral side-effects.
- Skipping the value-alignment check (the step within Phase 4) — without it, verify confirms contract conformance but never catches value-less over-engineering, the gold-plating this dimension exists to flag.
- Treating an orphan-requirement finding (serves no story) as CRITICAL — it is a WARNING by default; a requirement may serve product value diffusely, so the finding prompts confirmation, not a block.
- Running the scope check only against the delta specs without also checking baseline specs — a change that silently modifies behavior already covered by a baseline requirement is still unspecified for this change.
- Skipping the MODIFIED delta-integrity check (the orchestrator step within Phase 4) — `sdd-sync` replaces MODIFIED requirements wholesale, so a delta block that drops a baseline scenario causes silent contract deletion at sync; verify is the gate that catches it first.
- Classifying test file changes or formatting-only edits as meaningful changes in the scope check step — the scope check targets behavioral changes, not every diff hunk.
- Skipping the spec-drift check (the orchestrator step within Phase 4), or accepting a spec edit because its rationale sounds reasonable when the user approval line is missing.
- Reporting a clean pass when no proposal commit exists — the spec-drift check did not run, so spec edits made during implementation are unchecked.
