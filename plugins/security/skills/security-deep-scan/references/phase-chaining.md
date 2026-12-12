# Security Chaining

## Objective

Join weaknesses that an attacker can exploit in sequence, and report each chain as one finding rated by its combined outcome.
Keep weaknesses that require another defect or an unmet precondition as primitives so this phase can check whether another link supplies what they need.

## Artifact Resolution

The path references in this reference are the default locations for this phase.
If the user explicitly provides a different path for a required input or output, use the user-provided path instead.
Use the shared scan artifact path conventions in `scan-artifacts.md`.

## Primitives

Attack-path analysis (`severity-policy.md`, final policy) marks a candidate as `primitive` when it is a real weakness that an attacker cannot exploit alone because it requires another defect or an unmet precondition, such as a network position, a privilege, or a value that the attacker does not possess.
Each primitive records two one-sentence fields:

- `would_need`: the missing defect or precondition.
- `would_give`: what the attacker gains once that need is met.

Keep false positives and non-security bugs as `ignore`.
If the actor controlling the input already possesses the resulting privilege or access, no trust boundary is crossed and the candidate stays `ignore`.

## When Chaining Runs

Run chaining after attack-path analysis when there are at least two candidates across primitives and reportable findings, including at least one primitive.
Otherwise skip chaining and record why it was skipped.

## The Chain Builder

When subagents are available, dispatch one chain builder with a fresh context; otherwise run this step yourself after attack-path analysis finishes.
Give the chain builder the threat model, every primitive, and every reportable finding.
For each item, include its claim, affected locations, attack-path facts, and (for primitives) `would_need` with `would_give`.

1. Verify each primitive in code.
   Read the code for each primitive and state in one sentence what it needs and what it gives.
   Exclude any primitive that does not hold up in code and note the reason.

2. Match links.
   For each primitive, look for another primitive or reportable finding whose outcome satisfies its `would_need` for the same attacker, object, and value.
   An intentional application behavior available to the attacker (such as a route that exposes an identifier that another primitive requires) can connect two links.
   Cite its `file:line` in the chain's attack path; it is not an entry in `links`, because every link must be a primitive or a reportable finding.

3. Trace each chain end to end.
   Follow each chain from the attacker's initial input to the final outcome, verifying every link by reading the code at its `file:line`.
   Confirm that each link's output feeds the next link's input, that the same attacker can execute every step, and that the code permits the steps in sequence.
   Do not include any link whose code you have not read.

4. Emit each chain candidate.
   Record each chain with:

   - its links in execution order, each referencing its underlying candidate;
   - `break_at`, naming the link where a fix breaks the chain most simply, and placing the chain's primary location at that link;
   - the chain's attacker, entry point, and final outcome.

   Every chain must include at least one primitive.
   Do not emit a chain for steps that already form a single reportable finding's own attack path.

Write the chain builder's output to the chaining path in `scan-artifacts.md`.
Include any primitives excluded after reading the code and any candidate joins considered and rejected with reasons.

## Judging and Rating Each Chain

Treat each chain as a candidate and judge it under `phase-judging.md`.
If the chain has an end-to-end input, execute a validation run; otherwise dispatch a challenger.
When challenging a chain, check every link's `file:line` and every join; a single broken link refutes the chain.
Run attack-path analysis on each surviving chain using its combined outcome: the attacker required by the first link, the impact reached by the last link, and any preconditions that still remain after earlier links satisfy later ones.
Apply `severity-policy.md` to that combined outcome the same way as for any standalone finding.

## Reporting

The working notes and artifacts use `would_need`, `would_give`, and `break_at`; in `findings.json` these fields are `wouldNeed`, `wouldGive`, and `breakAt`.

- Emit each surviving chain as a canonical finding with `kind` set to `chain` (`final-report.md`), recording its ordered `links` and `breakAt`.
- Emit each primitive as a canonical finding with `kind` set to `primitive`, recording `wouldNeed` and `wouldGive`.
  The generated report lists all primitives in a dedicated section along with any chains that use them, including unused primitives because future code changes can supply their missing precondition.
- Keep standalone finding entries for reportable findings that also appear as chain links.
- Write chain remediation around the security invariant that the `breakAt` link must enforce, not just the specific path taken by this chain.

## Hard Rules

- Do not invent links: every link must cite a `file:line` that you read directly.
- Rate a chain by its combined outcome, not by its strongest individual link.
- Keep every valid primitive in the report even when no chain uses it.
- Keep every linked primitive and reportable finding as its own entry in the canonical JSON so chains never hide their underlying links.
