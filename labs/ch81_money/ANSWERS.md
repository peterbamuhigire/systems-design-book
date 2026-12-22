# Chapter 81 answer key

Run `python -B -m labs.ch81_money.money`.

| Step | Result |
|---|---|
| Month postings | 7: `m-01` to `m-06`, of which `m-05` is the wrong contribution, and its reversal `m-05-rev`; the wrong one is kept |
| Ledger invariant | holds: total debits equal total credits |
| Cash balance | 50,000 + 50,000 − 200,000 − 1,500 + 50,000 = −51,500 (the opening balance is left out) |
| Reconciliation | exactly one difference: `m-07`, 2,500 on the statement and not in the ledger (planted) |
| Split 1,000 three ways | 334, 333, 333; the spare shilling goes to the first share |
| Ties (half to even) | 1/2 = 0, 3/2 = 2, 5/2 = 2, 7/2 = 4 |

A retry with the same idempotency key returns the first posting and adds none. Document numbers run 1, 2, 3 per type; a void stays in the record and leaves no gap.

## Exercises

1. Money only moves from one place to another, so what leaves one account arrives in another. If a posting did not sum to zero, money would appear or vanish.
2. A reversal adds a new posting with opposite entries and a pointer to the original, so the trail stays. An edit changes or removes the old line and hides what was there.
3. It returns the first posting stored under that key and adds nothing. If the entries differ from the first ones, it refuses them with an error, because a used key must not hide a different payment.
4. Debit cash 30,000 and credit contributions 30,000. Cash is debited because it received the money.
5. The posting was never made (check the posting log for its key), or it was made under a different reference (match by amount and date). Also check whether the statement line is a fee the group did not know about.
6. Seven postings, the same as without the option. The key `m-03` is already stored, so the ledger returns the first posting.
7. It prints `no mismatch`, because the planted line `m-07` is no longer in the statement.
8. 1,000 divided by 7 is 142 remainder 6, so the first six shares are 143 and the last is 142: 143, 143, 143, 143, 143, 143, 142. They add to 1,000.
9. An edit destroys the record of what was posted and when, so the audit trail and any statement already reconciled no longer agree with the ledger. Post a reversal that cancels the wrong entry, then post the correct one; each posting still sums to zero.
10. The school's ledger is the source of record, so the bank's 90,000 is the copy that is wrong or late. Two causes: the school added a 30,000 charge after the last file was sent, or the school reversed a 30,000 payment after that file. Either one leaves the bank showing 30,000 too little owed. The check joins the two balances by pupil id and lists every pupil whose amounts differ, with both values and the date of the bank's last file. Then correct the copy from the source, never the source from the copy.
11. Send the same idempotency key with each try so the server stores one posting. Afterwards, search the ledger for postings with the same key or the same customer, amount and time, and reconcile against the provider's statement.

Lab step 5 (paper): debit savings 20,000 and credit cash 20,000. The debit (+20,000) and the credit (−20,000) sum to zero.

## Write your own

12. A good answer contains: (a) postings that each sum to zero; (b) an opening balance, so that the expected cash can be compared with the money counted; (c) each difference with a cause and a new posting, never an edit.

   *Sample, a fruit stall.* Opening cash 20,000; sales 85,000 and 60,000; stock 70,000; transport 5,000. Expected cash is 20,000 + 145,000 − 75,000 = 90,000 shillings. The tin holds 88,000, so 2,000 is missing. The cause is airtime bought and never written down: debit airtime 2,000, credit cash 2,000.

   *Common mistake:* changing a sales figure until the total agrees, which hides the airtime.
