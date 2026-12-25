---
name: test-first
description: Builds or changes behaviour by writing a failing test, making it pass and cleaning up, and improves weak or flaky tests. Use when someone asks for tests, TDD, better coverage, a regression test for a bug, or when new logic is added to a project that has tests. Not for prototypes someone says they will throw away, or for looks and layout.
---

# Test first

A test you have never seen fail proves nothing. It may test the wrong thing, or nothing at all.

## The round

1. **Choose one behaviour**, as a user or caller would say it: "an expired voucher is refused".
2. **Write the test**, in the project's own style, next to its siblings. Call the code as it should be called; this is where the interface is designed.
3. **Run it and see it fail**, for the expected reason. A typing error is not that. If it passes, the behaviour is there already or the test is wrong.
4. **Write the least code** that makes it pass.
5. **Run it, then the tests around it.**
6. **Clean up** while everything stays green: names, doubles, places. No new behaviour here.
7. Next behaviour. Start with the simplest, then the edges: none, one, many, too many, twice, wrong, not allowed.

**For a bug**, the test comes first too: it shows the bug, then the fix makes it pass. Take the fix out once to see that the test catches it.

If code was already written without a test, do not pretend. Write the test, break the code on purpose, see it fail, put it back.

## A good test

- Checks what comes out, not how it is done inside. It survives a rewrite.
- One reason to fail, and a name that says what broke.
- Expected values are written down, not calculated with the same formula as the code.
- Same result each time: fixed clock, fixed random seed, no order between tests, no real network.
- Real parts where they are quick: a real database in a container over a pretend one. Pretend only what is slow, costs money or belongs to others, and at the outer edge. A test full of pretend parts tests the pretence.
- Data in the test shows what matters: only the fields that play a part.

## When a test is hard to write

It is telling you about the code: it does too much, or reaches out in its middle. Separate deciding from doing: a plain function that decides, a thin shell that reads and writes. In old code without tests, first pin down what it does today, right or wrong, then change.

## Tests that fail now and then

Never repeat until green. Run it many times alone, then with the others. Look for time, order, shared state, waiting for a fixed number of seconds. Wait for the condition, not for the clock.

## Never

Delete, skip or loosen a test to get past it. If a test is wrong, say why, and change it as its own step. If a test cannot be run here, say so; do not call it passing.

Coverage shows what was never run. It does not show what was checked. Use it to find holes, not as a goal.
