"""Chapter 30 answer key, exercises 4 to 6. Run: python -m solutions.ch30_microservices.extensions"""
import random

from labs.ch30_microservices import advisory_registry_lab as lab


def false_removals(ttl, loss=0.05, hours=1, seed=32):
    """ex6: healthy instances whose heartbeats are lost 5% of the time. Count
    how often the registry drops a healthy instance, and for how long in total."""
    rng = random.Random(seed)
    drops, absent_s = 0, 0
    for _ in range(4):
        last = 0.0
        t = 0.0
        while t < hours * 3600:
            t += lab.HEARTBEAT
            if rng.random() >= loss:
                gap = t - last
                if gap > ttl:
                    drops += 1
                    absent_s += gap - ttl
                last = t
    return drops, absent_s

if __name__ == "__main__":
    for ttl, cache in ((15, 30), (15, 5), (6, 5), (6, 0)):
        r = lab.part_a(ttl, cache)
        print(f"ex4 TTL {ttl:2} s, cache {cache:2} s: {r['failed']:3} failed calls over {r['failing_for_s']:4.1f} s")
    for up in (0.995, 0.999):
        print(f"ex5 eight required services each up {up:.1%}: {lab.part_b(8, 0, up=up):.2%} of requests succeed")
    for ttl in (6, 11, 16):
        d, a = false_removals(ttl)
        r = lab.part_a(ttl=ttl, cache_s=5)
        print(f"ex6 TTL {ttl:2} s: healthy instances wrongly dropped {d:3} time{'s' if d != 1 else ''} in an hour ({a:.0f} s in all); "
              f"{r['failed']} failed calls after a real crash")
