---
name: security-deep-scan
description: |-
  Use when the user asks for a deep, exhaustive, multi-pass, or variance-reducing repository-wide or scoped-path security scan. Run repeated independent discovery passes over one resolved scope with worker-specific threat models, semantically merge candidates, synthesize one canonical validation threat model, then run validation, attack-path analysis, canonical JSON completion, and generated reporting once. Do not use for PRs, commits, branch diffs, or working-tree diffs.
metadata:
  short-description: Run a deeper security scan
  capability-profile: security_deep_scan
---

# Deep Security Scan

If you know another deep scan is already running over the same scope, ask the user whether to continue or stop before doing substantive work.

## Overview

Deep Security Scan is a higher-recall wrapper around the repository-wide and scoped-path exhaustive-scan machinery in `references/repository-wide-scan.md`.
It preserves the ordinary security-scan phase model and final report shape, but repeats the most variance-sensitive phase, finding discovery, before centralized judgment.

The wrapper owns orchestration only:

1. resolve one repository-wide or scoped-path scan target using the exhaustive-scan semantics in `references/repository-wide-scan.md`
2. run repeated independent discovery workers, each of which generates its own target-specific threat model before following `references/phase-finding-discovery.md`
3. semantically merge discovery outputs into one canonical candidate inventory
4. synthesize one canonical validation threat model from the worker threat models after discovery reaches a terminal state
5. follow `references/phase-validation.md`, `references/phase-attack-path-analysis.md`, canonical JSON completion, and generated report finalization once

Do not replace the established scan rules with custom shortcuts.

## Required Capabilities

Read `references/config-preflight.md` and dispatch and await the preflight execution described there with the `security_deep_scan` capability profile before evaluating the workflow-specific requirements below and before any substantive scan work.
Follow the returned block/warn/suggest/ready results.
On `blocked` or `incomplete`, present the exact reasons and any advisory guidance and config delta, ask the user whether to apply the remediation, and stop for the answer before substantive work; do not auto-fail.
Do not treat a config value that differs from a suggested patch as a warning unless the capability requirement itself is unmet.

The phase references (`references/phase-threat-model.md`, `references/phase-finding-discovery.md`, `references/phase-validation.md`, `references/phase-attack-path-analysis.md`) and the repository-wide and scoped-path exhaustive-scan machinery (`references/repository-wide-scan.md`) are bundled with this skill and always available, so no plugin-availability check is required before starting substantive scan phases.

This workflow does require parallel delegated workers for repeated discovery.
Treat explicit invocation of Deep Security Scan as the user's request for this delegated-worker workflow.
If delegation is unavailable in the current environment, do not claim Deep Security Scan ran; explain the limitation and offer an ordinary security scan as the fallback path.

When delegated discovery workers are spawned from the current scan, use the host's default subagent type, model, and reasoning effort.
The canonical worker brief in `references/discovery-worker-brief.md` is self-contained; spawn each discovery worker with a fresh context (no inherited coordinator history) when your host supports it.
These orchestration and worker rules are purpose-built for deep scanning and take precedence over any general subagent skill (e.g. `subagent-patterns`) during a deep scan.

## Cost Gate

Deep Security Scan is the highest-volume workflow in this set, by design: it re-runs discovery with six workers per round, repeating rounds until discovery is saturated or capped, so its discovery work is roughly an ordinary security scan's discovery × six × the number of rounds, plus the centralized validation and attack-path tail.

After the capability preflight returns `ready` and the target is resolved, and before goal setup or the first discovery round:

1. Size one single-pass review volume with the cheap deterministic inventory (`<python_command> <plugin_dir>/scripts/generate_rank_input.py make-repo-rank-input --repo <repo_root> --scope <scope> --out <discovery_dir>/rank_input.jsonl`): about `files × planned top-percent / 100` file-review passes.
   You may also give a rough input-token count for one pass as the total in-scope file size in characters divided by about 4.
   Then state the deep multiplier: × six workers × the number of rounds.
   Report token counts, not money; a dollar cost depends on token pricing, model, and input/output/cache ratios that change.
