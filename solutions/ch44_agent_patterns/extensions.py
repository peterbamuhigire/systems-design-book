"""Chapter 44 answer key, exercises 4 to 6. Run: python -m solutions.ch44_agent_patterns.extensions"""
from labs.ch44_agent_patterns import patterns_lab as lab


def deduplicating_consumer(crash_rates=(0.01, 0.05)):
    """ex4: the SMS-receipt service keeps the ids it has handled and skips repeats."""
    out = []
    for c in crash_rates:
        r = lab.dual_write(True, crash=c)
        seen, receipts = set(), 0
        for tx in r["published"]:
            if tx in seen:
                continue                          # already handled: skip
            seen.add(tx)
            receipts += 1
        out.append((c, len(r["published"]) - r["committed"], receipts - r["committed"]))
    return out


def pause_lengths(lengths=(10, 25, 40, 60)):
    """ex5: periods settled twice without fencing, for pauses of different lengths."""
    return [(s, lab.settlement(False, freeze_s=s)[1], lab.settlement(True, freeze_s=s)[1]) for s in lengths]


def hedge_thresholds(values=(10, 20, 30, 50, 100)):
    """ex6: when to send the second request."""
    return [(h, *lab.hedging(h)) for h in values]


if __name__ == "__main__":
    for c, dupes, with_check in deduplicating_consumer():
        print(f"ex4 crash rate {c:g}: {dupes} receipts sent twice without a check, {with_check} with one")
    for s, plain, fenced in pause_lengths():
        print(f"ex5 a {s:2} s pause: {plain} period{'s' if plain != 1 else ''} settled twice with a lease only, {fenced} with fencing")
    for h, p50, p99, p999, extra in hedge_thresholds():
        print(f"ex6 hedge after {h:3} ms: p99 {p99:6.1f} ms, p99.9 {p999:6.1f} ms; {extra:.1%} extra requests")
