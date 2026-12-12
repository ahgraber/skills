#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12,<3.15"
# dependencies = [
#   "pytest>=8",
# ]
# ///
"""Tests for primitives, chains, and judgments in the security-scan contract."""

import copy
import importlib.util
import json
from pathlib import Path
import shutil
import sys

import pytest

SKILL = Path(__file__).resolve().parents[2] / "skills" / "security-scan"
EXAMPLE = SKILL / "examples" / "completed-scan"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, SKILL / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


finalize = _load("finalize_scan_contract")

PRIMITIVE = {
    "kind": "primitive",
    "ruleId": "info-leak.internal-id",
    "identity": {"anchor": "order-id-in-error"},
    "title": "Error page shows another tenant's internal order id",
    "summary": "A failed lookup echoes the internal order id of the record it matched.",
    "severity": {"level": "low"},
    "confidence": {"level": "high", "rationale": "The error handler formats the id directly."},
    "taxonomy": {"category": "information-exposure", "cwe": ["CWE-209"]},
    "locations": [{"path": "src/errors.py", "startLine": 12}],
    "remediation": "Return a generic error without the matched id.",
    "provenance": {"source": "local_plugin"},
    "primitive": {
        "wouldNeed": "nothing beyond an account in any tenant",
        "wouldGive": "the internal id of another tenant's order",
    },
}

LINKED = {
    "ruleId": "authz.idor",
    "identity": {"anchor": "order-export-by-internal-id"},
    "title": "Order export trusts the internal id without a tenant check",
    "summary": "The export route loads any order by internal id.",
    "severity": {"level": "medium"},
    "confidence": {"level": "high", "rationale": "The handler skips the tenant filter."},
    "taxonomy": {"category": "authorization", "cwe": ["CWE-639"]},
    "locations": [{"path": "src/export.py", "startLine": 30}],
    "remediation": "Scope the export query to the caller's tenant.",
    "provenance": {"source": "local_plugin"},
    "kind": "primitive",
    "primitive": {
        "wouldNeed": "another tenant's internal order id, which is not guessable",
        "wouldGive": "a full export of that order",
    },
}

CHAIN = {
    "kind": "chain",
    "ruleId": "chain.cross-tenant-order-export",
    "identity": {"anchor": "error-id-then-export"},
    "title": "Any user can export another tenant's orders",
    "summary": "The id leaked by the error page is the input the export route needs.",
    "severity": {"level": "high"},
    "confidence": {"level": "high", "rationale": "Each link was read at its line."},
    "taxonomy": {"category": "authorization", "cwe": ["CWE-639"]},
    "locations": [{"path": "src/export.py", "startLine": 30}],
    "remediation": "Add the tenant filter to the export query.",
    "provenance": {"source": "local_plugin"},
    "chain": {
        "links": [
            {"ruleId": "info-leak.internal-id", "anchor": "order-id-in-error"},
            {"ruleId": "authz.idor", "anchor": "order-export-by-internal-id"},
        ],
        "breakAt": {"ruleId": "authz.idor", "anchor": "order-export-by-internal-id"},
    },
    "judgment": {"run": "not_runnable", "challenge": "upheld", "strength": "strong"},
}


def _scan_dir(tmp_path: Path, extra: list[dict]) -> Path:
    """Copy the example scan, unseal it, and append findings."""
    scan_dir = tmp_path / "scan"
    shutil.copytree(EXAMPLE, scan_dir)
    manifest = json.loads((scan_dir / "scan-manifest.json").read_text())
    manifest["scan"].pop("artifacts", None)
    manifest["scan"].pop("sealedAt", None)
    (scan_dir / "scan-manifest.json").write_text(json.dumps(manifest))
    findings = json.loads((scan_dir / "findings.json").read_text())
    findings["findings"].extend(copy.deepcopy(extra))
    (scan_dir / "findings.json").write_text(json.dumps(findings))
    return scan_dir


def _finalize(scan_dir: Path):
    return finalize.finalize_scan(scan_dir)


