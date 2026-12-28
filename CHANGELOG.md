# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [4.3.0] - 2026-12-27

### Breaking Changes

- `research` plugin — in Codex and Antigravity, the Jina MCP server now needs a Jina API key in the `JINA_API_KEY` environment variable. Codex does not start the Jina server when the variable is unset. Antigravity runs the server through `npx mcp-remote`, which needs Node.js; without the variable, Jina rejects every tool call, page reads included. To keep Jina, install Node.js for Antigravity and set `JINA_API_KEY` before starting Codex or `agy`. Jina's search tools need the key in every harness. See [the plugin install guide](docs/install/plugins.md#the-jina-mcp-server-and-its-api-key).

### Changed

- `research` plugin — in Claude Code and Copilot, the Jina MCP server reads its API key from `JINA_API_KEY`. In Claude Code, the variable takes precedence over the plugin's `jina_api_key` setting, which still applies when the variable is unset.

## [4.2.1] - 2026-12-13

### Changed

- `deep-research`, `mcp-research` — search queries must not presuppose the answer, because a query that contains a guess returns sources that confirm it ([search smuggling](https://www.danshapiro.com/blog/2026/12/search-smuggling/)). `deep-research` records the query behind each finding and re-searches with a neutral query when a claim depends on a query that presupposed it.

## [4.2.0] - 2026-12-10

### Added

- `agent-bridge` — an `antigravity` adapter drives the Google Antigravity CLI (`agy`). `spawn --agent antigravity --prompt "..."` opens the session with its first prompt and keeps the TUI running. The spawn refuses `--dangerously-skip-permissions` in each spelling `agy` accepts, such as `-dangerously-skip-permissions` and `--dangerously-skip-permissions=true`, and inline `--settings` JSON that sets `"toolPermission": "always-proceed"`. It marks the posture `OVERRIDDEN` for any other `--settings` value and for `--remote-agent`, whose remote permissions default to running every command without asking.
- `security-scan`, `security-deep-scan` — chaining. Real weaknesses that an attacker cannot exploit alone because they require another defect, a privilege, a network position, or another unmet precondition are now retained as `primitive` entries with what they need and what they grant, instead of being dropped as `ignore`. Low-impact outputs that another weakness could use as input (such as an identifier, token, path, version, or timing signal) are retained the same way. A chaining phase then joins primitives and reportable findings, verifying every link at a `file:line`, and reports each chain as one finding rated by its combined outcome and placed at the link where a fix breaks the chain most simply. The report lists primitives in a dedicated section alongside any chains that use them. `findings.json` gains optional `kind`, `primitive`, `chain`, and `judgment` fields, and finalization rejects any chain whose links reference a nonexistent finding, repeat a finding, do not include a primitive, or set `breakAt` to a link outside the chain. Scans written before this version still finalize.
- `security-deep-scan` — hunters. For each failure mode with a confirmed or upheld finding, a hunter states the broken security rule, enumerates every applicable site in the scan scope, and checks whether each site enforces the rule, violates it, or was not checked. Any new claims that a hunter reports go through judging like any other candidate.

### Changed

- `agent-bridge` — `spawn --agent claude` refuses inline `--settings` JSON that sets `permissions.defaultMode` to `bypassPermissions` or `dontAsk`, as it already refused `--permission-mode` with those values. A settings file path still runs, with the posture marked `OVERRIDDEN`.
- Plugins — in Antigravity, each plugin shows a display name, such as "Spec-Driven Development" for `sdd`, and two starter prompts on its detail page. Its logo now sits outside a dot-folder, so all nine plugins pass `agy plugin validate --strict`, which Google's Marketplace requires. Claude Code, Codex, and Copilot are unchanged.
- `security-scan`, `security-deep-scan` — findings are judged by roles independent of the worker that discovered them, as in `code-review`. Each candidate states a distinguishing attacker input, the expected secure behavior with its source, and its failure mode. A consolidator groups duplicates and assigns failure modes. Validation executes each candidate that has an input and records `confirmed`, `refuted`, or `not_runnable` strictly from captured run output. A challenger argues against every candidate that a run did not settle, and the user rules on disputed critical and high candidates before attack-path analysis. Refuted candidates are recorded in coverage as rejected with their reason. Discovery also reviews each file in two passes: one traces attacker input through existing code, and one checks each entry point and sensitive operation for missing controls. Deep scans cost more than before because the post-discovery phases add challengers and hunters.

## [4.1.2] - 2026-12-05

### Changed

- `writing-tests`, `formal-verification` — suggest [Ephyra](https://github.com/datadog-labs/ephyra) for agent-driven property-based testing. A coding agent writes the generator and rewrites it to reach code that the generated inputs have not run. The harness is a Rust crate, and the code under test can be in any language. `formal-verification` suggests it when the code cannot be reshaped for proof.

## [4.1.1] - 2026-12-05

### Added

- `antislop-writing` — for a draft of 500 words or more, the audit dispatches two subagents in parallel: a tells lens that checks the draft against the catalog of tells and reports overclaims first, and a reader lens that reads it as the intended reader and reports where that reader gets lost or cannot act. Both report without editing, and the main agent does the rewriting. A new optional `scripts/parse_audit.py` parses the draft with spaCy and flags long subject-verb gaps and reduced relative clauses at rates well above a signed human corpus. Its first run downloads about 220 MB; when the agent cannot run it, the agent's report opens with the skip and the command that fills the cache.

### Changed

- `antislop-writing` — the skill is reorganized into a six-step workflow (outline as claims, an optional sample, writing each section from its facts, audit, rewrite from the findings, mechanics) and thirteen drafting rules. Sentence length now follows the thought: Simplified Technical English governs only the sentences of a numbered step, so explanation is no longer pushed toward short, even sentences. New rules cover headings that must make sense read alone, the exact term the reader meets in the tool's output over a plain paraphrase, and claims stated no wider than their evidence. The technical register asks for coherent output excerpts that trim only noise, how-to guides that open with the reader's problem and its cost, and definitions placed where the reader first needs them. The catalog of tells adds the negated noun ("reports nothing" for "does not report anything").
- `antislop-writing` — `prose_audit.py` flags a document whose sentence lengths barely vary (standard deviation under 6 words over 15 or more sentences), excludes fenced code nested in list items from the prose it measures, and tells the writer to rank the facts in a sentence that joins three with "and" instead of splitting it.
- `sdd`, `sdd-apply`: clarify that edits to `Serves:` and `> Previously:` lines require user approval as requirement changes.

## [4.1.0] - 2026-11-29

### Added

- `writing-tests`, `python` — review tests for false greens, tests that stay green when the code is wrong. `writing-tests` gives five questions to ask in order, requires the expected value to come from a spec, a documented contract, or a value worked out by hand instead of the code's current output, and checks that a test or repair fails against code broken on purpose. The shared Python testing reference lists the pytest forms that pass whatever the code does, and both skills ship `scripts/run_falsegreen.py`, which runs the [falsegreen](https://github.com/vinicq/falsegreen) scanner through `uvx`.
- Plugins — the nine plugins install in Google Antigravity. Antigravity cannot add this repository as a marketplace, so `agy plugin install` takes a plugin's folder URL on GitHub, or the repository URL to install all nine; running it again updates. Each plugin loads in Antigravity's own format, so `research` registers the Jina MCP server, which Antigravity drops when it converts a Claude Code plugin. Jina runs without an API key there, and `core` is installed by hand as in Codex and Copilot. See `docs/install/plugins.md`.

### Changed

- `sdd-verify` — the orchestrator and its subagents apply the contract and coverage checks from one shared reference, so a single-agent run also skips the contract check for a waived requirement and reads each cited test's assertions, not only its name. A failing-suite override is recorded before the parallel-subagent gate, so the gate sees it. After an override run, the `code-review` offer says that the suite fails, so `code-review` will not start unless the user decides to review anyway.

### Fixed

- `sdd-verify`, `security-deep-scan` — the full instructions load in Antigravity, which reads only the first 24,000 bytes of a `SKILL.md` body. Detail used at a single step now lives in `references/`, and the skill reads it at that step.
- `security-deep-scan` — the discovery worker brief names each phase reference by its full path in the installed skill, so a worker that starts with a fresh context can open the files it is told to follow.

## [4.0.1] - 2026-11-20

### Added

- Plugins — each plugin has a README that lists its skills, gives its install commands for Claude Code, Codex, and Copilot, and describes its MCP servers and settings, and each plugin has a listing icon. `research` links Jina's privacy policy from its README and manifest.

### Fixed

- `agent-bridge` — the description has no angle brackets, so claude.ai no longer reports it as containing XML tags or strips the brackets from its trigger examples.

## [4.0.0] - 2026-11-20

### Added

- Plugins — the skills install as nine plugins from one marketplace in Claude Code, Codex, and GitHub Copilot (CLI and VS Code): `core`, `sdd`, `code`, `python`, `security`, `thinking`, `writing`, `research`, and `harness`. Each skill except `strudel` is in exactly one plugin. `core` holds the skills the others call on; Claude Code installs it as a dependency, and Codex and Copilot users install it themselves. `research` also registers the Jina MCP server. A plugin's version follows the `skills-v` release tags, so installed plugins update at each release. `npx skills` remains the default install path; see the README.
- `jj` — a skill for repositories that use Jujutsu colocated with git. The agent records one described change per logical step and uses the user's jj aliases. It never pushes, rewrites a pushed change, or edits the human's changes. At one approval gate at finalize it runs the repo's hooks (jj runs none), presents the stack, and signs the agent's changes with an agent key when one is configured. A teach mode, turned on in the session or by a `jj: teach` line in the project instructions, ends each turn with the jj commands run, why, and their git analogues.

### Changed

- `antislop-writing` — flags compressed prose that leaves the reader to unpack it: noun stacks, nouns used as verbs, things given a person's verb, a dropped "that" before a long clause, and a subject far from its verb. The fix restores the small words, so "lean" no longer means cutting them. The guidance follows Clark, Martin & Mahowald (2026), arXiv:2610.29162.

- `sdd-verify`, `sdd-propose` — `sdd-verify` checks only whether the evidence covers each claim; instead of hunting for defects it offers `code-review`, which receives the specs and the under-tested requirements, and `security-scan` for security-boundary changes. Universal claims tested only by examples get a WARNING, and `sdd-propose` plans a property-based or differential test for them. Narrowing a requirement must state the behavior it gives up.

- `code-review` — reviews are quick, standard, or deep, and the user picks one. Standard, the default, runs the quality, security, and spec lenses and a test adversary, then a challenger, in about seven subagent dispatches. Deep adds a per-branch list of domain features and hunts variants of each confirmed defect, for at most two rounds. A review can be resumed in a new session, the user rules only on disputed findings of critical or high priority, and a skipped check makes merge readiness unverified.

- `receiving-feedback` — treats review items as a sample: for each accepted item, the agent fixes the cause and searches the artifact and its neighbors for other instances of the same class.

- `sdd-propose` — completes an existing change that is missing artifacts, such as one from `sdd-derive`, `sdd-translate`, or a stubbed proposal. It keeps what the change has, asks only what its artifacts leave open, and writes the missing sections and files.

- `formal-verification` — covers Aeon, a research language whose refinement types Z3 checks, as a code verifier, and points users who cannot rewrite code for proof toward refinement-type checkers for existing languages. Records go in `.formal/<effort>/` instead of `.verify/<effort>/`, which `sdd-verify` uses for scratch; existing efforts keep their recorded directory.

- `sdd-verify`, `sdd-sync`, `sdd-archive` — each verify run keeps its log and report in `.verify/<run-id>/` and re-checks the previous run's blocking findings. `sdd-sync` accepts the newest report only from a run on committed code, and only while the code and specs are unchanged since that run, and a run that stops on a failing suite still writes its report. On the first run, `sdd-verify` asks whether git should ignore `.verify/`, which now moves with the change into the archive.

- `code-review`, `receiving-feedback`, `formal-verification` — before recommending a fix, the agent shows that it removes the defect (a run, a replayed input, or a trace through the code) and traces what the change touches next. A recommendation it could not check is labeled unchecked. In `code-review` this covers the suggested change of every blocking finding. In `formal-verification`, a fix counts only after a full re-run in which the counterexample no longer reproduces and every property that passed before still passes.

- `commit-message` — in a Jujutsu repository it drafts from the jj change itself, one message per change in a stack, ready for `jj describe --stdin`. jj has no staging area, so the staged-changes workflow found nothing to draft from there.

- `mcp-research` — uses any docs, web-search, or page-reader server the agent has, naming Context7, Exa, Jina, Perplexity, Tavily, and Brave Search as examples, and does not prefer a server bundled with a plugin over one the user installed.

### Removed

- `sdd`, `sdd-sync`, `sdd-translate` — the `.specs/schemas/.schema-sources.yaml` manifest. No step read it, and `schema-config.yaml` and git history hold its contents. Existing manifests can be deleted.

### Fixed

- `sdd`, `sdd-sync`, `sdd-verify` — a `<!-- modified-removes: ... -->` marker can name a baseline scenario whose name contains `,` or `;`. When the whole marker names one scenario, it removes only that scenario; otherwise it is read as a `,`/`;`-separated list as before. Such a name needs its own marker. The rule that scenario names avoid commas and semicolons is gone.
- `sdd-derive` — validation checks each spec against the run's output type, so a derive that writes a change directory passes it. Derive then checks the specs where it wrote them, which fails a spec written to the wrong tree.
- `sdd-sync`, `sdd-propose`, `sdd-translate` — the spec format check is told which format each skill wrote, so a synced baseline that still holds an ADDED section fails it.
- `sdd-verify` — on the parallel path, subagents are dispatched after the schema snapshot and the write-site enumeration, and each one receives its write-sites, so the write-site coverage check runs.
- `sdd` — the spec format check fails a requirement placed outside `## Requirements` or a delta section, and a requirement whose own statement has no RFC 2119 keyword; REMOVED entries are exempt. Before, one keyword anywhere in the file passed every requirement.
- `sdd-sync` — the stale-copy guard continues when the change's MODIFIED block already contains a later baseline edit, so a change rebased onto another change's sync can sync. A new capability is built from ADDED requirements only; MODIFIED, REMOVED, or RENAMED entries against a missing baseline stop sync.
- `sdd-verify` — with no schema config, verify warns when schema snapshots exist instead of skipping silently. MUST is handled as SHALL.
- `sdd-verify` — a recorded rebase onto another change's synced text no longer reads as an unapproved requirement change.
- `code-review`, `simplify` — a worktree review packet includes untracked files, and no packet includes the run files `sdd-verify` keeps in a change's `.verify/` directory.
- `sdd-archive` — a recorded override's follow-up task no longer counts as incomplete.

## [3.6.0] - 2026-10-20

### Changed

- `grill-me` — questions are open by default; the agent presents the decision space, with each choice's implications traced to the second and third order, only when the user does not know it or asks. On decisions that constrain others, the agent forms its view before asking and reveals it only after the user answers, opening its reply with an explicit verdict and that prior view instead of agreeing by default. A disagreement or a conflict with a settled decision ends the reply until the user resolves it. Answers about the user's own needs or taste get no verdict.
- `code-review`, `simplify`, `refactor` — findings are saved to a file: the path given for the run, else a location set in project instructions (AGENTS.md, CLAUDE.md), else the first existing `.review/`, `._scratch/`, or `.scratch/` at the repo root, else `$TMPDIR`. The skills never create those directories. `code-review` now saves its report, and its review packet follows the same order. Ledgers leave `.simplify/` and are named `simplify-<timestamp>-<scope>.md` or `refactor-<timestamp>-<scope>.md`; to have `refactor` find an existing ledger, move and rename it, or point `refactor` at it.
- `agent-bridge` — when the target writes a report, the controller names its path in the brief, because the target's own sandbox, `$TMPDIR`, and instructions file can put the default where the controller cannot find it.

## [3.5.0] - 2026-10-17

### Added

- `formal-verification` — a skill for formal methods work, opted into by the user: deciding whether formal verification fits and which tool, writing and validating the specification, checking or proving, connecting a design model to code, reporting, and keeping results current. Each stage is an entry point. Every effort records its purpose, its requirements trace, approvals, and results in an alignment file outside the source tree. Statements are frozen after the user approves them, every pass must first be seen to fail on a case it must reject, and the report cites saved checker output. It covers design models (TLA+, Alloy, P, Quint), code-level verifiers (Dafny, Verus, SPARK, Frama-C), and interactive provers (Lean, Rocq).

### Changed

- `sdd-propose` — during design, suggests formal verification once when a requirement meets three conditions: it governs behavior whose failing cases are rare combinations (concurrency, crash recovery, ordering, authorization, or a core algorithm), failure is expensive, and the planned tests only sample its universal claim. The user opts in. The formal work runs separately with `formal-verification`, and every SHALL keeps its evidence-producing task.

## [3.4.0] - 2026-10-17

### Added

- `writing-docstrings` — a skill for writing and auditing Python docstrings that a documentation site renders. It finds which objects the site renders, sets each docstring's register and shape by the level of its page, calibrates verdicts with the user three docstrings at a time before any bulk edit, and checks every stated fact against the code.
- `sdd` — an optional `changes/ORDER.md` records which active changes must wait for others, and which changes edit the same requirement. Each wait names the earlier change, a gate (`proposed`, `applied`, or `synced`), and a reason. `sdd-propose` assesses a new change against the active changes and updates the file, `sdd-apply` warns when a gate is not met, and `sdd-archive` removes the archived change and deletes the file when no ordering remains.

### Changed

- `sdd-sync` — stops before replacing a MODIFIED or REMOVED requirement that another change edited in the baseline after this change's proposal commit, because the replacement would revert that edit. The change copies the requirement again and records the rebase in `design.md` § Spec Changes. The sync report lists the other active changes that must rebase and the changes that are now ready to start.

## [3.3.3] - 2026-10-16

### Changed

- `simplify` — the duplication lens flags a value computed or read twice in one path, and the obfuscation catalog flags shared code that grows branches for one caller. Adapted from Claude Code's bundled `/simplify`.

## [3.3.2] - 2026-10-12

### Changed

- `sdd` — the spec format reference says how to write a baseline spec's `## Purpose`. It states why the capability exists, in domain terms, and what its requirements cover, in either order. A definition of the capability, a description of how it is used, or a list of what the spec covers does not state the need. Purpose leaves out mechanism, tool and vendor names, restated requirements, and history. The test is what would go unmet if the capability were removed; a Purpose that leaves the reader to infer the answer is missing the need.
- `sdd-sync` — a new capability's Purpose follows that rule. Sync uses the proposal's Intent as a source for the need but does not copy it, because the Intent explains why the change was needed.
- `sdd-derive` — when the code does not show why a capability exists, the derived baseline states the scope and records the missing need under `## Uncertainties` instead of inventing one.

## [3.3.1] - 2026-10-11

### Changed

- `sdd` — the spec format reference adds a refactor test for mechanism: if a change that no caller, third-party implementer, or operator could detect would force a spec sentence to change, the sentence pins mechanism. In a library, the published interface is the public API and the plugin protocols; an internal method, a private symbol, or the route one public method takes through another is mechanism. A public name is contract in the requirement that defines it, and a pin where another requirement cites it as its route. A scenario's THEN line asserts only what its requirement promises: a check of which internal method ran, a mock call count, or a span used to detect a route is a pin, and the same check is evidence when the requirement promises it.
- `sdd-apply` — when a refactor that no caller could observe forces a spec edit, the agent proposes restating the sentence as the outcome it protects, as a requirement change for the user to approve, instead of swapping the method name in the spec.
- `sdd-propose` — a baseline requirement copied into a MODIFIED block is checked for call-path pins, and each pin is restated as its outcome so the proposal's approval covers the fix. The validation checklist checks each code name in a requirement and each THEN line.
- `sdd-verify` — the spec-drift check warns on a spec edit whose only change replaces one internal method, symbol, or span name with another.

## [3.3.0] - 2026-10-03

### Changed

- `sdd-apply` — specs are the source of truth during implementation. When code conflicts with a spec, the code changes to match unless the spec change is one of two allowed kinds. The agent may add or revise a scenario without asking first, if the revision does not narrow what its requirement guarantees. It records the rationale and the scenario's source in a new `design.md` § Spec Changes, asks for approval at the end of the turn, and stops to ask after 5 scenarios in one turn that it chose itself. A requirement change needs the user's approval before implementation, recorded in `design.md` and in a new proposal § Resolved Questions. Commits that edit spec text list each spec change in the body. Apply does not start until the change directory is committed; changes already in progress need that commit first.
- `sdd-propose` — ends by committing the change directory once the user approves it. Every later spec edit is checked against this commit.
- `sdd-propose` — spec prose restates a signature only where its shape is the contract, meaning external consumers depend on its names, types, or order. Elsewhere the spec states the behavior and leaves the signature to the code and `design.md`, so a refactor that keeps the behavior does not put the spec out of date.
- `sdd-verify` — a spec-drift check flags as CRITICAL any spec edit made since the proposal commit that lacks its recorded user approval.
- `sdd-sync` — runs the spec-drift check again before syncing and stops on any unapproved spec edit. Errors in baseline specs found during implementation are recorded in `design.md` § Baseline Errors; sync fixes them after the user confirms, and reports them separately from the change's own edits.
- `sdd-sync` — a soft gate stops before sync when `tasks.md` still has unchecked tasks, lists them, and asks whether to proceed. Sync writes the change's behavior into the baseline specs, so an open task means the baseline would describe behavior that is not yet implemented. A task that a recorded verification override names as its follow-up task does not count, because the override process requires that task to stay open.

## [3.2.2] - 2026-09-09

### Added

- `sdd` — `scripts/check_spec_format.py` checks a spec's heading structure: heading levels, the `## Requirements` container, delta section headings, scenario nesting, bold GIVEN/WHEN/THEN, and RFC 2119 keywords. It detects baseline or delta per file and exits non-zero on a malformed spec. Symlinked into `sdd-propose`, `sdd-derive`, `sdd-sync`, and `sdd-translate`, which now run it before reporting.

### Changed

- `sdd` — the spec format reference states heading levels as exact rules rather than showing them only in a template, and says why: `sdd-sync` and `check_modified_completeness.py` find a requirement by matching `### Requirement:`, so one written at another level cannot be matched by a later change. A delta marker is a `##` section heading holding many requirements, not a prefix on a requirement heading. `sdd-propose`, `sdd-sync`, and `sdd-translate` repeat the rule where each writes a spec. `sdd-sync` gains the full baseline skeleton to write for a new capability.
- `sdd-derive` — `validate.py` calls the shared script for its structural checks instead of keeping its own copy, and keeps the derive-only ones: generation note, requirement naming, and `## Uncertainties`.

## [3.2.1] - 2026-09-07

### Added

- `antislop-writing` — three tells in the AI-tells catalog: stacked qualifiers, arguing with no one, and vague connections.
  Adapted from [blader/humanizer](https://github.com/blader/humanizer) v3.0.0.

## [3.2.0] - 2026-09-06

### Added

- `agent-bridge` — drive agents in another harness as windows of a tmux session the user starts and watches, with adapters for `codex`, `claude`, `copilot`, `gemini`, `cursor-agent`, and `pi`. `agent_bridge.py` spawns, steers, reads, and kills them, with JSON output throughout. The user starts the session, because tmux forks every agent from the server process and a server started from a tool call would give each agent that process's sandbox. A spawn adds no sandbox or approval flags and refuses arguments that would disable the CLI's approval gate. Windows record their owner, so several controllers can share one session.

## [3.1.3] - 2026-09-03

### Added

- `simplify` — a docstring lens, for docstrings that narrate the function body instead of stating the contract. Cut a sentence that would go false under a body rewrite preserving the caller contract; promote narration that wraps a real guarantee. Presence, convention, and parameter coverage stay with the linter. Tier turns on the consumer: doctests, snapshot tests, and CLI help built from `__doc__` are Tier 2; `help()`, hover, and generated reference pages are not.

### Changed

- `simplify` — docstrings leave the comments lens, which had covered them for staleness. That lens gains an evidence standard and a consumer check for comments a tool renders or executes, defers historical-comment rules to the target repository, and separates section-banner deletion from the overlong file that prompts it.

## [3.1.2] - 2026-09-03

### Changed

- `handoff` — compression now varies by item type instead of running at one uniform rate. Constraints and procedures are recorded verbatim with their source in a new Session Constraints section; decisions, rationale, and preferences are compressed to substance and reason; session narrative is dropped in favor of the end state. A constraint is any rule that limits or directs the work, including one written as a statement of fact rather than an instruction — the wording most often lost. When a session started from an earlier handoff, that handoff's constraints are copied forward word for word rather than summarized again, so a chain of handoffs does not erode them a round at a time, and a body of work split across several handoffs repeats each constraint in every handoff it covers. The section records what the session operated under and does not instruct the recipient, who may be reading for context rather than continuing the work. Before returning the document, the skill checks each constraint it identified against the finished section and restores any the draft dropped or paraphrased.

## [3.1.1] - 2026-09-01

### Changed

- `grill-me` — question rounds default to one question instead of the whole frontier at once. Up to three questions share a round only when they are facets of a single decision, tested by whether answering them in a different order would change the answers; questions that are merely both ready go in consecutive rounds. A question that asks for the user's own position — their priorities, taste, or risk tolerance — always stands alone.

## [3.1.0] - 2026-08-23

### Added

- `code-review` and `simplify` — a data-representation audit for designs that invite unforced errors, run as three tests: whether a structure can represent a state the domain disallows, whether it stores the same information in more than one place, and whether extending it with a new case leaves edit sites discoverable only by text search. Structures that cross a boundary are audited first, and a finding must carry the evidence its test produces or go unreported. The audit is a review area in `code-review` and a sixth lens in `simplify`, which share one reference.

### Changed

- `code-review` — the architecture subagent now dispatches whenever a change adds a state, variant, field, or case to a data structure that crosses a boundary, overriding the exemption that previously skipped it for localized pre-commit reviews. Data structures are also reviewed ahead of the logic that uses them.
- `simplify` — lenses are identified by name rather than by number. Dispatch, the ledger header, and anything else the user reads now name the lens instead of using `L1`–`L5`.
- `refactor` — the structural-move catalog gains two moves for correcting a data structure: collapsing mutually exclusive fields into one choice, and removing replicated information.

## [3.0.0] - 2026-08-20

### Breaking Changes

- Remove `explain-diff`, `mermaid`, and `visual-brainstorming`; their jobs move into the new skills below. Migrate installs: "explain this diff/PR" asks now trigger `teach-me` (same phrases; artifacts default to `.teach/` instead of `.explain/`); the Mermaid validate/render scripts ship inside `show-me` (`skills/show-me/scripts/`) and now render on `uv` alone, so an `mmdc` (Mermaid CLI), Node, or Chromium install kept only for them can go — their `--install-chromium` flag goes with it; the browser-based visual companion is `show-me`'s consent-gated session (`references/visual-session.md`).
- Removed the routed `python-*` sub-skill family (`python-concurrency-performance`, `python-data-state`, `python-design-modularity`, `python-errors-reliability`, `python-integrations-resilience`, `python-runtime-operations`, `python-testing`, `python-types-contracts`, `python-workflow-delivery`) — install the reworked `python` skill instead; `python-notebooks-async` remains for notebook event-loop work. Free-threaded testing guidance drops to git history until a project targets free-threaded builds.

### Added

- `show-me` — one skill for "I need to see this": pseudocode, call/component/file trees, Mermaid, sketch-level diffs, focused HTML, and charts of the data at hand, plus a consent-gated interactive browser session for design discussions. Visuals are ephemeral by default and saved only on request; dashboards and other durable deliverables are out of scope. Mermaid diagrams can be parse-checked and written to SVG/PNG/PDF entirely offline — `render_mermaid.py` takes its format from the output extension and accepts `--background` and `--scale`.
- `teach-me` — turn any subject — a historical period, music theory, a legal concept, a library, a code change — into a sized lesson: light in-chat by default, up to a saved, dated artifact with an interactive quiz. Lessons are grounded in real sources, never coin terminology, and accrete in `.teach/` into a curriculum across invocations.
- `grill-me` — an elicitative interview in question rounds that draws out the user's decisions, unstated opinions, and silent assumptions until alignment is confirmed. Recommendations are placed or withheld per question so the user is not led; the settled understanding carries forward via `handoff` on request.

### Changed

- `brainstorming` — the description now advertises its adversarial lenses for stress-testing a plan already on the table, and a new Seams section draws `show-me` visuals inline and offers `grill-me` when the user holds something to elicit rather than shape.
- `handoff` — accepting another skill's offer to save now counts as the file request; the skill writes the file without asking again.
- `code-review` — no longer triggers for building understanding of a change; those asks route to `teach-me`.
- `receiving-feedback` — triggers on any feedback that evaluates an artifact the agent produced or is responsible for, not only review feedback.
- `python` — reworked from a router into one house-style audit skill: a ruff pass under the project's own lint configuration, plus a judgment sweep for defaults no linter can check. It now fires when a change is about to be called done or on any review/audit request, reporting findings instead of imposing rules while writing, and local project policy outranks every house default.
- `python` — the supply-chain audit scripts now audit the project they are invoked from: the workspace root resolves from the working directory rather than the scripts' install location, and `uv audit` support is probed rather than assumed, so a uv build too old to audit falls through to pip-audit instead of failing with the dependencies unaudited.
- `writing-tests` — gains Python-specific testing practice (mocking, pytest, async, dependency audits) as a reference shared from `skills/python`.
- `interactive-notebook-demo` — gains the notebook event-loop reference shared from `python-notebooks-async`.
- Fast-moving references (ruff coverage, the nox matrix, notebook async) now open with a `Last verified:` date naming what to re-check.
- Skill scripts now run on Python 3.12 through 3.14. The previous `>=3.11,<3.13` bound refused to start on 3.13 or later, so a machine whose only interpreter was newer could not run them; Python 3.11 is no longer supported.
- Refined invocation notice trigger conditions and position.

### Fixed

- `sdd-apply` and `sdd-translate` — ship the `references/sdd-change-formats.md` file both skills tell the reader to consult; following their task-ordering and change-directory steps previously landed on a file that was never installed with the skill.
- `mcp-research` — select docs and research tools by capability rather than by exact tool identifier. The hard-coded `mcp__context7__*`, `mcp__exa__*`, and `mcp__jina__*` names match only a user-scope install; the same servers are namespaced differently when bundled in a plugin or supplied by another harness, so the skill directed the agent at tools that may not exist.

## [2.4.0] - 2026-08-17

### Changed

- `handoff` — record session evidence, never invent continuation. The skill now serves conversational transfers (ideation, research, writing) as well as repository work; repo state and the Changes Made and Validation sections are conditional. Every statement must trace to the user's words, the session's actions, or an artifact, and repository claims are verified against the working tree rather than conversation memory. Next Steps becomes Continuation and carries only user-given direction or the remainder of requested work — when none was established the author asks, and when none is given the section is omitted. A new References section passes along consulted sources with a note on why the recipient needs each.

## [2.3.2] - 2026-08-16

### Changed

- `simplify` — a pass now runs in one of two modes, and the user names it at the gate: **audit** reports findings and changes nothing, **fix** applies the edits whose behavior preservation is verifiable. The mode is never inferred from phrasing and never switches mid-pass, so an audit that turns up an obvious fix still edits nothing. Both modes find, tier, and prove removals identically; the tier on an audit finding tells the reader which ones a later fix pass takes without asking. The ledger records the mode, and an audit ledger reports proposals rather than results: `Applied` becomes `Proposed` with a tier per finding, `Removed` becomes `Proposed removals` with both proof answers still required, and net line movement is stated as an estimate.

### Removed

- `simplify` — drop the `code-review-graph` MCP integration: the availability gate, the per-lens tool dispatch, and the reference playbook are gone, so a pass behaves the same with or without the plugin installed. `refactor` keeps its own graph integration for blast-radius analysis.

## [2.3.1] - 2026-08-09

### Changed

- `receiving-feedback` — narrow the trigger so it fires only when a message gives something to evaluate: a claim, concern, question, or rationale about an artifact (asserting a defect, questioning a decision, supplying reasoning, or proposing a change to assess), plus external review comments to assess before implementing. An unambiguous parameter choice, approval, confirmation, typo or formatting fix, or bare revision instruction that carries no claim to evaluate no longer triggers it.

## [2.3.0] - 2026-08-07

### Added

- `refactor` — new skill for behavior-preserving structural change: decomposing a function, extracting or merging a module, collapsing a layer, breaking an import cycle, renaming across the tree. The edits it takes differ from `simplify` by risk rather than size: their behavior preservation cannot be verified on the spot. It plans first with counted (not estimated) blast radius, takes approval per move rather than for the whole plan, and executes one move at a time with verification green between each, so a restructuring cannot land as a single unreviewable diff. A test edit the plan did not enumerate requires stating what the test asserted, what coupled it to structure, and what still proves the contract holds; anything less is treated as a behavior change and reverted. It accepts work from a simplify ledger, a review report, or a direct request, with no dependency on another skill.

### Changed

- `simplify` — reworked around selectable lenses, verifiability-tiered edits, and a persisted report. Scope is now a parameter (current changes by default; a file, directory, or repo when named). Five lenses (duplication, obfuscative complexity, removal, comments, semantic naming) sit behind a selection gate; the efficiency lens is retired, and correctness, security, test adequacy, and hot-path concerns route to `code-review`. Edits whose behavior preservation is verifiable now apply directly, one at a time with verification between; contract changes, spec conflicts, and the unverifiable become recorded proposals. Deletion is the default only when nothing consumes the code and no historical reason still applies, and each pass writes a dated report to `.simplify/`.

## [2.2.2] - 2026-08-07

### Changed

- `antislop-writing` — add a *performed voice* class to the AI-tell catalog: maxims stated as instruction, and abstractions or the text itself given agency, with a technical-register rule holding explanation prose to the same plainness as instructions, plus self-check and audit-checklist prompts. Figuration is judged by the work it does, not by presence, so a clarifying metaphor stays while decorative substitution is cut; the maxim and reification rules are scoped by register, and editorial writing may earn one.

## [2.2.1] - 2026-08-06

### Changed

- `sdd` (and every `sdd-*` skill), `optimize-skills`, `handoff`, and `explain-diff` — artifact prose now has a stated register. Each skill carries a `Writing Style` section asking for the voice of a professional technical writer and ASD-STE100 Simplified Technical English.

## [2.2.0] - 2026-07-31

### Changed

- `antislop-writing` — instructional passages (runbook steps, procedures, error messages) now follow ASD-STE100 Simplified Technical English: condition before command, one instruction per sentence, modals restricted to `can`/`will`/`must`, and a deliberately flat rhythm the metronome tell no longer flags. Correspondence is exempt (an email request softens on purpose), RFC 2119 keywords take precedence in normative documents, and STE's approved dictionary and tense/contraction restrictions are declined. The tell catalog and audit checklist also draw on Orwell and The Economist's style guide: press-release clichés ("game-changer," "perfect storm"), moral instruction (the closing turn from analysis to sermon), neutral reporting verbs, matching the draft's spelling dialect and date conventions, and when hedging is earned — without adopting Economist newspaper conventions (dropped serial comma, spelled-out numbers, honorifics).

## [2.1.1] - 2026-07-28

### Fixed

- `debugging` — the skill loads again. Its frontmatter description was an unquoted YAML scalar containing `Triggers: "why is this failing"`, and the bare `: ` inside it made the whole frontmatter block unparsable, so any consumer that reads the frontmatter skipped the skill entirely.

## [2.1.0] - 2026-07-28

### Breaking Changes

- Python scripts use snake_case filenames, matching PEP 8 module naming. Shipped script paths change: `build-review-packet.py` → `build_review_packet.py` (`code-review`, `simplify`), `render-dot.py` → `render_dot.py` (`optimize-skills`), `find-specs-roots.py` → `find_specs_roots.py` (`sdd`). References inside each skill are updated; update any external hook, command, or wrapper that invokes these by path.

## [2.0.3] - 2026-07-28

### Changed

- `explain-diff` — save the artifact inside the repo by default instead of requiring it live
  outside version control. Asks where to persist the file, defaulting to `.explain/` at the repo
  root (or `docs/.explain/` when the project already organizes generated docs under `docs/`), and
  offers to keep the destination untracked via the repo's root `.gitignore` or a `*` `.gitignore`
  dropped inside the directory.

## [2.0.2] - 2026-07-28

### Changed

- `commit-message` — rebalance body discipline against two failure modes instead of one. An
  orientation trigger licenses naming what a new capability does and operates on, which large
  feature commits previously had no way to say; durable-artifact routing keeps contracts and
  rationale in the specs, design docs, or ADRs that already carry them, and defers only to an
  artifact that exists at draft time. Adds a paragraph budget counted per capability rather than
  per named surface, a repo-calibration step, a rule that a docstring or error message carried in
  the diff closes the gap so no body line survives on top of it, explicit precedence of routing
  over a fired trigger, and a Commit Train path for work landing as several commits.

### Fixed

- `commit-message` — retrieve staged changes with `git diff --cached` or the harness's own SCM
  tooling. The step previously named `get_changed_files`/`repositoryPath`, a different harness's
  primitive that never existed here, so every run silently fell through to the fallback. The step
  now also directs paging through a diff that exceeds one tool call's output limit, which a long
  diff would otherwise truncate into a message that reads complete.

## [2.0.1] - 2026-07-18

### Changed

- `receiving-feedback` — tighten pushback discipline: an evidence-symmetry hard gate makes a
  declination carry the same empirical burden as an acceptance (probe a testable finding before
  pushing back); a repeat finding from an independent reviewer escalates scrutiny instead of
  being answered by precedent; prior decisions are context to re-examine, never ground truth in
  a dispute about that decision; and a flawed proposed fix no longer discredits the defect it
  addresses. Description now also triggers on "review" and "commentary".

## [2.0.0] - 2026-07-14

### Breaking Changes

- Removed the `good-prose` skill — superseded by `antislop-writing`, which subsumes its scope.
  Update any direct invocations (`/good-prose` → `/antislop-writing`); references in `proof`,
  `deep-research`, `receiving-feedback`, `interactive-notebook-demo`, `editorial-review`, and
  `synthesize` now point to `antislop-writing`.

### Added

- `antislop-writing` skill — write, rewrite, or line-edit prose so it reads as a professional
  wrote it, not a model. Adds per-register modules (technical, editorial, correspondence), a
  signed-exemplars anchor, a leveled AI-tells catalog (each tell tagged strip or rewrite), a
  fact-inventory compose workflow, and a `prose_audit.py` mechanical tripwire scanner. Replaces
  `good-prose`.

### Changed

- `subagent-patterns` — a dispatch delegates labor, not accountability: briefs must carry the
  positive standard (a worked exemplar and rubric for quality-bar work like writing, design, or
  naming), not just constraints, or the worker satisfices to the smallest change that clears the
  bans; tacit-standard work (taste, voice, register, craft) stays inline.

## [1.1.0] - 2026-07-11

### Added

- `subagent-patterns` skill — a decision framework for subagent-supported development: resolve each
  dispatch along five axes (whether to dispatch, model tier, role, isolation, wiring) rather
  than picking a named pattern, with worked big:little (orchestrator) and little:big (oracle)
  presets, an archetype-decode step, a file-handoff dispatch discipline, and a per-task review
  loop. In-harness by design; defers to purpose-built skills (`code-review`, `sdd-verify`, and
  others) that own their own subagent-dispatch rules.

## [1.0.0] - 2026-07-10

First stable release. From here: breaking changes bump MAJOR, new skills/features bump
MINOR, fixes bump PATCH.

### Breaking Changes

- Removed the `spec-kit` skill family (`spec-kit`, `spec-kit-analyze`,
  `spec-kit-checklist`, `spec-kit-clarify`, `spec-kit-constitution`,
  `spec-kit-implement`, `spec-kit-plan`, `spec-kit-reconcile`, `spec-kit-specify`,
  `spec-kit-tasks`) — use the `sdd` skill suite instead.

## [0.16.0] - 2026-07-10

### Added

- `explain-diff` skill — turns a code change (diff, branch, commit, staged changes, or
  PR) into a self-contained, interactive HTML or Markdown learning artifact with a
  self-check quiz, grounded in learning-science principles.

## [0.15.0] - 2026-06-28

### Added

- `deep-research` skill for multi-round, verified web research.

### Changed

- `good-prose` now requires headings and sentences to carry information.

## [0.14.0] - 2026-06-25

### Added

- `security-scan` skillset (OpenAI-inspired), plus companion `security-deep-scan`,
  `security-fix-finding`, and `security-triage-finding` skills.
- Repo-utility scripts for OCR (`docling-ocr`) and page-markdown extraction
  (`download-page-markdown`).

### Changed

- `code-review` — pre-baked review packet, shared with `simplify`.
- Documented portability and agent-native script guidance for `optimize-skills` and
  `shell-scripts`.
- Clarified SDD spec-format requirement-modification rules, scenario naming, and
  `.verify/` directory usage.

### Fixed

- `visual-brainstorming` — fixed a server crash, hang, and unsafe file reads.
- `spec-kit` — return a non-zero exit code when a prefix matches multiple spec
  directories.

## [0.13.0] - 2026-06-17

### Added

- `strudel` skill for live-coding music patterns.
- `synthesize` skill for spine-led synthesis of source material.
- `editorial-review` skill for sparring-partner-style draft feedback.
- `interactive-notebook-demo` skill for feature-demo notebooks.
- North-star and user-story value layer in `sdd`.

### Changed

- Clarified `skills-mcp` installation instructions.

### Fixed

- `sdd` — guarded MODIFIED deltas from silently dropping baseline scenarios; added
  scope checks for unspecified changes.

## [0.12.0] - 2026-05-13

### Added

- `writing-tests` skill; `python-testing` gained test-double and portfolio-strategy
  guidance.

### Changed

- Unified and named `commit-message` body-discipline rules under a "cold-reader" test.
- Clarified README usage and contribution guidance.

### Fixed

- `sdd` — pinned the `SPECS_ROOT` contract and pointer-file semantics, ordered
  capability/task lists by build dependency, improved verification granularity, and
  supported multi-spec targets in monorepos.
- `proof` — tightened instructions to prefer direct file edits.

## [0.11.0] - 2026-05-03

### Added

- `alt-text` skill for describing images, charts, and diagrams.
- `debugging` skill.
- `changelog` skill for drafting `CHANGELOG.md` updates.

### Fixed

- Behavioral refinements across `api-design` (Hyrum's Law), `simplify`
  (behavior-preserving guards), `brainstorming` (additional lenses), `securing-code`
  (supply-chain checks), `python-testing`, and `code-review`.

## [0.10.0] - 2026-04-30

### Breaking Changes

- `skills-mcp` — sanitized the skill index and removed over-engineered parameters from
  its interface; callers passing the removed params must update calls.

### Added

- `skills-mcp`, a stdio MCP server that aggregates and deduplicates agent skills from
  vendor locations.
- SDD discovery script for resolving `SPECS_ROOT` candidates.

### Changed

- Hardened `skills-mcp`'s instructions surface and simplified its internals.
- `sdd-derive` — now uses subagent fan-out with reconciliation.

### Fixed

- Clarified task-referencing guidelines in `sdd-apply`.
- `sdd verify` now runs the full test suite instead of a worked subset.
- Reinforced the no-ephemeral-references rule across `sdd-apply` and `commit-message`.

## [0.9.0] - 2026-04-23

### Added

- `securing-code` skill based on OWASP Top 10 and secure-coding heuristics.
- `brainstorming` and `visual-brainstorming` skills.

### Changed

- Reframed `sdd` specs as outcome-contracts rather than procedures.
- `code-review` — added parallel-subagent review support.

### Fixed

- `commit-message` — added an override branch for edge-case workflows.

## [0.8.0] - 2026-04-12

### Added

- `receiving-feedback` skill for processing code review or doc-revision feedback.
- `simplify` skill for reuse/quality/efficiency passes on changed code.
- Pre-diagnostic git commands in `code-review` to surface hotspots before review.
- Testing-matrix references (nox, free-threaded Python) in `python-testing`.

### Changed

- All skills now announce invocation by name.
- Documented using skills with Claude Code on the web.

### Fixed

- Increased `receiving-feedback` invocation frequency by requiring its use.

## [0.7.0] - 2026-04-04

### Added

- `sdd` (spec-driven development) skill suite, including schema-conformance lifecycle
  checks.
- `api-design` skill with references for REST/GraphQL, pagination, URI design, and
  versioning.

### Changed

- `code-review` — added graph-aided triage tools.

### Fixed

- SDD specs-root resolution made more flexible, with an escape hatch for complex repo
  layouts; added warnings for missing schema config and stale artifacts; standardized
  on `.specs` as the schema config path; resolved unspecified derive/translate behavior
  for greenfield projects.
- Corrected stale RFC references and improved clarity in `api-design` docs.

## [0.6.0] - 2026-03-10

### Added

- `shell-scripts` skill covering shebang selection, quoting, and ShellCheck-guided
  fixes.
- `proof` skill for proofreading and light copy edits.
- AI writing tropes reference document (used by prose-related skills).

### Fixed

- Quoted skill frontmatter descriptions where required to keep YAML valid.

## [0.5.0] - 2026-02-08

### Added

- `spec-kit` skill suite with routed sub-skills, templates, and workflow tooling.
- `spec-kit-reconcile` skill for resolving spec drift.

## [0.4.0] - 2026-02-08

### Breaking Changes

- Renamed the `ai-skills` skill to `optimize-skills` — update any direct invocations
  (`/ai-skills` → `/optimize-skills`) and installed-skill references.

### Fixed

- Re-ran optimize-skills' self-optimization pass on its own definition.
- Removed the trigger-tests section from optimize-skills' generated output.

## [0.3.0] - 2026-02-07

### Added

- `mcp-research` skill for sourcing current technical documentation.
- `code-review` skill with issue template and best-practices references.
- `handoff` skill and template for transferring work between sessions.
- `commit-message` skill for drafting Conventional Commit messages.

### Changed

- Moved skill templates into `assets/` and refreshed README installation/usage
  instructions.

## [0.2.0] - 2026-02-06

### Added

- Python skill router plus ten focused sub-skills: concurrency & performance, data &
  state, design & modularity, errors & reliability, integrations & resilience,
  notebooks/async, runtime operations, testing, types & contracts, and workflow &
  delivery.

### Changed

- Tightened Python skill descriptions and consolidated scope/invocation guidance
  across the suite.

## [0.1.0] - 2026-02-04

### Added

- Initial skill collection and repository scaffold, with installation instructions for
  the `skills.sh` CLI (`npx skills add`).

[0.1.0]: https://github.com/ahgraber/skills/releases/tag/v0.1.0
[0.10.0]: https://github.com/ahgraber/skills/compare/v0.9.0...v0.10.0
[0.11.0]: https://github.com/ahgraber/skills/compare/v0.10.0...v0.11.0
[0.12.0]: https://github.com/ahgraber/skills/compare/v0.11.0...v0.12.0
[0.13.0]: https://github.com/ahgraber/skills/compare/v0.12.0...v0.13.0
[0.14.0]: https://github.com/ahgraber/skills/compare/v0.13.0...v0.14.0
[0.15.0]: https://github.com/ahgraber/skills/compare/v0.14.0...v0.15.0
[0.16.0]: https://github.com/ahgraber/skills/compare/v0.15.0...v0.16.0
[0.2.0]: https://github.com/ahgraber/skills/compare/v0.1.0...v0.2.0
[0.3.0]: https://github.com/ahgraber/skills/compare/v0.2.0...v0.3.0
[0.4.0]: https://github.com/ahgraber/skills/compare/v0.3.0...v0.4.0
[0.5.0]: https://github.com/ahgraber/skills/compare/v0.4.0...v0.5.0
[0.6.0]: https://github.com/ahgraber/skills/compare/v0.5.0...v0.6.0
[0.7.0]: https://github.com/ahgraber/skills/compare/v0.6.0...v0.7.0
[0.8.0]: https://github.com/ahgraber/skills/compare/v0.7.0...v0.8.0
[0.9.0]: https://github.com/ahgraber/skills/compare/v0.8.0...v0.9.0
[1.0.0]: https://github.com/ahgraber/skills/compare/v0.16.0...v1.0.0
[1.1.0]: https://github.com/ahgraber/skills/compare/v1.0.0...v1.1.0
[2.0.0]: https://github.com/ahgraber/skills/compare/skills-v1.1.0...skills-v2.0.0
[2.0.1]: https://github.com/ahgraber/skills/compare/skills-v2.0.0...skills-v2.0.1
[2.0.2]: https://github.com/ahgraber/skills/compare/skills-v2.0.1...skills-v2.0.2
[2.0.3]: https://github.com/ahgraber/skills/compare/skills-v2.0.2...skills-v2.0.3
[2.1.0]: https://github.com/ahgraber/skills/compare/skills-v2.0.3...skills-v2.1.0
[2.1.1]: https://github.com/ahgraber/skills/compare/skills-v2.1.0...skills-v2.1.1
[2.2.0]: https://github.com/ahgraber/skills/compare/skills-v2.1.1...skills-v2.2.0
[2.2.1]: https://github.com/ahgraber/skills/compare/skills-v2.2.0...skills-v2.2.1
[2.2.2]: https://github.com/ahgraber/skills/compare/skills-v2.2.1...skills-v2.2.2
[2.3.0]: https://github.com/ahgraber/skills/compare/skills-v2.2.2...skills-v2.3.0
[2.3.1]: https://github.com/ahgraber/skills/compare/skills-v2.3.0...skills-v2.3.1
[2.3.2]: https://github.com/ahgraber/skills/compare/skills-v2.3.1...skills-v2.3.2
[2.4.0]: https://github.com/ahgraber/skills/compare/skills-v2.3.2...skills-v2.4.0
[3.0.0]: https://github.com/ahgraber/skills/compare/skills-v2.4.0...skills-v3.0.0
[3.1.0]: https://github.com/ahgraber/skills/compare/skills-v3.0.0...skills-v3.1.0
[3.1.1]: https://github.com/ahgraber/skills/compare/skills-v3.1.0...skills-v3.1.1
[3.1.2]: https://github.com/ahgraber/skills/compare/skills-v3.1.1...skills-v3.1.2
[3.1.3]: https://github.com/ahgraber/skills/compare/skills-v3.1.2...skills-v3.1.3
[3.2.0]: https://github.com/ahgraber/skills/compare/skills-v3.1.3...skills-v3.2.0
[3.2.1]: https://github.com/ahgraber/skills/compare/skills-v3.2.0...skills-v3.2.1
[3.2.2]: https://github.com/ahgraber/skills/compare/skills-v3.2.1...skills-v3.2.2
[3.3.0]: https://github.com/ahgraber/skills/compare/skills-v3.2.2...skills-v3.3.0
[3.3.1]: https://github.com/ahgraber/skills/compare/skills-v3.3.0...skills-v3.3.1
[3.3.2]: https://github.com/ahgraber/skills/compare/skills-v3.3.1...skills-v3.3.2
[3.3.3]: https://github.com/ahgraber/skills/compare/skills-v3.3.2...skills-v3.3.3
[3.4.0]: https://github.com/ahgraber/skills/compare/skills-v3.3.3...skills-v3.4.0
[3.5.0]: https://github.com/ahgraber/skills/compare/skills-v3.4.0...skills-v3.5.0
[3.6.0]: https://github.com/ahgraber/skills/compare/skills-v3.5.0...skills-v3.6.0
[4.0.0]: https://github.com/ahgraber/skills/compare/skills-v3.6.0...skills-v4.0.0
[4.0.1]: https://github.com/ahgraber/skills/compare/skills-v4.0.0...skills-v4.0.1
[4.1.0]: https://github.com/ahgraber/skills/compare/skills-v4.0.1...skills-v4.1.0
[4.1.1]: https://github.com/ahgraber/skills/compare/skills-v4.1.0...skills-v4.1.1
[4.1.2]: https://github.com/ahgraber/skills/compare/skills-v4.1.1...skills-v4.1.2
[4.2.0]: https://github.com/ahgraber/skills/compare/skills-v4.1.2...skills-v4.2.0
[4.2.1]: https://github.com/ahgraber/skills/compare/skills-v4.2.0...skills-v4.2.1
[4.3.0]: https://github.com/ahgraber/skills/compare/skills-v4.2.1...skills-v4.3.0
[unreleased]: https://github.com/ahgraber/skills/compare/skills-v4.3.0...HEAD
