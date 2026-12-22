"""Chapter 29 lab: cold starts and costs for a USSD menu service run serverless.

A savings-and-loans USSD menu gets few requests at night and many in the
morning and evening. On a serverless platform each request runs in an
instance that handles one request at a time; a request that finds no idle
warm instance waits for a new one to start (a cold start). Idle instances
are kept warm for a while, then reclaimed. Part A simulates a day. Part B
compares the day's bill with always-on servers as traffic grows. With --bill
the lab instead prices twelve months, in whole Uganda shillings (UGX).

Prices are lab assumptions, chosen to be of a realistic order; they are not
any provider's price list.
"""
import argparse
import heapq
import math
import random

HOURLY = [0.001] * 5 + [0.5, 3, 12, 20, 15, 10, 10, 12, 10, 8, 8, 10, 18, 25, 15, 6, 2, 0.5, 0.05]  # requests/s
SERVICE_S = 0.060          # time to answer one menu request
COLD_S = 0.800             # extra time to start a new instance
PER_MILLION = 0.20         # $ per million requests (lab price)
PER_INSTANCE_S = 0.000004  # $ per second an instance runs a request, including start-up (lab price)
SERVER_PER_HOUR = 0.05     # $ per always-on server per hour (lab price)
SERVER_CAPACITY = 150      # requests/s one always-on server handles

# The twelve-month bill: example prices in whole UGX, made up for the exercise.
MONTH_REQUESTS = 20_000_000    # about 30 of Part A's days
LOG_BYTES = 3_000              # log record kept for each request
REPLY_BYTES = 2_000            # reply sent for each request
STORAGE_UGX = 100              # per GB held for a month
REQUESTS_UGX = 750             # per million requests
RUNNING_UGX = 15               # per 1,000 seconds of running time
SENT_UGX = 350                 # per GB sent out
BILL_LINES = ("storage", "requests", "running time", "bytes sent")


def arrivals(scale=1.0, seed=29, burst_rps=0):
    """Poisson arrivals following HOURLY. `burst_rps` adds that many requests
    a second for one minute from 12:00 (an SMS promotion telling everyone to dial in)."""
    rng = random.Random(seed)
    t, out = 0.0, []
    if burst_rps:
        brng, b = random.Random(seed + 1), 12 * 3600.0
        while True:
            b += brng.expovariate(burst_rps)
            if b >= 12 * 3600 + 60:
                break
            out.append(b)
    for h, rate in enumerate(HOURLY):
        r = rate * scale
        t = h * 3600.0
        while True:
            t += rng.expovariate(r)
            if t >= (h + 1) * 3600:
                break
            out.append(t)
    return sorted(out)


