# Python Testing Practices

This reference extends the language-agnostic foundations in the `writing-tests` skill (AAA structure, naming, test-doubles taxonomy, portfolio strategy, write-site and derived-pair coverage patterns, tests that cannot fail) with Python-specific practice.
The same file ships in both the `python` and `writing-tests` skills.

## `unittest.mock` discipline

**The naming is misleading.**
`Mock` and `MagicMock` behave as Stubs by default — configured via `return_value` or `side_effect`, they return canned values and do not self-verify.
They become Mocks (behavior verification) only when you call `.assert_called_with()` / `.assert_called_once_with()`.
Prefer asserting on observable output instead.

**Use `create_autospec()` or `autospec=True`.**
A plain `Mock()` accepts any arguments silently.
`create_autospec(SomeClass)` enforces the real method signatures: a call-site mismatch fails the test immediately rather than hiding a `TypeError` until production.

**Patch at the import location used by the module under test**, not at the original definition site:

```python
# Wrong: patches the definition; callers in other modules are unaffected
patch("requests.post", ...)

# Right: patches where your module imported it
patch("mymodule.client.requests.post", ...)
```

**Choose the lightest tool.**
Prefer `monkeypatch` for simple env/attribute patching and `unittest.mock` for call assertions or complex behavior.
Use `pytest-mock`'s `mocker` fixture when the project already depends on it (it handles teardown via the fixture lifecycle), but do not add the dependency solely for ergonomics.

**Prefer fakes to deep mock chains.**
An in-memory implementation (`FakeRepo`, a `dict`-backed store) replaces a multi-level `Mock()` chain.
Chains that mirror the production call graph are brittle and a sign that I/O has not been decoupled from logic.

## Pytest structure

- Prefer plain test functions over class wrappers unless grouping adds clear value.
- Mirror source modules for unit tests; organize integration tests by scenario or contract.
- Keep fixture scope as narrow as practical (`function` by default); prefer explicit fixture dependencies over hidden `autouse` fixtures.
- Use `pytest.mark.parametrize` for input matrices, with readable `id` values for complex cases.

## False-green patterns

These pytest and `unittest` forms pass whatever the code does.
They are the Python shapes of the questions in the `writing-tests` skill's "Tests That Cannot Fail" section.

- An `assert` inside `try` whose `except` catches `AssertionError` or `Exception` discards the failure.
  Use `pytest.raises` for an expected exception.
- A `pytest.raises` block that holds more than the call under test can pass because an earlier line raised.
  A `pytest.warns` block can pass in the same way because an earlier line emitted the warning.
  Keep only the target call inside the block, and check the message with `match=` or the captured `excinfo` when the exception type is broad.
- `@pytest.mark.xfail` without `strict=True` accepts an unexpected pass.
  Set `xfail_strict = true` in the pytest config.
- A test the runner does not collect is not counted: a `Test*` class with `__init__`, or a second test function with the same name in one module, which replaces the first.
- A test that returns a comparison, or states it as a bare expression, asserts nothing.
- `mock.assert_called_once` without parentheses reads an attribute and checks nothing.
- `capsys.readouterr()` or `caplog` output that no assertion reads has no effect on the result.
- An assertion on a coroutine that was never awaited checks an object that is always truthy.
- Running under `python -O` or with `PYTHONOPTIMIZE` set removes the `assert` statements that pytest does not rewrite: asserts in helper modules outside pytest's rewrite list, every assert under `--assert=plain`, and every assert in tests run by the `unittest` runner.
  pytest rewrites the asserts in test modules and `conftest.py`, so those still run.

### Scanner

`scripts/run_falsegreen.py`, shipped in both the `python` and `writing-tests` skills, runs the [falsegreen](https://github.com/vinicq/falsegreen) scanner through `uvx`.
falsegreen parses test files and never imports or runs them.
Run it from the target project's root, passing the script by its full path:

```sh
uv run <path-to-skill>/scripts/run_falsegreen.py --summary tests/
uv run <path-to-skill>/scripts/run_falsegreen.py --config-audit
```

The first form scans test files.
`--summary` prints the number of files scanned to stderr; read it, because a mistyped path scans 0 files and reports a clean result.
A file with a syntax error is counted as scanned and also reports clean, so run the suite as well.
The second form reads the pytest and coverage config for settings that weaken the suite: warnings that are not raised as errors, no coverage gate, or `-x` in `addopts`, which stops the run at the first failure and hides the rest.
When the project has no pytest config at all, it reports nothing, although none of those protections is set.
Every argument goes to falsegreen unchanged; `--help` lists them.

Exit codes: 0 no findings, 10 low-confidence findings only, 20 at least one high-confidence finding.
127 means `uvx` is not on PATH, and any other code means the scan did not run, for example a bad argument or no network on a cold cache.
Treat a high-confidence finding as a defect to fix.
Treat a low-confidence finding as a question for review: it may have a legitimate intent, such as a truthiness check on a boolean predicate or a deliberate characterization test.
The scanner finds structural patterns only, so a clean result does not show that the oracles are independent or that the test exercises the real unit.

## Test docstrings

Document the contract under test, not the mechanics.
Use the shortest form that captures contract, error path, and the implication of a regression:

- `Validates: <rule or invariant>`
- `Error path: <trigger> -> <expected handling/outcome>`
- `Implication: <what breaks or becomes risky if this regresses>`

```python
def test_retry_budget_exhaustion_marks_job_failed(job_runner):
    """Validates: retries stop at configured budget and state becomes terminal.
    Error path: transient dependency failures exceed retry budget -> permanent failed state.
    Implication: prevents silent infinite retries and queue starvation under outages."""
```

## Async testing

- Use `pytest-asyncio` when the project uses asyncio; set `asyncio_mode` explicitly in project config (`strict` or `auto`) and follow project convention.
- Test timeout and cancellation paths explicitly; for long-running async work, assert cleanup and terminal state, not just the raised exception type.
- Avoid sleep-based assertions for scheduling-sensitive behavior; use explicit coordination points.
- Run `pyleak` diagnostics on representative async integration tests when a change affects task lifecycle, deadlines, cancellation, or worker orchestration.
  Treat `pyleak` as dev/test tooling, not a runtime dependency.
- Assert that no tasks or threads remain leaked at test completion.

## Dependency audits

For dependency or lockfile changes, run the supply-chain audit scripts shipped in the `python` skill's `scripts/`.
Run from the target project's root, passing each script by its full path:

```sh
uv run pytest <path-to-python-skill>/scripts/test_uv_security_audit.py <path-to-python-skill>/scripts/test_pypi_security_audit.py -v
```

`test_uv_security_audit.py` uses `uv audit` against the lockfile and is preferred; `test_pypi_security_audit.py` is the pip-audit fallback and auto-skips when uv audit can run.
Both scripts probe `uv audit --help` rather than parsing a version, so a uv build too old for the audit command (or for its JSON output) falls through to pip-audit instead of failing.
Both warn (not fail) on findings, so read the warnings.

## Multi-version testing

For test matrices across Python versions (nox + uv configuration, CI patterns, dependency-matrix parametrization), see `references/multi-python-testing.md` in the `python` skill.
