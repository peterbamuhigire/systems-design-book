"""Chapter 65 answer key, exercises 5 to 7. Run: python -m solutions.ch65_voice_rooms.extensions"""
from collections import Counter

from labs.ch65_voice_rooms import voice_lab as lab


def big_rooms_first(gateways=50):
    """ex5: place listeners room by room, biggest rooms first, before small
    rooms fill the gateways."""
    members = lab.rooms()
    sizes = Counter(members)
    ordered = sorted(members, key=lambda r: (-sizes[r], r))
    return lab.place(ordered, gateways, policy="by-room-spill")


def nat_relays(calls=1000, people=5, behind_strict_nat=0.15, kbps=32):
    """ex6: in mesh calls, a participant behind a strict NAT needs every stream
    to and from them relayed; with an SFU every stream goes through the server
    anyway. Expected relayed Mbit/s across 1,000 five-person calls."""
    p = behind_strict_nat
    pairs = people * (people - 1) / 2
    relayed_pairs = pairs * (1 - (1 - p) ** 2)        # a pair needs a relay if either side is behind one
    mesh = calls * relayed_pairs * 2 * kbps / 1000      # both directions
    sfu_total = calls * people * (1 + (people - 1)) * kbps / 1000
    return mesh, sfu_total


def listeners_per_server(egress_mbps=1000, speakers=4):
    """ex7: how many show listeners one server with 1 Gbit/s egress can feed."""
    return {m: int(egress_mbps / lab.show(1, speakers, mode=m)) for m in ("forward-all", "loudest-2", "mix")}


if __name__ == "__main__":
    top, touched, avg = big_rooms_first()
    print(f"ex5 biggest rooms first: busiest gateway {top:,}; biggest room on {touched} gateways; {avg:.1f} on average")
    mesh, sfu = nat_relays()
    print(f"ex6 1,000 five-person calls: mesh relays {mesh:.0f} Mbit/s for people behind strict NATs; "
          f"an SFU carries {sfu:.0f} Mbit/s, all of it")
    for m, n in listeners_per_server().items():
        print(f"ex7 {m:11}: {n:,} listeners per 1 Gbit/s server")
