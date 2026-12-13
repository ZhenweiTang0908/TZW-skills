---
name: test-writing
description: "Write or extend automated tests when the same agent also writes or changes the code under test: independent oracles, proof that each test can fail, no test tampering, boundary-only mocking, property and mutation checks. Use while adding tests for a feature, fix, or untested module; not for diagnosing failures, reviewing someone else's suite, or choosing a test framework. [NIU]"
metadata:
  author: NiuNiu Tang
  version: "0.1.0"
---

# Test Writing (NIU)

This skill omits general testing advice the agent already knows (naming, Arrange-Act-Assert, test pyramid, isolation). It covers what goes wrong when one agent writes both the code and its tests: the tests inherit the code's misunderstanding, assertions are too weak to fail, and a red test gets "fixed" by changing the test.

## Use when

Adding or extending tests for a feature, an authorized fix, a refactor safety net, or an untested module. Compose with `engineering-quality` during implementation and with `diagnose` when a fix needs a regression test.

## Do not use when

- The task is to find out why an existing test fails; use `diagnose`.
- The task is reviewing a change or suite; use the built-in code review.
- The question is framework or CI setup only, with no tests to write.

## Expected input

A behavioral contract (Mini Spec, Fix Contract, issue, or the user's words) and the code scope. The workflow runs without user review: do not ask the user to approve plans or tests. Without a written contract, reconstruct one from the request, docs, types, and call sites, and encode each assumption in a test name.

## Inspect first

The contract, existing tests and fixtures near the code, the test runner command, and which dependencies are cheap to run for real (database, queue, local services). Read the contract before the implementation, so expectations come from the contract, not from the code.

## Rules

### 1. The oracle must not come from the implementation

- Derive every expected value from the contract, a hand calculation, a known-good example, or a simpler independent method. Never call the code under test (or a helper it uses) to compute the expected value.
- Do not mirror the implementation's logic in the assertion. If the test reads like the function body, it proves nothing.
- When subagents are available, get the oracle blind: give a fresh subagent only the contract and the public signatures (no implementation, no conversation) and have it write the expected values or the test bodies. Where its expectations disagree with the code, decide by the contract, not by the code.
- Prefer exact, specific assertions (full value, exact error type and message, exact state change) over `toBeDefined`, `not None`, `length > 0`, `toHaveBeenCalled`.

### 2. Every test must be seen failing for the right reason

- New behavior: run the test before the implementation exists and confirm it fails on the assertion, not on an import or setup error.
- Tests for existing code: temporarily break the code (flip a condition, drop a boundary `+1`, return early, remove a write), confirm the test fails, then restore. Report which mutation each key test caught.
- A test that cannot be made to fail is deleted or rewritten, not kept for coverage.

### 3. Do not tamper with tests to get green

Never, to make a run pass: weaken or delete an assertion, update an expected value to match the output, add `skip`/`xfail`/`.only`/`todo`, widen a timeout or retry to hide flakiness, catch the exception inside the test, accept a snapshot without reading the diff, or add code paths that special-case test inputs.

Tests that existed before this task, or that passed earlier in it, are frozen. If one looks wrong, decide by the contract without asking: change it only when the contract clearly contradicts it, and put the contract reason in a comment next to the change. If the contract does not settle it, leave the test unchanged and failing, and fix the code or record it as unresolved. A red test is better than a dishonest green one. See [the anti-cheat checklist](references/anti-cheat-checklist.md).

### 4. Mock only at the system boundary

- Never mock the unit under test or code the project owns to make a test easy. Use real collaborators.
- Fake or stub only what is slow, nondeterministic, or external: clock, randomness, third-party HTTP, email/SMS, payment.
- Run the real database (Testcontainers or a disposable local instance) for persistence, queries, transactions, and constraints. A mocked repository cannot catch a wrong query.
- Control time, randomness, and ordering explicitly so tests are deterministic.

### 5. Fewer tests, each with a reason

Each test names the bug class it catches (boundary, invalid input, permission, concurrency, state transition, persistence, error path). Tests that catch the same class of bug are merged into one parameterized test. Do not add tests for trivial getters, framework behavior, or types the compiler already checks.

### 6. Use stronger techniques where they pay off

- **Property-based tests** for logic with clear invariants (money totals, parsers and serializers, state machines, sorting and filtering). Writing an invariant is a second, independent oracle. Patterns: [property patterns](references/property-patterns.md).
- **Mutation check** for core domain modules instead of a coverage target: surviving mutants show weak assertions. See [mutation check](references/mutation-check.md).
- **Contract tests** where two separately deployed parts meet (frontend–backend, service–service).

## Process

1. Draft the test plan internally with [the test plan template](assets/test-plan.md): behavior, oracle source, level, bug class. It is a working tool, not something to show the user. If subagents are available, have a fresh one challenge the plan against the contract (missing bug classes, oracles that come from the code) and fix what it finds.
2. Write the tests, red first (rule 2).
3. Implement or keep the code; run the suite until green without touching accepted tests (rule 3).
4. For key tests, do the break-and-restore check; for core modules, run the mutation tool if available.
5. Self-check (below), then report.

## Self-check

1. Diff the test files on their own: any loosened assertion, changed expected value, new skip, or deleted test? Each needs a reason from the contract.
2. Search new tests for expected values computed by calling production code.
3. Search for mocks of project-owned modules.
4. Run the full relevant suite, not only the new tests.
5. Check that test names describe behavior, so a failure explains itself.

## Output

The tests themselves. No plan, table, or per-test report for the user. In the primary workflow's final message, add one line: the test command and its result. Add a second line only for something still unresolved (a frozen test left red, an assumption the contract did not settle).

## Permissions and safety

This skill does not authorize changing the contract, editing frozen tests to pass, or running tests against shared or production data. Containers and databases used by tests are disposable and local.

## Stop or escalate

Do not stop for approval. Stop only when going on would require something this skill does not authorize: a design change to make the code testable (hidden globals, no seam for time or I/O) beyond the task's scope, or a real dependency that cannot run locally. Test what is reachable, skip the rest, and name it in the one unresolved line.

## Routing examples

- Use: After a Mini Spec for order cancellation is approved, write tests for the cancellation rules before implementing.
- Use: Add a regression test for a bug that `diagnose` localized, showing it fails before the fix.
- Do not use: "Why does this test fail in CI?" (`diagnose`).
- Borderline: The user asks to "raise coverage" of a module. Write a plan around bug classes and mutation results instead, and explain why coverage alone is not the goal.

— NiuNiu Tang
