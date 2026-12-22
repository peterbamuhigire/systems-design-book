---
title: "Consistent hashing for prepaid-electricity token servers"
description: "Adding or losing a token server must move as few meters as possible. Place keys on a ring, even the load and bound the busiest server, with a lab."
chapter: 45
part: 5
needs: [15, 21, 41]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 15](ch:15) (a hash ring places keys on servers), [Chapter 21](ch:21) (sharding splits data across machines by a key) and [Chapter 41](ch:41) (replicas sit on a hash ring). You will meet: consistent-hash ring, bounded loads. Time: about 1.5 hours to read, 1 hour for the lab.*

![At night a man types into the keypad of an electricity meter on the wall of a house. The token is on the phone in his other hand. A girl beside him holds a torch, and its beam lights the meter.](../images/ch45-opening.svg)

**Opening picture.** The token on the phone works in this meter only. The purchase had to reach the one server that knows it.

## 45.1 The problem: Adding or losing a token server must move as few meters as possible

Customers top up prepaid electricity meters by mobile money and receive a 20-digit token to type into the meter. Each meter's state (credit, tariff band, the last token number issued) lives on one of eight token servers; each purchase must go to the server that holds its meter. The utility will add servers as customers grow, and servers will fail. In both cases as few meters as possible should change server, because each move means copying state and risking a duplicate token. The question: how do we add or lose a server and move as few meters as possible?

## 45.2 Learning goals: Place keys on a ring, even the load and bound the busiest server

By the end of this chapter you will be able to:

- show why hash mod N moves most keys when N changes;
- place keys and servers on a consistent-hash ring;
- even out load with virtual nodes, and weight servers by capacity;
- bound any server's load and say what that costs;
- explain what happens to a failed server's keys.

## 45.3 Core ideas: A ring moves one arc where mod N moves almost everything

*Mod N.* Taking a key's hash modulo the number of servers spreads keys evenly. When N changes from 8 to 9, though, a key keeps its server only if its hash gives the same remainder for both: about one key in nine. Nearly everything moves.

**Consistent-hash ring.** Hash servers and keys onto the same circle; a key belongs to the first server clockwise from it. A new server takes over only the arc between itself and the server before it; a removed server's arc passes to the next one. Only about 1/N of the keys move ([Chapter 41](ch:41) used the same ring for replicas).

*Virtual nodes.* With one point per server, arcs differ wildly in length, and one server can own twice its share. Placing each server at many points gives each many small arcs, which average out. A failed server's arcs are then scattered, so its keys spread over all the survivors instead of landing on one neighbour. A server twice as big gets twice as many points.

**Bounded loads.** Even a good ring can leave one server busy, from uneven arcs or busy keys. With bounded loads, no server takes more than c times the average; a key whose owner is full goes clockwise to the next server with room. A small c evens the load and moves more requests off their home server.

Figure 45.1 adds a ninth server under both schemes.

