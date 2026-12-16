"""Chapter 8 lab: trace a prepaid-electricity token purchase paid with mobile money.

Build a trace waterfall, find the critical path and bottleneck, compare sampling.
"""
import random
from dataclasses import dataclass, field


@dataclass
class Span:
    name: str
    start: float                 # ms from the start of the trace
    end: float
    parent: "Span | None" = None
    children: list = field(default_factory=list)

    @property
    def duration(self):
        return self.end - self.start

    def self_time(self):
        """Time not covered by any child: work done in this span itself."""
        intervals = sorted((c.start, c.end) for c in self.children)
        covered, cur_s, cur_e = 0.0, None, None
        for s, e in intervals:
            if cur_e is None or s > cur_e:
                if cur_e is not None:
                    covered += cur_e - cur_s
                cur_s, cur_e = s, e
            else:
                cur_e = max(cur_e, e)
        if cur_e is not None:
            covered += cur_e - cur_s
        return self.duration - covered


def child(parent, name, start, end):
    s = Span(name, start, end, parent)
    parent.children.append(s)
    return s


def token_purchase_trace():
    """One token purchase. auth and the meter lookup run in parallel; the rest is sequential."""
    root = Span("gateway POST /tokens", 0, 412)
    child(root, "auth.verify_token", 3, 21)
    meter = child(root, "meter.lookup", 4, 58)
    child(meter, "redis GET meter:42", 6, 9)
    child(meter, "postgres SELECT meter", 10, 55)
    tariff = child(root, "tariff.quote", 60, 118)
    child(tariff, "subsidy.lookup", 64, 110)
    pay = child(root, "payment.collect", 121, 405)
    child(pay, "fraud.score", 124, 160)
    child(pay, "mobile_money.debit", 163, 401)
    return root


def walk(span, depth=0):
    yield span, depth
    for c in sorted(span.children, key=lambda c: c.start):
        yield from walk(c, depth + 1)


def waterfall(root, width=50):
    scale = width / root.duration
    lines = []
    for s, d in walk(root):
        bar = " " * int(s.start * scale) + "#" * max(1, int(s.duration * scale))
        lines.append(f"{'  ' * d + s.name:32} {s.duration:6.0f} ms |{bar:<{width}}|")
    return "\n".join(lines)


def critical_path(span):
    """The spans the request waited for, in time order.

    Walk back from the span's end: take the child that finished last, then the
    child that finished last before that one started, and so on. Children that
    overlap a chosen child ran alongside it and are skipped. Then do the same
    inside every chosen child.
    """
    chosen, cursor = [], span.end
    for c in sorted(span.children, key=lambda c: c.end, reverse=True):
        if c.end <= cursor:
            chosen.append(c)
            cursor = c.start
    path = [span]
    for c in reversed(chosen):
        path += critical_path(c)
    return path


# Sampling ------------------------------------------------------------------------
def make_traces(n=10_000, error_rate=0.005, seed=8):
    rng = random.Random(seed)
    traces = []
    for i in range(n):
        error = rng.random() < error_rate
        latency = rng.lognormvariate(5.3, 0.4) * (3 if error else 1)   # ms; errors are slow
        traces.append({"id": i, "error": error, "latency": latency})
    return traces


def head_sample(traces, rate, seed=9):
    rng = random.Random(seed)                    # decided at the first span, before the outcome
    return [t for t in traces if rng.random() < rate]


def tail_sample(traces, slow_ms, base_rate, seed=9):
    rng = random.Random(seed)                    # decided after the trace completes
    return [t for t in traces
            if t["error"] or t["latency"] > slow_ms or rng.random() < base_rate]


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Chapter 8 lab")
    ap.add_argument("--head-rate", type=float, default=None,
                    help="add a head-based sampler at this rate, e.g. 0.9")
    args = ap.parse_args()
    root = token_purchase_trace()
    print("Part A: waterfall\n")
    print(waterfall(root))

    path = critical_path(root)
    print("\nPart B: critical path")
    for s in path:
        print(f"  {s.name:28} total {s.duration:5.0f} ms   self {s.self_time():5.0f} ms")
    worst = max(path, key=lambda s: s.self_time())
    print(f"  bottleneck: {worst.name} ({worst.self_time():.0f} of {root.duration:.0f} ms, "
          f"{worst.self_time() / root.duration:.0%})")

    traces = make_traces()
    lat = sorted(t["latency"] for t in traces)
    p99 = lat[int(0.99 * len(lat))]
    errors = sum(t["error"] for t in traces)
    slow = sum(t["latency"] > p99 for t in traces)
    print(f"\nPart C: sampling 10,000 traces ({errors} errors, {slow} slower than p99 = {p99:.0f} ms)")
    print(f"  {'strategy':26} {'kept':>6} {'errors kept':>12} {'slow kept':>10}")
    strategies = [("head-based 1%", head_sample(traces, 0.01)),
                  ("head-based 10%", head_sample(traces, 0.10)),
                  ("tail: errors + slow + 1%", tail_sample(traces, p99, 0.01))]
    if args.head_rate is not None:
        strategies.append((f"head-based {args.head_rate:.0%}", head_sample(traces, args.head_rate)))
    for name, kept in strategies:
        e = sum(t["error"] for t in kept)
        s = sum(t["latency"] > p99 for t in kept)
        print(f"  {name:26} {len(kept):>6} {e:>6} of {errors:<3} {s:>4} of {slow}")
