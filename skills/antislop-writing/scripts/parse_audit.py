#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12,<3.15"
# dependencies = [
#   "spacy>=3.8,<3.9",
#   "en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl",
# ]
# ///
"""Parse-based reading-cost measures for the antislop-writing skill (optional).

Report-only: parses a markdown document's body prose with spaCy and measures
two constructions that raise a reader's processing cost.

- Long dependency: a subject six or more words before its verb, so the reader
  holds the subject open across the gap. Also reports the document's mean
  dependency length.
- Reduced object relative clause: a relative clause with its own subject and no
  relativizer ("the bug the reviewer found broke the build").

Signed human prose uses both, so one instance is not a fault. Each report gives
the document's rates beside a human baseline and lists the flagged sentences as
places to reread; the reread decides. A document is flagged for rereading only
when a rate is well above the baseline (see FLAG_RATIO and FLAG_MIN_HITS, both
starting heuristics).

Usage:
    parse_audit.py FILE [FILE ...] [--json]
"""

from __future__ import annotations

import argparse
from functools import cache
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the skill directory
sys.path.insert(0, str(Path(__file__).resolve().parent))
from prose_audit import extract_body, split_sentences  # noqa: E402

# Starting heuristics.
LONG_DEP_GAP = 6  # this many words between a subject and its verb is a long dependency
FLAG_RATIO = 1.5  # a rate above this multiple of the baseline flags the document
FLAG_MIN_HITS = 2  # and only with at least this many instances, so one sentence cannot flag a short document

# Rates measured with this script on one signed human corpus: 38 blog posts
# (AIMLbling-about hugo/content/blog/*/index.md dated on or before 2026-07-14),
# 40,046 body words, 1,609 sentences (191 long dependencies, 77 reduced
# relatives). A point of reference, not a target: another writer will differ.
REFERENCE = {
    "long_dependency_per_100_sentences": 11.87,
    "reduced_relative_per_100_sentences": 4.79,
    "mean_dependency_length": 3.10,
}

SUBJECTS = {"nsubj", "nsubjpass", "csubj", "csubjpass"}
RELATIVIZERS = {"that", "which", "who", "whom", "whose", "where", "when", "why"}
RELATIVIZER_TAGS = {"WDT", "WP", "WP$"}
CODE_PLACEHOLDER = "CODESPAN"
_INLINE_CODE = re.compile(r"`[^`]+`")


@cache
def _nlp():
    import spacy

    return spacy.load("en_core_web_sm", disable=["ner", "lemmatizer"])


def _excerpt(sentence: str, limit: int = 140) -> str:
    return sentence if len(sentence) <= limit else sentence[: limit - 1] + "…"


def _verb_anchor(verb) -> int:
    """Index of the first word of the verb group (an auxiliary, if one precedes the verb)."""
    auxes = [t.i for t in verb.children if t.dep_ in ("aux", "auxpass") and t.i < verb.i]
    return min([verb.i, *auxes])


def long_dependencies(sent) -> list[str]:
    """Subjects separated from their verb group by LONG_DEP_GAP or more words."""
    hits = []
    for tok in sent:
        if tok.dep_ in SUBJECTS and tok.i < tok.head.i:
            end = _verb_anchor(tok.head)
            gap = sum(1 for t in sent.doc[tok.i + 1 : end] if not t.is_punct)
            if gap >= LONG_DEP_GAP:
                hits.append(f"{tok.text} … {sent.doc[end].text} (gap {gap})")
    return hits


def dependency_length(sent) -> tuple[int, int]:
    """Sum and count of arc lengths over non-punctuation arcs, root excluded."""
    total = n = 0
    for tok in sent:
        if tok.dep_ == "ROOT" or tok.is_punct or tok.head.is_punct:
            continue
        total += abs(tok.i - tok.head.i)
        n += 1
    return total, n


def reduced_relatives(sent) -> list[str]:
    """Relative clauses after their noun with their own subject and no relativizer."""
    hits = []
    for tok in sent:
        if tok.dep_ != "relcl" or tok.i < tok.head.i:
            continue
        kids = list(tok.children)
        # A relativizer can sit below the verb rather than on it ("whose token expired").
        between = list(sent.doc[tok.head.i + 1 : tok.i])
        if any(k.lower_ in RELATIVIZERS or k.tag_ in RELATIVIZER_TAGS for k in [*kids, *between]):
            continue
        if any(k.dep_ in ("nsubj", "nsubjpass") for k in kids):
            hits.append(f"{tok.head.text} [{tok.text}]")
    return hits


