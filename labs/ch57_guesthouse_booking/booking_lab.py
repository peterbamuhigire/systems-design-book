"""Chapter 57 lab: booking guesthouses near national parks.

Small guesthouses near the parks list their rooms; visitors book one to four
nights. Part A takes many bookings for the same popular week at once. Part B
finds free rooms quickly with availability bitmaps. Part C decides whether to
accept more bookings than rooms, because some guests never arrive.
"""
import argparse
import heapq
import math
import random


def requests(n=1000, season=30, window_ms=1000, seed=57):
    """Booking requests arriving within `window_ms`: (time ms, first night, nights)."""
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        first = rng.randrange(season - 4)
        out.append((rng.uniform(0, window_ms), first, rng.randint(1, 4)))
    return sorted(out)


def book(method, n=1000, rooms=10, season=30, window_ms=1000, work_ms=5, seed=57):
    """Each request reads which rooms are free for its nights, picks the first
    free room, and writes `work_ms` later.
    'check-then-insert': writes its nights whatever happened meanwhile.
    'night-by-night': inserts (room, night) rows one at a time under a unique
    key; on a clash it stops, leaving the nights already inserted.
    'transaction': inserts all its nights or none, atomically.
    'transaction-retry': the same, and on a clash reads again and tries
    another free room.
    Returns (room-nights sold twice, orphan room-nights held, bookings made)."""
    taken, chosen = {}, {}                             # (room, night) -> request; request -> room
    queue = [(t, 0, i, first, k) for i, (t, first, k) in enumerate(requests(n, season, window_ms, seed))]
    heapq.heapify(queue)
    doubles = orphans = made = 0
    while queue:
        t, kind, i, first, k = heapq.heappop(queue)
        nights = range(first, first + k)
        if kind == 0:                                  # read
            room = next((r for r in range(rooms) if all((r, d) not in taken for d in nights)), None)
            if room is not None:
                chosen[i] = room
                heapq.heappush(queue, (t + work_ms, 1, i, first, k))
            continue
        room = chosen.pop(i)                           # write
        if method == "check-then-insert":
            doubles += sum((room, d) in taken for d in nights)
            for d in nights:
                taken[(room, d)] = i
            made += 1
        elif method in ("transaction", "transaction-retry"):
            if all((room, d) not in taken for d in nights):
                for d in nights:
                    taken[(room, d)] = i
                made += 1
            elif method == "transaction-retry":
                heapq.heappush(queue, (t, 0, i, first, k))     # read again now
        else:                                          # night-by-night
            held = 0
            for d in nights:
                if (room, d) in taken:
                    orphans += held
                    break
                taken[(room, d)] = i
                held += 1
            else:
                made += 1
    return doubles, orphans, made


def inventory(guesthouses=2000, rooms=6, nights=365, occupancy=0.6, seed=570):
    """Bookings per room as (first, last) nights, and the same as bitmaps."""
    rng = random.Random(seed)
    lists, bitmaps = [], []
    for _ in range(guesthouses * rooms):
        b, bits, d = [], 0, 0
        while d < nights:
            if rng.random() < occupancy:
                k = rng.randint(1, 4)
                b.append((d, min(nights, d + k) - 1))
                bits |= ((1 << k) - 1) << d
                d += k
            else:
                d += rng.randint(1, 3)
        lists.append(b)
        bitmaps.append(bits & ((1 << nights) - 1))
    return lists, bitmaps


def search(lists, bitmaps, first, k, room_ids, method):
    """Rooms free for k nights from `first`. Returns (free rooms, comparisons)."""
    free, work = [], 0
    if method == "list":
        last = first + k - 1
        for r in room_ids:
            ok = True
            for a, b in lists[r]:
                work += 1
                if a <= last and b >= first:
                    ok = False
                    break
            if ok:
                free.append(r)
    else:
        mask = ((1 << k) - 1) << first
        for r in room_ids:
            work += 1
            if bitmaps[r] & mask == 0:
                free.append(r)
    return free, work


def overbook(rooms=20, booked=20, no_show=0.10):
    """Exact expectations when each booked guest independently fails to arrive
    with probability no_show. Returns (expected empty rooms, expected guests
    turned away)."""
    empty = walked = 0.0
    for arrive in range(booked + 1):
        p = math.comb(booked, arrive) * (1 - no_show) ** arrive * no_show ** (booked - arrive)
        empty += p * max(0, rooms - arrive)
        walked += p * max(0, arrive - rooms)
    return empty, walked


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 57 lab")
    ap.add_argument("--requests", type=int, default=1000, help="booking requests in Part A (default 1000)")
    ap.add_argument("--no-show", type=float, default=0.10, help="share of booked guests who never arrive (default 0.10)")
    args = ap.parse_args()

    print(f"Part A: {args.requests:,} requests for 10 rooms over a 30-night season, within 1 second")
    for m in ("check-then-insert", "night-by-night", "transaction"):
        doubles, orphans, made = book(m, args.requests)
        print(f"  {m:17}: {made:3} bookings; {doubles:3} room-nights sold twice; {orphans:3} orphan room-nights held")

    lists, bitmaps = inventory()
    area = range(0, 1800)                               # 300 guesthouses near one park, 6 rooms each
    print("\nPart B: rooms free for 3 nights from night 200, among 300 guesthouses (1,800 rooms)")
    for m in ("list", "bitmap"):
        free, work = search(lists, bitmaps, 200, 3, area, m)
        print(f"  {m:6}: {len(free)} rooms free; {work:,} comparisons")
    print(f"  bitmaps for all 12,000 rooms x 365 nights: {12_000 * 365 / 8 / 1024:,.0f} KB")

    print(f"\nPart C: 20 rooms; {args.no_show:.0%} of guests never arrive")
    for booked in (20, 22, 24):
        empty, walked = overbook(20, booked, args.no_show)
        print(f"  accept {booked} bookings: {empty:.2f} rooms empty and {walked:.2f} guests turned away on average")
