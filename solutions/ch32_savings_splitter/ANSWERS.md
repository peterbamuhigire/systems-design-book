# Chapter 32 answer key: A savings-group contribution and expense splitter

## Lab steps

- **Step 2.** In whole shillings, 10,000 split three ways is 3,334, 3,333 and 3,333, summing to 10,000. Rounding floating-point thirds gives 3,333 three times: 9,999, one shilling lost.
- **Step 3.** Over 500 expenses, no whole-shilling split fails to add up and 381 float splits fail. Across the season the balances sum to 0 in whole shillings and to -36 with floats: 36 shillings that appear nowhere.
- **Step 4.** Paying every share of every expense separately takes 2,137 transfers. Letting the biggest debtor pay the biggest creditor until all balances are zero takes 7, and the exact search confirms 7 is the fewest possible for this group of 8.
- **Step 5.** In Part C, with balances -5,000, +4,000, +5,000, -6,000 and +2,000, the greedy rule needs 4 transfers; 3 are enough (Akello pays Chebet 5,000; Draru pays Byaruhanga 4,000 and Ekwaro 2,000), because the group splits into two parts that each settle on their own.
- **Step 6.** With `--expenses 50`, 39 float splits fail to add up and the float balances sum to +11; the whole-shilling version is still exact. Paying share by share takes 214 transfers; greedy and fewest both take 7.

## Recall

1. Floating-point numbers cannot represent most decimal fractions exactly, so shares get rounded, and rounding each share separately loses or creates units. Money is stored as integers of the smallest unit (shillings, or cents), and every split must account for the remainder.
2. Net each member's balance (paid minus owed). Transfers then only need to move money from negative balances to positive ones, at most n - 1 of them.
3. Because a set of members whose balances sum to zero can settle among themselves; the fewest transfers is n minus the most such disjoint groups, which is an NP-hard search in general. Greedy does not look for those groups.

## Apply

4. The first split gives 334, 333 and 333. The second, with the extras starting at member 1, gives 333, 334 and 333. The totals are 667, 667 and 666, which sum to 2,000. The common wrong answer is 666.67 each; whole shillings cannot be split further, and that answer also hides who paid the extra shilling.

## Extend the lab

5. Measured with `python -m solutions.ch32_savings_splitter.extensions`: if the extra shillings always go to the first members of each split, over the season the first member pays 258 extra shillings and the last 0; rotating where the extras start spreads them from 106 to 138.
6. Measured: 10,000 split 3:2:2 by the largest-remainder method is 4,286, 2,857 and 2,857. Over 10,000 random weighted splits, rounding each share misses the total 4,318 times; largest remainder never does.
7. Measured on random groups: with 8 and 10 members greedy matched the fewest transfers (6 and 9); with 12 members it needed 10 against 9, and with 14, 11 against 10. The exact search took under a hundredth of a second for 14 members here, but it grows exponentially with the group: fine for a savings group, not for a whole market.

## Diagnose

8. Rounding each share on its own does not keep the sum, so the shares miss the total (exercise 6 counts 4,318 misses in 10,000 random weighted splits). Use the largest-remainder method: give every member the whole-shilling part, then hand the leftover shillings to the largest fractional parts, so the shares always add up exactly.

## Interview question

9. Store every amount as an integer number of shillings. Record each contribution and expense as an immutable entry (who paid, how much, who shares it, the split rule), and compute each share with a remainder rule that adds up exactly and rotates who pays the extra shilling. Derive balances from the entries, never store them by hand. Settle with the greedy rule, or with an exact search for small groups, and show members the few transfers to make. Keep an audit trail so the treasurer can explain any balance, and check after every change that balances sum to zero.

## Write your own

10. A good answer has shares that add up to each cost exactly, balances (paid minus owed) that sum to zero, and at most n - 1 transfers for n people.

   Sample: Amina pays 10,000 shillings for food and Brian 4,000 for transport, both shared with Cate. The food splits as 3,334, 3,333 and 3,333. For transport the extra shilling starts at Brian: 1,333, 1,334 and 1,333. The totals owed are 4,667, 4,667 and 4,666. The balances are Amina +5,333, Brian -667 and Cate -4,666, which sum to 0. Two transfers settle it: Cate pays Amina 4,666 and Brian pays Amina 667.

   The common mistake is to round every share the same way. Three shares of 3,333 come to 9,999, and one shilling is lost.
