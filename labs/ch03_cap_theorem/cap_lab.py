"""Chapter 3 lab: a boda-boda app's rider-status store, run as a CP cluster and as
an AP cluster through a network partition between two data centres."""


class Node:
    def __init__(self, name):
        self.name = name
        self.value, self.version = None, (0, "")   # version = (timestamp, writer)


class Cluster:
    """Three replicas of one rider's status. `mode` is 'CP' or 'AP'."""

    def __init__(self, mode):
        self.mode = mode
        self.nodes = {n: Node(n) for n in "ABC"}
        self.groups = [set("ABC")]          # nodes that can talk to each other
        self.clock = 0
        self.stats = {"writes_ok": 0, "writes_rejected": 0,
                      "reads_ok": 0, "reads_rejected": 0, "stale_reads": 0}
        self.acked = []                     # (version, value) of every acknowledged write

    def partition(self, *groups):
        self.groups = [set(g) for g in groups]

    def reachable(self, name):
        return next(g for g in self.groups if name in g)

    def write(self, via, value):
        self.clock += 1
        version = (self.clock, via)
        peers = self.reachable(via)
        if self.mode == "CP" and len(peers) < 2:          # no majority of 3
            self.stats["writes_rejected"] += 1
            return False
        for p in peers:                                   # replicate to whoever we can reach
            self.nodes[p].value, self.nodes[p].version = value, version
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
        if self.mode == "AP":              # anti-entropy: last writer wins
            newest = max(self.nodes.values(), key=lambda n: n.version)
            for n in self.nodes.values():
                n.value, n.version = newest.value, newest.version


def run(mode, ops_per_phase=100, partition=("A", "BC")):
    """Clients on node A and node C each write then read, before, during and
    after a partition (by default A cut off from B and C). Returns statistics."""
    c = Cluster(mode)
    counter = 0

    def traffic():
        nonlocal counter
        for _ in range(ops_per_phase):
            for via in "AC":
                counter += 1
                c.write(via, f"{via}{counter}")
                c.read("C" if via == "A" else "A")       # read from the other side

    traffic()                     # phase 1: healthy
    c.partition(*partition)
    traffic()                     # phase 2: partitioned
    # Writes A accepted while cut off: in AP mode, B and C never saw them.
    # Writes accepted during the partition by the side that loses at heal.
    phase2_writes = c.stats["writes_ok"] - 2 * ops_per_phase
    c.heal()
    # Last-writer-wins keeps one side's value; the other side's writes are lost.
    c.stats["acked_writes_lost_at_heal"] = max(0, phase2_writes - ops_per_phase)
    traffic()                     # phase 3: healed
    return c.stats


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Chapter 3 lab")
    ap.add_argument("--partition", default="A|BC",
                    help="the two sides of the partition, e.g. A|BC or AB|C")
    args = ap.parse_args()
    sides = tuple(args.partition.split("|"))
    print(f"{'':28}{'CP':>8}{'AP':>8}")
    cp, ap_ = run("CP", partition=sides), run("AP", partition=sides)
    for key in cp:
        print(f"{key:28}{cp[key]:>8}{ap_[key]:>8}")
