"""Chapter 41 answer key, exercises 5 to 7. Run: python -m solutions.ch41_sim_kv_store.extensions"""
from labs.ch41_sim_kv_store import kv_lab as lab


def five_replicas(pairs=((3, 3), (4, 2), (2, 4), (5, 1), (2, 2)), p_down=0.2):
    """ex5: N = 5 replicas, nodes down 20% of the time."""
    out = []
    for w, r in pairs:
        o = lab.quorum_run(w, r, p_down=p_down, n=5)
        out.append((w, r, o["write_failed"], o["read_failed"], o["stale_reads"]))
    return out


def read_repair(p_down=0.05):
    """ex6: W = 1, R = 2 (R + W = N, so not a strict quorum), with and without read repair."""
    plain = lab.quorum_run(1, 2, p_down=p_down)
    fixed = lab.quorum_run(1, 2, p_down=p_down, read_repair=True)
    return plain["stale_reads"], fixed["stale_reads"]


def leaf_counts(counts=(64, 256, 1024, 4096, 16384)):
    """ex7: hashes compared and records exchanged for trees of different sizes."""
    a, b = lab.two_replicas()
    return [(n, *lab.compare_trees(a, b, n)[:2]) for n in counts]


if __name__ == "__main__":
    for w, r, wf, rf, stale in five_replicas():
        print(f"ex5 N=5, W={w}, R={r}: {wf:,} writes failed, {rf:,} reads failed, {stale:,} stale reads")
    plain, fixed = read_repair()
    print(f"ex6 W=1, R=2: {plain} stale reads without read repair, {fixed} with it")
    for n, hashes, records in leaf_counts():
        print(f"ex7 {n:6,} leaves: {hashes:,} hashes compared, {records:,} records exchanged")
