"""Chapter 13 lab: a mobile-money platform on salary day.

Compare one big machine (vertical), a fixed fleet of small machines
(horizontal), and a small-machine fleet that autoscales. Prices are
illustrative units per machine-hour, not any provider's price list.
"""
import argparse
import math

SMALL_CAPACITY = 250          # transactions per second one small machine handles
SMALL_PRICE = 1.0             # price units per small machine per hour
BIG_MACHINES = {              # vertical options: capacity (tx/s), price per hour
    "8x": (2_000, 10.0),
    "16x": (4_000, 24.0),     # bigger machines cost more per unit of capacity
}
# Transactions per second at the start of each hour of salary day.
HOURLY = [400, 350, 300, 300, 350, 500, 900, 1300, 1500, 1500, 1400, 1400,
          1500, 1500, 1500, 1500, 1500, 3000, 3000, 2600, 2000, 1400, 900, 600]


def load_at(minute):
    """Linear between hourly points, except that load stays at 1,500 until
    17:00, when salaries land and it jumps to 3,000 within a minute."""
    h, m = divmod(minute, 60)
    a, b = HOURLY[h], HOURLY[(h + 1) % 24]
    if h == 16:                                   # flat until salaries land at 17:00
        return a
    return a + (b - a) * m / 60


def vertical(size):
    cap, price = BIG_MACHINES[size]
    over = sum(1 for m in range(1440) if load_at(m) > cap)
    return {"cost": price * 24, "overloaded_min": over, "blast_radius": 1.0}


def static_fleet(target_util=0.75, spare=1):
    peak = max(load_at(m) for m in range(1440))
    n = math.ceil(peak / (SMALL_CAPACITY * target_util)) + spare
    over = sum(1 for m in range(1440) if load_at(m) > n * SMALL_CAPACITY)
    return {"machines": n, "cost": n * SMALL_PRICE * 24, "overloaded_min": over,
            "blast_radius": 1 / n}


def autoscale(target_util=0.75, boot_min=10, every_min=5, spare=1, min_machines=3):
    """Every `every_min` minutes, ask for enough machines to run at `target_util`
    plus `spare`. New machines serve traffic `boot_min` minutes after the request."""
    running, pending = min_machines, []          # pending: (ready_minute, count)
    machine_minutes, over, worst = 0, 0, 0.0
    for m in range(1440):
        running += sum(c for t, c in pending if t == m)
        pending = [(t, c) for t, c in pending if t > m]
        load = load_at(m)
        if m % every_min == 0:
            want = max(min_machines, math.ceil(load / (SMALL_CAPACITY * target_util)) + spare)
            coming = sum(c for _, c in pending)
            if want > running + coming:
                pending.append((m + boot_min, want - running - coming))
            elif want < running:
                running = want                    # scale in at once
        cap = running * SMALL_CAPACITY
        over += load > cap
        worst = max(worst, load / cap)
        machine_minutes += running + sum(c for _, c in pending)   # booting machines cost too
    return {"cost": machine_minutes / 60 * SMALL_PRICE, "overloaded_min": over,
            "worst_util": worst}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 13 lab")
    ap.add_argument("--boot-min", type=int, default=10, help="minutes for a new machine to start (default 10)")
    ap.add_argument("--target-util", type=float, default=0.75, help="autoscaler target utilisation (default 0.75)")
    args = ap.parse_args()
    print("Salary day: peak 3,000 tx/s from 17:00\n")
    print(f"{'design':34} {'cost':>7} {'overloaded':>11} {'one failure loses':>18}")
    for size in BIG_MACHINES:
        r = vertical(size)
        print(f"{'vertical, one ' + size + ' machine':34} {r['cost']:>7.0f} {r['overloaded_min']:>7} min "
              f"{r['blast_radius']:>17.0%}")
    s = static_fleet(args.target_util)
    print(f"{'horizontal, ' + str(s['machines']) + ' small machines all day':34} {s['cost']:>7.0f} "
          f"{s['overloaded_min']:>7} min {s['blast_radius']:>17.0%}")
    a = autoscale(args.target_util, args.boot_min)
    print(f"{'horizontal, autoscaling':34} {a['cost']:>7.0f} {a['overloaded_min']:>7} min "
          f"{'one small machine':>18}")
    print(f"\nautoscaling: worst utilisation {a['worst_util']:.0%} "
          f"(target {args.target_util:.0%}, boot time {args.boot_min} min)")
