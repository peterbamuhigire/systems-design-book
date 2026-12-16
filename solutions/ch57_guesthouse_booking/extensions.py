"""Chapter 57 answer key, exercises 4 to 6. Run: python -m solutions.ch57_guesthouse_booking.extensions"""
from labs.ch57_guesthouse_booking import booking_lab as lab


def retry():
    """ex4: a refused transaction reads again and tries another room."""
    return lab.book("transaction"), lab.book("transaction-retry")


def any_three_nights(nights=365, k=3, rooms=1800):
    """ex5: for each room, every night on which a k-night stay could start, with
    k shifts and ORs of its bitmap, against checking each start night by hand."""
    _, bitmaps = lab.inventory()
    full = (1 << (nights - k + 1)) - 1
    starts = shifts = 0
    for b in bitmaps[:rooms]:
        busy = 0
        for j in range(k):
            busy |= b >> j
            shifts += 1
        starts += bin(~busy & full).count("1")
    naive = rooms * (nights - k + 1) * k
    return starts, shifts, naive


def overbooking_cost(empty_cost=60, walk_cost=150, no_shows=(0.10, 0.20), booked=range(20, 26)):
    """ex6: expected cost of empty rooms and turned-away guests for 20 rooms."""
    out = []
    for p in no_shows:
        costs = [(b, empty_cost * e + walk_cost * w) for b in booked for e, w in [lab.overbook(20, b, p)]]
        out.append((p, costs, min(costs, key=lambda c: c[1])))
    return out


if __name__ == "__main__":
    (d1, o1, m1), (d2, o2, m2) = retry()
    print(f"ex4 transaction: {m1} bookings; with a retry on another room: {m2} bookings, {d2} doubles, {o2} orphans")
    starts, shifts, naive = any_three_nights()
    print(f"ex5 {starts:,} possible 3-night stays found with {shifts:,} shift-and-OR steps; checking each night: {naive:,}")
    for p, costs, best in overbooking_cost():
        row = "; ".join(f"{b}: {c:.0f}" for b, c in costs)
        print(f"ex6 no-shows {p:.0%}: expected cost by bookings accepted {row}; cheapest {best[0]}")
