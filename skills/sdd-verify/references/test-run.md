---
name: test-run
description: Run-directory naming and the failing-suite override for sdd-verify Phase 2. Loaded by SKILL.md Phase 2.
---

# Test Run

## 1. Run directory

The run id is `<YYYY-MM-DD-HHMMSS>-<short HEAD SHA>`, with `-dirty` appended when the working tree holds a change to the code or the specs since `HEAD` (`references/sdd-change-formats.md` § 7), so each report keeps the log it cites and names the code it checked.
Outside a git work tree, use `<YYYY-MM-DD-HHMMSS>-no-git`.
A `-dirty` run is advisory: the tests ran on uncommitted code that the scope check does not read, so the run reports as usual but cannot clear the change for sync.
Commit and run verify again for a result `sdd-sync` accepts.
`.verify/` is run scratch; whether git tracks it is the user's choice.
Before creating the run directory, run `scripts/check_verify_ignored.py <specs-root>`.
When it reports `first_run` (no rule ignores `.verify/`, and no `.verify/` exists under the specs root), ask the user once whether to keep verification runs out of git by adding `.verify/` to `<specs-root>/.gitignore`.
On yes, run it again with `--add`.
On no, create the directory without a rule; later runs see that `.verify/` exists and do not ask again.
When it reports that the specs root is not inside a git work tree, skip the question and create the run directory.

## 2. Failing-suite override

If the user explicitly says they already know about the failing suite and wants to proceed anyway, continue only in a **failing-suite override** mode:

- Keep every test failure at its original severity in the report.
- Record that the remaining phases are diagnostic only, not a clean verification pass.
- Record the exception per `references/sdd-change-formats.md` before the parallel-subagent gate, so the gate reads a recorded override, and ensure `tasks.md` contains an unchecked remediation task.
- Never conclude "all applicable dimensions verified" or otherwise present the run as fully passing.
- The parallel-subagent gate step handles whether subagent dispatch is allowed under override; do not decide that here.