![Left: a table of the lab's first seven meters with the server that hash mod 8 and then hash mod 9 gives each: 04230000000, s7 then s2; 04230000001, s2 then s8; 04230000002, s3 then s5; 04230000003, s1 then s2; 04230000004, s0 then s5; 04230000005, s7 then s6; 04230000006, s1 then s4. None of the seven keeps its server; in the lab 88.9% of meters move. Right: a ring of eight servers, s0 to s7. A ninth, s8, joins between s1 and s2 and takes only the arc between s1 and itself; in the lab, with 100 virtual nodes for each server, 10.3% of meters move.](../images/ch45-figure-45-1.svg)

**Figure 45.1.** Mod N moves almost every meter when a server joins; a ring, drawn here with one point for each server, moves only one arc. Source: sections 45.3 and 45.4.

*Takeaway.* Use a ring so a change moves about 1/N of the keys, add virtual nodes to even the load, and bound loads when one server still runs hot.

## 45.4 Worked example: A ring moves about a tenth of the meters where mod N moves nearly nine tenths

With 100,000 meters on 8 servers, adding a ninth moves the meters shown in Table 45.1.

**Table 45.1.** Meters that move when a ninth server joins

| Scheme | Meters that move | Why |
| --- | --- | --- |
| Hash mod N | about 8/9 ≈ 88.9% | a key stays only if hash mod 8 = hash mod 9 |
| Ring, ideal | 1/9 ≈ 11.1% | the new server's fair share, taken from the others |
| Ring, 100 virtual nodes | 10.3% (measured) | close to the ideal; the new server's arcs are a little short |

At 2 KB of state per meter, mod N copies 178 MB; the ring copies about 21 MB.

*Steps to check the table.*

1. With hash mod N, a key stays put only if hash mod 8 equals hash mod 9, which holds for 1 key in 9, so 8/9 ≈ 88.9% move.
2. An ideal ring moves only the new server's fair share, 1/9 ≈ 11.1%; the lab measures 10.3% with 100 virtual nodes.
3. At 2 KB a meter, 88.9% of 100,000 meters is 178 MB; 10.3% is about 21 MB.

*Try it with.* There are 50,000 meters on 4 servers and a fifth joins, with 2 KB of state per meter. How many meters, and how many megabytes, move under hash mod N and under an ideal ring?

## 45.5 Trade-offs: Evenness, bounded loads and ring changes each have a price

- *Points against evenness.* More virtual nodes even the load and make the ring larger for every client to hold and update. Choose more virtual nodes when load must be even; choose fewer when every client must hold and update the ring cheaply.
- *Bounded loads.* Even load, but some requests go to a server that does not hold the meter's state and must fetch it. Choose a bound when one hot server could stop sales; choose the plain ring when a meter's state is costly to fetch from another server.
- *Ring changes.* Clients must agree on the ring; push changes from one place, versioned.
- *Other schemes.* Rendezvous (highest random weight) hashing and jump consistent hashing need no ring to store. Rendezvous hashing scores every server for each key; jump hashing can add or remove only the last server in the list.

## 45.6 Common mistakes: Four ways a ring still moves the wrong data

- *Hash mod N for state that is expensive to move.* The fix is a ring, so that growth moves about 1/N of the state.
- *One point per server.* Uneven, and a failure can nearly double one neighbour's load: in the lab's ring, when s4 fails, s6 goes from 16,646 meters to 31,108. Fix: 100 or more points per server.
- *Forgetting capacity.* Equal shares for unequal servers overload the small ones. Fix: give each server points in proportion to its capacity.
- *Moving keys before their state is copied.* A new server answers before it has the meter's last token number, and can issue that number again. Fix: copy the state first, then publish the new ring.

## 45.7 The lab: Add a server, even the load, weight two servers and bound the busiest

*Goal.* Add a ninth server under mod N and under a ring; measure evenness with 1 to 1,000 virtual nodes; weight two servers double; and cap the busiest server with bounded loads.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch45_token_hashing/hashing_lab.py` in the companion repository. Meter numbers are hashed with MD5 (Message-Digest algorithm 5); purchases are random with a fixed seed.

The ring and the lookup:

```python
class Ring:
    def __init__(self, weights, vnodes=100):
        """weights: server name -> relative capacity; a server gets vnodes x weight points."""
        self.points = sorted((h(f"{s}#{i}"), s)
                             for s, w in weights.items() for i in range(int(vnodes * w)))
        self.hashes = [p for p, _ in self.points]

    def owner(self, key):
        i = bisect.bisect(self.hashes, h(key)) % len(self.points)
        return self.points[i][1]
```

*Steps.*

1. Run `python -m labs.ch45_token_hashing.hashing_lab`.
2. In Part A, compare the meters that move; try fewer virtual nodes: `--vnodes 10`.
3. In Part B, compare the busiest server's share as virtual nodes increase.
4. In Part C, check that the double-capacity servers get about twice as many meters.
5. In Part D, compare the busiest server with and without bounded loads; try a tighter bound: `--bound 1.1`.

*Results to expect.* Table 45.2 gives the results (from the lab, default seeds).

**Table 45.2.** Lab results: adding, evening out, weighting and bounding

| Run | Result |
| --- | --- |
| Part A | mod N: 88.9% move; ring with 100 virtual nodes: 10.3% |
| `--vnodes 10` | ring: 13.0% move |
| Part B | busiest server 2.15, 1.47, 1.09, 1.04 × its share with 1, 10, 100, 1,000 virtual nodes |
| Part C | s0 18,146 and s1 20,121 meters; others 9,181 to 10,892; worst 1.09 × weighted share |
| Part D | owner only: busiest 1.46 × average; bounded at 1.25: 1.25 ×, 2.6% of requests elsewhere |
| `--bound 1.1` | 1.10 ×, 5.3% elsewhere |

*When your result differs.* The seed is fixed, so the shares and percentages in Table 45.2 must match exactly. If they differ, check `--vnodes` and `--bound` against their defaults for the main run; fewer virtual nodes make the move share and the busiest server worse.

*Limits of the lab.* Servers are entries in a table and a meter is a number. There is no real state to copy, no server that fails mid-move and no clients holding an old ring, which is where ring changes go wrong in practice.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can work out why mod N moves about 8/9 of keys.
- [ ] I can explain why more virtual nodes even out the load.
- [ ] I can say what a request sent to a non-owner costs.

## 45.8 Exercises: Recall the ring, count moved meters, extend the lab

The answers are under Chapter 45 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why does mod N move most keys when N changes, and how does a ring avoid it?
2. What do virtual nodes do for evenness and for failures?
3. What is consistent hashing with bounded loads?

*Apply*

4. A utility has 12 token servers and 60,000 meters, and adds a 13th. How many meters move under hash mod N, and how many in an ideal ring?

*Extend the lab*

5. Remove server s3 from a ring with 1 and with 100 virtual nodes. How many servers receive its meters, and how loaded is the busiest afterwards? Then remove s4 instead, and explain the difference.
6. Compare 10, 50, 100, 200 and 500 virtual nodes: points on the ring and the busiest server's share.
7. On the small ring, try bounds c of 1.05, 1.1, 1.25, 1.5 and 2. How busy is the busiest server, and how many requests go elsewhere?

*Diagnose*

8. A team gives every token server 500 virtual nodes and says every server now carries exactly the same load. Find the error.

*Interview question*

9. "Design how prepaid-meter records are spread over token servers so that servers can be added and can fail without reissuing or losing tokens."

*Write your own*

10. Suppose files or customers in an office are divided among clerks by number, and one more clerk joins. Count how many change hands if the rule is number modulo clerks, and how many if only a fair share moves. Name one busy file that neither rule can spread.

## 45.9 Design record: A decision record for the token-server ring

The decision that is hardest to change later is the first row of Table 45.3, because every client and every stored meter depends on the placement rule. The lab settles it with one comparison: a ninth server moves 10.3% of the meters on a ring and 88.9% under mod N. The other rows tune the ring and can change on any day. Appendix A has the empty form.

**Table 45.3.** Decision record for the token-server ring

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Placement | A consistent-hash ring, not hash mod N | Adding a ninth server moved 10.3% of the meters with a ring and 88.9% with mod N (from the lab, default seed) | Servers rarely change and the state is cheap to move |
| Virtual nodes | 100 for each unit of capacity | The busiest server held 1.09 times its share, against 2.15 with one point; the ring holds 800 points for 8 servers (from the lab) | Clients cannot hold or update a ring that size |
| Capacity | Weight by points | Two double-capacity servers held 18,146 and 20,121 meters against 9,181 to 10,892 for the others, at most 1.09 times the weighted share (from the lab) | Capacities change often |
| A failed server | Spread its meters over the survivors | When s4 failed, the busiest survivor held 1.09 times its share with 100 virtual nodes and 2.18 times with one point (from `solutions/ch45_token_hashing/extensions.py`) | Failures arrive together, for example a whole rack |
| Busy meters | Bounded loads at c = 1.25 | The busiest server held 1.25 times the average and 2.6% of requests went elsewhere; at c = 1.1, 5.3% (from the lab) | Fetching a meter's state from another server costs more than the imbalance |

For your own data, replace 2 KB a meter with the size of your own records and work out how long the copy takes at your network's speed. If you can copy everything in a quiet hour and you add a server once in several years, mod N may be enough; write that down as the reason.

## 45.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Version the ring and publish each change from one place, so that every client routes with the same ring. Copy a meter's state to its new owner before the ring change takes effect, and keep the old owner answering until the copy is checked. Place each meter's replicas on the next distinct servers, in different racks where you can. A ring does not fix a single very busy meter, so keep that meter's token numbers serialised on its owner. Rendezvous and jump hashing are alternatives when the server list is small and changes slowly.

*Review checklist.*

- Is the ring built from a version that every client can read?
- Is a server's state copied before it takes traffic?
- Does each server hold enough virtual nodes for the evenness you need?
- Are weights set from real capacity?
- Do replicas sit on distinct servers and racks?
- Is there a bound or a cache for hot meters?
- Are token numbers for one meter issued by one server at a time?

*Failure stories.* With one point for each server on the ring, the lab's busiest server held 2.15 times its share. When s4 failed, all 14,462 of its meters went to one neighbour, which then held 2.18 times its share (from the lab and the extensions, default seed). Source: the lab, not an outside incident.

*Last checked.* December 2026. The cited papers' details were checked, but the papers were not read again; check the proofs and bounds in the originals before relying on a figure.

## 45.11 Summary: A ring moves about 1/N of the keys, virtual nodes even the load and bounds clip the rest

- Mod N moves almost every key; a ring moves about 1/N.
- Virtual nodes even the load and spread a failed server's keys; weights are more points.
- Bounded loads cap the busiest server at the cost of some requests leaving home.

Further reading: David Karger et al., "Consistent Hashing and Random Trees", STOC, 1997. Vahab Mirrokni, Mikkel Thorup and Morteza Zadimoghaddam, "Consistent Hashing with Bounded Loads", SODA, 2018.
