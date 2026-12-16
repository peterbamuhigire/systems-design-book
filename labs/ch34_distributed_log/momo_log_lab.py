"""Chapter 34 lab: a partitioned log of mobile-money transaction events.

Producers append each transaction to one of several partitions, chosen by a
hash of the account. Each partition is an append-only list; an event's
offset is its position in it. A consumer group shares the partitions, each
partition read by exactly one member, which records (commits) how far it
has processed. Part A looks at how events spread over partitions. Part B
crashes a consumer between processing and committing, and checks what is
lost, what is repeated and what order is kept. Part C adds consumers.
"""
import argparse
import collections
import hashlib
import random


def partition_for(key, partitions):
    return int.from_bytes(hashlib.md5(key.encode()).digest()[:4], "big") % partitions


class Log:
    def __init__(self, partitions):
        self.parts = [[] for _ in range(partitions)]

    def append(self, key, value):
        p = partition_for(key, len(self.parts))
        self.parts[p].append((key, value))
        return p, len(self.parts[p]) - 1                 # (partition, offset)

    def read(self, p, offset, max_events):
        return self.parts[p][offset:offset + max_events]


def assign(partitions, members):
    """Range assignment: partitions split into contiguous blocks, one per member."""
    out = {m: [] for m in members}
    for i, p in enumerate(range(partitions)):
        out[members[i * len(members) // partitions]].append(p)
    return out


def transactions(n=20_000, accounts=500, super_agent_share=0.20, seed=34):
    """(account, sequence number within the account) in the order they happened.
    One super agent's till makes a fifth of all transactions."""
    rng = random.Random(seed)
    seq = collections.Counter()
    out = []
    for _ in range(n):
        acct = "agent-0001" if rng.random() < super_agent_share else f"acct-{rng.randrange(accounts):04d}"
        seq[acct] += 1
        out.append((acct, seq[acct]))
    return out


def produce(partitions=6, **kw):
    log = Log(partitions)
    for i, (acct, s) in enumerate(transactions(**kw)):
        log.append(acct, (s, i))                          # i = global order of the transaction
    return log


def consume(log, consumers=3, batch=100, crash=("c2", 5), commit="after", seed=340):
    """Members take turns reading a batch from each of their partitions. Member
    `crash[0]` dies during its `crash[1]`-th batch: after processing it (commit
    "after") or after committing it but before processing (commit "before").
    The group then rebalances its partitions among the survivors."""
    members = [f"c{i + 1}" for i in range(consumers)]
    owner = assign(len(log.parts), members)
    committed = [0] * len(log.parts)
    processed = []                                    # (account, seq, global order), in processing order
    batches = collections.Counter()
    crashed = False
    while any(committed[p] < len(log.parts[p]) for p in range(len(log.parts))):
        for m in list(owner):
            for p in owner[m]:
                events = log.read(p, committed[p], batch)
                if not events:
                    continue
                batches[m] += 1
                dies = (not crashed and crash and m == crash[0] and batches[m] == crash[1])
                if commit == "before":
                    committed[p] += len(events)
                    if dies:
                        break
                    processed += [(k, s, g) for k, (s, g) in events]
                else:
                    processed += [(k, s, g) for k, (s, g) in events]
                    if dies:
                        break
                    committed[p] += len(events)
            else:
                continue
            crashed = True                             # member m is gone: rebalance
            survivors = [x for x in owner if x != m]
            owner = assign(len(log.parts), survivors)
            break
    return processed


def check(processed, total):
    seen = collections.Counter(g for _, _, g in processed)
    last, order_breaks = {}, 0
    for k, s, _ in processed:
        if k in last and s < last[k]:
            order_breaks += 1
        last[k] = max(s, last.get(k, 0))
    globals_ = [g for _, _, g in processed]
    inversions = sum(1 for a, b in zip(globals_, globals_[1:]) if b < a)
    return {"processed": len(processed), "missing": total - len(seen),
            "repeated": sum(c - 1 for c in seen.values() if c > 1),
            "account_order_breaks": order_breaks, "global_order_breaks": inversions}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 34 lab")
    ap.add_argument("--partitions", type=int, default=6, help="partitions (default 6)")
    ap.add_argument("--consumers", type=int, default=3, help="consumers in the group (default 3)")
    ap.add_argument("--commit", choices=["after", "before"], default="after",
                    help="commit offsets after processing (default) or before")
    args = ap.parse_args()

    log = produce(args.partitions)
    sizes = [len(p) for p in log.parts]
    print(f"Part A: 20,000 transactions from 500 accounts and one super agent, {args.partitions} partitions")
    print("  events per partition: " + ", ".join(f"{s:,}" for s in sizes))
    print(f"  the super agent's partition: {partition_for('agent-0001', args.partitions)}; "
          f"largest / average = {max(sizes) / (sum(sizes) / len(sizes)):.2f}")

    print(f"\nPart B: {args.consumers} consumers; c2 dies during its 5th batch; offsets committed {args.commit} processing")
    r = check(consume(log, args.consumers, commit=args.commit), 20_000)
    print(f"  processed {r['processed']:,}; missing {r['missing']}; processed twice {r['repeated']}")
    print(f"  per-account order broken {r['account_order_breaks']} times; "
          f"global order broken {r['global_order_breaks']:,} times")

    print("\nPart C: consumers in the group and work per member (no crash)")
    for n in (1, 2, 3, 6, 8):
        owner = assign(args.partitions, [f"c{i + 1}" for i in range(n)])
        loads = sorted((sum(sizes[p] for p in ps) for ps in owner.values()), reverse=True)
        idle = sum(1 for ps in owner.values() if not ps)
        print(f"  {n} consumer{'s' if n > 1 else ' '}: busiest member handles {loads[0]:,} events; {idle} idle")
