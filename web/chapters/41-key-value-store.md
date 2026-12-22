---
title: "A key-value store for SIM-card registrations"
description: "Keep every SIM registration readable and never lose one while machines fail. Place replicas, choose W and R, and repair what a failure missed, with a lab."
chapter: 41
part: 5
needs: [3, 7, 17, 19]
read_minutes: 120
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 3](ch:3) (the consistency, availability, partition tolerance (CAP) theorem), [Chapter 7](ch:7) (replicas and quorums), [Chapter 17](ch:17) (key-value databases) and [Chapter 19](ch:19) (replication). You will meet: quorum, hinted handoff, read repair, anti-entropy, Merkle tree. Time: about 2 hours to read, 1 hour for the lab.*

![At a market table under an umbrella a registration agent holds up an identity card with no words in one hand and a small orange SIM card in the other. The customer stands at the end of the table and watches. A phone lies between them.](../images/ch41-opening.svg)

**Opening picture.** The agent ties one tiny subscriber identity module (SIM) card to one identity card. That small record must survive even when a machine fails.

## 41.1 The problem: Keep every SIM registration readable and never lose one while machines fail

Every SIM card must be registered to a national ID before it works. Agents in shops and markets register cards all day; fraud checks and the regulator read registrations back, by phone number. Each record is small, and the only question ever asked is "what is the registration for this number?": a key-value store. It must keep working when a machine fails, and never lose a registration.

The design puts each record on three of six machines. The question: how many of the three must a write reach and a read ask, and how do the ones that missed a write catch up?

## 41.2 Learning goals: Place replicas, choose W and R, and repair what a failure missed

By the end of this chapter you will be able to:

- place keys and replicas with a hash ring;
- choose W and R for N replicas, and say why R + W > N gives up-to-date reads;
- measure what each choice costs in failed operations when nodes fail;
- repair missed writes with hinted handoff and read repair;
- find differences between replicas with a Merkle tree.

## 41.3 Core ideas: Overlapping quorums give fresh reads, and three repairs close the gaps

*A ring.* Hash each node (several times, as virtual nodes) and each key onto a circle. A key's replicas are the first N distinct nodes clockwise from it. Adding a node moves only the keys next to it ([Chapter 45](ch:45)).

**Quorum.** A quorum is the number of replicas an operation must reach. Each write goes to all N replicas and succeeds once W acknowledge; each read asks R replicas and takes the newest version. If R + W > N, any read set and any write set share at least one replica, so a read sees the latest successful write. Bigger W makes writes fail when nodes are down; bigger R does the same to reads (Chapters [3](ch:3) and [7](ch:7)).

*No single coordinator.* A store that asks one coordination service which node owns each key has made that service a single point of failure: when it is down, no request can find its key. Let every node hold the ring (Chapter 45), and keep the coordination service on the control path only (adding nodes, changing the ring), never on the path of each read or write.

*Missed writes.* A replica that was down misses writes. Three repairs cover that, each at a different scale.

**Hinted handoff.** Another node accepts the write for the missing replica, with a note, and hands it over when the replica returns.

**Read repair.** A read that finds an old version writes the newest one back to the replicas it asked.

**Anti-entropy.** Replicas compare their data in the background and copy what differs.

**Merkle tree.** Comparing every record between two replicas sends everything. A Merkle tree hashes records into leaves and each pair of hashes into a parent; two replicas compare roots, and open only the branches whose hashes differ, down to the few leaves where records differ.

Figure 41.1 places one record on the ring, then shows why a write to two nodes and a read from two must meet.

![Left: six nodes, n1 to n6, stand clockwise on a ring. A record falls between n1 and n2, and an arc runs clockwise from it through n2, n3 and n4, the three nodes that store it. Right: the same three nodes in a row. A write reaches n2 and n3, which hold the new version, and misses n4, which holds the old one; two acknowledgements are enough. A read asks n3 and n4 and takes the newest answer, so it gets the new version from n3. In the lab, W=2 with R=2 gives 0 stale reads and W=1 with R=1 gives 422.](../images/ch41-figure-41-1.svg)

**Figure 41.1.** A record lives on the next three nodes clockwise, and quorums of two overlap. Node n3 belongs to both the write and the read, and it holds the new version. Source: section 41.3 and the lab in section 41.7.

*Takeaway.* Pick read and write quorums that overlap so a read meets the latest write, and close the gaps with hinted handoff, read repair and anti-entropy.

## 41.4 Worked example: Writing to two of three replicas fails in under 1% of operations

With N = 3 and each node down 5% of the time, independently, Table 41.1 gives the chance that an operation fails for each write quorum.

**Table 41.1.** Chance an operation fails for each write quorum

| Setting | Fails when | Chance per operation |
| --- | --- | --- |
| W = 1 | all 3 replicas are down | 0.05³ = 0.0125% |
| W = 2 | 2 or more are down | 3 × 0.05² × 0.95 + 0.05³ ≈ 0.73% |
| W = 3 | any one is down | 1 − 0.95³ ≈ 14.3% |

