"""Chapter 27 answer key, exercises 5 to 7. Run: python -m solutions.ch27_event_driven.extensions"""
import random

from labs.ch27_event_driven import parcel_saga_lab as lab


def refunds_with_failures(fail=0.10, retry=True, seed=271):
    """ex5: each refund call fails 10% of the time. Without retries the saga
    gives up; with retries (safe, because the refund is keyed by order id)
    it tries until the refund succeeds."""
    rng = random.Random(seed)
    log = lab.run_sagas()
    due = [e["order"] for e in log if e["kind"] == "PaymentRefunded"]
    done, calls = set(), 0
    for o in due:
        while True:
            calls += 1
            if rng.random() >= fail:
                done.add(o)
                break
            if not retry:
                break
    return len(due), len(done), calls


def out_of_order(delay_rate=0.02, versioned=False, seed=272):
    """ex6: the bus delays 2% of events by 1 to 10 places. Status read model:
    last event wins, or (versioned) an event older than the one already
    applied for that order is ignored."""
    rng = random.Random(seed)
    log = lab.run_sagas()
    keyed = [((i + rng.randint(1, 10) + 0.5) if rng.random() < delay_rate else i, e) for i, e in enumerate(log)]
    stream = [e for _, e in sorted(keyed, key=lambda x: x[0])]
    status, version = {}, {}
    for e in stream:
        if e["kind"] not in ("OrderPlaced", "Delivered", "OrderCancelled"):
            continue
        o = e["order"]
        if versioned and version.get(o, -1) > e["id"]:
            continue
        status[o], version[o] = e["kind"], e["id"]
    truth = {}
    for e in log:
        if e["kind"] in ("OrderPlaced", "Delivered", "OrderCancelled"):
            truth[e["order"]] = e["kind"]
    return sum(1 for o in truth if status[o] != truth[o])


def snapshot_restart(every=1000):
    """ex7: on restart, load the latest snapshot and replay only the events after it."""
    log = lab.run_sagas()
    last_snapshot = (len(log) // every) * every
    m = lab.replay(log[:last_snapshot])                  # the stored snapshot's state
    for e in log[last_snapshot:]:
        m.apply(e)
    full = lab.replay(log)
    same = (m.wallet, m.status, m.rider_busy) == (full.wallet, full.status, full.rider_busy)
    return len(log), len(log) - last_snapshot, same


if __name__ == "__main__":
    for retry in (False, True):
        due, done, calls = refunds_with_failures(retry=retry)
        print(f"ex5 refunds {'with retries' if retry else 'no retries  '}: {done} of {due} refunded, {calls} calls")
    for v in (False, True):
        print(f"ex6 2% of events delayed up to 10 places, {'versioned' if v else 'last wins'}: {out_of_order(versioned=v)} orders show the wrong status")
    total, replayed, same = snapshot_restart()
    print(f"ex7 snapshot every 1,000 events: restart replays {replayed} of {total:,}; same state as a full replay: {same}")
