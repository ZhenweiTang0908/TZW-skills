# Property Patterns

Use when the behavior has an invariant that is easier to state than to compute. Keep runs small locally (e.g. 100 cases) and larger in CI. Always keep the shrunk counterexample as a normal example test once it reveals a bug.

## The four patterns worth knowing

| Pattern | Property | Typical target |
|---|---|---|
| Round-trip | `decode(encode(x)) == x` | serializers, DTO mapping, URL/query builders, parsers |
| Invariant | a fact that holds for every input | order totals, stock never negative, sorted output is a permutation and ordered |
| Model / oracle | real system agrees with a trivially simple model | cache vs dict, repository vs in-memory list, state machine vs table |
| Idempotence / commutativity | `f(f(x)) == f(x)`; order of independent ops does not matter | normalization, retries, event handlers, backfills |

## TypeScript (fast-check + Vitest)

```ts
import fc from "fast-check";
import { test } from "vitest";

test("order total equals sum of line totals", () => {
  fc.assert(
    fc.property(
      fc.array(fc.record({ priceCents: fc.integer({ min: 0, max: 1_000_000 }), qty: fc.integer({ min: 1, max: 50 }) })),
      (items) => {
        const expected = items.reduce((s, i) => s + i.priceCents * i.qty, 0); // independent oracle
        return computeTotalCents(items) === expected;
      },
    ),
  );
});
```

Model-based state machines: `fc.commands` with a plain-object model.

## Python (Hypothesis + pytest)

```python
from hypothesis import given, strategies as st

@given(st.builds(Order, items=st.lists(item_strategy())))
def test_order_round_trips_through_json(order):
    assert Order.model_validate_json(order.model_dump_json()) == order
```

Model-based state machines: `hypothesis.stateful.RuleBasedStateMachine`.

## Pitfalls

- A property that re-implements the function is a mirror test. The oracle must be simpler or different in kind.
- Generators that filter most inputs (`assume`, `.filter`) silently test almost nothing; build valid inputs directly.
- Money in floats: generate integer cents.

— NiuNiu Tang
