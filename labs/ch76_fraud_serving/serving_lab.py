"""Chapter 76 lab: serving the model at national scale.

Part A plans capacity: the network's busiest hour, scaled to a service with
30 million customers, offered to a pool of CPU cores; how many cores keep the
99th-percentile wait low? Part B batches requests so that fixed per-call work
is shared. Part C shrinks the model to 8-bit integers and counts how many
decisions change.
"""
import argparse
import heapq
import random
from collections import Counter

from labs.fraud import data, model

NETWORK_CUSTOMERS = 3_240


def peak_rate(customers=30_000_000):
    """Checks per second in the network's busiest hour, scaled up."""
    txns, _, _ = data.load()
    busiest = max(Counter(int(x.t) for x in txns).values())
    return busiest, busiest * customers / NETWORK_CUSTOMERS / 3600


def simulate(rate, cores, batch=1, wait_ms=0.0, per_call_ms=1.5, per_item_ms=0.1,
             seconds=30, seed=76):
    """Poisson arrivals at `rate` per second to `cores` workers sharing one
    queue. A free worker takes up to `batch` waiting requests; if fewer are
    waiting it holds the oldest for at most `wait_ms` for more to arrive.
    A call costs `per_call_ms` plus `per_item_ms` per request.
    Returns latencies in ms (queueing + batching + service) and the offered
    load: work divided by what the cores can do while requests arrive. Above
    100% the queue grows without limit."""
    rng = random.Random(seed)
    arrivals, t = [], 0.0
    while t < seconds * 1000:
        t += rng.expovariate(rate / 1000)
        arrivals.append(t)
    free = [0.0] * cores                    # time each worker becomes free (a heap)
    heapq.heapify(free)
    lat, busy, i, n = [], 0.0, 0, len(arrivals)
    while i < n:
        ready = max(heapq.heappop(free), arrivals[i])
        # start when the batch is full or the oldest request has waited wait_ms, never before ready
        full = arrivals[i + batch - 1] if i + batch - 1 < n else float("inf")
        start = max(ready, min(full, arrivals[i] + wait_ms)) if batch > 1 else ready
        j = i + 1
        while j < n and j - i < batch and arrivals[j] <= start:
            j += 1
        service = per_call_ms + per_item_ms * (j - i)
        done = start + service
        busy += service
        lat.extend(done - a for a in arrivals[i:j])
        heapq.heappush(free, done)
        i = j
    return lat, busy / (cores * arrivals[-1])


def p99(values):
    s = sorted(values)
    return s[int(0.99 * (len(s) - 1))]


def part_a(rate, core_counts=(2, 3, 4, 6, 8)):
    out = []
    for c in core_counts:
        lat, util = simulate(rate, c)
        out.append((c, util, p99(lat)))
    return out


def part_b(rate, cores=2, plans=((1, 0.0), (8, 2.0), (32, 2.0), (32, 10.0))):
    out = []
    for batch, wait in plans:
        lat, util = simulate(rate, cores, batch, wait)
        out.append((batch, wait, util, p99(lat), sum(lat) / len(lat)))
    return out


def quantize(values, scale):
    """Round to an 8-bit integer step of `scale`, clipping to -127..127."""
    return [max(-127, min(127, round(v / scale))) for v in values]


def part_c(input_range="max", detail=False):
    """Score days 30-44 with the float model and with 8-bit versions; count
    decisions that change at the threshold chosen for the float model.
    input_range: 'max' scales each feature by its largest training value,
    'p99' by its 99th percentile, clipping the rest."""
    d = data.split()
    m = model.Logistic().fit(d["train"]["X"], d["train"]["y"])
    y, amounts = d["test"]["y"], d["test"]["amount"]
    s = m.score(d["test"]["X"])
    cost, thr, _, _ = model.best_cost(y, s, amounts)
    w_scale = max(abs(w) for w in m.w) / 127
    qw = quantize(m.w, w_scale)
    cols = list(zip(*d["train"]["X"]))
    if input_range == "max":
        x_scale = [max(abs(v) for v in c) / 127 or 1.0 for c in cols]
        ranges = x_scale
    else:
        x_scale = [sorted(abs(v) for v in c)[int(0.99 * (len(c) - 1))] / 127 or 1.0 for c in cols]
    ranges = x_scale

    def score_weights_only(x):
        return model.sigmoid(m.b + sum(q * w_scale * v for q, v in zip(qw, x)))

    def score_int8(x):
        qx = [max(-127, min(127, round(v / sc))) for v, sc in zip(x, x_scale)]
        return model.sigmoid(m.b + w_scale * sum(q * xq * sc for q, xq, sc in zip(qw, qx, x_scale)))

    out = [("float", s)]
    out.append(("int8 weights", [score_weights_only(x) for x in d["test"]["X"]]))
    out.append((f"int8 weights and inputs ({input_range})", [score_int8(x) for x in d["test"]["X"]]))
    rows = []
    for name, sc in out:
        flips = sum((a >= thr) != (b >= thr) for a, b in zip(s, sc))
        flagged = [p >= thr for p in sc]
        missed = sum(a for t, f, a in zip(y, flagged, amounts) if t and not f)
        honest = sum(1 for t, f in zip(y, flagged) if f and not t)
        rows.append((name, flips, sum(1 for t, f in zip(y, flagged) if t and f), honest, missed + 500 * honest))
    return (thr, rows, ranges, m, d) if detail else (thr, rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 76 lab")
    ap.add_argument("--customers", type=int, default=30_000_000, help="customers the service is sized for (default 30 million)")
    ap.add_argument("--input-range", choices=("max", "p99"), default="max", help="how Part C sets each input's 8-bit range (default max)")
    args = ap.parse_args()

    busiest, rate = peak_rate(args.customers)
    print(f"Part A: busiest hour {busiest} checks for {NETWORK_CUSTOMERS:,} customers; "
          f"scaled to {args.customers:,}: {rate:,.0f} checks a second")
    print("  each call 1.5 ms fixed + 0.1 ms per request, one request per call")
    for c, util, lat in part_a(rate):
        print(f"  {c} cores: offered load {util:6.1%}; p99 latency {lat:8.1f} ms")

    print("\nPart B: batching on 2 cores")
    for batch, wait, util, lat, mean in part_b(rate):
        print(f"  up to {batch:2} a call, wait at most {wait:4.1f} ms: offered load {util:6.1%}; "
              f"mean {mean:6.1f} ms, p99 {lat:8.1f} ms")

    thr, rows = part_c(args.input_range)
    print(f"\nPart C: 8-bit model on days 30-44, threshold {thr:.3f} chosen for the float model")
    for name, flips, caught, honest, cost in rows:
        print(f"  {name:32}: {flips:3} decisions changed; {caught:3} caught, {honest:3} honest flagged; cost {cost:9,.0f}")
