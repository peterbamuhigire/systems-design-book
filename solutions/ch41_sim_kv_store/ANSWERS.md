# Chapter 41 answer key: A key-value store for SIM-card registrations

## Lab steps

- **Step 2.** With 3 replicas and each node down 5% of the time, over 20,000 operations: W=1, R=1 fails 3 writes and returns 422 stale reads; W=2, R=1 fails 80 writes and returns 390 stale reads; W=2, R=2 fails 81 writes and 67 reads and returns no stale read; W=3, R=1 fails 1,443 writes; W=1, R=3 fails 1,421 reads. Every setting with R + W > 3 returns no stale read; the larger W or R, the more operations fail when nodes are down.
- **Step 3.** With `--p-down 0.2`: W=1, R=1 returns 1,618 stale reads; W=2, R=2 none, but fails 988 writes and 1,102 reads; W=3, R=1 fails 4,883 writes.
- **Step 4.** When n3 is down for a third of the day, it should hold 12,285 records and comes back with 4,018 out of date. With hinted handoff, the next node on the ring keeps the writes n3 missed and hands them over when it returns: 0 out of date.
- **Step 5.** To find the 37 records on which two replicas of 50,000 disagree, comparing every record reads 100,000, which is 50,000 on each side. A Merkle tree with 1,024 leaves compares 379 hashes and then reads 3,574 records (both copies counted) in the leaves whose hashes differ, and finds all 37. With `--leaves 64`, 113 hashes and 45,304 records.

## Recall

1. Keys and nodes are placed on a circle by hash; a key is stored on the first N distinct nodes clockwise from it, so adding or removing a node moves only nearby keys (Chapter 45).
2. If every write waits for W replicas and every read asks R, and R + W > N, the replicas read and written overlap, so a read always sees the latest successful write.
3. Hinted handoff covers short outages (a stand-in keeps missed writes); anti-entropy with Merkle trees repairs whatever is left, comparing hashes instead of records.

## Apply

4. Quorums overlap when R + W > 5. W/R of 3/3 (6), 4/2 (6) and 1/5 (6) give up-to-date reads; 2/2 (4) does not. A write with W = 3 fails when 3 or more of the 5 nodes are down: 10 × 0.1³ × 0.9² + 5 × 0.1⁴ × 0.9 + 0.1⁵ = 0.0081 + 0.00045 + 0.00001 ≈ 0.86%. With W = 5 it fails when any node is down: 1 − 0.9⁵ ≈ 41%. The common wrong answer is to pick W = 5 for safety and forget that every write now fails whenever one node is down.

## Extend the lab

5. Measured with `python -m solutions.ch41_sim_kv_store.extensions`, with N=5 and nodes down 20% of the time: W=3, R=3 fails 584 writes and 627 reads; W=4, R=2 fails 2,606 writes and 87 reads; W=2, R=4 fails 62 writes and 2,579 reads; W=5, R=1 fails 6,628 writes and 3 reads; all four give no stale reads. W=2, R=2 (R + W = 4, not more than 5) fails only 72 writes and 87 reads but returns 249 stale reads. Choose the split by whether registrations or fraud checks must keep working when nodes fail.
6. Measured: with W=1, R=2 (not a strict quorum), 26 reads are stale without read repair and 17 with it. Writing the newest version back to the replicas a read asked shrinks the window in which later reads can be stale.
7. Measured: Merkle trees with 64, 256, 1,024, 4,096 and 16,384 leaves compare 113, 231, 379, 531 and 661 hashes and then read 45,304, 13,332, 3,574, 950 and 248 records, counting both copies. More leaves cost a few more hash comparisons and save many records; real stores choose a depth so that leaves hold a few records each.

## Diagnose

8. Read repair mends only the keys that are read. A registration that nobody looks up stays out of date on the replica that missed its write, and the next failure can leave too few good copies. Anti-entropy compares whole ranges, for example with Merkle trees, and finds the keys that no read has touched. Keep both: read repair for hot keys, anti-entropy for the rest.

## Interview question

9. Partition by phone number on a consistent-hash ring with virtual nodes; keep 3 replicas, in different racks or sites. Use W=2, R=2 for registrations and fraud reads, so reads see the latest registration and one node can fail. Version each record (a version number from the registration system, or vector clocks if concurrent writes can happen) and resolve conflicts by a stated rule. Use hinted handoff for short outages, read repair on reads, and Merkle-tree anti-entropy in the background. Add a secondary index by national ID for "how many SIMs does this person hold", maintained asynchronously.

## Write your own

10. A good answer contains: (a) a chance of being out of reach, with a reason; (b) the failure chance for W = 1, 2 and 3; (c) W and R with R + W > 3, chosen for what the record needs.

    Sample: each of three places is out of reach on 10% of days. A write fails 0.1% of the time with W = 1 (all three out), 2.8% with W = 2 and 27.1% with W = 3. The group takes W = 2 and R = 2, because 2 + 2 > 3.

    The common mistake is to think that W = 3 is safest. Every read then finds the write, but one closed door stops all writing.
