---
name: challenge-review
description: Challenge a spec, plan, migration, or design against its contract, or audit business rules, routing, state transitions, and prompts for counterexamples and needless complexity. Review only, reports evidenced findings by severity. Not for reviewing code diffs; use the built-in code review for that. [NIU]
metadata:
  author: NiuNiu Tang
  version: "0.4.0"
---

# Challenge Review (NIU)

Try to break an artifact or a rule system before it is built on. Prefer a few evidenced findings to a catalog of generic objections. Review only: do not edit unless the user explicitly asks for fixes.

## Pick a mode

| Mode | Use when | Target |
|---|---|---|
| **Contract** | A spec, plan, architecture decision, migration, or business claim needs an independent challenge against a contract | ARTIFACT + CONTRACT |
| **Decision logic** | Rules, routing, classification, state transitions, prompts, or conditional code need falsification, even without an incident | The rule system, plus what feeds and consumes it |

Choose the mode from the target. If unclear, pick the one that fits and say which one you used.

## Do not use when

- The target is a code diff or completed implementation: use the built-in `/code-review` (Claude Code) or `/review` (Codex).
- The user asks why a failure occurs: use `diagnose`.
- The user wants an artifact drafted or changed rather than challenged.
- The user wants to understand existing behavior without judging it: use the `read-*` skills.

## Mode: Contract

Read the contract before the artifact. Inspect referenced evidence directly when available. Ignore the author's defense and conclusions where possible.

1. Construct contract violations and counterexamples.
2. Test hidden assumptions about identity, ordering, timing, permissions, failure, scale, compatibility, rollback, and observability, as relevant.
3. Look for internal contradictions, missing cases, unsafe operations, hidden coupling, and claims without evidence.
4. Separate confirmed defects from plausible concerns and from questions needing an owner's decision.
5. Prioritize by consequence and likelihood. Do not manufacture objections to look adversarial.

Each finding names the violated contract term, the triggering condition, and the likely impact. Say when the contract is too vague to judge.

## Mode: Decision logic

1. State the decision's inputs, outputs, invariants, and precedence rules.
2. List assumptions: nullability, ordering, timing, identity, exclusivity.
3. Construct counterexamples at boundaries, overlaps, missing values, reordered events, and conflicting rules.
4. Check for contradictory outcomes, unreachable or uncovered states, duplicated decisions, and hidden coupling. For a prompt plus deterministic post-processing, audit both and their interaction.
5. Compare complexity to the behavioral distinctions actually required.
6. Propose the smallest simplification that preserves confirmed behavior, and say what would change if behavior is not identical. "No change warranted" is a valid conclusion.

Use small truth tables or state-transition tables only when they clarify real relationships. Request a product decision when correctness depends on an unstated policy.

## Output

Findings first, ordered by severity. Each has location or rule path, trigger, impact, evidence, and a focused remediation direction. End with residual risk, or say nothing actionable remains and name what was not verified. Use [the challenge review template](assets/challenge-review-template.md) when saving.

## Stop or escalate

- Escalate critical security or data-loss risk immediately; do not execute a proof that could cause harm.
- Route root-cause work for an observed failure to `diagnose`.

## Routing examples

- Contract: "Challenge this migration plan against the zero-data-loss and rollback requirements in the brief."
- Decision logic: "Is this order-status logic too strict? Find counterexamples and a simpler equivalent."
- Do not use: "Review my diff." (built-in code review)
- Do not use: "Classification started failing after yesterday's deploy." (`diagnose`)

— NiuNiu Tang
