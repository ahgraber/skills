#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12,<3.15"
# dependencies = []
# ///
"""Project canonical security scan JSON into the standard reports."""

from __future__ import annotations

import argparse
from collections import Counter
import importlib.util
from pathlib import Path
import re
from types import ModuleType
from typing import Any

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "informational": 4}
REPORTABLE_SEVERITIES = {"critical", "high", "medium", "low"}
DISPOSITION_LABELS = {
    "reported": "Reported",
    "no_issue_found": "No issue found",
    "rejected": "Rejected",
    "not_applicable": "Not applicable",
    "needs_follow_up": "Needs follow-up",
}
RUN_LABELS = {
    "confirmed": "confirmed",
    "refuted": "refuted",
    "not_runnable": "not runnable",
    "not_run": "not run",
}
CHALLENGE_LABELS = {
    "upheld": "upheld",
    "disputed": "disputed",
    "refuted": "refuted",
    "not_challenged": "not needed",
}


class ReportProjectionError(ValueError):
    """Raised when a canonical scan cannot be projected into a valid report."""


def _load_script(name: str) -> ModuleType:
    path = Path(__file__).resolve().parent / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"security_scan_{name}", path)
    if spec is None or spec.loader is None:
        raise ReportProjectionError(f"could not load report helper: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _text(value: Any, fallback: str) -> str:
    candidate = value if isinstance(value, str) and value.strip() else fallback
    normalized = " ".join(candidate.split())
    if not normalized:
        return ""
    if re.match(r"^(?:#{1,6}\s|[-*+]\s|>\s|```|\d+\.\s|\|)", normalized):
        normalized = f"Text: {normalized}"
    rendered: list[str] = []
    cursor = 0
    for match in re.finditer(r"(?<!`)`([^`\n]+)`(?!`)", normalized):
        rendered.append(_escape_markdown_text(normalized[cursor : match.start()]))
        rendered.append(f"`{match.group(1)}`")
        cursor = match.end()
    rendered.append(_escape_markdown_text(normalized[cursor:]))
    return "".join(rendered)


def _escape_markdown_text(value: str) -> str:
    return re.sub(r"([\\`*\[\]<>])", r"\\\1", value)


def _strings(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    normalized: list[str] = []
    for item in value:
        text = _text(item, "")
        if text:
            normalized.append(text)
    return normalized


def _cell(value: Any) -> str:
    return _text(value, "none").replace("|", "\\|").replace("\n", "<br>")


def _link_label(value: Any, fallback: str) -> str:
    return _cell(value) or _cell(fallback)


def _bullets(items: list[str], fallback: str) -> list[str]:
    return [f"- {item}" for item in (items or [fallback])]


def _code_evidence_catalog(finding: dict[str, Any]) -> dict[str, dict[str, Any]]:
    raw = finding.get("codeEvidence", finding.get("code_evidence", []))
    if not isinstance(raw, list):
        return {}
    return {
        item["id"]: item
        for item in raw
        if isinstance(item, dict)
        and isinstance(item.get("id"), str)
        and isinstance(item.get("code"), str)
        and item["code"].strip()
    }


def _section_code_evidence(finding: dict[str, Any], section: dict[str, Any]) -> list[dict[str, Any]]:
    catalog = _code_evidence_catalog(finding)
    refs = section.get("evidenceRefs", section.get("evidence_refs", []))
    resolved = (
        [catalog[ref] for ref in refs if isinstance(ref, str) and ref in catalog] if isinstance(refs, list) else []
    )
    embedded = section.get("codeEvidence", section.get("code_evidence", []))
    if isinstance(embedded, list):
        resolved.extend(
            item
            for item in embedded
            if isinstance(item, dict) and isinstance(item.get("code"), str) and item["code"].strip()
        )
    unique: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for item in resolved:
        key = (str(item.get("id", "")), item["code"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)
    return unique


def _root_cause_code_evidence(finding: dict[str, Any], root_cause: dict[str, Any]) -> list[dict[str, Any]]:
    evidence = _section_code_evidence(finding, root_cause)
    legacy_code = root_cause.get("code")
    if not isinstance(legacy_code, str) or not legacy_code.strip():
        return evidence
    if any(item["code"] == legacy_code for item in evidence):
        return evidence
    root_location = next(
        (
            location
            for location in finding.get("locations", [])
            if isinstance(location, dict) and location.get("role") == "root_control"
        ),
        {},
    )
    return [
        *evidence,
        {
            "code": legacy_code,
            "label": "Broken control",
            "language": root_cause.get("language", ""),
            "location": root_location,
        },
    ]


def _code_evidence_location(item: dict[str, Any]) -> str:
    location = item.get("location")
    if isinstance(location, str):
        return location
    if isinstance(location, dict):
        item = location
    path = item.get("path")
    start = item.get("startLine")
    end = item.get("endLine", start)
    if not isinstance(path, str) or not path:
        return ""
    if not isinstance(start, int):
        return path
    return f"{path}:{start}" if end == start else f"{path}:{start}-{end}"


def _code_fence(code: str) -> str:
    longest_run = max((len(match.group(0)) for match in re.finditer(r"`+", code)), default=0)
    return "`" * max(3, longest_run + 1)


def _code_evidence_lines(evidence: list[dict[str, Any]]) -> list[str]:
    lines: list[str] = []
    for index, item in enumerate(evidence):
        label = _text(item.get("label"), f"Code evidence {index + 1}")
        location = _text(_code_evidence_location(item), "")
        explanation = _text(item.get("explanation"), "")
        language = item.get("language") if isinstance(item.get("language"), str) else ""
        language = language if re.fullmatch(r"[A-Za-z0-9_+.-]*", language) else ""
        code = item["code"]
        fence = _code_fence(code)
        heading = f"**{label}**"
        if location:
            heading += f" — `{location}`"
        lines.extend(["", heading])
        if explanation:
            lines.extend(["", explanation])
        lines.extend(["", f"{fence}{language}", code, fence])
    return lines


def _severity_mix(findings: list[dict[str, Any]]) -> str:
    counts = Counter(finding["severity"]["level"] for finding in findings)
    return ", ".join(f"{level}: {counts[level]}" for level in SEVERITY_ORDER if counts[level]) or "none"


def _confidence_mix(findings: list[dict[str, Any]]) -> str:
    counts = Counter(finding["confidence"]["level"] for finding in findings)
    return ", ".join(f"{level}: {counts[level]}" for level in ("high", "medium", "low") if counts[level]) or "none"


def _locations(finding: dict[str, Any]) -> str:
    rendered = []
    for location in finding["locations"]:
        start = location["startLine"]
        end = location.get("endLine", start)
        suffix = f":{start}" if end == start else f":{start}-{end}"
        rendered.append(f"{location['path']}{suffix}")
    return ", ".join(rendered)


def _finding_sort_key(finding: dict[str, Any]) -> tuple[int, str, str]:
    return (
        SEVERITY_ORDER.get(finding["severity"]["level"], len(SEVERITY_ORDER)),
        finding.get("occurrenceId", ""),
        finding["title"],
    )


def _target_scope_lines(target: dict[str, Any]) -> list[str]:
    lines = [
        f"- Target kind: {_text(target.get('kind'), 'not recorded')}",
        f"- Target ID: {_text(target.get('targetId'), 'not recorded')}",
    ]
    base_revision = _text(target.get("baseRevision"), "")
    head_revision = _text(target.get("headRevision"), "")
    if base_revision or head_revision:
        lines.append(f"- Revision range: {base_revision or 'unknown'}...{head_revision or 'unknown'}")
    revision = _text(target.get("revision"), "")
    if revision:
        lines.append(f"- Revision: {revision}")
    snapshot_digest = _text(target.get("snapshotDigest"), "")
    if snapshot_digest:
        lines.append(f"- Snapshot digest: {snapshot_digest}")
    return lines


def _surface_notes(surface: dict[str, Any]) -> str:
    notes = surface.get("notes", "No additional canonical notes were recorded.")
    receipt_refs = surface.get("receiptRefs", [])
    if not isinstance(receipt_refs, list) or not receipt_refs:
        return _cell(notes)
    evidence = ", ".join(item for item in receipt_refs if isinstance(item, str))
    if not evidence:
        return _cell(notes)
    return _cell(f"{notes} Evidence: {evidence}")


def _kind(finding: dict[str, Any]) -> str:
    return finding.get("kind", "finding")


def _judgment_lines(finding: dict[str, Any]) -> list[str]:
    judgment = finding.get("judgment")
    if not isinstance(judgment, dict):
        return []
    parts = []
    if judgment.get("run"):
        parts.append(f"Run: {RUN_LABELS.get(judgment['run'], judgment['run'])}.")
    if judgment.get("challenge"):
        challenge = CHALLENGE_LABELS.get(judgment["challenge"], judgment["challenge"])
        strength = f" ({judgment['strength']} evidence)" if judgment.get("strength") else ""
        parts.append(f"Challenger: {challenge}{strength}.")
    if judgment.get("ruling"):
        parts.append(f"User ruling: {judgment['ruling']}.")
    lines = ["", " ".join(parts)] if parts else []
    if judgment.get("argument"):
        label = "Dispute" if judgment.get("challenge") == "disputed" else "Challenger's argument"
        lines.extend(["", f"{label}: {_text(judgment['argument'], 'not recorded')}"])
    if judgment.get("rulingReason"):
        lines.extend(["", f"Ruling: {_text(judgment['rulingReason'], 'not recorded')}"])
    return lines


def _chain_lines(finding: dict[str, Any], anchors: dict[str, str], by_id: dict[str, dict[str, Any]]) -> list[str]:
    chain = finding.get("chain")
    if _kind(finding) != "chain" or not isinstance(chain, dict):
        return []
    lines = ["", "#### Chain", "", "Each link supplies the input or precondition required by the next:", ""]
    for step, link in enumerate(chain.get("links") or [], 1):
        target = by_id.get(link.get("findingId"), {})
        title = _link_label(target.get("title"), "Unknown link")
        anchor = anchors.get(link.get("findingId", ""))
        label = f"[{title}](#{anchor})" if anchor else title
        lines.append(f"{step}. {label} ({_locations(target) if target else 'location not recorded'})")
    break_target = by_id.get((chain.get("breakAt") or {}).get("findingId"), {})
    lines.extend(
        [
            "",
            f"Simplest fix to break this chain: remediate {_text(break_target.get('title'), 'the named link')}.",
        ]
    )
    return lines


def _primitive_section(number: int, primitive: dict[str, Any], used_by: list[tuple[str, str]]) -> list[str]:
    details = primitive.get("primitive") if isinstance(primitive.get("primitive"), dict) else {}
    cwes = ", ".join(primitive["taxonomy"]["cwe"]) or "none"
    chains = ", ".join(f"[{_link_label(title, 'Untitled chain')}](#{anchor})" for title, anchor in used_by)
    return [
        f'<a id="primitive-{number}"></a>',
        "",
        f"### Primitive P{number}: {_text(primitive['title'], 'Untitled primitive')}",
        "",
        "| Field | Value |",
        "| --- | --- |",
        f"| Severity alone | {_cell(primitive['severity']['level'])} |",
        f"| Confidence | {_cell(primitive['confidence']['level'])} |",
        f"| Category | {_cell(primitive['taxonomy']['category'])} |",
        f"| CWE | {_cell(cwes)} |",
        f"| Affected lines | {_cell(_locations(primitive))} |",
        "",
        _text(primitive["summary"], "No canonical summary was recorded."),
        "",
        f"- **Needs:** {_text(details.get('wouldNeed'), 'not recorded')}",
        f"- **Gives:** {_text(details.get('wouldGive'), 'not recorded')}",
        f"- **Used by:** {chains or 'no chain in this scan'}",
        f"- **Remediation:** {_text(primitive['remediation'], 'not recorded')}",
    ]


def _primitives_block(
    primitives: list[dict[str, Any]], all_findings: list[dict[str, Any]], anchors: dict[str, str]
) -> list[str]:
    """Render the Primitives section: weaknesses that an attacker cannot use alone."""
    if not primitives:
        return []
    used_by: dict[str, list[tuple[str, str]]] = {}
    for finding in all_findings:
        chain = finding.get("chain")
        if _kind(finding) != "chain" or not isinstance(chain, dict):
            continue
        for link in chain.get("links") or []:
            anchor = anchors.get(finding.get("findingId", ""))
            if anchor:
                used_by.setdefault(link.get("findingId", ""), []).append((finding["title"], anchor))
    lines = [
        "",
        "## Primitives",
        "",
        "A primitive is a real weakness that an attacker cannot exploit alone because it requires another defect or an unmet precondition.",
        "Any chain finding that uses a primitive is rated by the chain's combined outcome.",
    ]
    for number, primitive in enumerate(primitives, 1):
        lines.extend(["", *_primitive_section(number, primitive, used_by.get(primitive.get("findingId", ""), []))])
    return lines


def _finding_section(
    number: int,
    finding: dict[str, Any],
    anchors: dict[str, str] | None = None,
    by_id: dict[str, dict[str, Any]] | None = None,
) -> list[str]:
    validation = finding.get("validation") if isinstance(finding.get("validation"), dict) else {}
    raw_root_cause = finding.get("rootCause")
    root_cause = raw_root_cause if isinstance(raw_root_cause, dict) else {}
    attack_path = finding.get("attackPath") if isinstance(finding.get("attackPath"), dict) else {}
    dataflow = attack_path.get("dataflow") if isinstance(attack_path.get("dataflow"), dict) else {}
    reachability = attack_path.get("reachability") if isinstance(attack_path.get("reachability"), dict) else {}
    severity = finding["severity"]
    validation_summary = _text(
        validation.get("summary"),
        f"{finding['confidence']['rationale']} Validation details were not recorded separately.",
    )
    validation_evidence = _strings(validation.get("evidence"))
    validation_counterevidence = _strings(validation.get("counterEvidence"))
    root_cause_summary = _text(
        raw_root_cause if isinstance(raw_root_cause, str) else root_cause.get("summary"),
        "",
    )
    root_cause_code_evidence = _root_cause_code_evidence(finding, root_cause)
    validation_code_evidence = _section_code_evidence(finding, validation)
    attack_path_code_evidence = _section_code_evidence(finding, attack_path)
    dataflow_summary = _text(
        dataflow.get("summary"),
        f"The canonical finding records the affected path at {_locations(finding)}, but no expanded source-to-sink narrative was recorded.",
    )
    reachability_summary = _text(
        reachability.get("summary"),
        "Reachability was not recorded beyond the canonical finding summary and affected locations.",
    )
    severity_rationale = _text(
        severity.get("rationale"),
        f"The scan assigned {severity['level']} severity; no separate canonical severity rationale was recorded.",
    )
    severity_change = _text(
        severity.get("changeConditions"),
        "Additional runtime or deployment evidence could raise or lower this severity.",
    )
    remediation_tests = _strings(finding.get("remediationTests"))
    preventive_controls = _strings(finding.get("preventiveControls"))
    cwes = ", ".join(finding["taxonomy"]["cwe"]) or "none"
    title = _text(finding["title"], "Untitled finding")
    lines = [
        f'<a id="finding-{number}"></a>',
        "",
        f"### [{number}] {title}",
        "",
        "| Field | Value |",
        "| --- | --- |",
        f"| Severity | {_cell(severity['level'])} |",
        f"| Confidence | {_cell(finding['confidence']['level'])} |",
        f"| Confidence rationale | {_cell(finding['confidence']['rationale'])} |",
        f"| Category | {_cell(finding['taxonomy']['category'])} |",
        f"| CWE | {_cell(cwes)} |",
        f"| Affected lines | {_cell(_locations(finding))} |",
        "",
        "#### Summary",
        "",
        _text(finding["summary"], "No canonical finding summary was recorded."),
    ]
    lines.extend(_chain_lines(finding, anchors or {}, by_id or {}))
    if root_cause_summary or root_cause_code_evidence:
        lines.extend(["", "#### Root Cause", ""])
        if root_cause_summary:
            lines.append(root_cause_summary)
        lines.extend(_code_evidence_lines(root_cause_code_evidence))
    lines.extend(["", "#### Validation", "", validation_summary])
    if validation.get("method"):
        lines.extend(["", f"Validation method: {_text(validation['method'], 'not recorded')}"])
    lines.extend(_judgment_lines(finding))
    lines.extend(_code_evidence_lines(validation_code_evidence))
    if validation_evidence:
        lines.extend(["", "Evidence:", *_bullets(validation_evidence, "No evidence recorded.")])
    if validation_counterevidence:
        lines.extend(
            [
                "",
                "Counterevidence and remaining uncertainty:",
                *_bullets(validation_counterevidence, "None recorded."),
            ]
        )
    lines.extend(["", "#### Dataflow", "", dataflow_summary])
    for label, key in (("Source", "source"), ("Sink", "sink"), ("Outcome", "outcome")):
        if dataflow.get(key):
            lines.extend(["", f"- **{label}:** {_text(dataflow[key], 'not recorded')}"])
    transformations = _strings(dataflow.get("transformations"))
    if transformations:
        lines.extend(["", "Transformations:", *_bullets(transformations, "None recorded.")])
    lines.extend(_code_evidence_lines(attack_path_code_evidence))
    lines.extend(["", "#### Reachability", "", reachability_summary])
    for label, key in (
        ("Attacker", "attacker"),
        ("Entry point", "entrypoint"),
        ("Outcome", "outcome"),
    ):
        if reachability.get(key):
            lines.extend(["", f"- **{label}:** {_text(reachability[key], 'not recorded')}"])
    preconditions = _strings(reachability.get("preconditions"))
    if preconditions:
        lines.extend(["", "Preconditions:", *_bullets(preconditions, "None recorded.")])
    lines.extend(
        [
            "",
            "#### Severity",
            "",
            f"**{severity['level'].capitalize()}** — {severity_rationale}",
            "",
            severity_change,
            "",
            "#### Remediation",
            "",
            _text(finding["remediation"], "No canonical remediation was recorded."),
        ]
    )
    if remediation_tests:
        lines.extend(["", "Tests:", *_bullets(remediation_tests, "No tests recorded.")])
    if preventive_controls:
        lines.extend(["", "Preventive controls:", *_bullets(preventive_controls, "None recorded.")])
    return lines


# This assembles many independent report sections in sequence; the branch count
# reflects the document shape, not tangled control flow, so the limit is waived.
def build_report_markdown(  # noqa: C901
    manifest: dict[str, Any], findings_document: dict[str, Any], coverage: dict[str, Any]
) -> str:
    """Render the canonical scan documents into the standard report markdown."""
    scan = manifest["scan"]
    target = scan["target"]
    scope = scan["scope"]
    threat_model = scan.get("threatModel") if isinstance(scan.get("threatModel"), dict) else {}
    findings = sorted(
        (
            finding
            for finding in findings_document["findings"]
            if finding["severity"]["level"] in REPORTABLE_SEVERITIES and _kind(finding) != "primitive"
        ),
        key=_finding_sort_key,
    )
    primitives = sorted(
        (finding for finding in findings_document["findings"] if _kind(finding) == "primitive"),
        key=_finding_sort_key,
    )
    by_id = {finding.get("findingId", ""): finding for finding in findings_document["findings"]}
    anchors = {finding.get("findingId", ""): f"finding-{number}" for number, finding in enumerate(findings, 1)}
    anchors.update(
        {primitive.get("findingId", ""): f"primitive-{number}" for number, primitive in enumerate(primitives, 1)}
    )
    include_paths = _strings(coverage.get("includePaths", scope.get("includePaths", [])))
    exclude_paths = _strings(coverage.get("excludePaths", scope.get("excludePaths", [])))
    limitations = _strings(scope.get("limitations"))
    explicit_exclusions = coverage.get("explicitExclusions", [])
    lines = [
        f"# Security Review: {_text(target['displayName'], 'Unknown target')}",
        "",
        "## Scope",
        "",
        _text(
            scope.get("summary"),
            "The scan reviewed the canonical include paths and exclusions listed below.",
        ),
        "",
        f"- Scan mode: {coverage['mode']}",
        *_target_scope_lines(target),
        f"- Inventory strategy: {coverage['inventoryStrategy']}",
        f"- Included paths: {', '.join(include_paths) or 'none'}",
        f"- Excluded paths: {', '.join(exclude_paths) or 'none'}",
        f"- Runtime or test status: {_text(scope.get('runtimeStatus'), 'not recorded')}",
    ]
    artifacts_reviewed = _strings(scope.get("artifactsReviewed"))
    if artifacts_reviewed:
        lines.extend(["- Artifacts reviewed: " + ", ".join(artifacts_reviewed)])
    context = _text(scope.get("context"), "")
    if context:
        lines.extend([f"- Scan context: {context}"])
    for exclusion in explicit_exclusions:
        if isinstance(exclusion, dict):
            limitations.append(
                f"Excluded {_text(exclusion.get('pattern'), 'unspecified')}: "
                f"{_text(exclusion.get('reason'), 'reason not recorded')}"
            )
    if limitations:
        lines.extend(["", "Limitations and exclusions:", *_bullets(limitations, "None recorded.")])
    lines.extend(
        [
            "",
            "### Scan Summary",
            "",
            "| Field | Value |",
            "| --- | --- |",
            f"| Reportable findings | {len(findings)} |",
            f"| Severity mix | {_severity_mix(findings)} |",
            f"| Confidence mix | {_confidence_mix(findings)} |",
            f"| Primitives | {len(primitives)} |",
            f"| Coverage | {coverage['completeness']} |",
            f"| Validation mode | {_cell(scope.get('validationMode', 'not recorded'))} |",
            "",
            "Canonical artifacts: `scan-manifest.json`, `findings.json`, and `coverage.json`. This report is a deterministic projection of those files.",
            "",
            "## Threat Model",
            "",
            _text(
                threat_model.get("summary"),
                "No explicit canonical threat-model summary was recorded.",
            ),
        ]
    )
    for heading, key, fallback in (
        ("Assets", "assets", "No assets were recorded."),
        ("Trust Boundaries", "trustBoundaries", "No trust boundaries were recorded."),
        (
            "Attacker Capabilities",
            "attackerCapabilities",
            "No attacker capabilities were recorded.",
        ),
        ("Security Objectives", "securityObjectives", "No security objectives were recorded."),
        ("Assumptions", "assumptions", "No assumptions were recorded."),
    ):
        values = _strings(threat_model.get(key))
        if values:
            lines.extend(["", f"### {heading}", "", *_bullets(values, fallback)])
    lines.extend(["", "## Findings", ""])
    if findings:
        lines.extend(["| Finding | Severity | Confidence |", "| --- | --- | --- |"])
        for number, finding in enumerate(findings, 1):
            lines.append(
                f"| [{_link_label(finding['title'], 'Untitled finding')}](#finding-{number}) | {finding['severity']['level']} | {finding['confidence']['level']} |"
            )
        lines.extend(
            [
                "",
                "### Confidence Scale",
                "",
                "| Label | Meaning |",
                "| --- | --- |",
                "| high | Direct evidence supports the finding with no material unresolved blocker. |",
                "| medium | Evidence supports a plausible issue, but material runtime or reachability proof remains. |",
                "| low | Evidence is incomplete and the item is retained only for explicit follow-up. |",
            ]
        )
        for number, finding in enumerate(findings, 1):
            lines.extend(["", *_finding_section(number, finding, anchors, by_id)])
    else:
        lines.extend(
            [
                "### No findings",
                "",
                "No reportable findings survived the canonical discovery, validation, and reportability gates.",
            ]
        )
    lines.extend(_primitives_block(primitives, findings_document["findings"], anchors))
    surfaces = coverage.get("surfaces", [])
    if surfaces:
        lines.extend(
            [
                "",
                "## Reviewed Surfaces",
                "",
                "| Surface | Risk Area | Outcome | Notes |",
                "| --- | --- | --- | --- |",
            ]
        )
        for surface in surfaces:
            if not isinstance(surface, dict):
                continue
            lines.append(
                "| "
                + " | ".join(
                    (
                        _cell(surface.get("label", surface.get("id"))),
                        _cell(surface.get("riskArea", "not recorded")),
                        _cell(DISPOSITION_LABELS.get(surface.get("disposition"), surface.get("disposition"))),
                        _surface_notes(surface),
                    )
                )
                + " |"
            )
    open_questions = coverage.get("openQuestions", [])
    questions = list(open_questions) if isinstance(open_questions, list) else []
    deferred = coverage.get("deferred", [])
    if isinstance(deferred, list):
        questions.extend(
            {
                "question": item.get("reason", "Deferred review requires follow-up."),
                "followUpPrompt": " ".join(
                    (
                        f"Review deferred unit {item.get('id', 'unknown')} and close its stated proof gap.",
                        f"Paths: {', '.join(item.get('paths', []))}." if item.get("paths") else "",
                        (f"Surfaces: {', '.join(item.get('surfaceIds', []))}." if item.get("surfaceIds") else ""),
                    )
                ).strip(),
            }
            for item in deferred
            if isinstance(item, dict)
        )
    if questions:
        lines.extend(["", "## Open Questions And Follow Up", ""])
        for question in questions:
            if not isinstance(question, dict):
                continue
            lines.append(f"- {_text(question.get('question'), 'Unspecified open question.')}")
            prompt = _text(question.get("followUpPrompt"), "")
            if prompt:
                lines.append(f"  - Follow-up prompt: {prompt}")
    return "\n".join(lines).rstrip() + "\n"


def generate_report_markdown(
    manifest: dict[str, Any],
    findings: dict[str, Any],
    coverage: dict[str, Any],
) -> bytes:
    """Render and validate the report, returning UTF-8 bytes."""
    markdown = build_report_markdown(manifest, findings, coverage)
    validator = _load_script("validate_report_format")
    errors = validator.validate_report(markdown)
    if errors:
        raise ReportProjectionError("generated report failed validation: " + "; ".join(errors))
    return markdown.encode("utf-8")


def main() -> int:
    """Run the report-projection CLI."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
