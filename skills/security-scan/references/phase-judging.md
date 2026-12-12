# Security Judging

## Objective

Evaluate each candidate independently of the worker that discovered it.
Runners execute candidates that have an input, challengers test candidates that a run does not settle, and the user rules on disputed critical and high candidates.
Evaluate only existing candidates; do not search for new defects during judging.

## Artifact Resolution

The path references in this reference are the default locations for this phase.
If the user explicitly provides a different path for a required input or output, use the user-provided path instead.
Use the shared scan artifact path conventions in `scan-artifacts.md`.

## The Claim

Discovery writes each candidate as a claim (`phase-finding-discovery.md`, Output Contract).
Judging reads six fields from each claim:

- `site`: the `file:line` of the broken control or sink.
- `input`: the distinguishing attacker input where secure behavior and the current code diverge, or `null` if the worker cannot provide one.
- `expected`: the secure behavior for that input.
- `source`: the authority for `expected` (a threat-model section, specification or documented contract, protocol or format reference, or the project's own guard on a sibling path), or `null`.
- `predicted`: what the current code does with that input.
- `failure_mode`: a name and a one-sentence mechanism stating the input class, the operation it reaches, and the missing guard or broken assumption, written without file, function, or variable names so another reviewer can locate sibling instances from the description alone.

## Order

1. Consolidate candidates.
2. Run every candidate that has an input (`phase-validation.md`).
3. Challenge every candidate that a run did not settle.
4. Collect the user's ruling on each disputed critical or high candidate.

Attack-path analysis (`phase-attack-path-analysis.md`) and chaining (`phase-chaining.md`) follow.

## 1. Consolidate

Run one consolidator over the full candidate inventory to group duplicates and assign failure modes.
The consolidator does not judge whether a claim is valid and never rewrites a claim.

- Treat two candidates as the same defect when both claims name the same operation in code and the same class of input to it.
  Group by behavior instead of wording: citing different lines within one operation or different example inputs of the same class does not make two defects.
- Treat separate operations at different sites as separate defects even if their code is identical.
  Keep each as its own candidate and assign both to the same failure mode so every independently reachable instance stays visible (`repo-wide-instance-expansion.md`).
- If two claims disagree on `expected`, keep both.
- Link each duplicate to its primary candidate.
  The duplicate keeps its own ledger and inherits its primary's verdict.
- Assign every non-duplicate candidate to exactly one failure mode.
  Treat a claim's `failure_mode` as a hint, and write a name and description that hold for every candidate in the group.

Write the result to the consolidation path in `scan-artifacts.md`, listing each duplicate with its primary and each failure mode with its name, description, and candidate ids.
In an ordinary scan, the consolidator also handles cross-file dedupe, writing `dedupe_report.md` and `deduped_candidates.jsonl` per `scan-artifacts-and-ledger.md` when those artifacts apply.
In a deep scan, semantic merge (`semantic-merge.md`) has already written those files, so the consolidator assigns failure modes and marks any remaining duplicates.

## 2. Run

Validation (`phase-validation.md`) executes every candidate that has an input.
Include duplicates, because running a duplicate tests whether the grouping is sound.
Record one run verdict per candidate:

- `confirmed`: execution reached the claimed site and the observed output violated `expected`.
- `refuted`: execution reached the claimed site and the observed output satisfied `expected`.
- `not_runnable`: execution could not satisfy its preconditions (such as a live service, credentials, network access, an interleaving one run cannot force, or a sandbox restriction) or never reached the claimed site.
  Finish incomplete runs instead of marking them `not_runnable`.

Base run verdicts strictly on captured execution output.
Do not count a static trace, a predicted outcome, or an unsupported statement that a command ran.
If a discovery worker's command and printed output are already saved in the candidate's validation artifacts, reuse that run without repeating it.
If a duplicate's run disagrees with its primary's run, promote the duplicate to a standalone candidate in the same failure mode.

## 3. Challenge

Dispatch a challenger with a fresh context for every candidate that a run did not settle:

- any candidate without an input;
- any candidate whose run returned `not_runnable`;
- any candidate whose run returned `confirmed` against an `expected` with no `source`.

Assign at most twelve candidates to one challenger.
Provide the threat model plus each candidate's claim, discovery evidence, and validation report.
Omit other candidates' verdicts.
The challenger argues against each claim, checking for factual errors, overstatements, missing counterevidence, or misdiagnosis of the underlying issue.
It verifies that any cited `source` supports `expected` and checks reachability, because an input that no in-scope attacker can produce weakens or invalidates the claim.
Return one verdict per candidate:

- `upheld`: the evidence is sound; the argument states the strongest counterargument it tested and why that counterargument fails.
- `disputed`: both the claim and a credible counterargument remain unresolved; the argument states both sides.
  Also return `disputed` when the verdict depends on intended product behavior that neither the threat model nor the code settles, stating the question for the user and what each answer implies.
- `refuted`: the argument explains why the claim is wrong, backed by a code or spec citation.

Include an evidence strength (`strong`, `moderate`, or `weak`) on every verdict.
When the claim's severity hypothesis is too high or too low, also return a revised severity with its reason.
The challenger does not report new defects because it has already read every claim in its batch.

## 4. Rulings

Before attack-path analysis, show the user every `disputed` candidate with a critical or high severity hypothesis, including the claim, the challenger's argument, and the open question.
Ask the user to rule `upheld` or `refuted` with a reason, and record the ruling.
Lower-severity disputed candidates do not need a user ruling.
Attack-path analysis treats them as plausible with confidence capped at medium, and the final report states the dispute.

## What Survives

- Any candidate confirmed by a run, upheld by a challenger, or ruled `upheld` advances to attack-path analysis.
- Any disputed candidate without a ruling advances to attack-path analysis with its dispute recorded.
- Any candidate refuted by a run, refuted by a challenger, or ruled `refuted` is excluded from findings and closed in coverage as `rejected` with its reason so the rejection stays auditable.

Record each candidate's verdicts in canonical JSON under `judgment` (`final-report.md`).
Append one judging receipt to its candidate ledger recording the run verdict with its artifact, the challenge verdict with its strength and argument, and any user ruling with its reason.

## Hard Rules

- Do not give a challenger prior verdicts, other candidates' outcomes, or notes from earlier scans.
- Never assign a challenger a candidate discovered by that same worker.
- Do not record a run verdict without saved command and output evidence.
- Do not drop a refuted candidate silently; record it in coverage as `rejected` with its reason.
