"""Chapter 60 answer key, exercises 5 to 7. Run: python -m solutions.ch60_shared_editor.extensions"""
import random

from labs.ch60_shared_editor import editor_lab as lab


def by_kind(pairs=1000, seed=60):
    """ex5: which kinds of concurrent pair diverge without transformation?
    Replays the lab's pairs and counts (kinds, pairs, pairs that diverge)."""
    rng = random.Random(seed)
    seen, bad = {}, {}
    for _ in range(pairs):
        text = "".join(rng.choice("ABCDEFGH") for _ in range(rng.randint(0, 20)))
        a, b = lab.random_op(text, 1, rng), lab.random_op(text, 2, rng)
        kind = "/".join(sorted((a[0], b[0])))
        differ = lab.apply(lab.apply(text, a), b) != lab.apply(lab.apply(text, b), a)
        seen[kind] = seen.get(kind, 0) + 1
        bad[kind] = bad.get(kind, 0) + differ
    return sorted((k, seen[k], bad[k]) for k in seen)


def tombstones(delete_shares=(0.3, 0.5)):
    """ex6: how much of the document is tombstones after 200 rounds."""
    out = []
    for share in delete_shares:
        rng = random.Random(602)
        reps = [lab.Replica(s) for s in range(3)]
        for _ in range(200):
            sent = []
            for r in reps:
                ops = []
                for _ in range(5):
                    t = r.text()
                    if t and rng.random() < share:
                        ops.append(r.local_delete(rng.randrange(len(t))))
                    else:
                        ops.append(r.local_insert(rng.randrange(len(t) + 1), "x"))
                sent.append((r.site, ops))
            for r in reps:
                for site, ops in sent:
                    if site != r.site:
                        for op in ops:
                            r.integrate(op)
        r = reps[0]
        out.append((share, len(r.text()), sum(n[2] for n in r.nodes)))
    return out


def offline(rounds_away=50, seed=603):
    """ex7: replica 2 goes offline for 50 rounds while all three keep editing,
    then sends and receives everything at once."""
    rng = random.Random(seed)
    reps = [lab.Replica(s) for s in range(3)]
    from_two, to_two = [], []                           # edits replica 2 has not yet exchanged
    for _ in range(rounds_away):
        sent = []
        for r in reps:
            ops = []
            for _ in range(5):
                t = r.text()
                if t and rng.random() < 0.3:
                    ops.append(r.local_delete(rng.randrange(len(t))))
                else:
                    ops.append(r.local_insert(rng.randrange(len(t) + 1), rng.choice("abc")))
            sent.append((r.site, ops))
        for site, ops in sent:                          # 0 and 1 stay in touch; 2's edits wait
            if site == 2:
                from_two.extend(ops)
            else:
                to_two.extend(ops)                      # kept in the order they happened
                for op in ops:
                    reps[1 - site].integrate(op)
    before = len({r.text() for r in reps})
    for op in from_two:
        reps[0].integrate(op)
        reps[1].integrate(op)
    for op in to_two:
        reps[2].integrate(op)
    return before, len({r.text() for r in reps}), len(from_two), len(to_two)


if __name__ == "__main__":
    for kind, n, bad in by_kind():
        print(f"ex5 {kind:7}: {n} pairs, {bad} diverge without transformation")
    for share, visible, tomb in tombstones():
        print(f"ex6 {share:.0%} of edits are deletes: {visible:,} visible characters, {tomb:,} tombstones")
    before, after, sent, received = offline()
    print(f"ex7 offline for 50 rounds: {before} different texts before syncing, {after} after; "
          f"it sends {sent} edits and receives {received}")