2. Present the scope plainly, noting this is the high-volume option intended for high-assurance moments (pre-release, post-incident, compliance).
   Then stop and wait for the user's explicit approval before creating shared worklists or goals or spawning the first discovery round.
   This is a binary go/no-go on deep scan as scoped — do not propose narrowing the scope or switching to a lighter scan.
   Proceed without waiting only if the user's request already explicitly approved this scope.

## Goal Setup

After the capability preflight returns `ready`, if your host has goal/todo/task-tracking tools, create the coordinator goal capturing the objective; otherwise state the same objective in your first visible update and track it yourself.
The objective should state that the scan must not stop until the shared exhaustive worklists exist, discovery either reaches a terminal state or records the first-round no-plausible-candidates path, canonical discovery artifacts and any candidate ledgers are assembled, centralized validation and attack-path receipts are complete or explicitly deferred when those phases are required, and the final markdown report is written.

Use objective wording shaped like:

`Run the Deep Security Scan for <resolved repository target>; do not stop until the shared exhaustive worklists exist, discovery is saturated, capped, or on the first-round no-plausible-candidates path, canonical discovery artifacts and any candidate ledgers are assembled, centralized validation and attack-path receipts are complete or explicitly deferred when those phases are required, and the final markdown report is written.`

If a compatible active goal already exists in the coordinator thread, continue under it instead of creating a duplicate.

The coordinator owns the top-level Deep Security Scan goal and must not mark it complete until:

- the shared `rank_input.jsonl` and exhaustive `deep_review_input.jsonl` exist at the standard discovery paths
- every completed round has exactly six usable worker outputs, all workers idle, merge records, candidate inventories, and novelty comparison artifacts
- the discovery loop has a recorded terminal state of `saturated` or `capped`
- the canonical merged discovery report, deduped candidates, repository coverage ledger, and per-candidate ledgers are aligned
- for scans that enter the centralized tail, centralized validation and attack-path analysis have written required receipts or explicit deferred reasons for every canonical candidate or closure row that requires them
- the final markdown report has been written to the resolved final scan path

Do not enter `Goal Setup` until the capability preflight has returned `ready` and the `Cost Gate` has been approved by the user.

## User-Facing Contract

- The final answer should feel like an ordinary security-scan result.
- Do not expose discovery rounds, recurrence counts, worker-by-worker results, or merge bookkeeping in the final report unless the user explicitly asks.
- Preserve the standard canonical JSON and generated-report contract by using `references/final-report.md`.
- Keep intermediate artifacts for auditability, but do not dump them into the user-facing result.

## Non-Negotiable Orchestration Invariants

These invariants are part of the workflow contract.
Do not relax, reinterpret, or replace them with coordinator improvisation.

