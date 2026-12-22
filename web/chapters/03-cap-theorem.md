---
title: "The CAP theorem"
description: "A cut cable forces a choice between answering and being right. State the theorem, size a quorum and count the cost of each choice, then test it in a lab."
chapter: 3
part: 1
needs: [1]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 1](ch:1) (workers that must agree cost throughput). You will meet: the CAP (consistency, availability, partition tolerance) theorem, consistency, availability, partition tolerance, CP (consistent under partition) systems, AP (available under partition) systems, majority quorum, last writer wins, PACELC (partition: availability or consistency; else latency or consistency). Time: about 1.5 hours to read, 1 hour for the lab.*

![On a Mbarara roadside a woman frowns at her phone while a helmeted motorcycle taxi rider waits near her. Behind them an open trench holds a thick cable that has been cut in two, its thin strands showing at both ends.](../images/ch03-opening.svg)

**Opening picture.** A free rider and a waiting passenger. With the cable cut, the app must either refuse the ride or accept it without being sure.

## 3.1 The problem: A cut cable forces a choice between answering and being right

A boda-boda ride app stores each rider's status (available, on a trip, offline) on three servers in two data centres, one in Kampala and one in Mbarara. One afternoon the fibre link between them is cut. A passenger in Mbarara requests a ride, and the app tries to mark the nearest rider as "on a trip".

The server in Mbarara cannot talk to the other two. It has two choices. It can refuse the request, because it cannot confirm that the other servers agree the rider is free. Or it can accept the request and reconcile later, knowing that a server in Kampala may be giving the same rider to another passenger at the same moment. There is no third choice, and this chapter explains why. Which choice is right for which data?

## 3.2 Learning goals: State the theorem, size a quorum and count the cost of each choice

By the end of this chapter you will be able to:

- state the CAP theorem precisely, including what C, A and P mean;
- explain why a partition forces a choice between consistency and availability;
- describe how a majority quorum makes a system CP, and what the minority side loses;
- describe how an AP system stays available, and what it loses when the partition heals;
- use PACELC to discuss the trade-off when there is no partition;
- run both designs through a partition and count the cost of each.

## 3.3 Core ideas: During a partition a system keeps consistency or availability, never both

*The three properties.* In the CAP theorem's precise sense:

- **Consistency (C)** means linearisability: every read returns the most recent acknowledged write, as if there were one copy of the data. This is not the C in ACID ([Chapter 4](ch:4)).
- **Availability (A)** means every request sent to a working node gets a non-error response.
- **Partition tolerance (P)** means the system keeps operating when the network drops or delays messages between nodes.

**CAP theorem.** When a partition happens, a system must give up either C or A. Eric Brewer stated this in 2000; Seth Gilbert and Nancy Lynch proved it in 2002. The proof fits in a paragraph: put nodes on both sides of a partition, write a value on one side, read on the other. The reader either answers (and may return an old value, losing C) or waits until the partition heals (losing A).

*P is not optional.* Networks do partition: links fail, switches reboot, garbage-collection pauses make a node look dead. A distributed system cannot choose to be CA (consistent and available at once). The real question is what it does *during* a partition.

**CP systems** refuse requests they cannot make consistent. The usual tool is a majority quorum.

**Majority quorum.** An operation succeeds only if more than half the nodes take part. Two majorities always overlap, so two sides of a partition can never both accept writes. With 3 nodes, the side with 2 keeps working and the side with 1 refuses everything. Examples: ZooKeeper, etcd, and databases that use Raft or Paxos.

**AP systems** accept requests on every side and reconcile after the partition heals. Each side may accept writes to the same key, so the system needs a rule to resolve conflicts. The simplest rule is last writer wins.

**Last writer wins.** Keep the write with the latest timestamp and discard the other (LWW). LWW is simple and silently loses data. Better rules keep both versions (siblings) or merge them with CRDTs ([Chapter 60](ch:60)). Examples: Cassandra, and DynamoDB global tables in their default mode.

*Seeing that two versions conflict.* A timestamp can only say which write is later. A **version vector** can also say that neither writer saw the other: it keeps one counter per node, and a node adds 1 to its own counter when it accepts a write. Suppose a passenger's pickup note is at {A: 2, C: 1} when the cable is cut. Through A it becomes "blue gate", {A: 3, C: 1}. Through C it becomes "near the clinic", {A: 2, C: 2}. Compare counter by counter. A's version is ahead on A and behind on C, so neither contains the other: the writes are *concurrent*, and the store keeps both as siblings. Had A's version been {A: 3, C: 2}, it would be at least as high on every counter, so it had seen C's write and may safely replace it.

