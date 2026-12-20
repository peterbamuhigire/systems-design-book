# F8 answer key

A list and a deque give the same answer for the same seed; only the cost of
taking from the front differs (`list.pop(0)` moves every item, `deque.popleft()` does not).
Customers are conserved: arrived = served + waiting. The priority lane serves
b, d, a, c for the input in the lab. Run with `--seed 2` to see the numbers change.

Exercise 7: `kept = [p for p in [40, 120, 250, 90] if p > 100]` gives `[120, 250]`, and
`print(f"kept {len(kept)}")` prints `kept 2`.
Exercise 8: `--seed`, `--customers`, `--minutes` and `--container`.
