# Lightweight Developments

Lightweight Developments is a personal Codex skill set for maintaining existing SaaS products and internal tools. It turns informal requests into the smallest engineering workflow that is still reliable: a short contract for bounded changes, evidence-first diagnosis for failures, guarded read-only analysis for production data, and a fuller specification path only for genuinely large features.

The skills are written in English and use the open Agent Skills layout. Each skill includes UI metadata in `agents/openai.yaml` and a reusable output asset. Scripts are included only where deterministic checks improve reliability.

## Install or use

The project-local skills live under `.agents/skills/`. Copy that directory into a target repository, or copy selected skill folders into that repository's own `.agents/skills/` directory. Review and merge the accompanying `AGENTS.md` rules instead of blindly replacing an existing project file.

Start with natural language. Codex should select one primary skill, optionally `engineering-quality`, and at most one review skill when the risk justifies it. Explicit skill invocation remains available when routing needs correction.

## Quick workflow map

```text
Natural request
├─ small behavior change ─→ brief-to-mini-spec ─→ implement + engineering-quality ─→ optional built-in code review
├─ bug or incident       ─→ diagnose ─→ Fix Contract ─→ authorized fix ─→ optional built-in code review
├─ system understanding ─→ read-module / read-code-horizontally / read-code-vertically / read-state-and-model
├─ design quality gap   ─→ excellence-gap ─→ gap report, no edits
├─ production data      ─→ production-database-analysis ─→ read-only findings
├─ backfill job         ─→ backfill-task ─→ resumable, idempotent job design
├─ rules or decisions   ─→ challenge-review (Decision logic) ─→ no change, or Mini Spec
├─ challenge a spec     ─→ challenge-review (Contract); diffs use built-in code review
├─ pause or transfer    ─→ session-handoff
├─ planned bulk work    ─→ /transfer-job (explicit invocation only) ─→ Pi executes, Claude verifies
└─ merge or deploy      ─→ ship-change (explicit authorization only)
```

Work larger than a Mini Spec (new states, schema changes, permissions, external systems, hard rollback) is reported back to the user, who decides how to proceed. The old formal Spec path is deprecated; see `DESIGN.md`.

See the [complete user guide](docs/USER-GUIDE.md) for branch purposes, steps, examples, composition, and safety boundaries.

## Documents

- `docs/USER-GUIDE.md` is the practical manual and visual workflow map.
- `DESIGN.md` explains the workflow, boundaries, and directory layout.
- `ROUTING.md` is the compact selection guide and overlap audit.
- `AGENTS.md` supplies a minimal engineering baseline for repositories using the pack.

Deprecated skills (`brief-to-spec`, `spec-to-plan`, `implement-plan`, `verify-change`, `verify-spec`, `review-spec`, `spec-explainer`, `doubt-review`, `logic-audit`) are kept under `.agents/deprecated-skills/` for history only. They are not installed or routed to. `spec-explainer` was folded into `brief-to-mini-spec`; `doubt-review` and `logic-audit` were folded into `code-review`.

## Project tooling

The root `catalog.yaml` is the machine-readable pack inventory. The project tools use only the Python standard library:

```bash
uv run python scripts/validate_pack.py
uv run python scripts/audit_descriptions.py --threshold 0.35
uv run python -m unittest discover -s tests -v
uv run python scripts/package_skills.py
```

`validate_pack.py` checks skill metadata, UI metadata, signatures, assets, catalog coverage, and relative links. `audit_descriptions.py` surfaces likely routing overlap for human review. `package_skills.py` creates deterministic full-pack and per-skill ZIP files plus SHA-256 checksums under `dist/`.

One active skill includes a focused helper: `production-database-analysis/scripts/check_sql_read_only.py` conservatively rejects obviously unsafe SQL before database execution. It cannot replace server-enforced read-only credentials, transactions, timeouts, or human review.

## References used for design

This pack was independently written. Its structure was informed by the open Agent Skills specification and by the composable, evidence-oriented ideas in Superpowers. No text was copied from either project.

- Agent Skills specification: https://agentskills.io/specification
- Superpowers: https://github.com/obra/superpowers

— NiuNiu Tang
