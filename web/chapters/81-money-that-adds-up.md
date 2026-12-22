---
title: "Money that adds up"
description: "A savings group cannot say where 2,500 shillings went. Post, reverse, retry and reconcile, then test it in a lab you run yourself."
chapter: 81
part: 8
needs: [F5, F10, 4]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 4](ch:4) (a transaction happens fully or not at all), [Chapter F5](ch:F5) (a database keeps records you can look up) and [Chapter F10](ch:F10) (arithmetic and estimates). You will meet: double-entry, posting, reversal, ledger invariant, reconciliation, rounding rule, document number. Time: about 1.5 hours to read, 1 hour for the lab.*

![Under a mango tree a savings group gathers at a long table. The treasurer rubs out one line in an open ledger, leaving only an orange smudge among the written lines. At the other end three members look at the cash box, and one of them counts the notes.](../images/ch81-opening.svg)

**Opening picture.** Rubbing out stands for deleting a typed line. The mistake is gone, and at month end nothing in the book says why the totals differ.

## 81.1 The problem: A savings group cannot say where 2,500 shillings went

A savings group collects 50,000 shillings from each member every month. It lends 200,000 shillings to one member and pays a 1,500 shilling mobile-money fee. The treasurer types a contribution as 5,000 instead of 50,000, notices, and deletes the line. At month end the mobile-money statement shows 2,500 shillings that the book does not. Nobody can say whether the line was deleted, never typed or typed twice. How can the group undo a mistake without hiding it, stop a retry from paying twice and check its book against the statement?

## 81.2 Learning goals: Post, reverse, retry and reconcile

By the end of this chapter you will be able to:

- post a transfer as balanced debit and credit entries;
- explain why a posting is reversed with a new entry and never by deleting;
- make a posting call safe to retry with an idempotency key;
- reconcile a ledger against a statement and find the line that differs;
- state a rounding rule and issue document numbers from a counter that never resets.

## 81.3 Core ideas: Every line has two sides and nothing is torn out

Think of a cashbook where every line is two-sided: money leaves one place and arrives in another. A wrong line is crossed out by a correcting line below it, never torn out. A page with torn-out lines cannot be trusted, because nobody can tell what was there.

**Double-entry.** A way of recording money in which every movement is written twice, as an amount taken from one account and the same amount put into another. Taking is a credit and putting is a debit, so that the two always match. This book writes a debit as a positive amount and a credit as a negative one.

**Posting.** One balanced group of entries written to the ledger at one time, with a key that names it. A posting is added and never changed. A contribution of 50,000 shillings is one posting with two entries.

**Ledger invariant.** The rule that must be true after every posting, reversal and retry: the debits and the credits of the whole ledger are equal, and so are those of each posting. If it fails, the code has a bug and must stop, not carry on.

Money is an integer in minor units. In this book that means whole shillings, never a floating-point number, because a computer's floating-point numbers cannot hold some amounts exactly and the errors add up. Table 81.1 shows one transfer as a posting.

**Table 81.1.** One transfer as balanced debit and credit entries

| Posting | Account | Debit (+) | Credit (−) |
| --- | --- | --- | --- |
| m-01 | cash | 50,000 | |
| m-01 | contributions | | 50,000 |
| Total | | 50,000 | 50,000 |

**Reversal.** A new posting that has the opposite entries of an earlier one, so that the two cancel. The original stays and the reversal points to it. A reversal cannot itself be reversed, because that would hide the trail in a loop. To correct the amount, reverse the wrong posting and post the right one.

A posting call can be sent twice: a phone loses signal, the client retries and the server cannot tell. An idempotency key ([Chapter 6](ch:6)) lets it tell. The caller sends the same key with each try; the ledger stores the first posting under that key and, on a repeat, returns it and adds nothing. A used key that arrives with different entries is an error, and the ledger refuses it. Figure 81.1 shows a reversal and a retry side by side on the same posting.

