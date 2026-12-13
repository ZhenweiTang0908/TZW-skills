# Mutation Check

Coverage shows which lines ran; mutation testing shows whether any assertion would notice them being wrong. LLM-written suites often reach high coverage with a low mutation score, so use mutation results, not coverage, to judge a suite.

## Manual version (always available)

For each key test, make one deliberate break in the code it targets, run the test, confirm it fails, restore:

- flip a comparison (`<` ↔ `<=`, `==` ↔ `!=`)
- change a boundary (`+1`, `-1`, `0`)
- return early or return a default value
- drop a write, an event, or a permission check
- swap two arguments of the same type

Restore with version control (`git diff` must be empty for production files afterwards), not by hand.

## Tooling (core domain modules only; it is slow)

| Stack | Tool | Scoped run |
|---|---|---|
| TypeScript / JS | Stryker (`@stryker-mutator/core` + Vitest or Jest runner) | `npx stryker run --mutate "src/orders/**/*.ts"` |
| Python | mutmut | `mutmut run --paths-to-mutate src/orders/` then `mutmut results` |

Scope to the changed module; a full-repo run is rarely worth it.

## Reading the result

- **Survived mutant** → an assertion is missing or too weak. Add or sharpen a test that kills it.
- **Equivalent mutant** (the change does not alter behavior) → ignore; do not write a test for it.
- **No coverage** → that code is not exercised; decide whether it needs a test or is dead.
- Do not chase 100%. Kill survivors in logic the contract cares about.

— NiuNiu Tang
