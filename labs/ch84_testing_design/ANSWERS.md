# Chapter 84 answer key

Run `python -B -m labs.ch84_testing_design.testing_design`.

| Item | Result |
|---|---|
| Planted bug | `discount` uses `qty > 10`; the rule says 10 or more |
| Original suite (5, 20 and 11 items) | passes on the bug; none of them is at the boundary |
| New test, exactly 10 items at 100 each | expects 100 (computed as one tenth, not by calling the code); fails on the bug, passes on the fix |
| Top risk | boundary discount wrong, impact 4 x likelihood 4 = 16 |
| Schema change | adding `colour` is compatible; `price` int to float is reported as a break |
| Load test | seeded; p95 about 202 ms against 200 ms expected, tolerance 10 ms |
| Stress or volume | 5,000 users is a stress test; 5,000,000 rows is a volume test |