![Two panels. Left, a reversal: posting m-01 debits cash 50,000 and credits contributions 50,000. Below it, posting m-01-rev has the opposite entries, contributions debited and cash credited, and an arrow points back to m-01, which stays. Right, a retry: 1, a phone sends key m-01 and the ledger stores the posting; 2, the reply is lost; 3, the phone sends the same key again; 4, the ledger returns the first posting and adds nothing.](../images/ch81-figure-81-1.svg)

**Figure 81.1.** A reversal adds a new posting and a retry with the same key adds nothing. Nothing is rubbed out in either panel: the first posting stays where it was written. Source: section 81.3.

**Reconciliation.** Matching the ledger line by line against an outside record, such as a mobile-money statement, and listing every line that is missing from one side or differs in amount. The ledger and the statement are two witnesses to the same facts. A line one holds and the other lacks is a question to answer, not an error to bury.

*Takeaway.* Write every movement twice, never change or delete a posting, correct by reversal, let a key make retries safe, and match the ledger against the outside record.

## 81.4 Worked example: Post the savings group's month and share a fee

Work through the month in order.

1. *Post each event.* The first member's contribution is `m-01`: debit cash 50,000, credit contributions 50,000. The second is `m-02`. The loan is `m-03`: debit loans 200,000, credit cash 200,000. The fee is `m-04`: debit fees 1,500, credit cash 1,500. Each posting sums to zero.
2. *Post the mistake.* The treasurer posts `m-05` with 5,000 instead of 50,000. It cannot be edited.
3. *Reverse it.* Post `m-05-rev` with the opposite entries and a pointer to `m-05`. Both stay in the ledger; together they add nothing. Then post the correct contribution as `m-06`.
4. *Retry safely.* The app sends `m-03` again after a timeout. The ledger finds the key, returns the first posting and adds none.
5. *Check the invariant.* Total debits equal total credits. The cash balance is 50,000 + 50,000 − 200,000 − 1,500 + 50,000 = −51,500. Real cash cannot fall below zero: the month starts from an opening balance that this example leaves out. The figure says only that 51,500 more went out this month than came in.
6. *Reconcile.* Match the ledger's cash lines by reference against the statement. Every line matches except `m-07`: the statement shows 2,500 and the ledger has nothing.

The group now shares the 1,500 shilling fee over three members. The shares must add back to the fee, and 1,500 divides evenly into 500 each. An amount that does not divide evenly needs a rule for the left-over shilling. Table 81.2 splits 1,000 shillings three ways with the rule used in the lab.

**Table 81.2.** Rounding a split of 1,000 shillings three ways

| Share | Calculation | Amount |
| --- | --- | --- |
| First | 333 plus the spare shilling | 334 |
| Second | 333 | 333 |
| Third | 333 | 333 |
| Total | | 1,000 |

**Rounding rule.** A stated, written rule for the part that does not divide evenly. This one says: give every share the whole part, and give each leftover shilling to the first shares in order. A second rule in the lab halves a number to the nearest whole, and sends a tie to the even neighbour: 1 divided by 2 is 0, 3 divided by 2 is 2, 5 divided by 2 is 2 and 7 divided by 2 is 4. Without a stated rule, two parts of a system round differently and the books drift.

*Steps to check the cash balance.*

1. Add the money in: 50,000 + 50,000 + 50,000 = 150,000.
2. Add the money out: 200,000 + 1,500 = 201,500.
3. Subtract: 150,000 − 201,500 = −51,500, the balance the lab prints.

*Try it with.* The group adds a second fee of 1,000 shillings, posted as debit fees and credit cash. What is the new cash balance, and does the ledger still balance?

**Document number.** The number printed on an invoice, receipt or similar document, taken from one counter for its type that never resets and leaves no gap. A voided number stays on record and is never reused. Issue it inside the same transaction that saves the document.

## 81.5 Trade-offs in practice: Strictness costs a little and saves the audit

