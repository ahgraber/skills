---
name: report
description: Blocking classification, report template, Summary rules, and review handoff for sdd-verify Phase 9. Loaded by SKILL.md Phase 9.
---

# Report

Before writing the Summary, classify blocking status:

- Any finding or gate outcome the skill says "must fix before proceeding," "stop," or "blocked" is **blocking** by default.
- A blocking finding or gate outcome becomes **non-blocking for sync** only when a matching override is recorded per `references/sdd-change-formats.md`.
- Chat-only instructions are not sufficient once the report is finalized; the override must be written into the change artifacts.

For each entry in `design.md § Verification Overrides`, carry the audit record into the report:

- Echo the finding, stage, reason, constraints, follow-up task, approved-by value, and recorded value.
- If this verify run is proceeding under an override, the Summary must make that intervention explicit so later stages can recover the decision context without rereading the whole conversation.

```markdown
# Verification Report: {Change Name}

**Date:** {date} **Tasks:** {N}/{M} complete

## Evidence

| Requirement | Level (SHALL/SHOULD/MAY) | Tier (VERIFIED/TESTED/INSPECTED/WAIVED) | Citation                                   |
| ----------- | ------------------------ | --------------------------------------- | ------------------------------------------ |
| {name}      | SHALL                    | TESTED                                  | `tests/path::test_name`                    |
| {name}      | SHALL                    | WAIVED                                  | design.md § Verification Waivers → {ref}   |
| {name}      | SHOULD                   | INSPECTED                               | (no executable evidence — flagged WARNING) |

## CRITICAL

- {Description of issue} — {file:line or area}

## WARNING

- {Description of issue}

## SUGGESTION

- {Description of improvement}

## WAIVED

- {Requirement} — manual evidence: {reference} (per design.md § Verification Waivers; provenance: {predates change | added during implementation | added after verify failure})

## OVERRIDES

- {blocking finding or gate outcome} — stage: {stage}; reason: {reason}; constraints: {constraints}; follow-up: {tasks.md task text}; approved by: {approved by}; recorded: {recorded}

## PREVIOUS RUN

- {previous run id}: {finding} — {resolved: citation | still open | no longer applies: reason}

## SCOPE

- {Change description} — {file:line} · {related | unspecified} (CRITICAL/WARNING/SUGGESTION)

## CONFORMANCE

- [x] {What schema confirmed} — {requirement name}
- [ ] {What schema did not confirm} — {requirement name} (CRITICAL/WARNING)

## Summary

{1-2 sentences on overall status and recommended next step}
```

Omit empty sections (e.g., omit CONFORMANCE if no schema config exists; omit WAIVED if no waivers apply).

If Phase 2 proceeded under a failing-suite override, the Summary must say so explicitly and recommend fixing or isolating the failing tests before treating the verify run as complete.
If any blocking findings are overridden for sync, the Summary must say that the run is not a clean pass and that `sdd-sync` is permitted only under the recorded overrides.
If the run id ends in `-dirty`, the Summary must say that the run is advisory and that `sdd-sync` needs a run on committed code; do not use the clean-pass template below.

If no issues found:

```text
All applicable dimensions verified:
- [x] Completeness
- [x] Scope
- [x] Contract
- [x] Coverage
- [x] Coherence (if design.md exists)
- [x] Spec changes — every spec edit since the proposal commit has its recorded user approval
- [x] Conformance (if schema-config.yaml exists)
- [x] Evidence — every SHALL at TESTED or VERIFIED (or WAIVED with checkable manual evidence)

Ready for `sdd-sync`.
```

Only include checklist items for dimensions that actually applied — match what's in the report.

If the run has no remaining blockers but does include overrides, do not use the clean-pass template above.
State instead that verification found issues the user explicitly chose not to let block sync, and that remediation remains open in `tasks.md`.

## Offer the Review Handoff

Verify checks evidence; it does not search for defects.
After the report, on every run that did not stop on a failing suite, offer `code-review` in one line.
On a failing-suite override run, say in that line that the suite fails, so `code-review` will not start unless the user decides to review anyway; merge readiness is then `unverified`.
When the change touches a security boundary, also offer `security-scan`.
A change touches a security boundary when it parses or classifies untrusted input, makes an authorization, sandbox, or policy decision, or handles secrets or credentials.

For `code-review`, offer a review of the branch against `<base-branch>` (the branch the change will merge into), the commits this run judged, and state what you will give it.
`code-review` builds its packet and starts the review itself, after its own checks; do not run its scripts from this skill.
It refuses a branch review while a changed file differs from `HEAD`, so first ask the user to commit or set aside any uncommitted edits, including override and task records in `design.md` and `tasks.md`.
A `-no-git` run has no branch to review; do not offer `code-review`.

- The source of truth: the absolute path of each `specs/<capability>/spec.md` and of `design.md`, one packet `--include` each.
  The Verification Waivers and Verification Overrides in `design.md` record decisions about this run's evidence, not the author's intent for the code; say so to the reviewer.
- The intent: the proposal's Intent, for the user to confirm.
- The flagged requirements: each universal SHALL that got the Phase 5 step 5 WARNING, as the requirement's name, its text, and the input space it quantifies over, in the spec's words.
  Do not pass write-sites or this run's finding text.
  A standard review gives them to the test adversary, and a deep review also to the list builders; never pass them to inspectors.
  A quick review keeps no review state, so add them to its intent for the reviewer to check.

For `security-scan`, pass the change's branch diff as its target.

Run neither skill without the user's approval.
If the user declines, end the run.
A clean verify report states that the evidence covers the claims; do not present it as a finding that the code has no defects.

## Common mistakes

- Recording an override in `design.md` but failing to carry its context into the OVERRIDES section or Summary, which breaks the audit trail for later verify/sync work.
- Persisting the verification report into the change root (or anywhere but `.verify/`) — it is a derived snapshot that goes stale the moment code or specs move; write it only to this run's directory in `.verify/`, and rely on `design.md`/`tasks.md` for the durable record.
- Overwriting the previous run's report or test log — the report's citations then point at another run's evidence; give each run its own `.verify/<run-id>/` directory.
- Treating a previous blocking finding that this run did not notice as resolved — re-check each one (Phase 9) and state its outcome.
- Treating an override as a severity downgrade, or honoring a chat-only override without recording it in `design.md` and `tasks.md`.
