"""Chapter 34 answer key, exercises 4 to 6. Run: python -m solutions.ch34_distributed_log.extensions"""
import collections

from labs.ch34_distributed_log import momo_log_lab as lab


def idempotent_view(processed):
    """ex4: apply an event only if its sequence number is above the account's last applied one."""
    last, applied = {}, []
    for k, s, g in processed:
        if s <= last.get(k, 0):
            continue
        last[k] = s
        applied.append((k, s, g))
    return applied


def split_hot_key(partitions=6, tills=8):
    """ex5: key the super agent's transactions by till, so they spread over partitions."""
    log = lab.Log(partitions)
    for i, (acct, s) in enumerate(lab.transactions()):
        key = f"{acct}/till-{i % tills}" if acct == "agent-0001" else acct
        log.append(key, (s, i))
    sizes = [len(p) for p in log.parts]
    return sizes, max(sizes) / (sum(sizes) / len(sizes))


def moved_on_failure(partitions=12, consumers=6, dead="c3"):
    """ex6: partitions that change owner when one member dies: range assignment
    recomputed from scratch, against a sticky one that only moves the dead member's."""
    members = [f"c{i + 1}" for i in range(consumers)]
    before = lab.assign(partitions, members)
    owner_before = {p: m for m, ps in before.items() for p in ps}
    survivors = [m for m in members if m != dead]
    after_range = lab.assign(partitions, survivors)
    owner_range = {p: m for m, ps in after_range.items() for p in ps}
    # sticky: survivors keep theirs; the dead member's go to the least-loaded survivors
    load = collections.Counter({m: len(before[m]) for m in survivors})
    owner_sticky = {p: m for p, m in owner_before.items() if m != dead}
    for p in before[dead]:
        m = min(survivors, key=lambda x: (load[x], x))
        owner_sticky[p] = m
        load[m] += 1
    return (sum(1 for p in range(partitions) if owner_range[p] != owner_before[p]),
            sum(1 for p in range(partitions) if owner_sticky[p] != owner_before[p]))


if __name__ == "__main__":
    log = lab.produce()
    raw = lab.consume(log)
    r = lab.check(raw, 20_000)
    v = lab.check(idempotent_view(raw), 20_000)
    print(f"ex4 raw: repeated {r['repeated']}, account order broken {r['account_order_breaks']}; "
          f"skipping sequence numbers already applied: repeated {v['repeated']}, broken {v['account_order_breaks']}, "
          f"missing {v['missing']}")
    sizes, ratio = split_hot_key()
    print(f"ex5 super agent keyed by till: partitions {sizes}; largest / average {ratio:.2f}")
    moves = {d: moved_on_failure(dead=d) for d in ("c1", "c2", "c3", "c4", "c5", "c6")}
    rng = sorted(r for r, _ in moves.values())
    sticky = sorted(s for _, s in moves.values())
    print(f"ex6 12 partitions, 6 consumers, one dies: range assignment moves {rng[0]} to {rng[-1]} partitions "
          f"(depending on which), sticky moves {sticky[0]} to {sticky[-1]}")