**PACELC.** Daniel Abadi extended CAP: if there is a Partition, choose Availability or Consistency; Else, choose Latency or Consistency. Even with a healthy network, waiting for a majority to confirm a write takes time. Many systems choose low latency and weaker consistency most of the time, not only during partitions.

Figure 3.1 puts both designs through the same cut. CP gives up availability on the minority side; AP gives up consistency on both sides and loses writes when it heals.

![The same cluster is drawn twice: node A alone in Mbarara, nodes B and C in Kampala, and the link between the two cities cut. A client writes on each side. In the CP design A sees 1 of 3 nodes and refuses, while C copies its write to B, a majority, and accepts. When the link heals there is no conflict: A copies the writes it missed. In the AP design both sides accept, so A holds one write and B and C hold another. When the link heals, last writer wins and the other side's writes are lost.](../images/ch03-figure-3-1.svg)

**Figure 3.1.** A partition forces a choice in a three-node cluster split one against two. The CP design refuses one write and keeps one history; the AP design accepts both writes and later loses one. Source: sections 3.1 and 3.4.

*Takeaway.* When the network splits, a system must refuse some requests or answer with stale data. Choose which for each kind of data before it happens.

## 3.4 Worked example: A three-node cluster split one against two refuses or diverges

A 3-node cluster is split into {A} and {B, C}. Clients write through A and through C.

1. *Count.* A reaches 1 of 3 nodes. B and C reach 2 of 3.
2. *Majority.* A majority of 3 is 2, so only {B, C} may accept writes under CP.
3. *Compare.* Table 3.1 shows what each design does with the same requests.

**Table 3.1.** CP and AP behaviour during the worked partition

|  | CP (majority quorum) | AP (accept everywhere, LWW on heal) |
| --- | --- | --- |
| Write via A | Refused: A sees 1 of 3 nodes | Accepted on A only |
| Write via C | Accepted on B and C | Accepted on B and C |
| Read via A | Refused | Returns A's value, missing C's writes |
| Read via C | Returns the latest value | Returns C's value, missing A's writes |
| After the partition heals | No conflict: A copies the writes it missed | LWW keeps one side's writes and discards the other's |

With 5 nodes, a majority is 3, so the cluster tolerates any 2 failed or cut-off nodes. In general, a cluster of 2f + 1 nodes tolerates f failures. That is why quorum clusters have odd sizes: a 4th node adds cost without tolerating any more failures than 3.

*Try it with.* Split five nodes into {A, B} and {C, D, E}. Which side may write under CP, and how many failures does the cluster tolerate?

## 3.5 Trade-offs: Refuse requests to protect money, or answer them to stay up

- *Choose CP for money and coordination.* Account balances, leader election, locks and unique merchant codes must never diverge. Refuse when a wrong answer costs more than no answer, even if the refusals last as long as the cut.
- *Choose AP for availability-critical, merge-friendly data.* Rider locations, view counts, online presence and metrics can tolerate brief divergence, especially when merges are well defined (add-only sets, counters). Answer when silence costs more than a slightly stale reply.
- *The choice can be per operation.* Many databases let you set consistency per request: a quorum read for a wallet balance, a single-replica read for the list of nearby riders. [Chapter 7](ch:7) measures this.
- *Latency is paid every day.* PACELC's "else" branch applies whenever the network is healthy: every write in a CP system pays a round trip to a majority.

## 3.6 Common mistakes: Four ways to misuse the theorem

- *Calling a system "CA".* A system on one machine is CA only because it is not distributed. Once it has two nodes, partitions can happen.
- *Thinking CAP is a three-way pick.* You choose between C and A only *while* partitioned. A healthy CP system is also available.
- *Assuming AP means "no data loss".* With last-writer-wins, acknowledged writes disappear when the partition heals, and nothing reports it.
- *Using an even number of quorum nodes.* Four nodes need 3 for a majority and tolerate only 1 failure, the same as 3 nodes.

## 3.7 The lab: Run CP and AP clusters through a partition and count the cost

*Goal.* Run the same traffic through a CP cluster and an AP cluster, before, during and after a partition, and count refused requests, stale reads and lost writes.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch03_cap_theorem/cap_lab.py` in the companion repository. Three in-process nodes, A, B and C, hold one rider's status with a version (a logical timestamp plus the writer's name). The network is modelled as groups of nodes that can reach each other.

The write and read paths, where the two modes differ:

```python
def write(self, via, value):
    self.clock += 1
    version = (self.clock, via)
    peers = self.reachable(via)
    if self.mode == "CP" and len(peers) < 2:          # no majority of 3
        self.stats["writes_rejected"] += 1
        return False
    for p in peers:  # replicate to whoever we can reach
        self.nodes[p].value, self.nodes[p].version = value, version
        self.nodes[p].applied.add(version)
    self.stats["writes_ok"] += 1
    self.acked.append((version, value))
    return True

def read(self, via):
    peers = self.reachable(via)
    if self.mode == "CP" and len(peers) < 2:
        self.stats["reads_rejected"] += 1
        return None
    node = max((self.nodes[p] for p in peers), key=lambda n: n.version)
    self.stats["reads_ok"] += 1
    latest_acked = max(self.acked)[1] if self.acked else None
    if node.value != latest_acked:
        self.stats["stale_reads"] += 1
    return node.value

def heal(self):
    self.groups = [set("ABC")]
    newest = max(self.nodes.values(), key=lambda n: n.version)   # last writer wins
    self.stats["acked_writes_lost_at_heal"] = sum(
        version not in newest.applied for version, _ in self.acked)
    for n in self.nodes.values():
        n.value, n.version = newest.value, newest.version
        n.applied = set(newest.applied)
```

Each node remembers every version it has applied. When the link heals, the lab counts the acknowledged writes that the winning node never applied: those are the lost ones.

The traffic has three phases of 100 rounds. In each round, a client writes via A and reads via C, then writes via C and reads via A. Phase 1 is healthy, phase 2 has A cut off from B and C, and phase 3 is healed.

*Steps.*

1. Run `python -m labs.ch03_cap_theorem.cap_lab`.
2. For the CP column, explain each refused write and read: which side of the partition was it on?
3. For the AP column, explain why there are exactly 200 stale reads.
4. Explain where the 100 lost writes went, and why no client received an error for them.
5. Cut C off instead of A: add `--partition "AB|C"`. Predict both columns before you look. Whose writes does last-writer-wins drop now, and are they on the minority side?
6. On paper, take a 5-node cluster (majority 3) split into {A, B} and {C, D, E}. Which side keeps working in CP mode?

*Results to expect.* Table 3.2 is what the lab prints.

**Table 3.2.** Lab results: CP and AP clusters through a partition (from the lab, default seed)

|  | CP | AP |
| --- | --- | --- |
| Writes accepted | 500 | 600 |
| Writes refused | 100 | 0 |
| Reads answered | 500 | 600 |
| Reads refused | 100 | 0 |
| Stale reads | 0 | 200 |
| Acknowledged writes lost at heal | 0 | 100 |

CP refused every request that reached A during the partition: 100 writes and 100 reads. It never returned stale data and never lost a write. AP answered everything, but during the partition each side read only its own writes, giving 200 stale reads. When the partition healed, last-writer-wins kept C's newer value and discarded all 100 writes that A had acknowledged while cut off. Figure 3.2 sorts the writes: each column is a phase, each row is the node the client wrote through, and each cell is 100 writes.

![Two grids, one for each design. The columns are the three phases: link healthy, link cut and link healed. The rows are writes sent through A and through C, and each cell stands for 100 writes. The CP cluster accepts every cell but one: the 100 writes through A while the link is cut are refused, so it accepts 500 and refuses 100. The AP cluster accepts all 600 and refuses none, but the 100 it accepted through A during the cut are lost when the link heals.](../images/ch03-figure-3-2.svg)

**Figure 3.2.** Writes accepted, refused and later lost by the CP and AP clusters through the partition. Each cell stands for 100 writes, so the difference between the designs is one cell: refused in CP, lost in AP. Source: lab ch03_cap_theorem, `python -m labs.ch03_cap_theorem.cap_lab`, default partition.

*When your result differs.* The partition is scripted, so the counts in the table must match exactly (100 refused writes, 200 stale reads, 100 lost writes). A different count means the partition window or the node roles were edited.

*Limits of the lab.* It has three in-memory nodes and one clean cut. It cannot show a partial partition, clock skew or slow links, which break real clusters in less tidy ways.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say, for each mode, which clients would have noticed the partition and which would not.
- [ ] I can explain why the AP mode's lost writes are worse than the CP mode's refused writes for a mobile-money balance, and better for a rider's live location.

## 3.8 Exercises: Recall the ideas, size a quorum, extend the lab

*Recall*

1. What does the C in CAP mean, and how does it differ from the C in ACID?
2. How many node failures does a 7-node majority-quorum cluster tolerate?
3. During a partition, an AP system accepts a write on both sides for the same key. Name two ways to resolve the conflict.

*Apply*

4. A 9-node majority-quorum cluster is split into 4 nodes and 5 nodes. Which side keeps working, and how many node failures does the cluster tolerate in all?

*Extend*

5. Replace last-writer-wins with siblings: on heal, keep both values if their versions are concurrent, and count how many conflicts a client would have to resolve.
6. Store a passenger's saved pickup addresses as a set and merge by union on heal. How many are lost now? What goes wrong when the passenger deletes an address on one side?
7. Add a "read-your-writes" check: a client that wrote via A then reads via A. Does AP mode satisfy it during the partition? Does CP?

*Diagnose*

8. A design review says: "Our five-node majority cluster is CP. A cut splits it into two nodes and three, so both sides now refuse writes to stay consistent." Find the error and say what each side does.

*Interview question*

9. "Design the storage that issues merchant codes for a mobile-money network. Two merchants in different regions must never get the same code. What happens when the regions are partitioned?"

*Write your own*

10. Name two kinds of record kept at two or more sites of a school, shop or clinic you know. The link between them is down for an hour. For each record choose CP or AP, say what is refused or lost, and give the copies needed to survive one failure.

The answers are under Chapter 3 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

## 3.9 Design record: A decision record for the rider app's data

One app needs four answers here, because a wrong wallet balance and a stale rider status do different harm. For each kind of data, the **decision record** in Table 3.3 (template in Appendix A) says which side of the lab's trade the owner accepts: 100 refused writes and 100 refused reads, or 200 stale reads and 100 lost writes.

**Table 3.3.** Decision record for the rider app's data under a partition

| Data | Choice | Reason | During a partition | Revisit when |
| --- | --- | --- | --- | --- |
| Wallet balance | CP | A balance must never diverge | The minority side refuses; the lab refused 100 writes | Refusals pass the agreed limit |
| Merchant code | CP | Two merchants must never share a code | Claims on the minority side wait | A region cannot reach a majority for hours |
| Rider status | AP | A stale status is cheap and the next update fixes it | Each side answers; the lab counted 200 stale reads | Double-booked riders pass the agreed limit |
| Saved pickup addresses | AP with a set merge | Union loses no addition | A deleted address can return | Users report returned deletions |

List your own kinds of data in the first column and fill "During a partition" before "Choice". If the owner of the data cannot accept what that cell says, the choice is wrong.

## 3.10 Notes for practitioners: Quorum settings, merge rules and what a partition looks like

Skippable on a first reading.

*Production realities.* Partitions often look like slowness: a node pauses, a switch drops packets, a route flaps. Clients cannot tell a dead node from a slow one, so timeouts decide which side acts. In the lab the cut is known at once; in production, a timeout that is too short makes healthy nodes refuse work.

*Review checklist.*

- Is every kind of data marked CP or AP, with a reason?
- Does every quorum cluster have an odd number of nodes?
- Is the merge rule for AP data written down, and does it lose nothing that matters?
- Are refused requests counted and shown to the owner of the data?
- Has the partition case been rehearsed with a real or simulated cut?
- Is it clear which clients sit on the minority side?

*Failure stories.*

- The Dynamo paper describes a shopping cart that is always writable. When two copies diverge, the cart is merged by union, and an item that was deleted can come back. Source: Giuseppe DeCandia and others, "Dynamo: Amazon's highly available key-value store", *Proceedings of the 21st ACM Symposium on Operating Systems Principles*, 2007; read in December 2026. It is the same flaw as exercise 6.
- Martin Kleppmann argues that "CP" and "AP" labels describe real databases badly, because the theorem's definitions are narrower than the guarantees products give. Source: "A critique of the CAP theorem", arXiv 1509.05393, 2015; read in December 2026.

*Further reading.* The two sources above, and [Chapter 7](ch:7) on consistency in practice.

## 3.11 Summary: Choose consistency or availability for each kind of data before the partition comes

- During a network partition, a distributed system must choose consistency or availability.
- CP systems use majority quorums; the minority side refuses requests.
- AP systems answer everywhere and reconcile later; last-writer-wins silently loses acknowledged writes.
- PACELC adds the everyday trade-off: latency or consistency when there is no partition.
- The right choice depends on the data, and can differ per operation.

Further reading: Seth Gilbert and Nancy Lynch, "Brewer's conjecture and the feasibility of consistent, available, partition-tolerant web services", *ACM SIGACT News*, 2002. Eric Brewer, "CAP twelve years later: how the rules have changed", *IEEE Computer*, 2012. Daniel Abadi, "Consistency tradeoffs in modern distributed database system design", *IEEE Computer*, 2012.