Of the lab's 10,000 or so writes, that predicts about 1, 73 and 1,430 failures; the lab measures 3, 80 and 1,443. W = 2, R = 2 costs under 1% of operations and gives up-to-date reads.

*Steps to check the table.*

1. With W = 1, a write fails only if all 3 replicas are down: 0.05³ = 0.000125, or 0.0125%.
2. With W = 2, it fails if 2 or 3 are down: 3 × 0.05² × 0.95 + 0.05³ ≈ 0.73%.
3. With W = 3, it fails if any one is down: 1 − 0.95³ ≈ 14.3%. For about 10,000 writes, that is about 1, 73 and 1,430 failures.

*Try it with.* Each of 3 replicas is down 10% of the time, independently. What is the chance that a write fails with W = 1, and with W = 2?

## 41.5 Trade-offs: W and R against failed operations, and availability against overlap

- *W and R.* Choose a low W when registrations must not fail and fraud checks may read a slightly old record; choose R + W > N when every read must see the latest one.
- *Sloppy quorums.* Counting a hint-holding stand-in towards W keeps writes available during outages, and weakens the overlap guarantee until hints are delivered. Choose strict quorums when a stale read is worse than a refused write.
- *Conflicts.* Two agents updating one number at once need versions and a rule (last writer wins, or keep both and decide later).
- *Tree size.* More Merkle leaves mean more hashes to keep and fewer records to send when they differ.

## 41.6 Common mistakes: Four ways a replicated store serves old data or loses a write

- *R + W ≤ N, expecting fresh reads.* Reads can miss the latest write. Fix: choose R + W > N, such as 2 and 2 of 3.
- *Replicas on the same rack.* One power failure takes all three. Fix: spread them over racks or sites.
- *No anti-entropy.* Hints are lost if the stand-in fails, and nobody notices. Fix: compare replicas in the background with Merkle trees.
- *Last writer wins with unsynchronised clocks.* A machine with a fast clock wins every conflict. Fix: give each record a version number, or measure and bound the clock error.

## 41.7 The lab: Run quorums, take a node down for a third of a day and compare two replicas

*Goal.* Run 20,000 registrations and lookups while nodes fail at random, with five W and R settings; take one node down for a third of the day with and without hinted handoff; and find the 37 records on which two replicas of 50,000 disagree.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch41_sim_kv_store/kv_lab.py` in the companion repository. The store is simulated in one process with a fixed seed; the ring uses 32 virtual nodes per machine.

A read asks R replicas that are up and keeps the newest version:

```python
            asked = rng.sample(up, r)
            seen = max((stores[node].get(key, -1) for node in asked), default=-1)
            if seen < latest.get(key, -1):
                out["stale_reads"] += 1
            if read_repair and seen >= 0:
                for node in asked:
                    stores[node][key] = seen