- *Reverse or edit.* Editing is shorter to code and leaves no trail. A reversal costs one more row and keeps every state the books have been in. Reverse the entry when anyone may later audit the books; choose an edit only for a draft that has not been posted.
- *One posting or two calls.* Writing both sides as one posting keeps them from ever being out of step. Two separate writes can fail half way.
- *Key per call or per business event.* A key for each business event, such as a member's contribution for a month, stops a double payment even if the client builds a new request. A key made fresh for each try does nothing.
- *Reconcile daily or monthly.* A daily check finds a 2,500 shilling gap while people still remember it. A monthly check finds it after the trail has gone cold. Reconcile daily when many payments arrive each day; choose monthly only when the statement itself comes once a month.
- *Round at the end or at each step.* Rounding each step can drift away from the total. Fix the rule, apply it where the total is split and test it on ties.

## 81.6 Common mistakes: Five ways money stops adding up

- *Deleting a wrong line.* The trail is gone and the statement will not match. Reverse it.
- *A floating-point number for money.* A value like 0.1 has no exact form in binary, so sums drift. Hold whole minor units.
- *A retry that posts twice.* Without a stored key, a timeout and a second tap move the money twice.
- *A gap in document numbers.* Numbers made with a count of existing rows plus one reuse a number after a delete and leave a gap after a rollback. Issue them from one counter, inside the same transaction as the document.
- *Reconciling by eye.* A person scanning two lists misses a line. Match by reference in code and list the differences.

## 81.7 The lab: Post, reverse and reconcile a savings group's month