- exactly `6` usable discovery workers per completed round
- the same canonical discovery brief for every worker, except for mechanical substitutions such as target metadata, round id, worker id, and worker-specific artifact paths
- no themed lanes, candidate-family hints, prior-round novelty hints, or coordinator-added framing around worker prompts
- no shared pre-discovery threat model; each worker must generate and use its own worker-specific threat model for the resolved target
- the coordinator must create one shared authoritative `<discovery_dir>/rank_input.jsonl` plus one exhaustive shared `<discovery_dir>/deep_review_input.jsonl` before the first discovery round, and every discovery worker must consume that same shared worklist pair without regenerating, reranking, or overwriting it
- collect all round outputs before merge
- wait for every worker in the round to complete and become idle before any later round is spawned
- merge only preserved artifacts from completed workers, never live worker state
- during an active discovery round, the coordinator is orchestration-only: it may resolve paths, create shared worklists, monitor worker progress, verify artifact existence, and check parseability or schema conformance, but it must not perform repository-specific security discovery, sink hunting, candidate generation, or validation prep grounded in target code
- before all six workers in a round have completed and become idle, the coordinator may inspect worker artifacts only for existence, completeness, parseability, and schema conformance; it must not read substantive candidate content or infer emerging vulnerability families from partial-round outputs
- the canonical candidate inventory, novelty comparison, and semantic merge may be derived only from preserved completed worker artifacts collected after a round closes; coordinator-originated repo analysis, side notes, or pre-merge hypotheses are not discovery inputs
- merge candidates only when the merged candidate's remediation would remediate every upstream candidate being merged; if fixing the merged issue would leave any upstream issue independently exploitable, independently reportable, or otherwise materially unresolved, keep them separate
- maintain the standard `finding_discovery_report.md` candidate shape through every merge pass; the merged report is the canonical candidate inventory, not a later summary derived from some other inventory
- every canonical merged candidate must remain present in the merged discovery report passed to validation unless validation itself later rejects it; no candidate may disappear during artifact synthesis or support-artifact consolidation
- every canonical merged candidate must have a standard canonical `findings/<candidate_id>/candidate_ledger.jsonl` record that names the absorbed worker candidates and ledgers it subsumes before centralized validation begins
- do not spawn a later round until the prior round has fully completed its output collection, worker idle transition, merge, and novelty comparison
- stop only after a fully completed round produces zero new canonical merged discovery candidates
- an incomplete round, failed spawn, or partial merge is never evidence of saturation
- if the initial worker spawn batch fails before any worker has started because the host cannot resolve the current sender thread, treat that as a transient orchestration failure and retry the full round cleanly rather than treating it as worker failure or partial progress

## Shared Setup

Start this setup only after the `security_deep_scan` capability preflight has returned `ready`.

1. Read `references/repository-wide-scan.md` first and follow its repository-wide or scoped-path scan semantics exactly.
2. Resolve one target once: either the full checked-out repository or a user-specified path, package, folder, or submodule-like scope within it.
   Deep Security Scan does not support PR diffs, commits, branch diffs, or working-tree diffs; direct those requests to an ordinary security scan.
   Never silently widen a scoped-path target to the repository root.
3. Create or adopt the coordinator scan goal described in `Goal Setup` for that active scan context.
4. Resolve the ordinary security-scan paths once using its shared artifact-path rules:
   - `repo_name`
   - `security_scans_dir`
   - `scan_id`
   - `scan_dir`
   - `artifacts_dir`
   - `context_dir`
   - `discovery_dir`
   - `coverage_dir`
   - `reconciliation_dir`
   - `findings_dir`
5. Do not generate a shared pre-discovery threat model in the coordinator.
6. Reserve the standard per-scan `<context_dir>/threat_model.md` path for the later canonical validation threat model that will be synthesized only after the discovery loop reaches a terminal state.
7. Create the fixed parent-provided coverage scope before any discovery worker starts:
   - generate `<discovery_dir>/rank_input.jsonl` once using the ordinary deterministic exhaustive-scan worklist helper: `<python_command> <plugin_dir>/scripts/generate_rank_input.py make-repo-rank-input --repo <repo_root> --scope <scope> --out <discovery_dir>/rank_input.jsonl`
   - use the repository root as `<scope>` for a repository-wide target and the exact resolved relative or absolute scoped path for a scoped-path target
   - treat Deep Security Scan as exhaustive for this version: run `<python_command> <plugin_dir>/scripts/generate_rank_input.py copy-deep-review-input --rank-input <discovery_dir>/rank_input.jsonl --out <discovery_dir>/deep_review_input.jsonl` and declare that worklist pair authoritative and exhaustive for every worker
   - do not create or require `rank_output.jsonl`; Deep Security Scan does not use ranked truncation in this version
   - every worker must consume those shared standard-path worklists as parent-provided inputs while writing its own worker-local ledgers, candidates, coverage ledger, and discovery report

