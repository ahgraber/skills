# Post-Discovery Phases

Enter the post-discovery phases only after the discovery loop has a recorded terminal state (`saturated` or `capped`), and after assembling the support artifacts in `deep-scan-artifacts.md` § Exhaustive Scan Support Artifact Assembly and confirming § Terminal Evidence Before the Post-Discovery Phases.

After the discovery workers finish, run judging, hunting, attack-path analysis, chaining, and report finalization once over the canonical merged candidate set.

## Flow

The chart shows the whole deep scan; the discovery rounds are in `SKILL.md`, and the steps below cover everything after them.
`assets/deep-scan-flow.svg` is the rendered chart.

```dot
digraph deep_security_scan {
    rankdir=TB;
    node [shape=box];

    start [label="Scan starts", shape=doublecircle];
    gate [label="Preflight, then cost gate:\nthe user approves the scope"];
    round [label="Discovery round:\nsix independent workers"];
    merge [label="Merge the round's candidates"];
    novel [label="New candidates?", shape=diamond];
    cap [label="Ten rounds run?", shape=diamond];
    prepare [label="Sanity-check the candidates,\nsynthesize one threat model"];
    consolidate [label="Consolidator"];
    runnable [label="Has an input?", shape=diamond];
    runner [label="Runner"];
    settled [label="Run settles it?", shape=diamond];
    challenge [label="Challenger"];
    verdict [label="Verdict", shape=diamond];
    ruling [label="User rules on disputed\ncritical and high candidates"];
    rejected [label="Coverage: rejected,\nwith the reason"];
    hunt_due [label="Failure mode\nnot hunted yet?", shape=diamond];
    hunter [label="Hunter"];
    unchecked [label="Sites not checked?", shape=diamond];
    followup [label="Follow-up hunter,\nunchecked sites only"];
    attack [label="Attack-path analysis"];
    decision [label="Policy decision", shape=diamond];
    ignored [label="Dropped as ignore"];
    chain_due [label="Two or more primitives and findings,\nat least one primitive?", shape=diamond];
    chainer [label="Chain builder"];
    chain_judge [label="Judge each chain (run or challenger),\nthen rate it by its combined outcome"];
    finalize [label="Canonical JSON,\nthen finalization"];
    report [label="Report", shape=doublecircle];

    start -> gate -> round -> merge -> novel;
    novel -> cap [label="yes"];
    cap -> round [label="no"];
    cap -> prepare [label="yes: capped"];
    novel -> prepare [label="no: saturated"];
    prepare -> consolidate -> runnable;
    runnable -> runner [label="yes"];
    runnable -> challenge [label="no"];
    runner -> settled;
    settled -> verdict [label="yes"];
    settled -> challenge [label="no"];
    challenge -> verdict;
    verdict -> ruling [label="disputed"];
    ruling -> verdict [label="ruled", style=dotted];
    verdict -> rejected [label="refuted"];
    verdict -> hunt_due [label="confirmed or upheld"];
    hunt_due -> hunter [label="yes"];
    hunt_due -> attack [label="no"];
    hunter -> consolidate [label="new claims, which\ndo not start a hunt", style=dotted];
    hunter -> unchecked;
    unchecked -> followup [label="yes"];
    unchecked -> attack [label="no"];
    followup -> consolidate [label="new claims", style=dotted];
    followup -> attack;
    verdict -> attack [label="disputed, lower severity"];
    attack -> decision;
    decision -> ignored [label="ignore"];
    decision -> chain_due [label="reportable or primitive"];
    chain_due -> chainer [label="yes"];
    chain_due -> finalize [label="no: record why"];
    chainer -> chain_judge;
    chain_judge -> finalize;
    finalize -> report;
}
```

## Steps

1. Sanity-check the canonical candidate inventory and canonical merged `finding_discovery_report.md` against the underlying discovery evidence:
   - remove accidental overclaims;
   - repair merges that collapsed distinct issues;
   - ensure affected locations and proof tuples remain concrete;
   - confirm no canonical candidate disappeared while producing the standard discovery artifact;
   - confirm `<reconciliation_dir>/deduped_candidates.jsonl` and the canonical per-candidate ledgers match the same merged candidate set and preserve worker provenance.
2. Synthesize one canonical validation threat model from the worker threat models, and write it to the standard per-scan `<context_dir>/threat_model.md` path:
   - preserve distinct attacker models, trust boundaries, privileged surfaces, and risk framings that remain relevant to canonical merged candidates;
   - normalize contradictions conservatively rather than erasing plausible but materially useful distinctions;
   - treat it as context for judging and attack-path analysis, not as a retroactive filter over the discovery candidate set.
3. Judge every canonical candidate (`phase-judging.md`):
   - the consolidator assigns failure modes (semantic merge already decided duplicates, though the consolidator marks any duplicates the merge kept apart);
   - runners (`phase-validation.md`) execute each candidate that has an input, at most three candidates per runner subagent;
   - challengers evaluate each candidate that a run did not settle, at most twelve per challenger, each with a fresh context and never reusing a discovery worker;
   - the user rules on each disputed candidate of critical or high severity.
4. Hunt (`hunting.md`): dispatch one hunter per failure mode with a confirmed or upheld candidate, plus one follow-up hunter if the first leaves any sites `not checked`.
   Judge the hunters' new claims as in step 3; hunter-generated claims do not start new hunts.
5. Analyze attack paths (`phase-attack-path-analysis.md`) once over the surviving judged candidates and the validation closure rows that require it.
   Keep real weaknesses that need another step as primitives.
6. Chain (`phase-chaining.md`): join primitives and reportable findings into chains, judge each chain, and rate each chain by its combined outcome.
7. Finalize: author the complete canonical manifest, findings, and coverage JSON once per `final-report.md`, populating each finding's `judgment`, `kind`, `primitive`, and `chain` fields, then run `python <plugin_dir>/scripts/finalize_scan_contract.py --scan-dir <scan_dir> --source-root <repo_root>` so finalization generates the markdown report.

Do not bypass judging because a candidate recurred across multiple discovery workers.
Recurrence shows that multiple workers noticed the same area, not that the candidate is valid or reportable.

## Evidence Before Finalizing

- every canonical candidate has a judging receipt recording a run verdict, a challenge verdict, or both;
- every disputed critical or high candidate has the user's ruling;
- every failure mode with a confirmed or upheld candidate has a hunt file, and every hunter claim has a judging receipt;
- chaining has written `chains.json` or recorded why it was skipped.
