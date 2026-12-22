# Chapter 78 answer key

| Question | Answer |
|---|---|
| Orphans in the planted trace | requirement R3 (no test), test T3 (no requirement), design D2 and D3 (no need) |
| Weighted scores | managed queue 4.2, database table 4.0, own broker 2.0 |
| Is the winner safe? | No. Raising the cost weight by 0.1, or lowering the risk weight by 0.1, ties the two (the lab names the database table). Say so in the decision record. |
| Planted close call (A 3/4, B 4/3, equal weights) | flagged: either weight move flips the winner to B |
| Decision record | six fields plus status; an empty assumptions list fails |

## Exercises in section 78.8

| Question | Answer |
|---|---|
| 1. Three statuses | Open: no choice yet. Provisional: chosen, with a named event that reopens it. Firm: stands until a change request. |
| 2. Why list do nothing | It is the baseline: the cost of the problem if no one acts. Common wrong answer: "it is never a real option". It is, and it shows whether the effort is worth it. |
| 3. Three orphans | A requirement with no test, a test with no requirement, a design item with no need. |
| 4. Risk weight 0.4 | The managed queue and the database table tie at 4.11 (the lab then names the database table, by name order). The choice is a close call and the record says so. Common wrong answer: "the managed queue still wins"; its lead is gone. |
| 5. Design item pointing to a requirement with no need | Yes. It is in `design_without_need`, because the chain does not reach a need. |
| 6. `--cost-weight 0.4` | The database table and the managed queue tie at 4.0909; the record should name a tie-break rule and stay provisional. |
| 7. `--delta 0.05` | The winner is stable; a flip needs a larger move than 0.05, so the choice is less fragile than the default test suggests, but still not safe against a 0.1 move. |
| 8. Diagnose | A gap of 0.02 is smaller than the change a small move in one weight makes, so the choice is a close call. Record it as provisional with a named event that reopens it, and say how close the scores were. |
| 9. Inherited system | Search the repository and tickets for records, interview the longest-serving staff, write down what you find as provisional decisions with named owners, and leave a record for each choice you make. |

## Write your own

10. A good answer contains: (a) two real options and doing nothing, scored from 1 to 5; (b) weights written before the scores; (c) the effect of moving each weight by 0.1 both ways, and a status that fits it.

   *Sample, a farm pump.* Weights: cost 0.4, reliability 0.4, ease of repair 0.2. The petrol pump (3, 3, 4) scores 3.2, the solar pump (2, 5, 3) scores 3.4 and doing nothing (5, 1, 1) scores 2.6. If the reliability weight falls to 0.3, both pumps total 2.9, and 2.9 / 0.9 = 3.22: a tie. No other move changes the winner. Record the solar pump as provisional.

   *Common mistake:* scoring a cheap option low on cost. A higher score is better, so cheap scores high.
