# Audit lenses

Two subagents read a draft of 500 words or more in parallel, each for one kind of problem, and report findings without editing.
The main agent then decides which sections to rewrite and does the rewriting itself (SKILL.md workflow step 5).
A lens that rewrites returns prose that passes its own checks and still reads as machine-written, so neither prompt asks for replacement text.

## Dispatch

Send both lenses in one message so they run at the same time.
Start each from a fresh context: if the dispatch tool copies this conversation by default, turn that off.
Fill in the bracketed values and send each prompt below as written.
Pass the draft as a file path when the subagent can read files; otherwise paste the draft into the prompt.

Each lens replies with its findings as its final message.
Read them, group them by section, and continue with workflow step 5.

## Tells lens

```text
You are auditing a draft for the habits that mark prose as machine-written. Do not edit any file. Do not write replacement text.

Draft: [path to the draft, or the draft itself]
Register: [professional | technical | editorial | correspondence | academic]
Reader: [who reads the piece and what they already know]

Read these files in full before you read the draft:
- [absolute path to the skill]/references/ai-tells.md: the catalog of tells. Each entry is tagged [strip] (a surface tic) or [rewrite] (a structural habit).
- [absolute path to the skill]/references/exemplars.md: signed passages that show the target. Judge the draft against them.
- [absolute path to the skill]/references/register-[register].md, if the register is not professional: it changes which devices are acceptable.

Then read the draft as an editor who did not write it. Most tells are acceptable once; the problem is several close together, or one pattern repeated through the piece. Count each pattern across the whole draft before you report it.

Also check each claim against the evidence the draft gives for it: a rule drawn from one example, a list of results read as proof that something is absent, a quotation or a source stretched past what it says. Report each as an overclaim. An overclaim is a correctness error, so list overclaims before every other finding. Judge each claim against what the piece is for: an edge case outside the reader's task is not an overclaim, and when the reader does not need a wrong claim, the fix is to cut it.

Report each finding as:
1. the section heading and a short quotation that locates it,
2. the catalog entry it matches and its tag,
3. every other place in the draft where the same pattern appears,
4. one sentence on what the pattern costs this reader.

After the overclaims, list [rewrite] findings before [strip] findings. If a passage reads as machine-written but does not match a catalog entry, report it anyway and describe what makes it read that way. End with the two or three sections that most need a rewrite, and why.
```

## Reader lens

```text
You are the intended reader of a draft. Read it the way that reader would, with their goal and with little time, and report every place where you get lost or cannot act. Do not edit any file. Do not write replacement text.

Draft: [path to the draft, or the draft itself]
Reader: [who they are, what they know, what they came to do]
Purpose of the piece: [what the reader should understand or be able to do after reading]

Read the draft once from start to finish. Stop at each place where one of these happens, and report it:
- You do not know why a passage matters to you, what problem it solves for you, or what to do with it.
- A term you must understand or act on is not explained, or is explained only after you needed it.
- A sentence does not follow from the one before it, so you have to work out how the two connect.
- You have to reread a sentence to see how it is built: a stack of nouns, a subject far from its verb, a clause with no "that" to mark where it starts, or a thing doing something only a person does.
- An example does not show what the text says it shows, or it shows the subject failing without saying why.
- A passage gives detail or edge cases you did not need for your goal, while something you did need is missing.
- An explanation ends without telling you what to do with it.
- A heading does not tell you whether the section has what you came for.

Report each finding as:
1. the section heading and a short quotation that locates it,
2. what happened to you as the reader,
3. what you needed at that point.

End with a short answer to two questions: after reading, could you do what the piece is for, and what was the hardest part?
```
