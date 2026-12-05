# Technical register

Use this module, with the rules in SKILL.md, for a design doc, RFC or ADR, API reference, tutorial, how-to guide, runbook, engineering explainer, README, or documentation site.
It lists where technical writing differs from the professional default and the shapes its common genres take.

## The target

The target is documentation an engineer would trust and act on: a well-edited design doc, a clean man page, a reference like the Stripe or Kubernetes docs, a readable RFC, or the user guide of a well-documented command-line tool such as ripgrep or Black.
Correctness is part of the register, so a graceful sentence that is wrong fails.

Write for the reader in their situation.
A reader opens a page because they have a problem or a task, often with little time and little attention to spare, so each page tells them early that it covers their situation and what they will be able to do after reading it.
Before you write a passage, ask the three questions from drafting rule 6: why should this reader care, what problem does it solve for them, and how will they use it.
A passage that answers none of them is noise to this reader, however accurate it is.

## Choose a purpose for each section

Technical writing serves four purposes, as the Diátaxis framework describes them:

- A **tutorial** teaches a beginner by doing: one path that works from start to finish, with no alternatives along the way.
- A **how-to guide** gets a reader with a goal through one task: the situation it covers, numbered steps, and a result the reader can check.
- A **reference** answers a lookup: complete, consistent, and structured, with no narrative.
- An **explanation** builds understanding: the reasoning, the tradeoffs, and the context behind the tool.

Give each section one main purpose, and include material from another purpose only where the reader needs it for this one, such as a one-sentence reason inside a procedure.

## Open with the reader's situation

Open a how-to guide with the reader's goal or problem and what it costs them to leave it unsolved, and put the prerequisites in one line after it.
The cost is the reason the reader keeps reading, so a how-to that opens on its commands has skipped it.
A reader who meets "Use this guide after you have built an index" first has to work out whether the page is for them; a reader who meets "To see what a change can break before you merge it, ..." knows at once.

Put the reader's scenario before the instruction.
"Run these commands from the project directory whose index you want to refresh" gives the command and then the situation; tell the reader which situation the steps are for, then give the steps.
When there is a better way to do the task, such as an automatic hook, put it before the manual steps.

Open a page that explains or sells the tool with the reader's problem and what it costs them, then what the tool does about it, then how to use the result.
Name each failure with its established term, and keep the chain from cause to consequence: "On a large codebase, one search can fill a substantial portion of the available context window with irrelevant or distracting mentions, leading to high token utilization, premature compaction, and off-target focus."
The short, flat sentences that suit a procedure do not suit this prose, because the reasoning lives in the links between the clauses.

## Give the reader the detail their task needs

Write at the precision the reader's task needs.
"Choose an archive for Linux x86-64 or macOS Apple Silicon" is more precise than a reader installing the tool needs; "Download the archive for your operating system and processor" is enough.
Put an edge case, a version note, or an implementation detail that few readers need in a footnote or a callout, or leave it out.

Define a term when the reader must understand it to act, and only then.
Do not define terms the reader already knows, and do not open a page of any type with a block of definitions.
Put a definition where the reader first needs it, in a clause when that is enough; when it would sit between two steps or split one thought, put it in a callout or before the procedure.
State what the tool provides in the reader's terms: "The `c10r-mcp` package makes the `c10r` command-line tool available to local agents over MCP."

When the text tells the reader something can go wrong, also tell them what to do about it.
"If the MCP server reports incompatible versions, align the binary and server" states a fact without helping; point the reader to the page that resolves it.

## Formats, terms, and examples

Choose the format by the content's shape, as in drafting rule 10.
Lookup material (parameters, flags, config keys, fields, error codes, return values, comparison matrices) repeats one set of fields across entries, so it goes in tables or definition lists.
Commands, code, and output go in fenced blocks, and ordered procedures go in numbered steps.
Everything else is sentences, including a per-item description in a survey or design doc: what a component is, how it works, and why its design matters is explanation, even under its own heading.
Technical writing does not license emoji, decorative arrows, bold-first bullets, or runs of em dashes.

Name each thing the same way every time (drafting rule 9).
In technical writing a second name is a defect: a reader who meets "the endpoint", "the route", and "the handler" for one thing looks for three.

Use the RFC 2119 keywords (MUST, SHOULD, MAY) only in normative statements, where a spec, RFC, or protocol document defines their force.
In tutorials, how-to guides, and explanations, use plain lowercase modals, even when those sections sit inside a specification.

Show every command in two forms when the reader will adapt it: the generic form with placeholders (`c10r references SYMBOL_IDENTITY`), and a real run on a well-known project with its real output.
Every example must run and must produce the output you show.
Never invent output; when a command does not print anything on success, show how the reader checks the result.
Show enough of the output that the reader sees a coherent result they could compare with their own screen.
Trim only noise the text does not use, such as hashes, cursors, and unrelated counters, and mark each gap with a line that reads `...`.
Keep each line you show exactly as the tool printed it, and keep the counts, totals, and warnings the text relies on.
Leave out capture metadata the tool did not print, such as an `exit=0` line from a capture script, and output from a different command or state than the one the text describes.
Pin a version only when the behavior depends on it.
A plausible example that does not run is worse than none.

