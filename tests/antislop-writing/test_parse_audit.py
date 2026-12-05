#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12,<3.15"
# dependencies = [
#   "pytest>=8.0",
#   "spacy>=3.8,<3.9",
#   "en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl",
# ]
# ///
"""Tests for the antislop-writing parse_audit.py reading-cost scanner."""

import importlib.util
import json
from pathlib import Path
import sys

import pytest

SCRIPT = Path(__file__).parents[2] / "skills" / "antislop-writing" / "scripts" / "parse_audit.py"


def _load_module():
    sys.dont_write_bytecode = True  # keep __pycache__ out of the skill directory
    spec = importlib.util.spec_from_file_location("parse_audit", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


pa = _load_module()


def _counts(sentence: str) -> tuple[int, int]:
    result = pa.analyze([sentence])
    return result["long_dependency"]["count"], result["reduced_relative"]["count"]


def test_reduced_object_relative_is_flagged():
    assert _counts("The bug the reviewer found broke the build.")[1] == 1


def test_relative_with_that_is_not_flagged():
    assert _counts("The bug that the reviewer found broke the build.")[1] == 0


def test_nested_relativizer_counts_as_present():
    assert _counts("The user whose token expired could not log in again.")[1] == 0


def test_long_subject_verb_gap_is_flagged():
    assert _counts("The report that the committee wrote about the budget last spring was late.")[0] == 1


def test_short_subject_verb_gap_is_not_flagged():
    assert _counts("The report was late.")[0] == 0


def _write_doc(tmp_path: Path) -> Path:
    doc = tmp_path / "sample.md"
    doc.write_text(
        "The bug the reviewer found broke the build. The report that the committee wrote about the budget "
        "last spring was late. The team shipped the patch on Friday.",
        encoding="utf-8",
    )
    return doc


def test_report_shows_rates_and_reference(tmp_path, capsys):
    doc = _write_doc(tmp_path)
    assert pa.main([str(doc)]) == 0
    out = capsys.readouterr().out
    assert "sample.md" in out
    assert "/100 sentences" in out
    assert f"baseline {pa.REFERENCE['reduced_relative_per_100_sentences']}/100" in out
    assert "reference (one signed human corpus" in out
    assert "The bug the reviewer found" in out


def test_json_output_parses(tmp_path, capsys):
    doc = _write_doc(tmp_path)
    assert pa.main([str(doc), "--json"]) == 0
    results = json.loads(capsys.readouterr().out)
    assert len(results) == 1
    result = results[0]
    assert result["sentences"] == 3
    assert result["reduced_relative"]["count"] == 1
    assert result["long_dependency"]["count"] == 1
    assert result["reference"] == pa.REFERENCE


def test_single_instance_does_not_flag_document(tmp_path, capsys):
    doc = _write_doc(tmp_path)
    pa.main([str(doc), "--json"])
    assert json.loads(capsys.readouterr().out)[0]["flags"] == []


def test_rates_well_above_baseline_flag_document(tmp_path, capsys):
    doc = tmp_path / "dense.md"
    doc.write_text(
        "The bug the reviewer found broke the build. We reverted the change the intern made yesterday. "
        "The library the team chose has no maintainers. The team shipped the patch on Friday.",
        encoding="utf-8",
    )
    pa.main([str(doc), "--json"])
    flags = json.loads(capsys.readouterr().out)[0]["flags"]
    assert any("reduced relatives" in flag for flag in flags)


if __name__ == "__main__":
    sys.exit(
        pytest.main([__file__, "-v", f"--rootdir={Path(__file__).parent}", f"--confcutdir={Path(__file__).parent}"])
    )
