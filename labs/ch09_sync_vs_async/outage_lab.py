"""Chapter 9 lab: keep a bus-ticket booking service selling through a 5-minute
outage of its SMS provider.

The booking service takes 2 bookings a second. Each booking must send the
ticket by SMS. The SMS provider handles up to 5 messages a second, and is down
from t = 100 s to t = 400 s.
"""
import collections

BOOKING_RATE = 2           # bookings per second
SMS_CAPACITY = 5       # SMS per second when the provider is up
OUTAGE = (100, 400)      # seconds
DURATION = 900           # seconds simulated


def sms_up(t):
    return not (OUTAGE[0] <= t < OUTAGE[1])


def synchronous():
    """The booking handler calls the SMS provider and fails the booking if the call fails."""
    made = failed = 0
    for t in range(DURATION):
        for _ in range(BOOKING_RATE):
            if sms_up(t):
                made += 1
            else:
                failed += 1                      # the passenger sees an error page
    return {"bookings_made": made, "bookings_failed": failed}


def asynchronous(queue_capacity=None):
    """The booking handler puts an SMS job on a queue and returns at once.
    A worker drains the queue whenever the SMS provider is up."""
    q = collections.deque()                      # enqueue time of each pending SMS
    made = dropped = sent = 0
    max_depth = 0
    max_delay = 0
    drained_at = None
    for t in range(DURATION):
        for _ in range(BOOKING_RATE):
            made += 1                          # the booking always succeeds
            if queue_capacity is not None and len(q) >= queue_capacity:
                dropped += 1                     # queue full: this SMS is lost
            else:
                q.append(t)
        if sms_up(t):
            for _ in range(min(SMS_CAPACITY, len(q))):
                max_delay = max(max_delay, t - q.popleft())
                sent += 1
        max_depth = max(max_depth, len(q))
        if t >= OUTAGE[1] and drained_at is None and len(q) <= BOOKING_RATE:
            drained_at = t
    return {"bookings_made": made, "bookings_failed": 0, "sms_sent": sent,
            "sms_dropped": dropped, "max_queue_depth": max_depth,
            "worst_sms_delay_s": max_delay,
            "back_to_normal_s_after_outage": drained_at - OUTAGE[1] if drained_at else None}


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Chapter 9 lab")
    ap.add_argument("--sms-capacity", type=int, default=SMS_CAPACITY,
                    help="messages per second the SMS provider accepts when up (default 5)")
    ap.add_argument("--queue-capacity", type=int, default=300,
                    help="size of the bounded queue in the third run (default 300)")
    ap.add_argument("--duration", type=int, default=DURATION,
                    help="seconds to simulate (default 900)")
    args = ap.parse_args()
    SMS_CAPACITY, DURATION = args.sms_capacity, args.duration

    print("Synchronous call:")
    for k, v in synchronous().items():
        print(f"  {k:32} {v}")
    for cap in (None, args.queue_capacity):
        print(f"\nAsynchronous with a queue (capacity {cap or 'unbounded'}):")
        for k, v in asynchronous(cap).items():
            print(f"  {k:32} {v}")