def test_a_chain_resolves_its_links_to_finding_ids(tmp_path: Path):
    _, findings, _ = _finalize(_scan_dir(tmp_path, [PRIMITIVE, LINKED, CHAIN]))
    by_anchor = {f["identity"]["anchor"]: f for f in findings["findings"]}
    chain = by_anchor["error-id-then-export"]["chain"]
    assert [link["findingId"] for link in chain["links"]] == [
        by_anchor["order-id-in-error"]["findingId"],
        by_anchor["order-export-by-internal-id"]["findingId"],
    ]
    assert chain["breakAt"]["findingId"] == by_anchor["order-export-by-internal-id"]["findingId"]


def test_the_report_lists_primitives_apart_and_links_each_chain(tmp_path: Path):
    scan_dir = _scan_dir(tmp_path, [PRIMITIVE, LINKED, CHAIN])
    _finalize(scan_dir)
    report = (scan_dir / "report.md").read_text()
    findings_part, primitives_part = report.split("## Primitives", 1)
    assert "### [" in findings_part
    assert "Any user can export another tenant's orders" in findings_part
    assert "#### Chain" in findings_part
    assert (
        "Simplest fix to break this chain: remediate Order export trusts the internal id without a tenant check."
        in findings_part
    )
    assert "Primitive P" in primitives_part
    assert "**Needs:** nothing beyond an account in any tenant" in primitives_part
    assert "Any user can export another tenant's orders" in primitives_part
    assert "### [" not in primitives_part.split("## Reviewed Surfaces")[0]
    assert "Run: not runnable. Challenger: upheld (strong evidence)." in findings_part
    assert "| Primitives | 2 |" in report


def test_finalizing_a_sealed_chain_again_is_stable(tmp_path: Path):
    scan_dir = _scan_dir(tmp_path, [PRIMITIVE, LINKED, CHAIN])
    _, first, _ = _finalize(scan_dir)
    _, second, _ = _finalize(scan_dir)
    assert first == second


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda c: c["chain"]["links"].pop(), "at least two links"),
        (
            lambda c: c["chain"]["links"].__setitem__(1, {"ruleId": "authz.idor", "anchor": "no-such-finding"}),
            "names no finding",
        ),
        (
            lambda c: c["chain"].__setitem__(
                "breakAt",
                {"ruleId": "path-traversal.archive-extraction", "anchor": "archive-entry-write-without-containment"},
            ),
            "must name one of the chain's links",
        ),
        (
            lambda c: c["chain"]["links"].__setitem__(1, dict(c["chain"]["links"][0])),
            "names this finding twice",
        ),
    ],
)
def test_a_malformed_chain_is_refused(tmp_path: Path, change, message):
    chain = copy.deepcopy(CHAIN)
    change(chain)
    with pytest.raises(finalize.ContractError, match=message):
        _finalize(_scan_dir(tmp_path, [PRIMITIVE, LINKED, chain]))


def test_a_chain_without_a_primitive_is_refused(tmp_path: Path):
    linked = {k: v for k, v in LINKED.items() if k not in {"kind", "primitive"}}
    primitive = {k: v for k, v in PRIMITIVE.items() if k not in {"kind", "primitive"}}
    with pytest.raises(finalize.ContractError, match="at least one primitive"):
        _finalize(_scan_dir(tmp_path, [primitive, linked, CHAIN]))


def test_a_primitive_must_say_what_it_needs_and_gives(tmp_path: Path):
    primitive = copy.deepcopy(PRIMITIVE)
    del primitive["primitive"]["wouldGive"]
    with pytest.raises(finalize.ContractError, match="wouldGive"):
        _finalize(_scan_dir(tmp_path, [primitive]))


def test_a_disputed_finding_carries_the_argument(tmp_path: Path):
    linked = {k: v for k, v in LINKED.items() if k not in {"kind", "primitive"}}
    linked["judgment"] = {"challenge": "disputed"}
    with pytest.raises(finalize.ContractError, match="disputed finding needs the challenger's argument"):
        _finalize(_scan_dir(tmp_path, [linked]))


def test_a_scan_without_new_fields_still_finalizes(tmp_path: Path):
    scan_dir = _scan_dir(tmp_path, [])
    _finalize(scan_dir)
    report = (scan_dir / "report.md").read_text()
    assert "## Primitives" not in report
    assert "| Primitives | 0 |" in report


if __name__ == "__main__":
    _here = str(Path(__file__).resolve().parent)
    raise SystemExit(
        pytest.main(
            [str(Path(__file__).resolve()), "-v", "-p", "no:cacheprovider", "--rootdir", _here, "--confcutdir", _here]
        )
    )
