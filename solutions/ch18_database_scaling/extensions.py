"""Chapter 18 answer key, exercises 4 to 6. Run: python -m solutions.ch18_database_scaling.extensions"""
from labs.ch18_database_scaling import fees_db_lab as lab


def replicas_needed(read_rate, write_rate, max_n=100, max_ms=None):
    """Smallest replica count whose replicas are not overloaded (and under max_ms, if set)."""
    for r in lab.sizing_table(read_rate, write_rate, max_n)[1:]:
        if r["replica_ms"] is not None and (max_ms is None or r["replica_ms"] <= max_ms):
            return r["replicas"], r["replica_ms"]
    return None, None


if __name__ == "__main__":
    n, ms = replicas_needed(lab.READ_RATE * 0.4, lab.WRITE_RATE)
    print(f"ex4 cache hits 60% of balance checks: {lab.READ_RATE * 0.4:,.0f} reads/s reach the database; "
          f"{n} replicas, mean {ms:.1f} ms")
    print("ex5 replicas needed as writes grow (2,400 reads/s):")
    for w in (300, 600, 900, 1100, 1190, 1200):
        n, ms = replicas_needed(lab.READ_RATE, w)
        print(f"  {w:5} writes/s: " + (("no number of replicas is enough" if w >= lab.REPLICA_CAPACITY else "more than 100 replicas") if n is None else f"{n} replicas, mean {ms:.1f} ms"))
    for window in (1.0, 5.0):
        s, p = lab.stale_reads(ryw_window_s=window)
        print(f"ex6 read-your-writes for {window:g} s: {s:.1%} stale, {p:.1%} of post-payment reads to the primary")
