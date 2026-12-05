# AI Writing Tells

This catalog lists the patterns that mark prose as machine-written, grouped by linguistic level.
Each entry is tagged by how you fix it:

- `[strip]` marks a surface tic, such as a word, a mark, or a formatting habit, that you can remove or replace without changing what the sentence says.
- `[rewrite]` marks a structural habit, such as a repeated contrast or a sentence that hides its actor.
  Removing the words leaves the structure, so go back to what the passage asserts and write it again.

Fix the `[rewrite]` entries first.
Text with every `[strip]` tic removed still reads as machine-written when its structure is unchanged, so the `[strip]` pass is cleanup after the rewrite.

Most patterns are acceptable once; the tell is several close together, or one pattern repeated through the piece.
Where an entry says that a single instance fails, as with a decorative figure in technical prose, the entry overrides this rule.

Two kinds of pattern need opposite fixes.
Symmetry and promotional polish (forced triads, repeated contrasts, inflated significance) need cutting.
Compression (noun stacks, nouns used as verbs, things given a person's verb, a dropped "that", a subject far from its verb) needs the missing words put back.

## Contents

1. [Lexical](#1-lexical-word-choice): word and phrase choice
2. [Syntactic](#2-syntactic-sentence-patterns): sentence-level constructions
3. [Discourse and structure](#3-discourse-and-structure): paragraph and document structure
4. [Rhetorical stance](#4-rhetorical-stance-the-ai-voice): the writer's posture toward the reader
5. [Formatting and markup](#5-formatting-and-markup): marks, decoration, and artifacts

---

## 1. Lexical (word choice)

Most entries here are `[strip]`: replace the word and keep the sentence.
Watch for clusters; one "leverage" means little, while five style words in one paragraph mark the text.

### Magic adverbs — [strip]

An adverb such as "quietly", "deeply", "fundamentally", "remarkably", or "arguably" makes an ordinary observation sound significant.
Avoid: "quietly orchestrating workflows", "the one that quietly suffocates everything else".
Fix: delete the adverb, or state the significance with a fact.

### "Delve" and the AI vocabulary — [strip]

A set of words that models use far more than people do: delve, utilize, leverage (as a verb), robust, streamline, harness, certainly, additionally, moreover.
Studies of published prose since 2023 find that the shift is in style words like these, not in content (see `ATTRIBUTION.md`).
Avoid: "Let's delve into the details", "leverage these robust frameworks".
Fix: use the plain word, or omit it: "look at", "use".

### "Tapestry", "landscape", and ornate nouns — [strip]

A grand noun stands where a plain one would do: tapestry for anything interconnected, landscape for any field, and paradigm, synergy, ecosystem, realm, and interplay.
Avoid: "the rich tapestry of human experience", "navigating the complex landscape of modern AI".
Fix: name the actual thing.

### Press-release phrases — [strip]

A figure of speech worn smooth by repetition does not do any work: game-changer, perfect storm, low-hanging fruit, move the needle, paradigm shift, silver bullet, sea change, tip of the iceberg, double-edged sword.
Orwell's first rule covers them: never use a figure of speech you are used to seeing in print.
If a phrase would sit unremarked in any company's press release, it does not say anything specific in yours.
The "Dead metaphor" entry in section 3 covers the other failure, a fresh image repeated until it dies.
Avoid: "a perfect storm of factors made this a genuine game-changer".
Fix: say what the phrase stands for: which factors coincided, and how far the needle moved.

### Copula avoidance ("serves as") — [strip]

The writer replaces "is", "are", or "has" with a grander verb: serves as, stands as, marks, represents, features, boasts.
Models are trained to avoid repeating words, and the plain copula is the word they avoid.
Avoid: "The building serves as a reminder of the city's heritage."
Fix: use "is", "are", or "has" where it is accurate: "The building is a reminder of the city's heritage."

### Empty intensifiers — [strip]

"Very", "highly", "extremely", and "incredibly" prop up a weak adjective.
Fix: cut the intensifier, or replace the pair with a stronger single word or a fact.

### Stacked qualifiers — [strip]

Hedges pile up until every claim sounds uncertain: "it could potentially be argued that the policy might have some effect".
Watch for "to be fair", "it's also possible", "could potentially", "might arguably", and "in some cases it may".
Fix: keep the hedges the source supports and cut the rest: "The policy may affect outcomes."
If the claim without its hedges says more than the source supports, the claim itself is the defect, and you need to rewrite it.
The editorial register puts the limit at hedging a conclusion the evidence already supports (see `register-editorial.md`).

### Filler transitions — [strip]

A connective signals a turn without making one: "it's worth noting", "it bears mentioning", "importantly", "interestingly", "notably".
Avoid: "It's worth noting that this approach has limitations."
Fix: delete the transition and state the point, or state the real connection.

### Invented concept labels — [rewrite]

The writer coins an abstract label that sounds analytical and does not have an argument behind it, usually a domain word plus paradox, trap, creep, divide, vacuum, or inversion: "the supervision paradox", "the acceleration trap", "workload creep".
The label names a conclusion so the writer can skip the argument for it, and several in one piece are a strong signal.
Fix: make the argument, or use the established term if one exists.
A label is craft when the passage has already proved what it names: a "verification tax" coined after the mechanism is argued earns its place, while "the supervision paradox", asserted and never shown, does not.
The argument comes first, and the label follows it.

### Noun stacks — [rewrite]

Three or more nouns form a modifier chain and leave the relations between them for the reader to work out: "dry-run write prevention", "existing xfailed lazy-intermediate Lookup behavior", "a horror movie soundtrack generator".
A stack often forms a phrase the reader has never seen ("class-time shutdown requirement"), and it can group two ways, as in the headline "Squad Helps Dog Bite Victim".
Fix: give the nouns their relations back with verbs and prepositions: "new tests check that a dry run does not change anything".
An established compound such as "HTTP request header" or "unit test suite" is a term; the test is whether the reader has met the whole phrase before.
Invented concept labels are one kind of noun stack.

### Nouns used as verbs — [strip]

The writer uses a noun as a verb where no such verb is in common use: "calendar it", "footnote it", "ticket this".
The reader has to stop and work out what part of speech the word is.
Fix: use the conventional verb phrase: "add it to your calendar", "put it in a footnote", "open a ticket for this".
Conversions that are already conventional, such as "email", "bottle", and "google", are fine.

---

## 2. Syntactic (sentence patterns)

Most entries here are `[rewrite]`: the construction is the tell, so you recast the sentence; replacing one word does not fix it.

### Negative parallelism — [rewrite]

"It's not X; it's Y" is the most widely recognized AI tell.
It presents every point as a surprising correction, which makes ordinary claims sound profound.
The causal variant "not because X, but because Y" is the same device.
One contrast can sharpen a point; three in one piece become a rhythm the reader notices.
Avoid: "It's not bold.
It's backwards." / "Half the bugs you chase aren't in your code.
They're in your head."
Fix: state the main point directly: "Memory is a navigable workspace with structure."
"X rather than Y", "X instead of Y", and "X, not Y" are the same device in other syntax, so removing one form tends to increase the others; count every form together.
Keep a contrast only where the reader would otherwise believe Y, at about one per page, and do not put one in a heading.
When a contrast does correct a real belief, the positive statement usually reads better.

### "Not X. Not Y. Just Z." countdown — [rewrite]

The writer negates two or more things to build tension before the reveal, as if narrowing toward the truth.
Avoid: "Not a bug.
Not a feature.
A fundamental design flaw."
Fix: lead with Z and support it.

### Self-answered rhetorical question ("The X? A Y.") — [rewrite]

The writer asks a question no reader asked, then answers it at once for drama.
Avoid: "The result?
Devastating." / "The scary part?
This attack vector is perfect for developers."
Fix: make the assertion directly: "The result was devastating."

### Anaphora abuse — [rewrite]

Several sentences in a row open with the same words.
Avoid: "They assume users will pay.
They assume developers will build.
They assume ecosystems will emerge."
Fix: combine them into one sentence, or vary the openings and keep only the sentences that carry information.

### Tricolon abuse — [rewrite]

The writer groups items in threes by habit, often several groups in a row, or extends the pattern to four and five.
One group of three can be elegant; three groups in a row are a reflex.
Avoid: "Products solve problems; platforms create worlds.
Products scale linearly; platforms scale exponentially."
Fix: list what is there: two items if there are two, five if there are five.

### Superficial "-ing" tails — [rewrite]

A participle phrase added to the end of a sentence claims significance and does not say anything: "highlighting its importance", "reflecting broader trends", "underscoring its role as a dynamic hub".
Avoid: "...contributing to the region's rich cultural heritage."
Fix: delete the tail, or make it a sentence with a direct verb and a real claim.

### False ranges ("from X to Y") — [rewrite]

"From X to Y" implies a scale with a meaningful middle; models use it to join two loosely related things.
Avoid: "From innovation to cultural transformation", where nothing lies between the two.
Fix: list the items plainly, or name the actual scale.

### Gerund fragment litany — [rewrite]

After a claim, a series of verbless fragments illustrates it: "Fixing small bugs.
Writing straightforward features.
Implementing well-defined tickets."
The claim already said everything, and the fragments add only cadence and length.
Fix: cut the fragments, or fold one concrete example into the claim.

### Things that act like people — [rewrite]

An inanimate subject takes a verb that normally needs a person or an animal, as shorthand for a longer plain phrase: "this asymmetry bites" (causes failures), "`is_file()` swallows that and returns False" (catches the error), "the whole conversation is eating its own tail".
Readers use animacy to parse a sentence, so the mismatch makes them read it twice.
Fix: name what happens in plain words: "this asymmetry causes failures", "`is_file()` catches the error and returns `False`".
Conventional verbs for software and documents, such as "returns", "accepts", "raises", and "lists", are not this tell.
"Abstraction or document as agent" in section 4 is the related case, where a concept or the text itself acts in order to sound authoritative.

### Dropped signposts — [strip]

The writer removes an optional "that" or relative pronoun, so the reader cannot see where a clause starts: "the fix the reviewer flagged in the second pass broke the build", "make sure the config the installer writes is valid".
People keep the optional word more often when the clause after it is long or hard to predict.
Fix: restore "that" where a clause begins after a noun, or after verbs such as "make sure", "found", and "said": "the fix that the reviewer flagged in the second pass broke the build".
A short, predictable clause can go without it ("the file I sent").

### Negated noun ("verb no noun") — [strip]

The writer negates the object instead of the verb: "the change breaks no rule", "Sentinel adds no declarations and reports nothing", "a standard review dispatches no list builder", "the function has no side effects".
The clipped form reads as terse spec-speak, and repeated through a piece it makes the prose tiring.
Fix: negate the verb: "the change does not break a rule", "Sentinel does not add a declaration, nor does it report anything", "the function does not have side effects".
In an instruction, write "Do not edit the file", not "Edit no file".

### Long reach — [rewrite]

A long stretch of words separates a subject from its verb, or a modifier from what it modifies: "A cat who can always get up and away is a much calmer cat."
The reader holds the open phrase in memory until the sentence closes it.
Fix: put the long part last, or split it out: "A cat is much calmer when it can always get up and leave."

---

## 3. Discourse and structure

Every entry here is `[rewrite]`: these patterns work above the sentence, so a word-level pass leaves them intact.
Check the structure before you polish clauses.

### Short punchy fragment paragraphs — [rewrite]

Very short sentences or fragments stand as separate paragraphs to manufacture emphasis.
Avoid: "He published this.
Openly.
In a book.
As a priest."
Fix: join them into sentences that carry the thought, and keep a lone short sentence for one real beat.

### Listicle in a trench coat — [rewrite]

A list poses as prose by opening each paragraph with "The first...", "The second...", "The third...".
Models often do this after being told to stop making lists.
Avoid: "The first wall is...
The second wall is...
The third wall is..."
Fix: write paragraphs with topic sentences, or use an honest list if the items are short and parallel.

### Fragment-stack catalog entries — [rewrite]

A heading or bold label sits over verbless fragments that describe one item: "A self-hosted file-management platform.
13.9k stars.
Go backend, vanilla-JS frontend."
This form is common in tool surveys, landscape documents, and design docs, where writers defend it as reference structure.
A reference entry is one of many items that share a fixed set of fields; this is one item described with the verbs deleted.
Fix: write the entry as sentences with a subject ("Filestash is..."), and keep a real comparison of many items against the same columns as a table.

### Headings that name a topic without helping the reader — [rewrite]

In a piece read straight through, a heading that only names its topic or promises "why", "what", or "how" makes the reader read the section to learn its point.
Avoid: `## What the catalog measures` / `### The provider, and why it is the constrained role`.
Fix: state the section's claim: `## Three roles, one contract each` / `### Search: the index must commit inside the metadata transaction`.
A label that promises brevity ("The thesis, in one line") and then runs for paragraphs breaks its own promise.
In a piece readers navigate, such as documentation or a reference, a conventional title ("How X works"), the thing's name, or the reader's question is the right heading; the tell there is a heading that squeezes the section into a summary phrase ("Read answers and their limits").

### Obvious-instruction sentences — [rewrite]

A sentence tells the reader to do what reading already implies, or restates the sentence before it.
Avoid: after "The three roles are the metadata store, the blob store, and the search provider," the sentence "Read each candidate against all three."
Fix: delete it and open with the substantive claim.
Before you delete, check that the sentence does not link its neighbors; a sentence that carries the thread from one idea to the next stays (SKILL.md drafting rule 6).

### Empty "not one thing" openers — [rewrite]

A vague subject meets a setup device: "A backend is not one thing", "X is more than just Y".
Fix: lead with the concrete claim and an informative subject: "A backend plays up to three roles, each with its own contract."

### Arguing with no one — [rewrite]

The text answers an objection, or rejects an alternative, that appears nowhere else in the piece.
A pre-emptive defense answers a critic the text never names, and a fake alternative raises an option only to dismiss it.
Both are usually left over from an earlier draft, and several unrelated rejections close together are a stronger signal than one.
Avoid: "I'm not saying X." / "Don't get me wrong."
Fix: delete the defense and state the claim it was guarding.
Where a reader would really weigh the alternative, keep it and give the real reason it loses; an objection attributed to a named source and answered in full is argument.
The editorial register runs on answered counterarguments, so judge by whether anyone holds the position (see `register-editorial.md`).

### Fractal summaries — [rewrite]

"Tell them what you'll say; say it; tell them what you said" is applied at every level, so each subsection, each section, and the document all get a summary.
Avoid: "In this section we'll explore... [3,000 words] ...as we've seen in this section."
Fix: cut the preview and the recap, and let the content stand.

### Signposted conclusion — [rewrite]

The writer announces the ending with "In conclusion", "To sum up", or "In summary", and the announcement does not give the reader anything.
Fix: end on the last substantive point, and delete the signpost.

### One-point dilution — [rewrite]

The writer restates a single argument many ways across thousands of words, with new metaphors and framings that do not add anything, so that it feels comprehensive.
Fix: make the point once, support it, and stop.

### Content duplication — [rewrite]

Whole sections or paragraphs repeat almost word for word, which happens when a model loses track of a long piece.
Fix: delete the duplicate and keep the stronger version.

### Register drift — [rewrite]

The voice, formality, or vocabulary shifts partway through a piece: a precise technical section lapses into marketing, or a formal memo turns chatty.
The shift often marks the join between a passage a person wrote and a generated one.
Fix: choose the target register, hold it from start to end, and rewrite the join.

### Dead metaphor — [rewrite]

The writer latches onto one metaphor and repeats it five to ten times across the piece.
Avoid: "walls and doors" used thirty times; "the ecosystem needs ecosystems to build ecosystem value".
Fix: introduce a metaphor once, use it, and move on.
In technical and instructional prose, judge a figure by the work it does, not by how often it appears.
A metaphor that clarifies earns its place, even on first use.
What fails on first use is decorative substitution: a vivid word in place of a plain one with the same meaning, such as "shape" for structure, "rung" for level, or "budget" for effort, which makes the reader decode an image where a term would be faster.
Fix decorative substitution on sight, as you would copula avoidance.
A term the argument has already earned, such as the "verification tax" under "Invented concept labels", is craft.

### Historical-analogy stacking — [rewrite]

The writer lists companies or eras in quick succession to borrow authority, especially in technical writing.
Avoid: "Apple didn't build Uber.
Facebook didn't build Spotify.
Stripe didn't build Shopify."
Fix: keep the one analogy that does work, and develop it.

### "Despite its challenges" formula — [rewrite]

The writer acknowledges problems only to dismiss them, on a fixed pattern: "Despite its [positives], [subject] faces challenges...
Despite these challenges, [optimistic close]."
Fix: state the real obstacle and what follows from it, or cut the gesture.

### Engineered symmetry — [rewrite]

This is the balanced, tidy voice that several entries above share, and it survives a word-level pass because no single word is wrong.
Find it by structure: contrasts on a loop, forced groups of three, convergence scaffolding ("three teams independently converged... this is not accidental"), and sweeping closers ("won the first fifty years; it will win the next ten").
Fix: keep at most one contrast per stretch, list what is there, state a finding without first announcing it, and close on a concrete claim.

---

## 4. Rhetorical stance (the "AI voice")

Every entry here is `[rewrite]`: each is a posture toward the reader and the material, not a phrase.

The first two entries perform wisdom and authority in place of stating the point.
They appear in explanatory and instructional prose, where each figure is used only once and so escapes the density rule that applies to dead metaphor.
Ask whether the line draws attention to itself as writing.
In technical, instructional, and most professional prose, the reader needs to see through the sentence to its content, so a sentence the reader admires as prose has failed.
In editorial and persuasive writing one earned maxim is a legitimate device, so judge both entries by the register (see `register-editorial.md`).

### Maxim as instruction (sententious voice) — [rewrite]

The writer casts a directive or a plain fact as a general truth or a crafted definition, so the line reads as wisdom where the reader needed an instruction.
Look for a short, self-contained statement that generalizes, an emphatic ending ("and nothing else", "is what needs an argument", "becomes permanent"), or a definition phrased for its sound.
Avoid: "Refactor changes the shape of working code and nothing else." / "A shim added for safety becomes permanent." / "Backups you have not tested are backups you do not have."
Fix: state the directive or fact plainly: "Refactor changes code structure only; it does not change behavior." / "Test your backups; an untested backup may not restore."
If the line could serve as an epigraph or a poster, rewrite it as the instruction it stands for.

### Abstraction or document as agent — [rewrite]

An abstract noun, or the text itself, is the subject of an active verb, so a concept appears to act and no one is named as doing the work.
This is the abstract form of copula avoidance (section 1) and is related to self-narration (below).
Avoid: "This report recommends caution." / "The data demands a rethink." / "Verification licenses the change." / "Requirements arrive from three places."
Fix: name the real actor (the writer, the reader, you, or the system) and the concrete action: "We recommend caution." / "A change is safe only once verification confirms it."

### Significance and stakes inflation — [rewrite]

The writer makes everything world-historical, so a post about API pricing becomes a meditation on civilization.
Watch for "pivotal", "crucial", "vital", "testament", "marks a shift", "will define the next era", and "reshape how we think about everything".
Fix: state the specific consequence at its actual scale.

### Promotional tone — [rewrite]

Marketing adjectives stand in for description: vibrant, stunning, world-class, groundbreaking, must-visit, nestled, seamless.
Fix: describe the thing neutrally and add a concrete detail.

### Notability padding — [rewrite]

The writer drops the names of media outlets, makes vague claims of "coverage", or cites follower counts that do not bear on the point.
Fix: give one specific, relevant example, or cut the claim.

### Vague attribution — [rewrite]

A claim is pinned to unnamed authorities, such as "experts say", "observers note", "industry reports", or "some critics argue", often turning one source into many.
Fix: name the source, or remove the claim.

### Vague connection — [rewrite]

The writer asserts that two things are related without naming the relation: "associated with", "in association with", "connected to", "in connection with", "linked to", "tied to".
"He was associated with the leadership of ExampleCorp" does not say whether he ran the company, sat on its board, or consulted for it.
Vague attribution hides the source; this entry covers the hidden relation.
Avoid: "The concerts were organised in connection with the anniversary celebrations."
Fix: name the relation the source gives: "The concerts were part of the anniversary celebrations."
Where the source does not state the relation, keep the vague wording, because a specific relation you invented is a worse failure than the tell.

### Fabricated or broken citations — [rewrite]

A citation looks rigorous and does not have anything behind it: a broken link, an invalid DOI or ISBN, a page number that does not exist, a search-results link used as a source, or a reference to a section, table, work, or "see also" entry that is tangential, points nowhere, or was never written.
Fix: check every link and identifier, cite the specific source or cut the claim, and remove cross-references that point nowhere.

### "Here's the kicker" false suspense — [rewrite]

A transition promises a revelation before an ordinary point: "here's the thing", "here's where it gets interesting", "here's what most people miss".
Fix: state the point without the buildup.

### "Think of it as" patronizing analogy — [rewrite]

The writer reaches for "think of it as..." or "it's like a..." by habit, as if the reader needed a metaphor for everything, and the metaphor is often less clear than the concept.
Avoid: "Think of it like a highway system for data."
Fix: explain the thing directly, and add an analogy only when it makes the concept clearer.

### "Imagine a world where" futurism — [rewrite]

The writer sells an argument by asking the reader to imagine the good things that follow from agreeing.
Fix: make the case from evidence.

### False vulnerability — [rewrite]

The writer performs self-awareness, breaking the fourth wall or admitting a bias in a polished, risk-free way.
Avoid: "And yes, I'm openly in love with the platform model." / "This is not a rant; it's a diagnosis."
Fix: cut it, or make the admission specific and give it a consequence.

### "The truth is simple" — [rewrite]

The writer asserts that a point is obvious, clear, or simple in place of showing it, and the assertion usually marks a point that needs support.
Avoid: "History is unambiguous on this point." / "The reality is simpler and less flattering."
Fix: show the point, and delete the claim that it is obvious.

### "Let's break this down" pedagogy — [rewrite]

The writer takes a teacher's voice with expert readers: "let's unpack this", "let's explore", "let's dive in".
Fix: present the material.

### Moral instruction — [rewrite]

The analysis stops and becomes a sermon: "governments must act now", "this cannot be allowed to continue", "we should all recognize that...", "it is vital that people understand...".
The reader gets a verdict where the evidence should be.
Fix: state the case and its consequence, and let the imperative follow: "the case for acting is strong, and each quarter of delay costs about $2m."

### Preamble and self-narration — [rewrite]

The text describes the work in place of doing it: a paragraph that restates the task before answering, an overlong recap of what changed, "in this piece I will argue", or process notes left from a draft.
Fix: cut it and open on the substance.

### Sycophancy and chatbot leakage — [strip]

Excess praise or agreement, or phrases from an assistant's replies, appear in the text: "Great question", "Of course", "Hope this helps", "Let me know".
Fix: remove them, unless the piece is a message where that courtesy is normal (see `register-correspondence.md`).

### Generic positive conclusions — [rewrite]

The piece ends on optimism with no specifics: "the future looks bright", "the possibilities are endless".
Fix: close on a concrete next step, fact, or open question.

### Formulaic challenges and future sections — [rewrite]

A boilerplate "Challenges" or "Future outlook" section does not name a specific obstacle or date.
Fix: name the concrete obstacle, date, or action, or drop the section.

---

## 5. Formatting and markup

Most entries here are `[strip]`: mechanical habits and leftover artifacts.
A person typing in an editor produces straight quotes and plain lists.

### Em-dash overuse — [strip]

The writer uses em dashes for every pause and aside; a person might use two or three in a piece, a model twenty.
Fix: replace most of them with commas, parentheses, or periods.

### Bold labels on list items — [strip]

Each list item opens with a bold keyword or a bold label and a colon, and the items stand in for paragraphs.
Fix: in body prose, turn the items into sentences; in a real list, drop the bold unless the label is a term being defined.

### Unicode decoration — [strip]

Arrows (→, ⇒) and curly quotes and apostrophes appear where a person typing would produce `->` and straight quotes.
Fix: straighten the quotes, and replace each arrow with a word or `->`.

### Emojis — [strip]

Decorative emoji appear in headings, list items, or prose.
Fix: remove them.

### Title-case headings — [strip]

Headings use Title Case where the house style is sentence case.
Fix: change them to sentence case.

### Subject lines in body text — [strip]

An email-style "Subject:" line appears inside prose.
Fix: remove it.

### Knowledge-cutoff disclaimers — [strip]

The text says "as of my last update" or "based on the information available to me".
Fix: remove the disclaimer, and supply a verified fact if the reader needs one.

### Placeholder and phrasal templates — [strip]

Scaffolding is left in the text: "This section will cover...", "[Insert example here]".
Fix: replace it with real content, or delete it.

### Generator and markup artifacts — [strip]

A model or a paste leaves stray tokens and broken markup: generator markers such as "oaicite", "contentReference", or a trailing "+1"; broken or mismatched markup; generic terms capitalized as if they were proper nouns; or a table that holds prose in place of rows.
Fix: delete the artifact, lowercase the generic term, and repair the markup.