def _rate(count: int, sentences: int) -> float | None:
    return round(100 * count / sentences, 2) if sentences else None


def analyze(sentences: list[str]) -> dict:
    """Measure both constructions over a list of sentences."""
    long_dep: list[dict] = []
    reduced: list[dict] = []
    long_count = reduced_count = dl_total = dl_n = 0
    texts = [_INLINE_CODE.sub(CODE_PLACEHOLDER, s) for s in sentences]
    for sentence, doc in zip(sentences, _nlp().pipe(texts), strict=True):
        dep_hits: list[str] = []
        orc_hits: list[str] = []
        for sent in doc.sents:
            dep_hits.extend(long_dependencies(sent))
            orc_hits.extend(reduced_relatives(sent))
            total, n = dependency_length(sent)
            dl_total += total
            dl_n += n
        long_count += len(dep_hits)
        reduced_count += len(orc_hits)
        if dep_hits:
            long_dep.append({"hits": dep_hits, "sentence": _excerpt(sentence)})
        if orc_hits:
            reduced.append({"hits": orc_hits, "sentence": _excerpt(sentence)})
    return {
        "sentences": len(sentences),
        "long_dependency": {
            "count": long_count,
            "per_100_sentences": _rate(long_count, len(sentences)),
            "sentences": long_dep,
        },
        "reduced_relative": {
            "count": reduced_count,
            "per_100_sentences": _rate(reduced_count, len(sentences)),
            "sentences": reduced,
        },
        "mean_dependency_length": round(dl_total / dl_n, 2) if dl_n else None,
        "dependency_arcs": dl_n,
    }


def _document_flags(stats: dict) -> list[str]:
    flags = []
    for key, label in (("long_dependency", "long dependencies"), ("reduced_relative", "reduced relatives")):
        feature = stats[key]
        baseline = REFERENCE[f"{key}_per_100_sentences"]
        rate = feature["per_100_sentences"]
        if rate is not None and feature["count"] >= FLAG_MIN_HITS and rate > FLAG_RATIO * baseline:
            flags.append(
                f"{label}: {rate}/100 sentences is above {FLAG_RATIO}× the baseline {baseline}/100 — "
                "reread the sentences listed below"
            )
    return flags


def audit_file(path: Path) -> dict:
    """Audit one markdown file and return its rates, flagged sentences, and document flags."""
    body = extract_body(path.read_text(encoding="utf-8"))
    stats = analyze(split_sentences(body))
    return {
        "file": str(path),
        "words": len(body.split()),
        **stats,
        "reference": REFERENCE,
        "flag_rule": f"rate > {FLAG_RATIO}× baseline and at least {FLAG_MIN_HITS} instances (starting heuristic)",
        "flags": _document_flags(stats),
    }


def render_report(result: dict) -> str:
    """Format one audit result as a human-readable report block."""
    ref = result["reference"]
    lines = [f"== {result['file']} ==", f"body words: {result['words']}, sentences: {result['sentences']}"]
    for key, label in (("long_dependency", "long dependencies"), ("reduced_relative", "reduced relatives")):
        feature = result[key]
        lines.append(
            f"{label}: {feature['count']} ({feature['per_100_sentences']}/100 sentences; "
            f"baseline {ref[f'{key}_per_100_sentences']}/100)"
        )
    lines.append(
        f"mean dependency length: {result['mean_dependency_length']} (baseline {ref['mean_dependency_length']})"
    )
    if result["flags"]:
        lines.append("flagged for rereading:")
        lines.extend(f"  - {flag}" for flag in result["flags"])
    else:
        lines.append("rates: nothing flagged")
    for key, label in (("long_dependency", "long dependency"), ("reduced_relative", "reduced relative")):
        if result[key]["sentences"]:
            lines.append(f"places to reread ({label}; one instance is not a fault):")
            lines.extend(f"  - {', '.join(s['hits'])} :: {s['sentence']}" for s in result[key]["sentences"])
    lines.append(f"flag rule: {result['flag_rule']}")
    lines.append(
        "reference (one signed human corpus; a comparison point, not a target): "
        f"long dependencies {ref['long_dependency_per_100_sentences']}/100 sentences, "
        f"reduced relatives {ref['reduced_relative_per_100_sentences']}/100 sentences, "
        f"mean dependency length {ref['mean_dependency_length']}"
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """CLI entry point: audit each file and print a report or JSON."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="+", type=Path, help="markdown files to audit")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of a report")
    args = parser.parse_args(argv)

    results = [audit_file(path) for path in args.files]
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print("\n\n".join(render_report(r) for r in results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
