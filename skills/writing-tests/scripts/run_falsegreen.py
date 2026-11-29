#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12,<3.15"
# dependencies = []
# ///
"""Run the falsegreen scanner on Python test files through `uvx`.

    uv run run_falsegreen.py [falsegreen arguments...]

falsegreen (https://github.com/vinicq/falsegreen, MIT) parses pytest and
unittest files and reports tests that stay green when the code under test is
wrong. It reads the files and never imports or runs them. Every argument is
passed to falsegreen unchanged; `--help` lists them.

`uvx` uses a cached falsegreen when one meets the minimum version, so a run
needs the network only when the cache is empty or too old. The minimum is the
first release with the options the skill documents (`--summary`,
`--config-audit`).

Exit codes 0, 10, and 20 are falsegreen's: no findings, low-confidence
findings only, at least one high-confidence finding. Exit 127 means `uvx` is
not on PATH, and 130 means the run was interrupted. Any other code means the
scan did not run, for example a bad argument or no network on a cold cache.
"""

from __future__ import annotations

import shutil
import subprocess
import sys

FALSEGREEN_REQUIREMENT = "falsegreen>=0.9.2"
UVX_MISSING_EXIT = 127
INTERRUPTED_EXIT = 130


def build_command(uvx: str, args: list[str]) -> list[str]:
    """Return the `uvx` command line that runs falsegreen with `args`."""
    return [uvx, FALSEGREEN_REQUIREMENT, *args]


def main(argv: list[str]) -> int:
    """Run falsegreen with `argv` and return its exit code."""
    uvx = shutil.which("uvx")
    if uvx is None:
        print("run_falsegreen: uvx not found on PATH; install uv (it provides uvx).", file=sys.stderr)
        return UVX_MISSING_EXIT
    try:
        return subprocess.run(build_command(uvx, argv), check=False).returncode  # noqa: S603
    except KeyboardInterrupt:
        return INTERRUPTED_EXIT


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