*Goal.* Post a month, reverse the wrong posting, retry one safely and find the planted mismatch.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch81_money/money.py`; run it from the repository root with `python -m labs.ch81_money.money`. It keeps the ledger in memory, makes no network call and prints the same output every time.

*Options.* `--total 1000` and `--ways 3` set the amount to split and the number of shares (defaults 1,000 and 3). `--clean` drops the planted statement line `m-07`. `--retry` posts `m-03` a second time with the same key.

*Steps.*

1. Run the command above and read the counts, the invariant line and the cash balance.
2. Run it with `--retry` and see that the number of postings does not change.
3. Run it with `--clean` and see that the mismatch line goes.
4. Run it with `--total 10 --ways 4` and check that the shares add to 10.
5. On paper, post a transfer of 20,000 shillings from cash to savings as balanced debit and credit entries, and check that the entries sum to zero.
6. Answer the exercises, then fill the posting rules for a system of your own.

*Results to expect (from the lab).*

```text
postings: 7 | invariant holds: True
cash balance: -51500
mismatch: m-07 missing in ledger ledger None statement 2500
split 1000 3 ways: [334, 333, 333]
ties to even: [0, 2, 2, 4]
```

Table 81.3 pairs every cash line; only `m-07` has no partner.

**Table 81.3.** Reconciliation of the ledger against the statement

| Reference | Ledger | Statement | Result |
| --- | --- | --- | --- |
| m-01 | 50,000 | 50,000 | Match |
| m-02 | 50,000 | 50,000 | Match |
| m-03 | −200,000 | −200,000 | Match |
| m-04 | −1,500 | −1,500 | Match |
| m-05 and m-05-rev | 0 | none | Nets to nothing, so it drops out |
| m-06 | 50,000 | 50,000 | Match |
| m-07 | none | 2,500 | Missing in the ledger |

The lab holds seven postings: six real ones and the reversal. The original `m-05` stays beside `m-05-rev`. The match is by reference and the result is sorted, so the same input gives the same list every time. A clean reconciliation shows that this ledger and this statement agree. It does not show that the statement itself is right.

*When your result differs.* The lab has no random part, so the output must match exactly. If it differs, check that you ran it from the repository root with the default options; if only the mismatch line differs, check that you did not pass `--clean`.

*Limits of the lab.* The ledger lives in memory and has one writer. A real ledger has many writers, a database constraint on the key and statements that arrive late in another format.

## 81.8 Exercises and review questions: Recall the terms, run the ledger, change a rule

The answers are under Chapter 81 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why does every posting sum to zero?
2. What is the difference between a reversal and an edit?
3. What does the ledger return when a posting arrives with a key it has seen?

*Apply*

4. A member pays 30,000 shillings. Write the posting and say which account is debited.
5. The statement shows a line of 2,500 shillings that the ledger lacks. Name two possible causes and the first check for each.

*Extend the lab*

6. Run `python -m labs.ch81_money.money --retry`. How many postings are there, and why?
7. Run it with `--clean`. What does the reconciliation print?
8. Run it with `--total 1000 --ways 7`. List the shares and show that they add to 1,000.

*Diagnose*

9. An engineer finds a wrong amount in a posted entry, edits the amount in place and says the books are now right. Find the error.

*Interview question*

10. A school holds each pupil's fee balance, and the bank holds a copy from the last payment file. On Monday the school's ledger shows 120,000 shillings owed for pupil `p-17` and the bank shows 90,000. Say which is the source of record, name two causes of the drift and write the check that finds every pupil whose two balances differ.
11. "A payment call timed out and the client sent it again. How do you make sure the customer is not charged twice, and how would you find out afterwards if they were?"

*Write your own*

12. Take one week of takings and payments from a stall, a club or your own pocket, with names left out. Post each as balanced debits and credits, compare the cash balance with the money you count, and list every difference with its cause.

## 81.9 Design record: A posting contract for each kind of posting

Two treasurers must post the same event in the same way. The posting contract in Table 81.4 (template in Appendix A) fixes the entries, the key, the way back and the person allowed for each kind. The key column is what holds the lab at seven postings when `m-03` is sent twice.

**Table 81.4.** Posting rules for the savings group

| Posting kind | Entries | Idempotency key | Reversed by | Who may post |
| --- | --- | --- | --- | --- |
| Contribution | Debit cash, credit contributions | Member and month | A reversal, then a new posting | Treasurer |
| Loan | Debit loans, credit cash | Loan number | A reversal | Treasurer, with chair's approval |
| Fee | Debit fees, credit cash | Fee kind and month | A reversal | Treasurer |
| Reversal | The opposite of the original | The original's key plus a suffix | Not reversible | Treasurer |

Each document, such as a receipt, takes its number from one counter for its type. A void stays on record and leaves no gap. The kinds and keys are this group's choices. A group that collects weekly must change the contribution key to member and week, or the second week's payment will be taken for a repeat.

## 81.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* A real ledger sits in a database, where the idempotency key carries a unique constraint and the posting and its entries are written in one transaction ([Chapter 4](ch:4)). Contiguous document numbers come from a counter row locked inside that transaction, never from a count of rows plus one, which breaks under two writers. Statements arrive late and in other formats, so reconciliation needs a clear owner and a daily job. Payments that cross several services need an undo for each step ([Chapter 88](ch:88)). Currencies other than shillings need their own minor unit and rate rules; keep each currency in its own accounts.

*Review checklist.*

- Is every amount an integer in minor units?
- Does every posting sum to zero, and does a test prove the ledger invariant?
- Is a wrong posting reversed, never edited or deleted?
- Does a retry with the same key add nothing?
- Is the rounding rule written down and tested on ties?
- Are document numbers contiguous per type, with voids kept?
- Does a reconciliation run on a schedule and have an owner?

*Failure stories.* In the lab, the wrong contribution is crossed out by a reversal, so the books stay balanced and the trail stays whole. The 2,500 shilling gap is found only because the ledger and the statement are matched by reference.

*Further reading.* Bellemare on compensating postings and idempotent calls; Rawat and Pathak on idempotent tool calls; and Dennis and others on design by contract, with its preconditions and invariants.

## 81.11 Summary: Two sides, no deletes, safe retries and a match

- Record every movement as a balanced posting, with money as integers in minor units.
- Correct a mistake with a reversal that points to the original; never edit or delete.
- Give each posting call an idempotency key so a retry adds nothing.
- State the rounding rule and test it on ties.
- Reconcile against the outside record by reference and list every difference.
