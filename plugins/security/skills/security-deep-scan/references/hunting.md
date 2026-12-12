# Hunting

A hunter starts from a failure mode with at least one confirmed or upheld candidate (`phase-judging.md`).
It states the security rule that those candidates violate, lists every site in the scan scope where that rule applies, and checks each site.
By enumerating sites from the codebase's own definitions, registries, and call sites rather than only from the initial candidates, a hunter catches instances that discovery missed.

## When to Hunt

After the first judging pass in the post-discovery phases, dispatch one hunter with a fresh context for each failure mode that has at least one candidate confirmed by a run, upheld by a challenger, or ruled `upheld` by the user.
A disputed candidate without a ruling does not start a hunt.

- Assign one hunter per failure mode.
  If that hunter leaves any sites marked `not checked`, dispatch one follow-up hunter to evaluate only those unchecked sites using the first hunter's `expected` and `searched` values, without searching for additional sites.
  If the second hunter still leaves sites `not checked`, record them in coverage as `deferred` with the reason; never dispatch a third hunter.
- Send every new claim that a hunter emits through judging (consolidate, run, challenge, and rulings) like any other candidate.
  Hunter-generated claims do not start new hunts because the hunter has already searched the scope for that rule.
- If a candidate is confirmed in a failure mode after its hunter has already run, do not start another hunter.
  Record that candidate in the existing hunt file as found after the hunt.

## The Hunter's Input

Give the hunter the failure mode's name and description, the threat model, the scan scope, and the failure mode's confirmed or upheld candidates.
For each candidate, include its `site`, `input`, `expected`, and `source`, omitting any run output.
Do not pass unrelated candidates, verdicts on other failure modes, or notes from earlier scans.

## The Hunter's Task

1. Check the expectations.
   For each candidate whose claim cites a `source`, verify that the source supports `expected` and record the result.
   If a candidate's source does not support `expected`, mark it `unsupported`, exclude it from the hunt, and return it to the challenger with that reason.
   If no candidate is supported, stop and leave the remaining fields empty.

2. Write `expected`.
   Restate the candidates' expected behavior as one general rule in a single sentence: one operation and the guard it requires, with no file, function, or variable names.
   Do not narrow the rule to the input type, route, or role shown in the initial candidates; cover any other kind where the same operation requires the same guard.
   If covering every candidate requires "or" or a list of behaviors, the candidates violate more than one rule.
   In that case, write `expected` for the largest single-rule group and record every other candidate in `misgrouped` with the reason.

3. Write `searched`.
   List the authoritative sources that produce every site where the rule applies, giving each source's location.
   Examples include a route table, a set of handler or codec definitions, a registry, a call-site search for the sink, or a set of templates.
   Include both the immediate set containing the known candidate sites and the next broader set that contains it, stopping once a broader set cannot be enumerated concretely.
   Build the site list from `searched`, not from the initial candidates or their inputs.

4. Decide every site.
   List each member of `searched` as a site (`path:line`).
   Read the code at each site and assign one status:

   - `handled`: the reason cites the line that enforces the rule;
   - `claims`: the site violates the rule, and the reason explains how;
   - `not checked`: you did not read its code, and the reason explains why.

   A passing test is not evidence that a site is handled.
   Every supported, non-misgrouped candidate's site must appear in `sites` with status `claims`.
   If any is missing, `searched` is too narrow; widen it and enumerate again.

5. Report new claims.
   For each `claims` site other than the initial candidates' own sites, write a claim (`phase-judging.md`, The Claim) with that site and the input that violates the rule there.

## Output

Write one JSON object to the hunt path in `scan-artifacts.md`:

```json
{
  "failure_mode": "<name>",
  "expectations": [
    {
      "candidate_id": "",
      "expected_supported": true,
      "reason": ""
    }
  ],
  "misgrouped": [
    {
      "candidate_id": "",
      "reason": ""
    }
  ],
  "expected": "<the rule, in one sentence>",
  "searched": [
    "<authoritative source that enumerates applicable sites, and where it lives>"
  ],
  "sites": [
    {
      "site": "path:line",
      "status": "handled | claims | not checked",
      "reason": ""
    }
  ],
  "claims": [
    "<a claim for each site that violates expected, other than the initial candidates' sites>"
  ]
}
```

Before accepting the file, the coordinator checks that:

- `expected`, `searched`, and `sites` are non-empty unless every candidate is unsupported;
- every `claims` site is either an initial candidate's site or backed by an entry in `claims`;
- every entry in `claims` matches a `claims` site;
- no candidate appears in both `misgrouped` and `sites`.

Return any misgrouped candidate to the consolidator once.
If the hunter for its new failure mode also marks it misgrouped, keep it in that failure mode and note in the report that no hunt covered it.

## Coverage

Record each hunt in the repository coverage ledger with the rule, what was searched, and the counts of `handled`, `claims`, and `not checked` sites.
A `handled` site provides coverage evidence for the surfaces it belongs to; a `not checked` site keeps its surface open as `deferred`.
