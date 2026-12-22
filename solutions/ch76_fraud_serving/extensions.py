"""Chapter 76 answer key, exercises 5 to 7. Run: python -m solutions.ch76_fraud_serving.extensions"""
from labs.ch76_fraud_serving import serving_lab as lab
from labs.fraud import data, model


def cores_needed(target_ms=5.0, factors=(1, 2, 3), max_cores=16):
    """ex5: fewest cores with p99 at most `target_ms`, for traffic at 1, 2 and 3
    times the busiest hour, one request per call or batches of 8 within 2 ms."""
    _, rate = lab.peak_rate()
    out = []
    for f in factors:
        row = [f]
        for batch, wait in ((1, 0.0), (8, 2.0)):
            row.append(next(c for c in range(1, max_cores + 1)
                            if lab.p99(lab.simulate(rate * f, c, batch, wait)[0]) <= target_ms))
        out.append(tuple(row))
    return out


def rethreshold():
    """ex6: give the 8-bit model (weights and inputs, 99th-percentile ranges)
    its own threshold, chosen on the same days."""
    thr, rows, ranges, m, d = lab.part_c("p99", detail=True)
    w_scale = max(abs(w) for w in m.w) / 127
    qw = lab.quantize(m.w, w_scale)
    s = [model.sigmoid(m.b + w_scale * sum(q * max(-127, min(127, round(v / sc))) * sc
                                           for q, v, sc in zip(qw, x, ranges))) for x in d["test"]["X"]]
    cost, t2, caught, honest = model.best_cost(d["test"]["y"], s, d["test"]["amount"])
    return t2, cost, caught, honest


def clipped_frauds():
    """ex7: with 99th-percentile ranges, how many frauds have each feature clipped."""
    _, _, ranges, _, d = lab.part_c("p99", detail=True)
    out = {}
    for j, f in enumerate(data.FEATURES):
        limit = 127 * ranges[j]
        n = sum(1 for x, t in zip(d["test"]["X"], d["test"]["y"]) if t and abs(x[j]) > limit)
        if n:
            out[f] = n
    return dict(sorted(out.items(), key=lambda kv: -kv[1]))


if __name__ == "__main__":
    for f, plain, batched in cores_needed():
        print(f"ex5 {f}x the busiest hour: {plain} cores one at a time, {batched} core{'s' if batched > 1 else ''}"
              " in batches of 8 (p99 <= 5 ms)")
    t2, cost, caught, honest = rethreshold()
    print(f"ex6 8-bit (p99 ranges) at its own threshold {t2:.4f}: cost {cost:,.0f}; {caught} caught, {honest} honest flagged")
    print("ex7 frauds with a clipped feature: " + "; ".join(f"{k} {v}" for k, v in clipped_frauds().items()))
