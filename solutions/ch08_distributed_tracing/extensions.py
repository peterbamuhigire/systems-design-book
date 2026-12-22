"""Chapter 8 answer key, exercises 5 to 7. Run: python -m solutions.ch08_distributed_tracing.extensions"""
import json
import random

from labs.ch08_distributed_tracing import tracing_lab as lab


def top_self_time(root, k=3):
    return sorted(lab.critical_path(root), key=lambda s: s.self_time(), reverse=True)[:k]


def decoy_trace():
    """A trace whose longest leaf span (report.render, 80 ms) runs alongside
    the critical path and is not on it."""
    root = lab.Span("gateway GET /statement", 0, 100)
    lab.child(root, "report.render", 0, 80)
    b = lab.child(root, "ledger.read", 0, 100)
    lab.child(b, "cache GET", 0, 40)
    lab.child(b, "postgres SELECT entries", 40, 100)
    return root


def to_otel(root, trace_id="4bf92f3577b34da6a3ce929d0e0e4736"):
    """Flatten a trace into OpenTelemetry-style span records (times in ns)."""
    out, ids = [], {}

    def visit(s):
        ids[id(s)] = f"{len(ids) + 1:016x}"
        out.append({"traceId": trace_id, "spanId": ids[id(s)],
                    "parentSpanId": ids[id(s.parent)] if s.parent else "",
                    "name": s.name, "startTimeUnixNano": int(s.start * 1e6),
                    "endTimeUnixNano": int(s.end * 1e6)})
        for c in s.children:
            visit(c)
    visit(root)
    return json.dumps(out)


def from_otel(text, drop=None):
    """Rebuild trees from a flat span list; spans whose parent is missing become roots."""
    recs = [r for r in json.loads(text) if r["name"] != drop]
    spans = {r["spanId"]: lab.Span(r["name"], r["startTimeUnixNano"] / 1e6, r["endTimeUnixNano"] / 1e6) for r in recs}
    roots = []
    for r in recs:
        s, parent = spans[r["spanId"]], spans.get(r["parentSpanId"])
        if parent:
            s.parent = parent
            parent.children.append(s)
        else:
            roots.append(s)
    return roots


def slow_endpoint_rule(slo_ms=600, window=200, seed=80):
    """10,000 traces over 3 endpoints. tariff.quote (10% of traffic) slows to
    double latency for traces 4,000 to 4,999. The base sampler keeps errors,
    traces over the global p99 and 1% of the rest; the rule also keeps every
    trace of an endpoint while that endpoint's p99 over its last `window`
    traces exceeds the SLO."""
    rng = random.Random(seed)
    traces = []
    for i in range(10_000):
        ep = rng.choices(["tokens", "tariff.quote", "balance"], [0.6, 0.1, 0.3])[0]
        lat = rng.lognormvariate(5.3, 0.4) * (2 if ep == "tariff.quote" and 4000 <= i < 5000 else 1)
        traces.append({"id": i, "ep": ep, "latency": lat, "error": rng.random() < 0.005})
    lat = sorted(t["latency"] for t in traces)
    p99 = lat[int(0.99 * len(lat))]
    base = {t["id"] for t in lab.tail_sample(traces, p99, 0.01)}
    recent, extra, breach_traces = {}, set(), {}
    for t in traces:
        hist = recent.setdefault(t["ep"], [])
        hist.append(t["latency"])
        del hist[:-window]
        ep_p99 = sorted(hist)[int(0.99 * len(hist))] if len(hist) >= 50 else 0
        if ep_p99 > slo_ms:
            breach_traces[t["ep"]] = breach_traces.get(t["ep"], 0) + 1
            if t["id"] not in base:
                extra.add(t["id"])
    return len(base), len(extra), breach_traces


if __name__ == "__main__":
    print("ex5 lab trace, top self time on the critical path: " +
          ", ".join(f"{s.name} {s.self_time():.0f} ms" for s in top_self_time(lab.token_purchase_trace())))
    print("ex5 decoy trace: " + ", ".join(f"{s.name} {s.self_time():.0f} ms" for s in top_self_time(decoy_trace())) +
          "; report.render (80 ms) is not on the path")
    text = to_otel(lab.token_purchase_trace())
    roots = from_otel(text)
    print(f"ex6 {len(json.loads(text))} flat spans rebuilt into {len(roots)} tree; "
          f"critical path again {len(lab.critical_path(roots[0]))} spans")
    broken = from_otel(text, drop="payment.collect")
    print(f"ex6 with payment.collect lost: {len(broken)} roots ({', '.join(r.name for r in broken)})")
    for w in (200, 1000):
        base, extra, breach = slow_endpoint_rule(window=w)
        print(f"ex7 p99 over each endpoint's last {w} traces: rule adds {extra} traces to the base {base}; "
              f"traces kept for being in breach, by endpoint: {breach}")
