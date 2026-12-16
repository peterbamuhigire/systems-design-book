"""Chapter 29 answer key, exercises 4 to 6. Run: python -m solutions.ch29_serverless.extensions"""
import heapq

from labs.ch29_serverless import ussd_serverless_lab as lab


def provisioned(n_warm, burst_rps=200):
    """ex4: keep `n_warm` instances always warm (provisioned). Cold starts
    happen only when more than that are needed at once."""
    r = lab.simulate(burst_rps=burst_rps)
    times = lab.arrivals(1.0, 29, burst_rps)
    idle, busy, cold = [(0.0, i) for i in range(n_warm)], [], 0
    pinned = set(range(n_warm))
    nid = n_warm
    for t in times:
        while busy and busy[0][0] <= t:
            f, i = heapq.heappop(busy)
            idle.append((f, i))
        idle = [(f, i) for f, i in idle if i in pinned or t - f <= 600]
        if idle:
            idle.sort()
            _, i = idle.pop()
            d = lab.SERVICE_S
        else:
            i, nid = nid, nid + 1
            d = lab.COLD_S + lab.SERVICE_S
            cold += 1
        heapq.heappush(busy, (t + d, i))
    return r["cold"], cold


def cold_cost(cold_ms_list=(200, 800, 3000), burst_rps=200):
    """ex5: during the noon burst, slower start-ups mean requests pile up while
    instances start, so the platform starts even more instances."""
    out = []
    for ms in cold_ms_list:
        lab.COLD_S = ms / 1000
        r = lab.simulate(burst_rps=burst_rps)
        out.append((ms, r["cold_by_hour"][12], r["p99_ms"]))
    lab.COLD_S = 0.8
    return out


def always_on_at_night():
    """ex6: the cheapest always-on choice for today's traffic is still two servers;
    compare the cost per thousand requests."""
    r = lab.simulate()
    sl = lab.serverless_cost(r["requests"], r["billed_s"])
    n, sv = lab.servers_cost(max(lab.HOURLY))
    return sl / r["requests"] * 1000, sv / r["requests"] * 1000


if __name__ == "__main__":
    for n in (0, 5, 20):
        before, after = provisioned(n)
        print(f"ex4 burst of 200/s at noon, {n:2} instances provisioned: {after} cold starts (none provisioned: {before})")
    for ms, cold, p99 in cold_cost():
        print(f"ex5 burst of 200/s, cold start {ms:4} ms: {cold} cold starts between 12:00 and 13:00")
    a, b = always_on_at_night()
    print(f"ex6 cost per 1,000 requests today: serverless ${a:.5f}, two always-on servers ${b:.5f}")
