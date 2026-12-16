"""Chapter 60 lab: a shared editor for district planning documents.

Officers in different sub-counties edit the same plan, often offline for
hours. Part A merges two concurrent edits by position, naively and with
operational transformation (OT). Part B keeps three replicas in step with a
sequence CRDT, with no central server and deliveries in any order.
"""
import argparse
import random

# ---------------------------------------------------------------- Part A: OT


def apply(text, op):
    if op[0] == "ins":
        _, pos, ch, _ = op
        return text[:pos] + ch + text[pos:]
    _, pos = op[:2]
    return text[:pos] + text[pos + 1:]


def transform(a, b):
    """Rewrite op a so that it has the same effect after op b has been applied."""
    if a is None:
        return None
    if a[0] == "ins":
        _, pa, ch, sa = a
        if b[0] == "ins":
            _, pb, _, sb = b
            if pb < pa or (pb == pa and sb < sa):       # b went in before a: shift right
                return ("ins", pa + 1, ch, sa)
            return a
        _, pb = b[:2]
        return ("ins", pa - 1, ch, sa) if pb < pa else a
    _, pa = a[:2]
    if b[0] == "ins":
        _, pb, _, _ = b
        return ("del", pa + 1) if pb <= pa else a
    _, pb = b[:2]
    if pb == pa:
        return None                                    # both deleted the same character
    return ("del", pa - 1) if pb < pa else a


def random_op(text, site, rng):
    if text and rng.random() < 0.4:
        return ("del", rng.randrange(len(text)))
    return ("ins", rng.randrange(len(text) + 1), rng.choice("abcdefgh"), site)


def concurrent_pairs(pairs=1000, transformed=True, seed=60):
    """Two officers each make one edit to the same text at the same time; each
    site applies its own edit, then the other's. Returns how many pairs end
    with the two sites showing different text."""
    rng = random.Random(seed)
    differ = 0
    for _ in range(pairs):
        text = "".join(rng.choice("ABCDEFGH") for _ in range(rng.randint(0, 20)))
        a, b = random_op(text, 1, rng), random_op(text, 2, rng)
        if transformed:
            a2, b2 = transform(a, b), transform(b, a)
        else:
            a2, b2 = a, b
        site1 = apply(text, a)
        site1 = apply(site1, b2) if b2 else site1
        site2 = apply(text, b)
        site2 = apply(site2, a2) if a2 else site2
        differ += site1 != site2
    return differ


# ---------------------------------------------------------------- Part B: CRDT

class Replica:
    """A sequence CRDT in the style of RGA: every character has a unique id
    (counter, site) and is inserted after the id of its left neighbour; among
    characters inserted after the same neighbour, the larger id comes first.
    Deleting only marks a character as a tombstone. With by_id=False a new
    character simply goes right after its neighbour, whatever else is there."""

    def __init__(self, site, by_id=True):
        self.site, self.clock, self.by_id = site, 0, by_id
        self.nodes = []                                 # [id, char, deleted]
        self.index = {}

    def _pos(self, node_id):
        return -1 if node_id is None else next(i for i, n in enumerate(self.nodes) if n[0] == node_id)

    def integrate(self, op):
        if op[0] == "ins":
            _, after, new_id, ch = op
            if new_id in self.index:
                return                                   # already have it
            i = self._pos(after) + 1
            while self.by_id and i < len(self.nodes) and self.nodes[i][0] > new_id:
                i += 1                                   # skip later-inserted siblings and their children
            self.nodes.insert(i, [new_id, ch, False])
            self.index[new_id] = True
            self.clock = max(self.clock, new_id[0])
        else:
            _, target = op
            self.nodes[self._pos(target)][2] = True

    def local_insert(self, visible_pos, ch):
        """Insert ch so it appears at visible position visible_pos."""
        seen, after = 0, None
        for n in self.nodes:
            if seen == visible_pos:
                break
            after = n[0]
            if not n[2]:
                seen += 1
        self.clock += 1
        op = ("ins", after, (self.clock, self.site), ch)
        self.integrate(op)
        return op

    def local_delete(self, visible_pos):
        k = -1
        for n in self.nodes:
            if not n[2]:
                k += 1
                if k == visible_pos:
                    op = ("del", n[0])
                    self.integrate(op)
                    return op
        raise IndexError(visible_pos)

    def text(self):
        return "".join(n[1] for n in self.nodes if not n[2])


def crdt_rounds(replicas=3, rounds=200, ops_per_round=5, by_id=True, seed=600):
    """Each round every replica edits locally, then all replicas receive the
    others' operations, each origin's in order but origins interleaved at
    random. Returns (rounds where replicas disagreed afterwards, visible
    characters, tombstones, ids kept)."""
    rng = random.Random(seed)
    reps = [Replica(s, by_id) for s in range(replicas)]
    disagreements = 0
    for _ in range(rounds):
        sent = []
        for r in reps:
            ops = []
            for _ in range(ops_per_round):
                t = r.text()
                if t and rng.random() < 0.3:
                    ops.append(r.local_delete(rng.randrange(len(t))))
                else:
                    ops.append(r.local_insert(rng.randrange(len(t) + 1), rng.choice("abcdefghij")))
            sent.append((r.site, ops))
        for r in reps:
            queues = [list(ops) for site, ops in sent if site != r.site]
            while any(queues):
                q = rng.choice([q for q in queues if q])
                r.integrate(q.pop(0))
        texts = {r.text() for r in reps}
        disagreements += len(texts) > 1
    r = reps[0]
    tomb = sum(n[2] for n in r.nodes)
    return disagreements, len(r.text()), tomb, len(r.nodes)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 60 lab")
    ap.add_argument("--pairs", type=int, default=1000, help="pairs of concurrent edits in Part A (default 1000)")
    ap.add_argument("--replicas", type=int, default=3, help="replicas in Part B (default 3)")
    args = ap.parse_args()

    print(f"Part A: {args.pairs:,} pairs of concurrent edits to the same text")
    print(f"  apply the other's edit as sent : {concurrent_pairs(args.pairs, False):4} pairs end with different text")
    print(f"  transform it first (OT)        : {concurrent_pairs(args.pairs, True):4} pairs end with different text")

    print(f"\nPart B: {args.replicas} replicas, 200 rounds of 5 edits each; other sites' edits arrive interleaved")
    d, _, _, _ = crdt_rounds(args.replicas, by_id=False)
    print(f"  new character goes straight after its neighbour: {d:3} rounds end with replicas disagreeing")
    d, visible, tomb, kept = crdt_rounds(args.replicas)
    print(f"  siblings ordered by id (RGA)                  : {d:3} rounds end with replicas disagreeing")
    print(f"  document: {visible:,} visible characters; {tomb:,} tombstones; {kept:,} ids kept")