```

*Steps.*

1. Run `python -m labs.ch41_sim_kv_store.kv_lab`.
2. In Part A, compare failed writes, failed reads and stale reads for each W and R.
3. Make nodes fail more often: `--p-down 0.2`.
4. In Part B, count the records n3 has out of date when it returns, with and without hinted handoff.
5. In Part C, compare the work of finding the differing records; then try a smaller tree: `--leaves 64`.

*Results to expect.* Table 41.2 gives the results (from the lab, default seeds).

**Table 41.2.** Lab results: quorums, hinted handoff and Merkle trees

| Run | Result |
| --- | --- |
| Part A, W=1 R=1 | 3 writes failed; 422 stale reads |
| Part A, W=2 R=1 | 80 writes failed; 390 stale reads |
| Part A, W=2 R=2 | 81 writes and 67 reads failed; 0 stale |
| Part A, W=3 R=1 / W=1 R=3 | 1,443 writes failed / 1,421 reads failed; 0 stale |
| `--p-down 0.2` | W=1 R=1: 1,618 stale; W=2 R=2: 988 writes and 1,102 reads failed, 0 stale |
| Part B | n3 holds 12,285 records; 4,018 out of date without hinted handoff, 0 with it |
| Part C | 100,000 records read (50,000 on each replica); or 379 hashes and 3,574 records with 1,024 leaves, finding all 37 |
| `--leaves 64` | 113 hashes, 45,304 records |

Record counts in Part C include both replicas' copies.

*When your result differs.* The store is simulated with a fixed seed, so every count in Table 41.2 must match exactly. Failure counts in Part A are random draws, so a changed `--p-down` or a different seed moves them; compare them with the estimates in Table 41.1 and expect the same order of size.

*Limits of the lab.* All nodes are objects in one process, and a node is either up or down. There is no network partition, slow node, disk fault or clock error, and the records are small and fixed in number. A write that fails leaves nothing behind here; in a real store it may already have reached one replica, and a later read can return it.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say which settings give fresh reads, and why.
- [ ] I can predict W=3's failures from the chance a node is down.
- [ ] I can explain how a Merkle tree narrows 100,000 records to a few thousand.

## 41.8 Exercises: Recall the pieces, choose a quorum, extend the lab

The answers are under Chapter 41 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How does a hash ring choose a key's replicas?
2. Why does R + W > N give up-to-date reads?
3. What do hinted handoff, read repair and anti-entropy each fix?

*Apply*

4. A store keeps N = 5 replicas, and each node is down 10% of the time. Which of W/R = 3/3, 2/2, 4/2 and 1/5 give up-to-date reads? What is the chance that a write fails with W = 3, and with W = 5?

*Extend the lab*

5. With N = 5 and nodes down 20% of the time, compare W/R of 3/3, 4/2, 2/4, 5/1 and 2/2.
6. With W = 1 and R = 2, count stale reads with and without read repair.
7. Compare Merkle trees of 64, 256, 1,024, 4,096 and 16,384 leaves: hashes compared and records exchanged.

*Diagnose*

8. A team says read repair keeps every replica up to date, so it has dropped anti-entropy. Find the error.

*Interview question*

9. "Design a store for SIM-card registrations keyed by phone number that keeps working when machines fail and never shows a fraud check an old registration."

*Write your own*

10. Suppose a savings-group ledger, or another record you care about, is kept in three places. Estimate the chance that a place is out of reach. Compute how often a write fails for W = 1, 2 and 3, then choose W and R with a reason.

## 41.9 Design record: A decision record for the registration store

Table 41.3 fixes how many replicas a registration must reach before the agent is told "done". Two of three is the answer: 81 failed writes in about 10,000, and 0 stale reads against 422 with one replica. Use the decision record in Appendix A for your own version.

**Table 41.3.** Decision record for the registration store

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Placement | Three replicas on a ring with virtual nodes, in different racks | Replicas in one rack fail together; the lab spreads each machine over 32 points on the ring | A whole site must survive, which needs replicas in another site |
| Quorum | W = 2, R = 2 | 81 writes and 67 reads failed of about 20,000, with 0 stale reads; W = 1, R = 1 failed 3 writes but returned 422 stale reads (from the lab) | Nodes fail more often: at 20% down, W = 2, R = 2 failed 988 writes and 1,102 reads |
| Short outage | Hinted handoff | A node down a third of the day came back with 4,018 of 12,285 records out of date, and 0 with hints (from the lab) | Outages outlast the time a stand-in keeps its hints |
| Reads | Read repair | With W = 1, R = 2, stale reads fell from 26 to 17 (from `solutions/ch41_sim_kv_store/extensions.py`) | Most keys are read rarely, so reads repair little |
| Background repair | Merkle trees of about 1,024 leaves | 379 hashes and 3,574 records found all 37 differences between two replicas of 50,000; 64 leaves needed 45,304 records (from the lab) | Leaves hold many records each, so the tree is too shallow |
| Conflicts | A version on each record and a stated rule | Judgement, not measured: last writer wins is simple and depends on trusted clocks | Two agents often update one number at once |

Before you copy W = 2 and R = 2, find out how often your own machines are down and put that figure into Table 41.1. Then name one read in your system that may be old and one that may not, because they need not share the same R.

## 41.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Spread the three replicas across racks or sites, and test the loss of a whole rack before it happens. Version every record, and decide what a conflict does before the first one arrives. Run anti-entropy at a low priority so that repair does not slow registrations, and watch how many hints are waiting, since a growing pile means a replica has been gone too long. Replace a failed machine by streaming its ranges from the other replicas, and throttle the stream. Keep the registration and the national-ID index separate, because one is read by number and the other by person.

*Review checklist.*

- Are the replicas in different racks or sites?
- Is R + W > N for the reads that must be fresh?
- What do writes do when W replicas are not up?
- Do hints expire, and does anti-entropy catch what they miss?
- Is there a stated rule for two writes to one key?
- Do clocks, if used for versions, have a known error?
- Is the repair traffic limited?
- Is a rack failure tested?

*Failure stories.* The Dynamo paper describes a store built for shopping carts, where refusing a write cost more than showing an old cart. Its designers accepted writes during failures with hinted handoff and repaired differences later with Merkle trees. Source: DeCandia and others, "Dynamo: Amazon's Highly Available Key-value Store", SOSP, 2007, details checked in December 2026; no numbers are taken from it.

*Last checked.* December 2026. The Dynamo paper's details were checked, but the paper was not read again; check any product that claims the same features against its current documentation.

## 41.11 Summary: Overlap the quorums, hand off short outages and compare trees for the rest

- Hash rings place keys and replicas; virtual nodes even out the load.
- R + W > N gives fresh reads; W and R decide what fails during outages.
- Hinted handoff, read repair and Merkle-tree anti-entropy bring replicas back together.

Further reading: Giuseppe DeCandia et al., "Dynamo: Amazon's Highly Available Key-value Store", SOSP, 2007. Ralph C. Merkle, "A Digital Signature Based on a Conventional Encryption Function", CRYPTO, 1987.
