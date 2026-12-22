# Chapter 3 answer key: The CAP theorem

## Lab steps

- **Step 2.** In CP mode, every request that reached A during the partition was refused: 100 writes via A and 100 reads via A. A could see only itself, 1 of 3 nodes.
- **Step 3.** In AP mode, during the partition, each side saw only its own writes. Each of the 100 rounds made two reads across the partition (via C after A's write, via A after C's write), and both returned the other side's old value: 200 stale reads.
- **Step 4.** Last-writer-wins kept the value with the highest version. C wrote last in every round, so C's value won and all 100 writes A had acknowledged during the partition were overwritten. No client got an error: the loss happened inside the heal.
- **Step 5.** With `--partition "AB|C"` the totals are the same: one node is isolated, now C. In CP mode C's 100 writes and 100 reads are refused; in AP mode the stale reads are again 200. Last-writer-wins still drops A's 100 partition writes, even though A is now on the majority side: LWW keeps the newest timestamp, not the majority's view, which is one reason it is risky.
- **Step 6.** With 5 nodes, a majority is 3, so {C, D, E} keeps working and {A, B} refuses everything.

## Recall

1. CAP's C is linearisability: one up-to-date copy as seen by every client. ACID's C is about keeping the database's invariants (constraints) true after each transaction.
2. A 7-node majority quorum tolerates 3 failures (majority = 4).
3. Last-writer-wins by timestamp; keep both versions (siblings) for the application or user to merge; merge automatically with a CRDT such as a set union or a counter.

## Apply

4. The 5-node side keeps working, because 5 is a majority of 9 (the majority is 5). A cluster of 2f + 1 = 9 nodes tolerates f = 4 failures. The common wrong answer is that the 4-node side also works at reduced capacity: it is not a majority, so in CP mode it refuses every request.

## Extend the lab

5. Measured with `python -m solutions.ch03_cap_theorem.extensions`: after 100 writes on each side of the partition, the two sides' latest versions are concurrent (neither side saw the other's), so the client must resolve **1 conflict** for the key, choosing between A'99 and C'99. Last-writer-wins would silently keep C'99.
6. Measured: union merge loses no added address (clinic and school both survive). But "market", deleted on one side during the partition, comes back, because union cannot tell "deleted" from "never added". Fix with an observed-remove set (OR-Set) that records removals as tombstones.
7. Measured: in AP mode the write via A is accepted and the read via A returns it, so read-your-writes holds during the partition. In CP mode A is in the minority: the write is refused and so is the read (it returns nothing). The guarantee is not violated, but the client can neither write nor read.

## Diagnose

8. The error is that a CP system refuses writes only on the side that cannot reach a majority. Of five nodes, three are a majority (3 ≥ 3), so the three-node side keeps accepting reads and writes; only the two-node side refuses them. The common wrong answer, that CP stops everywhere, confuses giving up availability on the minority side with giving it up everywhere.

## Interview question

9. A merchant code must be unique across regions, which needs agreement, so the claim operation must be CP: a consensus group (Raft or Paxos) spanning at least three regions, where a new code is issued only with a majority. During a partition, a region cut off from the majority cannot issue new codes: the agent sees "try again later" and the merchant can trade with a temporary receipt. Looking up existing codes can be served from local replicas. Alternative: give each region its own block of codes (a regional prefix), which avoids global consensus at the cost of codes that reveal the region.

## Write your own

10. A good answer contains: (a) two records with different harms, so that the choice is made for each record and not for the whole organisation; (b) what a person at the cut-off site sees during the hour, and what happens when the link returns; (c) the number of copies, from the majority rule.

    Sample: a school with three campuses. Fee receipt numbers are CP: two campuses must never issue the same number, so the campus that is cut off refuses to issue them. If 12 parents come in that hour, 12 receipts wait. The visitors' list is AP: each campus keeps adding names and the lists are joined afterwards, so nothing is lost. Three copies have a majority of 2 and survive one failure.

    The common mistake is to say that two copies survive one failure. A majority of 2 is 2, so losing either copy stops every write.
