# Anti-Cheat Checklist

Run this over the diff before declaring tests done. Any hit needs a contract reason written next to the change, or it is reverted.

## In test files

- [ ] An assertion was removed, loosened (`toEqual` → `toBeDefined`, exact → `toContain`, `==` → `>=`), or its expected value changed.
- [ ] A test was deleted, renamed away, or moved out of the suite's discovery path.
- [ ] `skip`, `xfail`, `.only`, `todo`, `@pytest.mark.skip`, `it.skip`, or a conditional early `return` was added.
- [ ] A `try/catch` or `pytest.raises(Exception)` that swallows the real failure was added.
- [ ] A timeout, retry count, or tolerance was widened.
- [ ] A snapshot or golden file was regenerated. Read the diff of the snapshot itself: does the new output match the contract?
- [ ] An expected value is computed by calling production code or a helper it shares.
- [ ] A project-owned module, or the unit under test, is mocked.

## In production code

- [ ] A branch checks for a test-only input, environment variable, or flag (`if NODE_ENV === 'test'`, magic IDs, hard-coded return values).
- [ ] A comment names a specific test.
- [ ] Error handling was changed only so that a test stops seeing an error.

## In configuration

- [ ] Test discovery patterns, coverage thresholds, or mutation thresholds were lowered.
- [ ] CI steps were removed or made non-blocking.

— NiuNiu Tang
