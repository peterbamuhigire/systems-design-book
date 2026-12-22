"""Chapter 11 answer key, exercises 5 to 7. Run: python -m solutions.ch11_fault_tolerance.extensions"""
import collections
import random

from labs.ch11_fault_tolerance import retry_lab as lab


def simulate(policy, budget=None, fallback=0.0, seed=11):
    """The lab's simulation with two additions. `budget`: retries in the last
    second may not exceed this share of new requests in the last second.
    `fallback`: when the breaker refuses a call, this share of requests is
    answered from a cache instead of failing."""
    rng = random.Random(seed)
    steps = int(lab.DURATION / lab.TICK)
    pending = collections.defaultdict(list)
    load = [0] * steps
    lost = served_by_fallback = refused_by_budget = 0
    breaker = lab.Breaker()
    recent_new, recent_retries = collections.deque(), collections.deque()   # (step, count)
    per_tick_new = int(lab.NEW_RATE * lab.TICK)
    for s in range(steps):
        t = s * lab.TICK
        attempts = [0] * per_tick_new + pending.pop(s, [])
        recent_new.append((s, per_tick_new))
        retries_now = 0
        while recent_new and recent_new[0][0] <= s - 10:
            recent_new.popleft()
        while recent_retries and recent_retries[0][0] <= s - 10:
            recent_retries.popleft()
        down = lab.OUTAGE[0] <= t < lab.OUTAGE[1]
        capacity_left = int(lab.CAPACITY * lab.TICK)
        for tries in attempts:
            fast_fail = policy == "breaker" and not breaker.allow(t)
            if fast_fail:
                if rng.random() < fallback:
                    served_by_fallback += 1
                    continue
                ok = False
            else:
                load[s] += 1
                ok = not down and capacity_left > 0
                capacity_left -= 1
                if policy == "breaker":
                    breaker.record(t, ok)
            if ok:
                continue
            if tries < lab.MAX_RETRIES and not fast_fail:
                if budget is not None:
                    used = sum(c for _, c in recent_retries) + retries_now
                    allowed = budget * sum(c for _, c in recent_new)
                    if used + 1 > allowed:
                        refused_by_budget += 1
                        lost += 1
                        continue
                retries_now += 1
                due = s + max(1, round(lab.policy_delay(policy, tries + 1, rng) / lab.TICK))
                pending[due].append(tries + 1)
            else:
                lost += 1
        recent_retries.append((s, retries_now))
    per_second = int(1 / lab.TICK)
    peak = max(sum(load[i:i + per_second]) for i in range(0, steps, per_second))
    return {"peak": peak, "lost": lost, "fallback": served_by_fallback, "refused_by_budget": refused_by_budget}


def metastable(retries, trigger=(10.0, 20.0), spike_rate=130, timeout=0.2, seed=60):
    """ex7: a server that slows down instead of failing. Requests wait in one
    FIFO queue. A client gives up after `timeout`; the server does not know and
    still spends capacity on the abandoned request when it reaches it. With
    retries on, a client that gives up sends a new copy at once (up to 3 times).
    New traffic is 80/s, except 130/s during the trigger.
    Returns useful answers per second, for each second."""
    rng = random.Random(seed)
    q = collections.deque()                      # [sent at, tries, abandoned]
    steps = int(lab.DURATION / lab.TICK)
    good = [0] * int(lab.DURATION)
    for s in range(steps):
        t = s * lab.TICK
        rate = spike_rate if trigger[0] <= t < trigger[1] else lab.NEW_RATE
        n_new = int(rate * lab.TICK) + (rng.random() < (rate * lab.TICK) % 1)
        for _ in range(n_new):
            q.append([t, 0, False])
        for _ in range(int(lab.CAPACITY * lab.TICK)):   # the server works through the queue
            if not q:
                break
            sent, tries, abandoned = q.popleft()
            if not abandoned and t - sent <= timeout:
                good[int(t)] += 1
        retry = []
        for item in q:                                   # clients that have waited too long give up
            if not item[2] and t - item[0] > timeout:
                item[2] = True
                if retries and item[1] < lab.MAX_RETRIES:
                    retry.append([t, item[1] + 1, False])
        q.extend(retry)
    return good


if __name__ == "__main__":
    jitter = simulate("backoff+jitter")
    capped = simulate("backoff+jitter", budget=0.10)
    print(f"ex5 backoff with jitter: peak {jitter['peak']}/s, lost {jitter['lost']}; "
          f"with a 10% retry budget: peak {capped['peak']}/s, lost {capped['lost']} "
          f"({capped['refused_by_budget']} retries refused)")
    plain = simulate("breaker")
    fb = simulate("breaker", fallback=0.70)
    print(f"ex6 breaker: lost {plain['lost']}; with a fallback for 70%: lost {fb['lost']}, "
          f"answered from the fallback {fb['fallback']}")
    for r in (False, True):
        g = metastable(r)
        print(f"ex7 {'with retries   ' if r else 'without retries'}: goodput during trigger {sum(g[10:20]) / 10:.0f}/s, "
              f"5-30 s after it ends {sum(g[25:50]) / 25:.0f}/s, last 10 s {sum(g[50:60]) / 10:.0f}/s")
