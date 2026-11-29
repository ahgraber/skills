---
name: requirement-checks
description: Contract-satisfaction and scenario-coverage checks for sdd-verify Phases 5 and 6. Read by the orchestrator on the single-agent path and by each subagent on the parallel path.
---

# Requirement Checks

These are the per-requirement checks of Phases 5 and 6.
On the single-agent path the orchestrator runs them for every requirement.
On the parallel path each subagent runs them for the requirements in its scope, and the orchestrator does not run them again.
A step marked **Subagent** applies only to a subagent.

## 1. Phase 5: Check Contract Satisfaction

Skip requirements flagged as missing in Phase 4.
For each requirement at TESTED or VERIFIED tier, confirm the cited evidence actually demonstrates the contract claim — do not just trust the test name.
INSPECTED-tier requirements are not contract-checked here; their tier already determined the finding in Phase 4.
WAIVED requirements are not contract-checked either; the waiver replaces this check.

If Phase 2 is in failing-suite override mode, Contract findings are still useful for triage, but they do not clear the change for release or sync.

For each implemented requirement at TESTED or VERIFIED:

1. Read the requirement text — this is the **contract claim** (`references/sdd-spec-formats.md` § 1).
   Specs are property statements about observable state, not code descriptions.
2. Read the delta spec scenarios — concrete **evidence** sampling the claim.
3. Inspect the cited test or output to verify each scenario's GIVEN/WHEN/THEN holds in the executed evidence (not just in source code that was never run).
   Read the assertions: a test named `test_returns_no_results_for_blocked_query` could still assert the wrong thing.
4. **For universal SHALL claims** (ADDED or MODIFIED), use the write-site enumeration produced in Phase 4.
   For each enumerated write-site, check the test execution log for at least one cited test that exercises the contract _through that site_ — not just through the canonical path.
   If a write-site has no covering test in the log, flag **CRITICAL: partition-incomplete evidence — write-site `<path:line>` for SHALL `<name>` has no test coverage.**
   A passing test on one path is not evidence for a deduplication shortcut, retry branch, or composition step that writes the same value.
   **Subagent:** the enumeration arrives under **Implementation write-sites in scope** in your dispatch input.
   It is the authoritative scope for this check; do not enumerate write-sites yourself, and do not narrow or extend the list.
   If a universal SHALL has no enumeration entry but you believe one was expected (the requirement text is universal and ADDED or MODIFIED), record `MISSING-INPUT: write-site enumeration for <requirement>` and treat the requirement as advisory.
5. **Check that the evidence covers the claim's input space.**
   For each universal SHALL, compare the inputs the claim quantifies over with the inputs the cited evidence exercises: the write-sites from step 4, the partitions (`references/sdd-spec-formats.md` § 1.6), and generated evidence (§ 1.7).
   For example, a requirement that says "for any query satisfying C, the system SHALL return no relevant results" is not demonstrated by tests that use only the scenario queries.
   When § 1.7 says the claim needs generated evidence and the evidence is example tests only, flag **WARNING: `<name>` quantifies over `<input space>`, but its evidence samples only `<what the tests exercise>` — add a property or differential test.**
   Read only the cited evidence, the enumerated write-sites, and the code they exercise.
   Do not construct new inputs, write probe scripts, or list edges to probe; that is defect search, and the Phase 9 review handoff owns it.
6. Flag deviations as CRITICAL (the evidence or code read in this phase contradicts the requirement or a scenario, or a write-site lacks evidence) or WARNING (partially meets the requirement, or the evidence does not cover the claim's input space).

## 2. Phase 6: Check Scenario Coverage

For each requirement, assess whether its scenarios meaningfully sample the contract claim.
This is a coverage heuristic, not a formal check — it guards against requirements whose scenarios are too thin to catch a plausible failure.

If Phase 2 is in failing-suite override mode, label Coverage conclusions as provisional because the suite is already known red.

Coverage smells to flag as WARNING:

- **Happy-path only** — every scenario describes a well-formed, success-bound case.
  Missing boundary or adversarial cases.
- **No precondition variation** — all scenarios share essentially the same GIVEN.
  Fails to exercise different parts of the input space.
- **Scenarios restate the requirement** — the scenario adds no information beyond the requirement text.
  No independent test value.
- **Universal claim, single scenario** — the requirement states a property over a class of inputs ("for any X", "whenever Y"), but only one scenario is provided _and_ the partition heuristic does not flag any positive signal.
  This is a quantitative concern: the input space may be uniform but the sample size is one.
- **Partition-incomplete coverage** — apply the partition heuristic in `references/sdd-spec-formats.md` § 1.6.
  When a positive signal fires (lifecycle states, identity/equivalence, multi-source composition, derived-pair invariant) but scenarios cover only some partitions of the input space, flag this distinct from "single scenario."
  This is a qualitative concern: the input space partitions into named arms and only some are sampled.
  Example: a SHALL with identity/equivalence semantics whose only scenario covers `(novel input)` and never `(equivalent-to-existing input)` — partition-incomplete, even if multiple scenarios are present.

Flag as SUGGESTION (not WARNING) if the requirement is genuinely narrow and a single scenario is adequate (e.g., "the response Content-Type SHALL be `application/json`").
