#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12,<3.15"
# dependencies = [
#   "pytest>=8.0.0",
# ]
# ///
"""Behavior tests for the writing-tests skill's falsegreen runner.

The end-to-end tests run the scanner through `uvx`, so they need `uvx` on PATH
and network access to PyPI on a cold cache.

Run: uv run tests/writing-tests/test_run_falsegreen.py
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

_SCRIPT = Path(__file__).resolve().parents[2] / "skills" / "writing-tests" / "scripts" / "run_falsegreen.py"
_spec = importlib.util.spec_from_file_location("run_falsegreen", _SCRIPT)
assert _spec is not None
assert _spec.loader is not None
runner = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = runner
_spec.loader.exec_module(runner)

needs_uvx = pytest.mark.skipif(shutil.which("uvx") is None, reason="uvx not on PATH")


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603
        [sys.executable, str(_SCRIPT), *args], capture_output=True, text=True, check=False
    )


def test_build_command__requires_minimum_version_and_passes_args_unchanged():
    command = runner.build_command("uvx", ["tests/", "--format", "json"])

    assert command == ["uvx", "falsegreen>=0.9.2", "tests/", "--format", "json"]


def test_main__uvx_missing__returns_127_with_message(monkeypatch, capsys):
    monkeypatch.setattr(runner.shutil, "which", lambda _name: None)

    code = runner.main(["tests/"])

    assert code == 127
    assert "uvx not found" in capsys.readouterr().err


def test_main__interrupted__returns_130(monkeypatch):
    def interrupt(*_args, **_kwargs):
        raise KeyboardInterrupt

    monkeypatch.setattr(runner.shutil, "which", lambda _name: "/usr/bin/uvx")
    monkeypatch.setattr(runner.subprocess, "run", interrupt)

    assert runner.main(["tests/"]) == 130


@needs_uvx
def test_script__always_true_assert__exits_20(tmp_path):
    (tmp_path / "test_demo.py").write_text("def test_add():\n    result = 2 + 3\n    assert True\n")

    result = _run(str(tmp_path))

    assert result.returncode == 20, result.stdout + result.stderr
    assert "C5" in result.stdout


@needs_uvx
def test_script__truthiness_only_assert__exits_10(tmp_path):
    (tmp_path / "test_demo.py").write_text("def test_add():\n    result = 2 + 3\n    assert result\n")

    result = _run(str(tmp_path))

    assert result.returncode == 10, result.stdout + result.stderr
    assert "C6" in result.stdout


@needs_uvx
def test_script__test_that_checks_its_result__exits_0(tmp_path):
    (tmp_path / "test_demo.py").write_text("def test_add():\n    assert 2 + 3 == 5\n")

    result = _run(str(tmp_path))

    assert result.returncode == 0, result.stdout + result.stderr


if __name__ == "__main__":
    here = str(Path(__file__).parent)
    raise SystemExit(pytest.main([__file__, "-q", "--rootdir", here, "--confcutdir", here]))
