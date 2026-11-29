---
name: schema-checks
description: Schema snapshot and conformance checks for sdd-verify Phases 3 and 7. Loaded by SKILL.md Phase 3 and Phase 7.
---

# Schema Checks

## 1. Phase 3: Generate Schema Snapshot

If `.specs/.sdd/schema-config.yaml` exists, regenerate "after" snapshots **now**, before evidence classification, so the schema diff is available as VERIFIED evidence in Phase 4.

1. Generate snapshots into `.specs/changes/<name>/schemas/after/`.
2. Compute the before→after diff and store the diff path for Phase 4 and Phase 7 to consume.

If no schema config exists, apply the missing-config policy in `references/sdd-schema.md` § 4: warn when `.specs/schemas/` holds snapshots, and skip silently when it does not.
Phase 7 is where the diff is interpreted against the spec; this phase only produces the artifact.

## 2. Phase 7: Check Conformance

If Phase 3 produced a schema diff:

1. **Schema-vs-schema diff** (before → after) — what was added, modified, removed?
   Does this align with `schemas/expected.md` (if present)?
2. **Schema-vs-spec cross-check**:
   - ADDED requirements describing API or data shapes: does the schema confirm the change?
     Flag as CRITICAL if missing.
   - REMOVED requirements: is the corresponding schema element actually gone?
     Flag as WARNING if still present.
   - MODIFIED requirements: does the schema change match the new behavior?
3. **Drift detection** — schema changes with no corresponding spec requirement: flag as WARNING ("Schema shows new `<field/endpoint>` — not covered by any requirement").
4. **Authored schema check** — if the repo contains a committed authored schema (e.g., a hand-maintained `openapi.yaml`), diff it against the newly generated snapshot.
   Flag genuine divergences as WARNING; tolerate documented additions (e.g., vendor extensions, computed fields) noted in `design.md`.

If `schemas/expected.md` exists but Phase 3 was skipped (no `schema-config.yaml`), note this in the report — the user expected schema tracking but it was not configured.
