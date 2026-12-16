"""Chapter 21 lab: sharding a health-insurance claims database.

Members file claims from clinics in 16 districts; two districts hold almost
half the members. We split the claims across 8 database shards two ways:
by a hash of the member number, and by district (each shard owns whole
districts). We compare how evenly the data spreads, which queries touch one
shard and which touch all, and what an outbreak in one district does to the
busiest shard.
"""
import argparse
import collections
import hashlib
import random

# Share of members in each district (synthetic, but skewed like a real country).
DISTRICTS = {
    "Kampala": 0.25, "Wakiso": 0.20, "Mukono": 0.07, "Mbarara": 0.06, "Gulu": 0.05,
    "Jinja": 0.05, "Mbale": 0.05, "Lira": 0.04, "Masaka": 0.04, "Arua": 0.04,
    "Fort Portal": 0.03, "Soroti": 0.03, "Hoima": 0.03, "Kabale": 0.02, "Tororo": 0.02,
    "Moroto": 0.02,
}
SHARDS = 8


def h(s):
    return int.from_bytes(hashlib.md5(s.encode()).digest()[:8], "big")


def members(n=200_000, seed=21):
    rng = random.Random(seed)
    names, weights = list(DISTRICTS), list(DISTRICTS.values())
    return [(f"M{i:07d}", rng.choices(names, weights)[0]) for i in range(n)]


def hash_shard(member, district, shards=SHARDS):
    return h(member) % shards


def district_map(shards=SHARDS):
    """Range-style placement: districts in a fixed order, dealt to shards so
    each shard gets two districts. Balanced by count of districts, not by load."""
    names = list(DISTRICTS)
    per = len(names) // shards
    return {d: i // per for i, d in enumerate(names)}


def spread(counts, shards=SHARDS):
    """Busiest shard's load divided by the average shard's load."""
    total = sum(counts.values())
    return max(counts.get(s, 0) for s in range(shards)) / (total / shards)


def claims(mems, per_member=20.0, outbreak=None, surge=10.0, seed=210):
    """One day's claims as (member, district). In the outbreak district every
    member claims `surge` times as often."""
    rng = random.Random(seed)
    out = []
    for m, d in mems:
        rate = per_member * (surge if d == outbreak else 1.0) / 100   # claims per member per day: 0.2 normally
        k = int(rate) + (rng.random() < rate - int(rate))
        out.extend([(m, d)] * k)
    return out


def run(shards=SHARDS, outbreak="Gulu", surge=10.0):
    mems = members()
    dmap = district_map(shards)
    by_district = lambda m, d: dmap[d]
    rows = {}
    for name, place in (("hash of member", lambda m, d: hash_shard(m, d, shards)), ("by district", by_district)):
        data = collections.Counter(place(m, d) for m, d in mems)
        normal = collections.Counter(place(m, d) for m, d in claims(mems))
        busy = collections.Counter(place(m, d) for m, d in claims(mems, outbreak=outbreak, surge=surge))
        rows[name] = {
            "data_spread": spread(data, shards),
            "claims_spread": spread(normal, shards),
            "outbreak_spread": spread(busy, shards),
            "district_report_shards": 1 if name == "by district" else len({place(m, d) for m, d in mems if d == outbreak}),
            "member_history": "1 shard" if name != "by district" else "1 shard, after a directory lookup",
        }
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 21 lab")
    ap.add_argument("--shards", type=int, default=SHARDS, help="number of shards (default 8; must divide 16 for district placement)")
    ap.add_argument("--outbreak", default="Gulu", choices=list(DISTRICTS), help="district with an outbreak (default Gulu)")
    ap.add_argument("--surge", type=float, default=10.0, help="claims multiplier in the outbreak district (default 10)")
    args = ap.parse_args()
    if len(DISTRICTS) % args.shards:
        ap.error("--shards must divide 16")
    rows = run(args.shards, args.outbreak, args.surge)
    print(f"200,000 members in 16 districts, {args.shards} shards; busiest shard / average shard (1.00 = perfectly even)")
    print("  placement        members  claims, normal day  claims, outbreak  district report  one member's history")
    for name, r in rows.items():
        print(f"  {name:15} {r['data_spread']:8.2f} {r['claims_spread']:19.2f} {r['outbreak_spread']:17.2f}"
              f" {r['district_report_shards']:10} shard{'s' if r['district_report_shards'] > 1 else ' '}"
              f"   {r['member_history']}")
    print(f"  (outbreak: {args.outbreak} claims {args.surge:g}x as often; report = all of {args.outbreak}'s claims)")
