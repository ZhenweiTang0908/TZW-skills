# Test Plan (internal working tool)

Fill this in before writing tests. It is not shown to the user.

Contract: <Mini Spec / Fix Contract / issue / reconstructed from code — name the source>

| # | Behavior (from the contract) | Oracle source | Level | Bug class caught | Red proof |
|---|---|---|---|---|---|
| 1 | Cancelling a paid order refunds the full amount | Contract §2; hand-computed 42.50 | integration (real DB) | state transition + persistence | failed before impl |
| 2 | Order total = sum of line items, for any items | Invariant (property test) | unit | arithmetic, rounding | mutant `+` → `-` caught |
| 3 | ... | | | | |

Columns:

- **Oracle source**: contract clause, hand calculation, known-good example, invariant, or blind subagent. Never "output of the code".
- **Level**: unit, integration (real DB or service), contract, E2E. Prefer the lowest level that still exercises the real collaborator.
- **Bug class caught**: boundary, invalid input, permission, concurrency, state transition, persistence, error path, arithmetic. Two rows with the same class and level are a merge candidate.
- **Red proof**: "failed before impl", or the break-and-restore mutation it caught.

Assumptions not settled by the contract:

- <assumption> → encoded in test `<name>`

— NiuNiu Tang
