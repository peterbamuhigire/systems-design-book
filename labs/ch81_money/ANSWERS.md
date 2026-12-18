# Chapter 81 answer key

Run `python -B -m labs.ch81_money.money`.

| Step | Result |
|---|---|
| Month postings | 7 (six real, one wrong contribution m-05 and its reversal m-05-rev; the original is kept) |
| Ledger invariant | holds: total debits equal total credits |
| Cash balance | 50,000 + 50,000 - 200,000 - 1,500 + 50,000 = -51,500 |
| Reconciliation | exactly one difference: `m-07`, 2,500 on the statement and not in the ledger (planted) |
| Split 1,000 three ways | 334, 333, 333; the spare shilling goes to the first share |
| Ties (half to even) | 1/2 = 0, 3/2 = 2, 5/2 = 2, 7/2 = 4 |

A retry with the same idempotency key returns the first posting and adds none. Document numbers run 1, 2, 3 per type; a void stays in the record and leaves no gap.