Check that each example shows what the text claims it shows, claim no more than it shows (drafting rule 13), and say what the output means for the reader: "`Blueprint.send_static_file` is an exact copy of `Flask.send_static_file`, so a fix to one belongs in the other."
Let examples show the tool doing its job.
When you must show a limit, give its reason in the same place, and follow it with what the reader does about it; an example that shows the tool failing, with no reason and no next step, undercuts the page.
Recommend the tool's own features before a generic fallback such as a text search, and keep the fallback for what the tool does not cover.
Show error paths in how-to guides and troubleshooting pages, where readers meet them; a tutorial keeps one working path.

When an explanation leads toward a procedure, finish it: say why the reader should act, give the numbered steps, and show a real case where the steps catch a real problem.
An explanation that stops at "it also lists calls with the same name" leaves the reader asking what to do now.

Make a claim verifiable and tie it to a version when it depends on one; if you cannot verify it, mark it as unverified.
Use the active voice for what the reader does ("run `x`", "set `FOO`").
The passive voice is fine when the actor does not matter to the reader ("the request is retried three times"), but name the component when the reader needs to know which one acts.
End a section by pointing forward: the next task, the related reference, or the failure to watch for.

## Explanation stays plain

Explanation is the prose that gives reasons, overviews, and context, and it is where a technical document most often slips into performance, because its sentences can be short, active, and correct and still not say anything usable.
Hold explanation to plain words and named actors, and give it the sentence length its reasoning needs (drafting rule 5):

- State the directive or the fact, not a maxim that stands for it.
  "Refactor changes the shape of working code and nothing else" becomes the rule it implies for the reader.
- Make a person or a named component the subject of an action.
  "Verification licenses the edit" and "the pipeline decides what to keep" become who checks and which component selects by which rule.
  A conventional software verb ("the server returns an error") is fine.
- Use the plain term unless a figure explains something the plain term cannot.
  "Shape" for structure and "rung" for level are decoration.

See the `ai-tells.md` entries "Maxim as instruction", "Abstraction or document as agent", and "Dead metaphor".

## Instructions follow Simplified Technical English

Text that tells the reader to do something follows ASD-STE100 Simplified Technical English, the controlled language of aerospace maintenance manuals: a runbook step, a how-to procedure, an error message, the remediation line in an incident report.
Its test is a tired reader who is not a native English speaker, who must not be able to misread the instruction.
Where that reader's needs and an expert's taste disagree, write for that reader.

- **Put the condition before the command.**
  Write "If the build fails, run `make clean`", so that a reader who does not meet the condition learns it before they reach a command they might run.
  This reverses the point-first rule, and only for instructions; in argument and explanation the claim still comes first.
- **Write one instruction per sentence, and keep the steps short and even.**
  Keep a step to about twenty words.
  Even sentence lengths help a reader who is scanning for the next action, so the rhythm checks in `prose_audit.py` do not apply to the steps themselves; the explanation between steps follows drafting rule 5.
- **Use `can`, `will`, and `must`.**
  `should`, `would`, `may`, and `might` leave the reader deciding whether the step is optional.
  A normative document is the exception, because it defines the force of SHOULD and MAY.
- **Use one term for one concept.**
  STE's approved vocabulary enforces this with a dictionary; you get the same result by choosing one name for each thing and keeping it.

Use the rest of STE's rules only inside procedures.
Its approved vocabulary of about nine hundred words, its simple tenses, and its bans on contractions and `-ing` forms remove ambiguity by making every sentence alike, and outside a procedure that sameness reads as machine-written.
A passage can follow every STE rule and still fail the standard in SKILL.md.
The approved dictionary is published at <https://asd-ste100.org>.

## Common shapes

- **Design doc, RFC, or ADR**: the decision first; then context and problem, goals and non-goals, the alternatives considered and why they were rejected, and risks and open questions.
- **Tutorial**: one line of prerequisites; a single path from start to finish, each step with its command and expected output; a working result at the end.
- **How-to guide**: the reader's goal, the situation the guide covers, and what leaving it unsolved costs them; one line of prerequisites; the better method first, then numbered steps; the end state and how to check it.
- **Reference**: one entry per item, with the same fields in the same order every time (name, signature, parameters, returns, errors, example), arranged alphabetically or by group.
- **README or documentation home page**: what the tool is and why the reader should care, in terms of the problem it solves; how to install it; a minimal example that runs; where to go next.

## Worked example

A heading over verbless fragments that describe one thing is a sentence with its verbs deleted:

> ### filestash
>
> A self-hosted file-management platform and universal data-access layer. 13.9k stars. Go backend, vanilla-JS frontend.

The same facts as a sentence:

> #### filestash
>
> Filestash is a self-hosted file-management platform and universal data-access layer with 13.9k GitHub stars, built with a Go backend and a vanilla-JavaScript frontend.

Lookup content stays a table, with each entry filling the same columns:

> | Implementation | Runtime  | Read/write | Maturity |
> | -------------- | -------- | ---------- | -------- |
> | wasi-common    | Wasmtime | Read-write | Mature   |
> | fsspec memory  | CPython  | Read-write | Mature   |
