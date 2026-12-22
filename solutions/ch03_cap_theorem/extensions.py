"""Chapter 3 answer key, exercises 5 to 7. Run: python -m solutions.ch03_cap_theorem.extensions"""
from labs.ch03_cap_theorem import cap_lab as lab


def siblings_run(ops=100):
    """ex5: AP cluster, partition A | BC, clients write via A and C. On heal,
    keep every value whose version neither side has seen (concurrent writes)
    as a sibling instead of letting the last writer win."""
    c = lab.Cluster("AP")
    seen = {n: set() for n in "ABC"}             # versions each node has applied
    def write(via, value):
        c.write(via, value)
        for p in c.reachable(via):
            seen[p].add(c.nodes[via].version)
    for i in range(ops):
        write("A", f"A{i}"); write("C", f"C{i}")
    c.partition("A", "BC")
    for i in range(ops):
        write("A", f"A'{i}"); write("C", f"C'{i}")
    a_latest, c_latest = c.nodes["A"].version, c.nodes["C"].version
    concurrent = a_latest not in seen["C"] and c_latest not in seen["A"]
    siblings = [c.nodes["A"].value, c.nodes["C"].value] if concurrent else [max(c.nodes.values(), key=lambda n: n.version).value]
    lww_kept = max(c.nodes.values(), key=lambda n: n.version).value
    return len(siblings) - 1, siblings, lww_kept


def set_union_run():
    """ex6: a passenger's saved addresses as a set on each side, merged by union."""
    a = {"home", "work", "market"}
    bc = set(a)
    a.add("clinic")                  # added via A during the partition
    bc.add("school")                 # added via C during the partition
    bc.discard("market")             # deleted via C during the partition
    merged = a | bc
    lost_adds = {"clinic", "school"} - merged
    resurrected = {"market"} & merged
    return merged, lost_adds, resurrected


def read_your_writes(mode):
    """ex7: during partition A | BC, a client writes via A and reads via A."""
    c = lab.Cluster(mode)
    c.write("A", "before")
    c.partition("A", "BC")
    ok = c.write("A", "mine")
    got = c.read("A")
    return ok, got


if __name__ == "__main__":
    n, sib, lww = siblings_run()
    print(f"ex5 conflicts for the client to resolve: {n} (siblings {sib}); last-writer-wins would keep only {lww}")
    merged, lost, back = set_union_run()
    print(f"ex6 union merge: {sorted(merged)}; added addresses lost: {len(lost)}; deleted address back: {sorted(back)}")
    for mode in ("AP", "CP"):
        ok, got = read_your_writes(mode)
        print(f"ex7 {mode}: write via A {'accepted' if ok else 'refused'}; read via A returns {got!r}")
