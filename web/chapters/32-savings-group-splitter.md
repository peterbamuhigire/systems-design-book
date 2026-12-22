---
title: "A savings-group contribution and expense splitter"
description: "Splits must add up to the shilling, and settling must need few transfers. Split money exactly, balance a season and settle it, then test it in a lab."
chapter: 32
part: 4
needs: [4]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 4](ch:4) (a transaction moves data from one valid state to another). You will meet: net balance, largest-remainder method, greedy settlement, invariant. Time: about 1.5 hours to read, 1 hour for the lab.*

![Eight members of a savings group sit on chairs in a circle in a hall. Two pairs of neighbours pass large coins from hand to hand. One member checks a phone, and the others look on.](../images/ch32-opening.svg)

**Opening picture.** Eight members shared many costs, but only a few coins need to move. The skill is to settle every debt with the fewest payments.

## 32.1 The problem: Splits must add up to the shilling, and settling must need few transfers

A savings group of eight members keeps its accounts in a phone app. Members pay for shared things (hall hire for the meeting, a contribution to a member's family funeral, transport to visit a project) and each expense is split among the members it was for. At the end of the season the app tells everyone who pays whom, and members send the money by mobile money, paying a fee on each transfer.

Two things must be right. Every split must add up to the shilling, or the treasurer's books never balance. And the settlement should need few transfers, because each one costs a fee and a reminder. The question: how do we split money to the exact shilling and settle with the fewest transfers?

## 32.2 Learning goals: Split money exactly, balance a season and settle it

By the end of this chapter you will be able to:

- store and split money in whole units so that every split adds up exactly;
- share the leftover units fairly over many splits;
- reduce a season of expenses to one balance per member, and check that the balances sum to zero;
- compare greedy settlement, which needs at most n − 1 transfers, with the fewest possible, and say when they differ;
- write the invariants a money module must keep, and test them.

## 32.3 Core ideas: Integers, remainders and balances keep the books exact

*Money is an integer.* Floating-point numbers cannot hold most decimal fractions exactly, which tempts a programmer to round. Rounding each share on its own then loses or invents units: 10,000 shillings split three ways and rounded is 3,333 three times, one shilling short. Store amounts as whole shillings (or cents, where cents exist) and never let a share be computed in floating point.

*Splits must account for the remainder.* Divide with remainder: each share gets the quotient, and the remainder goes one unit at a time to some members. Over a season the same members should not always pay the extra unit, so rotate where the extras start.

**Largest-remainder method.** The largest-remainder method splits an amount by weight: give each member the whole part of their weighted share, then hand out the leftover units to the members with the largest fractional remainders. For 10,000 shillings in the proportions 3:2:2 the shares are 4,285.7, 2,857.1 and 2,857.1; the whole parts sum to 9,999, and the leftover shilling goes to the first member.

**Net balance.** A member's net balance is the total they paid minus the total they owe. Every expense adds its amount once and subtracts its shares, which sum to the same amount, so the balances always sum to zero: a check the app can run after every change. Settlement then only has to move money from members with negative balances to members with positive ones.

**Greedy settlement.** Greedy settlement repeatedly lets the biggest debtor pay the biggest creditor as much as one of them needs. Each transfer brings at least one member to zero, so n members need at most n − 1 transfers. The fewest possible is n minus the largest number of separate groups whose balances each sum to zero, because each such group can settle within itself. Finding those groups is NP-hard, which means that no method is known that stays quick as the group grows. For eight to fifteen members an exact search is still quick.

**Invariant.** An invariant is a fact that must be true after every change. Shares sum to the amount; balances sum to zero; transfers bring every balance to zero. Tests that check these over thousands of random splits catch more than a few examples chosen by hand.

Figure 32.1 draws the whole season. Check one member: their transfers add up to their balance.

![Left: 500 expenses, which would take 2,137 transfers to settle share by share. An arrow leads to eight members' balances. Four members owe 610,031 shillings in all and stand on the left; four are owed the same 610,031 and stand on the right, so the balances sum to zero. 7 arrows from the first four to the others are the transfers: Draru pays Faraja 259,052; Draru pays Hadijah 191,932; Ekwaro pays Hadijah 33,975; Ekwaro pays Byaruhanga 23,068; Chebet pays Byaruhanga 5,229; Chebet pays Akello 32,303; Gimei pays Akello 64,472.](../images/ch32-figure-32-1.svg)

**Figure 32.1.** Netting reduces many expense shares to one balance per member, and a few transfers settle the balances. The two sides add up to the same amount, so a few arrows can bring every balance to zero. Source: section 32.3.

*Takeaway.* Keep money in whole units and split with a remainder rule, then check the invariant that balances sum to zero after every change.

## 32.4 Worked example: Greedy settles five members in 4 transfers, and 3 are enough

Five members end a season with the balances in Table 32.1 (positive means the group owes them).

**Table 32.1.** Net balances of five members after a season of expenses

| Member | Balance |
| --- | --- |
| Akello | −5,000 |
| Byaruhanga | +4,000 |
| Chebet | +5,000 |
| Draru | −6,000 |
| Ekwaro | +2,000 |

They sum to zero. The greedy rule: Draru, the biggest debtor, pays Chebet, the biggest creditor, 5,000, leaving Draru at −1,000. Akello pays Byaruhanga 4,000, leaving Akello at −1,000. Akello and Draru each pay Ekwaro 1,000. That is 4 transfers.

But Akello and Chebet form a group that sums to zero, and so do Draru, Byaruhanga and Ekwaro. Akello pays Chebet 5,000; Draru pays Byaruhanga 4,000 and Ekwaro 2,000. That is 3 transfers: 5 members minus 2 groups.

*Steps to check the settlement.*

1. Check that the five balances sum to zero.
2. Greedy: the biggest debtor pays the biggest creditor, and repeat until every balance is zero (4 transfers here).
3. Fewest: find groups of members whose balances sum to zero; transfers = members minus groups.

*Try it with.* Four members end with balances −3,000, −2,000, +1,000 and +4,000. How many transfers does greedy need, and does any smaller group of them sum to zero?

## 32.5 Trade-offs: Fewer transfers can cost fairness in who pays whom

- *Fewest transfers against who pays whom.* The fewest transfers may ask a member to pay someone they never shared an expense with. Some groups prefer that each debt goes back to the member who paid. Choose this when transfer fees are high and members trust the treasurer; choose pay-back-the-payer when members want to see who owes whom.
- *Fewest transfers against smallest amounts.* Fewer transfers can mean larger ones; with a fee per transfer, fewer usually wins.
- *Exact search against a rule of thumb.* Choose the exact search when the group is small; choose the greedy rule when it has hundreds of members, and accept a few extra transfers.
- *Rounding rules are a policy.* Who pays the extra shilling is a decision for the group, written down and applied the same way every time.

## 32.6 Common mistakes: Four ways the books stop adding up

- *Floats for money.* Shares do not add up, and balances sum to a few shillings that belong to nobody. Fix: store whole shillings.
- *Rounding each share separately.* Even with integers, rounding a weighted share on its own misses the total. Fix: use the largest-remainder method.
- *Storing balances by hand.* A typed balance cannot be explained or rebuilt. Fix: derive balances from the recorded expenses.
- *One transfer per share of every expense.* Correct, and hundreds of times more transfers than needed. Fix: net the balances first.

## 32.7 The lab: Split a season, then settle it three ways

*Goal.* Split 500 random expenses among a group of eight members in whole shillings and in floats, compare the totals, then settle the season three ways: share by share, greedily, and with the fewest transfers.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch32_savings_splitter/splitter_lab.py` in the companion repository. The expenses are random with a fixed seed: each is paid by one member and shared by between two and eight.

A split that adds up exactly and rotates the extra shillings:

```python
def split(amount, n, start=0):
    """Split `amount` whole shillings into `n` shares that differ by at most 1
    and add up exactly. The extra shillings go to members starting at `start`,
    so over many splits nobody always pays the extra."""
    base, extra = divmod(amount, n)
    return [base + (1 if (i - start) % n < extra else 0) for i in range(n)]
```

The greedy settlement:

```python
def greedy_settle(bal):
    """Repeatedly let the biggest debtor pay the biggest creditor."""
    bal = list(bal)
    transfers = []
    while True:
        cr = max(range(len(bal)), key=lambda i: bal[i])
        db = min(range(len(bal)), key=lambda i: bal[i])
        if bal[cr] == 0:
            return transfers
        x = min(bal[cr], -bal[db])
        transfers.append((db, cr, x))
        bal[cr] -= x
        bal[db] += x
```

*Steps.*

1. Run `python -m labs.ch32_savings_splitter.splitter_lab`.
2. In Part A, compare the two splits of 10,000 shillings three ways.
3. Over the 500 expenses, count the splits that do not add up, and the sum of all balances, for each kind of split.
4. In Part B, compare the number of transfers paying share by share, greedily, and the fewest possible.
5. In Part C, compare greedy with the fewest for the worked example's five balances.
6. Run a shorter season: `--expenses 50`.

*Results to expect.* Table 32.2 gives the results (from the lab, default seed).

**Table 32.2.** Lab results: split a season, then settle it

| Run | Result |
| --- | --- |
| Part A, 10,000 three ways | whole shillings 3,334 + 3,333 + 3,333 = 10,000; floats 3,333 × 3 = 9,999 |
| Part A, 500 expenses | splits that do not add up: whole shillings 0, floats 381; balances sum to 0 and −36 |
| Part B | share by share 2,137 transfers; greedy 7; fewest 7 |
| Part C | greedy 4 transfers; fewest 3 |
| `--expenses 50` | floats: 39 splits wrong, balances sum to +11; share by share 214; greedy 7; fewest 7 |

The whole-shilling splits lose nothing. The float splits, each share rounded on its own, sometimes lose a shilling and sometimes invent one, and end the season 36 out. Netting balances turns 2,137 transfers into 7.

*When your result differs.* The seed is fixed, so every count must match Table 32.2 exactly. If the numbers differ, check that `--expenses` is at its default of 500 for the main run, and that the file is unchanged.

*Limits of the lab.* The expenses are random, and the model has no mobile-money fees, disputes or members who leave. The exact search tries combinations of members, which suits eight members and would be far too slow for thousands.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain why the balances must sum to zero.
- [ ] I can settle the worked example in 3 transfers by hand.
- [ ] I can say why greedy needs at most n − 1 transfers.

## 32.8 Exercises: Recall the pieces, split a bill, extend the lab

The answers are under Chapter 32 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why are floats wrong for money, and what is used instead?
2. What does netting balances do to the settlement problem?
3. Why can greedy settlement need more transfers than the fewest, and why is the fewest hard to find in general?

*Apply*

4. Split 1,000 shillings among 3 members, twice. In the first split the extra shilling goes to member 0; in the second, the extras start at member 1. What does each member pay in total?

*Extend the lab*

5. Give the extra shillings always to the first members of each split instead of rotating. How many extra shillings does each member pay over the season?
6. Split 10,000 shillings in the proportions 3:2:2 by the largest-remainder method. Over 10,000 random weighted splits, how often does rounding each share miss the total?
7. On random groups of 8, 10, 12 and 14 members, compare greedy with the fewest transfers. How long does the exact search take?

*Diagnose*

8. A team splits a weighted bill by rounding each member's share to the nearest shilling. Members complain that the total they pay is sometimes a shilling more or less than the bill. Find the error.

*Interview question*

9. "Design the money module of an app that lets a group record shared expenses and tells members who pays whom at the end. Show how you store amounts, split them, and settle, and what you test."

*Write your own*

10. Take two shared costs from your home, club or savings group, paid by different people, where at least one does not divide evenly. Split both in whole shillings, show that the net balances sum to zero, and list the transfers that settle them.

## 32.9 Design record: A money-module record for the savings group

Members will ask the treasurer why each rule exists, so this decision record (template in Appendix A) puts a count beside every rule. The one that rules out floats in Table 32.3 is 381 of 500 splits that do not add up. For your own group, change the currency and its smallest unit, and agree who pays the extra unit before anyone writes code.

**Table 32.3.** Money-module record for the savings group

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Storing amounts | Whole shillings | Floats fail 381 of 500 splits, and the balances sum to −36; whole shillings fail none (from the lab, default seed) | Another currency with cents is added |
| Who pays the extra shilling | Rotate where the extras start | Giving extras to the first members costs the first one 258 extra shillings and the last 0; rotation spreads them from 106 to 138 (from `solutions/ch32_savings_splitter/extensions.py`) | The group wants a different rule, written down |
| Weighted splits | Largest-remainder method | Rounding each share misses the total in 4,318 of 10,000 random splits; largest remainder never does (from the extensions) | Weights change during a season |
| Balances | Derived from the expense entries, checked to sum to zero | Floats left the balances summing to −36 over a season (from the lab) | Never; keep deriving them |
| Settlement | Greedy for large groups, exact search up to about 14 members | 2,137 transfers share by share against 7; greedy needs 10 against 9 at 12 members (from the lab and the extensions) | Members refuse transfers to people they never shared with |

## 32.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Record each expense as an entry that is never edited; a correction is a new entry that reverses the old one. Keep the split rule with the entry, so a split can be recomputed. Mobile-money fees depend on the amount, so check whether one larger transfer costs less than two small ones before choosing the settlement. Show members the working behind every balance, because a treasurer who cannot explain a figure will not be believed.

*Review checklist.*

- Is every amount an integer in the smallest unit?
- Do the shares of every split sum to the amount, in a test over random cases?
- Do the balances sum to zero after every change?
- Is the rule for the extra unit written down and applied the same way each time?
- Are balances derived from the entries, never typed?
- Does the settlement bring every balance to zero?
- Can a member see which expenses make up their balance?

*Failure stories.* In February 1991 a Patriot missile battery at Dhahran failed to intercept a missile. The US General Accounting Office found that the system's clock counted tenths of a second in a fixed-point number that cut off the repeating binary fraction. After about 100 hours of running, the error was about a third of a second, enough to look in the wrong place. Source: US General Accounting Office, report IMTEC-92-26, February 1992, read in December 2026. A small rounding error that is never corrected can add up, as the lab's float splits show over a season.

## 32.11 Summary: Keep money whole, derive balances and test the invariants

- Keep money in whole units; split with remainder and decide, once, who pays the extra unit.
- Derive balances from recorded expenses; they always sum to zero.
- Greedy settlement needs at most n − 1 transfers; the fewest is n minus the most zero-sum groups.
- Test invariants over many random cases, not a few chosen ones.

Further reading: Tom Verhoeff, "Settling Multiple Debts Efficiently: An Invitation to Computing Science", *Informatics in Education* 3(1), 2004, pages 105 to 126. Martin Fowler, *Patterns of Enterprise Application Architecture*, Addison-Wesley, 2002 (the Money pattern and its allocation of remainders).