def simulate(keep_warm_s=600, scale=1.0, seed=29, burst_rps=0):
    """Returns cold starts, total requests, latency p50/p99 (ms), billed instance-seconds,
    and the cold-start share by hour."""
    times = arrivals(scale, seed, burst_rps)
    idle = []                      # (time it became idle, instance id); warm instances
    busy = []                      # (time it becomes idle, instance id)
    lat, billed, cold, next_id = [], 0.0, 0, 0
    cold_by_hour = [0] * 24
    req_by_hour = [0] * 24
    for t in times:
        while busy and busy[0][0] <= t:
            free_at, iid = heapq.heappop(busy)
            idle.append((free_at, iid))
        idle = [(f, i) for f, i in idle if t - f <= keep_warm_s]      # reclaim the long-idle ones
        h = int(t // 3600)
        req_by_hour[h] += 1
        if idle:
            idle.sort()
            _, iid = idle.pop()                                         # most recently used
            d = SERVICE_S
        else:
            iid, next_id = next_id, next_id + 1
            d = COLD_S + SERVICE_S
            cold += 1
            cold_by_hour[h] += 1
        lat.append(d)
        billed += d
        heapq.heappush(busy, (t + d, iid))
    lat.sort()
    n = len(lat)
    return {"requests": n, "cold": cold, "p50_ms": lat[n // 2] * 1000, "p99_ms": lat[int(0.99 * n)] * 1000,
            "billed_s": billed, "cold_by_hour": cold_by_hour, "req_by_hour": req_by_hour}


def serverless_cost(requests, billed_s):
    return requests / 1e6 * PER_MILLION + billed_s * PER_INSTANCE_S


def servers_cost(peak_rps):
    n = max(2, math.ceil(peak_rps / SERVER_CAPACITY) + 1)      # one spare, and never fewer than two
    return n, n * 24 * SERVER_PER_HOUR


def break_even(cold, step=0.5):
    """Smallest traffic multiple at which the serverless bill exceeds the servers' bill."""
    scale = step
    while scale < 1000:
        reqs = sum(HOURLY) * 3600 * scale
        if serverless_cost(reqs, reqs * SERVICE_S + cold * COLD_S) > servers_cost(max(HOURLY) * scale)[1]:
            return scale
        scale += step
    return None


def year_bill(keep_months=12, months=12):
    """Each line of the bill, month by month, in whole UGX. Storage is charged on what is
    held at the month's end: every month's log records until they are `keep_months` old."""
    log_gb = MONTH_REQUESTS * LOG_BYTES // 10**9
    running_s = MONTH_REQUESTS * 60 // 1000                     # 60 ms a request; cold starts add almost nothing
    return {
        "storage": [min(m, keep_months) * log_gb * STORAGE_UGX for m in range(1, months + 1)],
        "requests": [MONTH_REQUESTS * REQUESTS_UGX // 10**6] * months,
        "running time": [running_s * RUNNING_UGX // 1000] * months,
        "bytes sent": [MONTH_REQUESTS * REPLY_BYTES * SENT_UGX // 10**9] * months,
    }


def print_bill(keep_months):
    bill = year_bill(keep_months)
    print(f"Twelve months at {MONTH_REQUESTS:,} requests a month; log records kept {keep_months} "
          f"month{'s' if keep_months != 1 else ''} (example prices, UGX)")
    print("  line            month 1   month 12   12 months")
    for name in BILL_LINES:
        print(f"  {name:12} {bill[name][0]:10,} {bill[name][-1]:10,} {sum(bill[name]):11,}")
    print(f"  {'total':12} {sum(v[0] for v in bill.values()):10,} {sum(v[-1] for v in bill.values()):10,} "
          f"{sum(map(sum, bill.values())):11,}")
    print(f"  largest line over the year: {max(BILL_LINES, key=lambda name: sum(bill[name]))}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 29 lab")
    ap.add_argument("--keep-warm-min", type=float, default=10, help="minutes an idle instance stays warm (default 10)")
    ap.add_argument("--cold-ms", type=float, default=800, help="cold start time, ms (default 800)")
    ap.add_argument("--burst", type=float, default=0, help="extra requests/s for one minute at 12:00 (default 0)")
    ap.add_argument("--bill", action="store_true", help="price twelve months in UGX instead of simulating a day")
    ap.add_argument("--keep-months", type=int, default=12, help="with --bill, months a log record is kept (default 12)")
    args = ap.parse_args()
    if args.keep_months < 1:
        ap.error("--keep-months must be at least 1")
    if args.bill:
        print_bill(args.keep_months)
        raise SystemExit
    COLD_S = args.cold_ms / 1000

    r = simulate(args.keep_warm_min * 60, burst_rps=args.burst)
    print(f"Part A: one day, {r['requests']:,} USSD requests; instances kept warm {args.keep_warm_min:g} min, "
          f"cold start {args.cold_ms:g} ms")
    print(f"  cold starts {r['cold']:,} ({r['cold'] / r['requests']:.3%}); latency p50 {r['p50_ms']:.0f} ms, "
          f"p99 {r['p99_ms']:.0f} ms")
    night = sum(r["cold_by_hour"][:5]) / max(1, sum(r["req_by_hour"][:5]))
    noon = r["cold_by_hour"][12]
    print(f"  12:00 to 13:00: {r['req_by_hour'][12]:,} requests, {noon} cold starts")
    print(f"  between 00:00 and 05:00: {sum(r['req_by_hour'][:5])} requests, {night:.0%} of them cold")

    print("\nPart B: the day's bill as traffic grows (lab prices)")
    print("  traffic   requests/day   serverless $/day   always-on servers   servers $/day")
    for scale in (1, 3, 10, 30, 100):
        reqs = sum(HOURLY) * 3600 * scale
        billed = reqs * SERVICE_S + r["cold"] * COLD_S            # cold starts are few once traffic is steady
        sl = serverless_cost(reqs, billed)
        n, sv = servers_cost(max(HOURLY) * scale)
        print(f"  x{scale:<6} {reqs:14,.0f} {sl:18.2f} {n:19} {sv:15.2f}")
    print(f"  serverless first costs more than servers at x{break_even(r['cold']):g} today's traffic")
