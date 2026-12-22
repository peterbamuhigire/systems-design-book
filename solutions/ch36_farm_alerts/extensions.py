"""Chapter 36 answer key, exercises 5 to 7. Run: python -m solutions.ch36_farm_alerts.extensions"""
from labs.ch36_farm_alerts import alert_lab as lab


def breaker_thresholds(values=(3, 5, 20)):
    """ex5: open the breaker after this many failures in a row, on a day with no
    outage when the main provider fails 2% or 30% of messages."""
    out = []
    for n in values:
        for fail in (0.02, 0.30):
            r = lab.run(outage_s=0, breaker_after=n, a_fail=fail)
            out.append((n, fail, r["breaker_trips"], r["cost"]))
    return out


def no_backoff():
    """ex6: retry after 1 second instead of 30, 60, 120 ... (no failover)."""
    return lab.run(failover=False, backoff=False), lab.run(failover=False, backoff=True)


def backup_sizes(values=(25, 50, 75, 100)):
    """ex7: how big the backup must be to keep warnings p95 under 5 minutes."""
    return [(b, lab.run(b_per_s=b)["warning_p95"], lab.run(b_per_s=b)["cost"]) for b in values]


if __name__ == "__main__":
    for n, fail, trips, cost in breaker_thresholds():
        print(f"ex5 breaker after {n:2} failures in a row, main fails {fail:.0%}, no outage: "
              f"{trips} trips, {cost / 1e6:.2f}M UGX")
    fast, slow = no_backoff()
    print(f"ex6 retry after 1 s : {fast['warning_lost']:,} warnings and {fast['price_lost']:,} prices lost")
    print(f"ex6 retry with backoff: {slow['warning_lost']:,} warnings and {slow['price_lost']:,} prices lost")
    for b, p95, cost in backup_sizes():
        print(f"ex7 backup of {b:3}/s: warnings p95 {p95} s; cost {cost / 1e6:.2f}M UGX")
