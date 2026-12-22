"""Chapter 63 answer key, exercises 5 to 7. Run: python -m solutions.ch63_settlement_queue.extensions"""
from labs.ch63_settlement_queue import queue_lab as lab


def lag_limits(values=(500, 3000)):
    """ex5: how far behind may a follower be and still count as in sync?"""
    return [(v, lab.run("all", lag_limit=v)) for v in values]


def crash_times(values=(3200, 5000, 8000)):
    """ex6: losses with an unclean election, by how long B has been behind."""
    return [(c, lab.run("all", election="unclean", crash_ms=c)["lost"]) for c in values]


def far_follower():
    """ex7: follower A sits in a recovery site 40 ms away; B is local."""
    followers = {"A": lambda t: 40.0, "B": lab.normal}
    return lab.run("all", 2, "clean", followers), lab.run("1", 1, "clean", followers)


if __name__ == "__main__":
    for v, r in lag_limits():
        print(f"ex5 in sync if within {v} ms: ack p50 {r['p50']:.0f} ms, p99 {r['p99']:.0f} ms; {r['lost']} lost")
    for c, lost in crash_times():
        print(f"ex6 leader dies at {c / 1000:g} s, unclean election: {lost:,} acknowledged messages lost")
    every, one = far_follower()
    print(f"ex7 acks=all with a follower 40 ms away: p50 {every['p50']:.0f} ms, {every['lost']} lost; "
          f"acks=1: p50 {one['p50']:.0f} ms, {one['lost']} lost")
