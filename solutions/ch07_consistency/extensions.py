"""Chapter 7 answer key, exercises 4 to 6. Run: python -m solutions.ch07_consistency.extensions"""
import bisect
import math
import random

from labs.ch07_consistency import consistency_lab as lab


def read_repair(quorum_share, n_reads=20_000, seed=40):
    """ex4: W = 1 writes. A share of reads are quorum reads (R = 2) that write the
    newest version they saw back to the older replica; the rest are R = 1 reads.
    Returns the stale share of the R = 1 reads (against the newest acknowledged write)."""
    lags, replicas = lab.build_history()
    n_writes = len(lags)
    ack = sorted((k * lab.WRITE_EVERY + min(lags[k]), k) for k in range(n_writes))
    ack_t = [a for a, _ in ack]
    ack_best, b = [], -1
    for _, k in ack:
        b = max(b, k)
        ack_best.append(b)
    rng = random.Random(seed)
    horizon = (n_writes - 100) * lab.WRITE_EVERY
    reads = sorted(rng.uniform(1.0, horizon) for _ in range(n_reads))
    repaired = [-1] * lab.N                       # highest version written back to each replica so far
    stale = singles = 0
    for t in reads:
        def ver(i):
            return max(lab.version_at(replicas[i], t), repaired[i])
        if rng.random() < quorum_share:
            pair = rng.sample(range(lab.N), 2)
            newest = max(ver(i) for i in pair)
            for i in pair:
                repaired[i] = max(repaired[i], newest)
        else:
            singles += 1
            j = bisect.bisect_right(ack_t, t)
            latest = ack_best[j - 1] if j else -1
            stale += ver(rng.randrange(lab.N)) < latest
    return stale / singles


def read_your_writes(n=20_000, seed=41):
    """ex5: a client writes (W = 1) and reads back at once from one random
    replica; if that replica is older than its write, it reads the next one.
    With W = 1 exactly one replica is sure to have the write when it is
    acknowledged, so the client finds it within three reads.
    Returns (share needing a retry, mean reads per check, share needing 3 reads)."""
    rng = random.Random(seed)
    reads_used = []
    for _ in range(n):
        lag = [rng.expovariate(1 / lab.MEAN_LAG) for _ in range(lab.N)]
        acked = min(lag)
        for tries, i in enumerate(rng.sample(range(lab.N), lab.N), start=1):
            if lag[i] <= acked:
                reads_used.append(tries)
                break
    return (sum(1 for k in reads_used if k > 1) / n, sum(reads_used) / n,
            sum(1 for k in reads_used if k == 3) / n)


def push_pull_rounds(n, seed):
    rng = random.Random(seed)
    informed = {0}
    rounds = 0
    while len(informed) < n:
        rounds += 1
        new = set()
        for _ in range(len(informed)):            # push
            new.add(rng.randrange(n))
        for node in range(n):                     # pull: uninformed nodes ask one random node
            if node not in informed and rng.randrange(n) in informed:
                new.add(node)
        informed |= new
    return rounds


if __name__ == "__main__":
    for share in (0.0, 0.1, 0.5):
        print(f"ex4 quorum reads with repair {share:4.0%}: stale R = 1 reads {read_repair(share):.2%}")
    r, mean, three = read_your_writes()
    print(f"ex5 read-your-writes at R = 1: {r:.1%} of checks retry; {mean:.2f} reads per check on average; {three:.1%} need all 3")
    for n in (10, 100, 1_000, 10_000):
        push = sum(lab.gossip_rounds(n, s) for s in range(20)) / 20
        pp = sum(push_pull_rounds(n, s) for s in range(20)) / 20
        print(f"ex6 {n:6} nodes: push {push:5.1f} rounds, push-pull {pp:5.1f} rounds (log3 n = {math.log(n, 3):.1f})")
