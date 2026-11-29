#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12,<3.15"
# dependencies = [
#   "pytest>=8",
# ]
# ///
"""Guard: every SKILL.md body fits in the 24,000 bytes Antigravity loads.

Antigravity reads only the first 24,000 bytes of a SKILL.md body, the text after the
frontmatter, and drops the rest without telling the user. `agy plugin validate` reports
a longer body as a warning. Move detail into `references/` to stay under the limit.
"""

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SKILLS = REPO / "skills"
LIMIT = 24_000


def _skill_files() -> list[Path]:
    return sorted(SKILLS.glob("*/SKILL.md"))


def _body_bytes(path: Path) -> int:
    _, _, body = path.read_bytes().split(b"---", 2)
    return len(body.lstrip(b"\n"))


def test_skills_are_found():
    assert _skill_files(), f"no SKILL.md files under {SKILLS}"


@pytest.mark.parametrize("path", _skill_files(), ids=lambda p: p.parent.name)
def test_body_fits_the_antigravity_limit(path: Path):
    size = _body_bytes(path)
    assert size <= LIMIT, f"{path.parent.name}: SKILL.md body is {size} bytes; Antigravity loads only {LIMIT}"


if __name__ == "__main__":
    here = str(Path(__file__).parent)
    raise SystemExit(pytest.main([__file__, "-q", "--rootdir", here, "--confcutdir", here]))
