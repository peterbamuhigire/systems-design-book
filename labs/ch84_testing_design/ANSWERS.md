# Chapter 84 answer key

Run `python -B -m labs.ch84_testing_design.testing_design`.

| Item | Result |
|---|---|
| Planted bug | `discount` uses `qty > 10`; the rule says 10 or more |
| Original suite (5, 20 and 11 items) | passes on the bug; none of them is at the boundary |
| New test, exactly 10 items at 100 each | expects 100 (computed as one tenth, not by calling the code); fails on the bug, passes on the fix |
| Top risk | boundary discount wrong, impact 4 × likelihood 4 = 16 |
| Schema change | adding `colour` is compatible; `price` int to float is reported as a break |
| Load test | seeded; p95 202.5 ms against 200 ms expected, tolerance 10 ms |
| Stress or volume | 5,000 users is a stress test; 5,000,000 rows is a volume test |

## Chapter exercises (section 84.8)

1. Impact times likelihood. It decides the order because the worst risks get the strongest tests first and the least likely, least harmful ones may be left untested on purpose.
2. If the test gets its answer from the code, a bug in the code is copied into the answer and the test always passes. The expected 100 for ten items comes from the rule and the price list.
3. A stress test raises users or request rate past the design limit. A volume test raises stored data with the user count held steady.
4. 49,999, 50,000 and 50,001, because the rule changes on the line and a wrong comparison shows only at 50,000. Choose the unit layer: the rule is one small function, so a fault shows there in milliseconds, without a database or a browser.
5. A golden-set check by properties: words the answer must contain and must not contain, not an exact sentence.
6. Buggy 0, fixed 0 and expected 0. Nine items earns no discount under either rule, so the test at 9 passes on both and shows the rule does not start early; only 10 separates them.
7. A volume test (5,000,000 rows, 10 users).
8. With 100 requests p95 is 195.8 ms, inside the 10 ms tolerance of 200, but a small sample moves the percentile more from run to run, so a larger sample is steadier.
9. An expected value taken from the code under test copies its bugs into the answer, so the test passes whatever the code does. Work out the expected value from the rule and the price list, and say that passing tests show nothing about faults they cannot see.
10. Open answer: check which tests sit on boundaries, whether expected values came from the code, which layer could see the fault, then add the test that fails and fix.

## Write your own

11. A good answer contains: (a) three cases, one on the line and one each side; (b) answers worked from the written rule, not from the till or the spreadsheet; (c) three risks scored and put in order, with a test beside each.

   *Sample, a library fine.* The fine is 200 shillings for each day after day 14. Day 13 gives 0, day 14 gives 0 and day 15 gives 200. Risks: a fine charged on day 14, 3 × 4 = 12; a returned book not recorded, 4 × 2 = 8; a spelling slip on the receipt, 1 × 3 = 3. Test the fine first.

   *Common mistake:* testing day 1 and day 10 only. Both pass even if the rule starts a day early.
