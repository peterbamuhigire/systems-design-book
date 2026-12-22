"""Chapter F8 lab: customers at one till, with a seed, options and a results block.

Compares a list and a deque for the queue (same answer; different cost as it grows).
"""
import argparse
import heapq
import random
import sys
from collections import deque


def service_order(customers):
    """customers: [(name, priority)]. Higher priority first; ties in arrival order (a heap)."""
    heap = [(-prio, i, name) for i, (name, prio) in enumerate(customers)]
    heapq.heapify(heap)
    return [heapq.heappop(heap)[2] for _ in range(len(heap))]


def simulate(seed=1, customers=25, minutes=60, container="deque"):
    """One till. Arrivals are random in the opening minutes; each customer takes 1 to 3 minutes."""
    rng = random.Random(seed)
    arrivals = sorted(rng.randrange(minutes) for _ in range(customers))
    queue = deque() if container == "deque" else []
    served, clock, waits, i = 0, 0, [], 0
    busy_until = 0
    for clock in range(minutes):
        while i < len(arrivals) and arrivals[i] <= clock:
            queue.append(arrivals[i])
            i += 1
        if clock >= busy_until and queue:
            arrived = queue.popleft() if container == "deque" else queue.pop(0)
            waits.append(clock - arrived)
            busy_until = clock + rng.randint(1, 3)
            served += 1
    waiting = len(queue) + (len(arrivals) - i)
    return {"seed": seed, "container": container, "arrived": customers, "served": served,
            "waiting": waiting, "mean_wait_min": round(sum(waits) / len(waits), 2) if waits else 0.0}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Chapter F8 lab: a till queue simulation")
    ap.add_argument("--seed", type=int, default=1, help="random seed (default 1)")
    ap.add_argument("--customers", type=int, default=25, help="customers who arrive (default 25)")
    ap.add_argument("--minutes", type=int, default=60, help="minutes the till is open (default 60)")
    ap.add_argument("--container", choices=["list", "deque"], help="run one container only (default: both)")
    args = ap.parse_args(argv)
    for c in ([args.container] if args.container else ["list", "deque"]):
        r = simulate(args.seed, args.customers, args.minutes, c)
        print(f"{c:5} arrived={r['arrived']} served={r['served']} waiting={r['waiting']} "
              f"mean wait={r['mean_wait_min']} min")
    print("priority lane:", service_order([("a", 0), ("b", 1), ("c", 0), ("d", 1)]))


if __name__ == "__main__":
    sys.exit(main())