Do not let individual discovery workers reinterpret or widen the scan target, but do let them independently generate their own target-specific threat models at worker-specific paths before discovery begins.

## Deep Discovery Loop

Run discovery in synchronous rounds:

- `6` independent discovery workers per round
- maximum `10` rounds total
- stop after the first full round that adds no new canonical merged discovery candidates of any kind

Always run at least one round.

Before the first round, read `references/discovery-worker-brief.md` (the brief each worker receives), `references/deep-scan-artifacts.md` (worker output paths and merge outputs), and `references/semantic-merge.md` (the merge rules).
After each round, run the Required Round-Transition Checklist below.

Do not reuse completed discovery workers across rounds.
Later rounds should consume only the preserved artifacts, not prior worker state.
Before spawning any later round, confirm that every worker from the prior round has completed and become idle; do not interrupt an already completed worker.

While a discovery round is active, keep the coordinator neutral.
It may perform orchestration bookkeeping and artifact-health checks, but it must not run its own target-specific discovery lane, form candidate hypotheses, queue likely finding families, or do repository-grounded validation preparation before the round closes.

This stop rule measures discovery saturation only.
It does not claim that validated findings or final reportable findings have saturated; validation, canonical JSON completion, and report projection still happen once after the discovery loop completes.

If the first round finds no plausible candidates, write the appropriate canonical no-findings discovery artifact and continue directly to the final security-scan no-findings assembly path.

### Required Round-Transition Checklist

Execute this checklist in order for every completed round.
Do not skip steps.

1. confirm the round has exactly six usable completed discovery workers
2. confirm every worker artifact needed for this scan type has been collected under its worker-specific path
3. confirm all six completed workers from the round are idle
4. confirm no worker from that round remains running
5. merge the round's preserved artifacts with prior preserved artifacts into the standard discovery-report shape
6. write the merge record, the round-specific candidate inventory, and the canonical merged `finding_discovery_report.md`
7. compute novelty against the prior canonical candidate inventory
8. choose exactly one next action:
   - stop, only if the completed round added zero new canonical clusters of any kind
   - spawn the next six-worker round, only after every prior checklist step is complete

## Worker Isolation

Each discovery worker must be independent:

- same resolved scan target
- its own worker-local goal when the worker runtime has goal/todo/task-tracking tools
- its own independently generated threat model for the resolved target written to its worker-specific artifact path
- same discovery rules
- same canonical worker brief except for mechanical substitutions such as target metadata, round id, worker id, and output paths
- the same parent-provided authoritative `<discovery_dir>/rank_input.jsonl` and exhaustive `<discovery_dir>/deep_review_input.jsonl` inputs
- no access to prior workers' findings or merge outputs
- no top-level `references/phase-validation.md`, no top-level `references/phase-attack-path-analysis.md`, and no canonical finalization
- no file edits

The goal is not shallow parallelism; the goal is independent high-quality discovery diversity from repeated same-brief stochastic passes.

## Discovery Worker Brief

Read `references/discovery-worker-brief.md` when you spawn each round.
Give every worker the text block in that file verbatim, with only the substitutions its opening lines allow.

## Discovery Artifacts

Read `references/deep-scan-artifacts.md` before you assign worker output paths, after each merge pass, and before the centralized tail.
It defines the worker artifact layout and the affected-location contract, the canonical outputs each merge pass retains, the support artifacts to assemble before validation, and the terminal evidence the centralized tail needs.

## Semantic Merge After Each Round

Read `references/semantic-merge.md` before each merge pass.

## Centralized Tail

Enter the centralized tail only after the discovery loop has a recorded terminal state:

- **saturated**: a fully completed round added zero new canonical clusters of any kind
- **capped**: the maximum round count was reached while novelty was still appearing

