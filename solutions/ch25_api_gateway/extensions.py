"""Chapter 25 answer key, exercises 4 to 6. Run: python -m solutions.ch25_api_gateway.extensions"""
import hashlib
import hmac
import random

from labs.ch25_api_gateway import eservices_gateway_lab as lab


def per_service_timeouts(n=20_000, seed=26):
    """ex4: each service's timeout at its own p99 (measured from 20,000 samples)."""
    rng = random.Random(seed + 1)
    p99 = {}
    for s, (m, sd) in lab.LATENCY.items():
        xs = sorted(m * rng.lognormvariate(0, sd) for _ in range(n))
        p99[s] = xs[int(0.99 * n)]
    rng = random.Random(seed)
    totals, partial = [], 0
    for _ in range(n):
        lat = {s: m * rng.lognormvariate(0, sd) for s, (m, sd) in lab.LATENCY.items()}
        partial += any(v > p99[s] for s, v in lat.items())
        totals.append(max(min(v, p99[s]) for s, v in lat.items()))
    totals.sort()
    return p99, totals[n // 2], totals[int(0.99 * n)], partial / n


def rotation(overlap, n=4000, seed=28):
    """ex5: the signing key changes at t = 300 s; each client picks up the new
    key at a random moment in the next 300 s. Without overlap the gateway
    accepts only the new key from t = 300; with overlap it accepts both until 600."""
    old, new = b"key-2026-11", b"key-2026-12"
    rng = random.Random(seed)
    switch_at = {f"client-{i:02d}": rng.uniform(300, 600) for i in range(40)}
    rejected = 0
    for _ in range(n):
        t = rng.uniform(0, 600)
        c = rng.choice(list(switch_at))
        secret = new if t >= switch_at[c] else old
        mac = hmac.new(secret, c.encode(), hashlib.sha256).hexdigest()
        accepted = [new] if t >= 300 else [old]
        if overlap:
            accepted = [old, new]
        ok = any(hmac.compare_digest(mac, hmac.new(k, c.encode(), hashlib.sha256).hexdigest()) for k in accepted)
        rejected += not ok
    return rejected, n


def two_instances():
    """ex6: client-07's retry loop through 1 gateway, and through 2 behind round
    robin, each instance with its own in-memory buckets."""
    loop = [(120 + k / 50, lab.sign("client-07"), "/permits/987") for k in range(3000)]
    one = lab.gateway(loop)[0][200]
    a = lab.gateway(loop[0::2])[0][200]
    b = lab.gateway(loop[1::2])[0][200]
    return one, a + b


if __name__ == "__main__":
    p99, p50, worst, part = per_service_timeouts()
    print("ex4 timeouts at each service's p99: " + ", ".join(f"{s} {v:.0f} ms" for s, v in p99.items()) +
          f"; dashboard p50 {p50:.0f} ms, p99 {worst:.0f} ms, incomplete {part:.2%}")
    for ov in (False, True):
        r, n = rotation(ov)
        print(f"ex5 key rotation {'with' if ov else 'without'} an overlap: {r} of {n:,} requests rejected")
    one, two = two_instances()
    print(f"ex6 client-07's 3,000-request loop: 1 gateway lets {one} through; 2 gateways with separate buckets let {two}")
