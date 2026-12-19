"""Chapter 65 lab: a community voice-chat and call-in platform.

Community radio presenters host live voice rooms where listeners can call
in; small groups also hold voice meetings. Part A places 200,000 connected
listeners on gateway servers. Part B compares three ways of moving audio in a
group call. Part C sizes a call-in show with 5,000 listeners.
"""
import argparse
import random
import zlib
from collections import Counter

# ---------------------------------------------------------------- Part A


def rooms(users=200_000, n_rooms=2000, seed=65):
    """Room sizes follow Zipf's law: a few shows have thousands of listeners."""
    rng = random.Random(seed)
    weights = [1 / (r + 1) for r in range(n_rooms)]
    members = rng.choices(range(n_rooms), weights=weights, k=users)
    return members


def place(members, gateways=50, capacity=5000, policy="by-user"):
    """Assign each listener's connection to a gateway. Returns (largest
    gateway load, gateways touched by one message to the biggest room, average
    gateways touched per room message, weighting rooms by size)."""
    if policy == "by-room-spill" and len(members) > gateways * capacity:
        raise SystemExit(f"{len(members):,} listeners do not fit on "
                         f"{gateways} gateways of {capacity:,}")
    load = Counter()
    where = {}                                         # room -> Counter of gateways
    if policy == "by-room-spill":
        sizes = Counter(members)
        start = {r: zlib.crc32(str(r).encode()) % gateways for r in sizes}
    for user, room in enumerate(members):
        if policy == "by-user":
            g = zlib.crc32(str(user).encode()) % gateways
        elif policy == "by-room":
            g = zlib.crc32(str(room).encode()) % gateways
        else:
            g = start[room]
            while load[g] >= capacity:                 # full: spill to the next gateway
                g = (g + 1) % gateways
        load[g] += 1
        where.setdefault(room, Counter())[g] += 1
    sizes = Counter(members)
    biggest = sizes.most_common(1)[0][0]
    weighted = sum(len(where[r]) * n for r, n in sizes.items()) / len(members)
    return max(load.values()), len(where[biggest]), weighted


# ---------------------------------------------------------------- Part B

def per_person(n, topology, kbps=32):
    """Upload and download kbit/s for each participant, and the streams the
    server must decode and encode, for a call of n people all able to speak."""
    if topology == "mesh":
        return (n - 1) * kbps, (n - 1) * kbps, 0
    if topology == "sfu":                              # the server forwards, it does not decode
        return kbps, (n - 1) * kbps, 0
    return kbps, kbps, 2 * n                           # mcu: decode n, encode n mixes (each without the listener)


def largest_call(topology, uplink=250, downlink=1000, kbps=32):
    """The biggest call a phone with these link speeds can join."""
    n = 2
    while True:
        up, down, _ = per_person(n + 1, topology, kbps)
        if up > uplink or down > downlink or n >= 500:
            return n
        n += 1


# ---------------------------------------------------------------- Part C

def show(listeners=5000, speakers=4, kbps=32, mode="forward-all"):
    """Egress in Mbit/s for a call-in show: 'forward-all' sends each speaker's
    stream to every listener; 'mix' sends listeners one mixed stream;
    'loudest-2' forwards only the two loudest speakers at any moment."""
    streams = {"forward-all": speakers, "mix": 1, "loudest-2": min(2, speakers)}[mode]
    return listeners * streams * kbps / 1000


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 65 lab")
    ap.add_argument("--gateways", type=int, default=50, help="gateway servers in Part A (default 50)")
    ap.add_argument("--uplink-kbps", type=int, default=250, help="a phone's upload speed in Part B (default 250)")
    args = ap.parse_args()

    members = rooms()
    print(f"Part A: 200,000 listeners in 2,000 rooms; {args.gateways} gateways of 5,000 connections each")
    print(f"  biggest room: {Counter(members).most_common(1)[0][1]:,} listeners")
    for policy in ("by-user", "by-room", "by-room-spill"):
        top, touched, avg = place(members, args.gateways, policy=policy)
        print(f"  {policy:13}: busiest gateway {top:6,}; a message to the biggest room touches {touched:2} gateways; "
              f"{avg:4.1f} on average")

    print(f"\nPart B: group calls at 32 kbit/s audio on a phone with {args.uplink_kbps} kbit/s up, 1,000 down")
    for topo in ("mesh", "sfu", "mcu"):
        up, down, work = per_person(10, topo)
        print(f"  {topo:4}: in a 10-person call each phone sends {up:3} and receives {down:3} kbit/s; "
              f"server codes {work:2} streams; largest call {largest_call(topo, args.uplink_kbps)}")

    print("\nPart C: a call-in show, host and 3 callers, 5,000 listeners")
    for mode in ("forward-all", "loudest-2", "mix"):
        print(f"  {mode:11}: {show(mode=mode):5.0f} Mbit/s leaving the servers")