Before you begin, assemble the support artifacts in `references/deep-scan-artifacts.md` § Exhaustive Scan Support Artifact Assembly, and confirm the evidence in § Terminal Evidence Before the Centralized Tail.

Once the recorded terminal state is present:

1. sanity-check the canonical candidate inventory and canonical merged `finding_discovery_report.md` against the underlying discovery evidence
   - remove accidental overclaims
   - repair merges that collapsed distinct issues
   - ensure affected locations and proof tuples remain concrete
   - confirm no canonical candidate disappeared while producing the standard discovery artifact
   - confirm `<reconciliation_dir>/deduped_candidates.jsonl` and the canonical per-candidate ledgers match the same merged candidate set and preserve worker provenance
2. synthesize one canonical validation threat model from the worker threat models and write it to the standard per-scan `<context_dir>/threat_model.md` path
   - preserve distinct attacker models, trust boundaries, privileged surfaces, and risk framings that remain relevant to canonical merged candidates
   - normalize contradictions conservatively rather than erasing plausible but materially useful threat-model distinctions
   - treat this canonical validation threat model as downstream context for validation and attack-path analysis, not as a retroactive filter over the discovery candidate set
3. confirm `<context_dir>/threat_model.md` exists, then follow `references/phase-validation.md` once over the canonical merged discovery inputs
4. follow `references/phase-attack-path-analysis.md` once over the surviving validated findings and closure rows that require it
5. populate the complete canonical manifest, findings, and coverage JSON once by authoring the canonical JSON contract per `references/final-report.md`, then run `python <plugin_dir>/scripts/finalize_scan_contract.py --scan-dir <scan_dir> --source-root <repo_root>` so finalization generates the markdown report projection

Do not bypass validation simply because a candidate recurred across multiple discovery workers.
Recurrence is search evidence, not reportability proof.

## Final Output Rules

- Emit only the ordinary generated report output expected for the resolved scan target.
- Do not author `report.md`.
  Populate all report semantics in canonical JSON using `references/final-report.md`, run `python <plugin_dir>/scripts/finalize_scan_contract.py --scan-dir <scan_dir> --source-root <repo_root>`, and include the generated markdown report path in the response.
- Populate the optional structured details in `references/finding-detail-fields.md` from the same validated evidence used in the generated report.
- Keep priorities, severities, confidence, affected locations, validation reasoning, reachability, attack paths, and remediation in the normal security-scan style.
- Do not mention:
  - number of discovery workers
  - number of rounds
  - candidate recurrence
  - semantic cluster ids
  - raw novelty metrics
- If no findings survive the centralized pipeline, produce the ordinary security-scan no-findings report.

## Failure Handling

- Incomplete discovery and preserved partial artifacts are resumable conditions.
  Do not declare the scan failed because a round, turn, context window, or goal run ends with work remaining.
  Record meaningful progress, leave the durable scan running, and continue or hand off from the saved artifacts.
  Reserve terminal failure for an unrecoverable blocker after the recovery steps in `references/deep-scan-failure-handling.md` are exhausted or for an explicit cancellation path.
- For any failure, read `references/deep-scan-failure-handling.md` and follow it before you stop, retry, or continue: missing dependencies or delegated workers, a failed or crashed worker (with or without partial artifacts), a failed or capacity-limited spawn, missing or inconsistent artifacts, malformed `affected_locations`, orchestration drift, and the ten-round cap.

## Guardrails

- Do not edit repository files during scanning.
- Create the coordinator goal described in `Goal Setup` and the worker-local discovery goals described in the worker brief only after the capability preflight has returned `ready` and when goal/todo/task-tracking tools are available.
  Keep their completion boundaries separate.
- Do not widen or reinterpret a scoped-path target after it has been resolved.
- Do not collapse the security-scan phases together.
- Do not let discovery workers see one another's results.
- Do not let repeated speculative phrasing turn into a reportable issue without centralized validation.
- Do not merge away independently reachable vulnerable instances that the security scan would normally keep separate.
