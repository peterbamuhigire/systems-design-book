"""Chapter 20 lab: keeping a hospital's patient records when disks die.

Part A stores a file of (synthetic) patient records across four data disks
and one XOR parity disk, deletes a disk, rebuilds it, and checks the result
byte for byte. A second lost disk cannot be rebuilt.
Part B compares three schemes over a year of disk failures: three full
copies, 4+1 parity and 6+3 erasure coding. A formula gives the expected
data-loss rate; a simulation at exaggerated failure rates checks the formula.
"""
import argparse
import hashlib
import json
import math
import pathlib
import random
import shutil
import tempfile

SCHEMES = {                      # name: (disks per group, failures it survives, data disks)
    "3 copies": (3, 2, 1),
    "4+1 parity": (5, 1, 4),
    "6+3 erasure": (9, 3, 6),
}
HOURS_PER_YEAR = 24 * 365
CHECK_AFRS = (3.0, 1.0, 0.3)     # deliberately high, so the simulation sees losses


# ---------- Part A: XOR parity on real bytes ----------

def make_records(n=2_000, seed=20):
    rng = random.Random(seed)
    wards = ["maternity", "paediatrics", "surgical", "medical", "outpatients"]
    recs = [{"patient_no": f"P{i:06d}", "ward": rng.choice(wards), "age": rng.randrange(0, 95),
             "visits": rng.randrange(1, 30)} for i in range(n)]
    return json.dumps(recs).encode()


def xor_blocks(blocks):
    out = bytearray(len(blocks[0]))
    for b in blocks:
        for i, x in enumerate(b):
            out[i] ^= x
    return bytes(out)


def stripe(data, k=4):
    """Split into k equal data blocks (zero-padded) plus one parity block."""
    size = math.ceil(len(data) / k)
    blocks = [data[i * size:(i + 1) * size].ljust(size, b"\0") for i in range(k)]
    return blocks + [xor_blocks(blocks)]


def write_disks(root, blocks):
    for i, b in enumerate(blocks):
        d = root / f"disk{i}"
        d.mkdir(parents=True, exist_ok=True)
        (d / "block").write_bytes(b)


def rebuild(root, n_disks):
    """Rebuild every missing disk from the others; fails if more than one is missing."""
    present = {i: (root / f"disk{i}" / "block").read_bytes()
               for i in range(n_disks) if (root / f"disk{i}" / "block").exists()}
    missing = [i for i in range(n_disks) if i not in present]
    if len(missing) > 1:
        raise RuntimeError(f"disks {missing} lost: XOR parity can rebuild only one")
    for i in missing:
        write_disks_one(root, i, xor_blocks(list(present.values())))
    return missing


def write_disks_one(root, i, block):
    d = root / f"disk{i}"
    d.mkdir(parents=True, exist_ok=True)
    (d / "block").write_bytes(block)


def read_back(root, k, length):
    return b"".join((root / f"disk{i}" / "block").read_bytes() for i in range(k))[:length]


# ---------- Part B: how often does each scheme lose data? ----------

def loss_rate_formula(n, m, afr, repair_hours):
    """Expected data-loss events per group per year: a first failure starts it,
    and m more of the remaining disks must fail before repairs finish.
    Valid when afr * repair time is small."""
    lam = afr / HOURS_PER_YEAR                          # failures per disk-hour
    rate = n * lam
    for j in range(1, m + 1):
        rate *= (n - j) * lam * repair_hours / j        # j failures already waiting, any finishing first
    return rate * HOURS_PER_YEAR


def loss_rate_simulated(n, m, afr, repair_hours, group_years=20_000, seed=20):
    """Count data-loss events in simulated group-years. A failed disk is
    repaired after `repair_hours`; data is lost when more than m are down."""
    rng = random.Random(seed)
    lam = afr / HOURS_PER_YEAR
    horizon = group_years * HOURS_PER_YEAR
    t, down, losses = 0.0, [], 0                         # down: repair finish times
    while True:
        up = n - len(down)
        t_fail = t + rng.expovariate(up * lam) if up else math.inf
        t_fix = min(down) if down else math.inf
        t = min(t_fail, t_fix)
        if t >= horizon:
            break
        if t == t_fix:
            down.remove(t_fix)
        else:
            down.append(t + repair_hours)
            if len(down) > m:
                losses += 1
                down = []                                # restore the group from backup and carry on
    return losses / group_years


def overhead(n, m, k):
    return (n - k) / k


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 20 lab")
    ap.add_argument("--lose", default="2", help='disks to delete in Part A, e.g. "2" or "1,3" (default 2)')
    ap.add_argument("--afr", type=float, default=0.02, help="annual failure rate per disk (default 0.02)")
    ap.add_argument("--repair-hours", type=float, default=24.0, help="hours to replace and rebuild a disk (default 24)")
    ap.add_argument("--disks", type=int, default=1800, help="disks in the hospital's storage (default 1800)")
    args = ap.parse_args()

    print("Part A: 4 data disks + 1 XOR parity disk")
    data = make_records()
    root = pathlib.Path(tempfile.mkdtemp(prefix="ch20_"))
    try:
        write_disks(root, stripe(data))
        lose = [int(x) for x in args.lose.split(",")]
        for i in lose:
            shutil.rmtree(root / f"disk{i}")
        print(f"  {len(data):,} bytes of records; deleted disk(s) {lose}")
        try:
            rebuilt = rebuild(root, 5)
            ok = hashlib.sha256(read_back(root, 4, len(data))).hexdigest() == hashlib.sha256(data).hexdigest()
            print(f"  rebuilt disk(s) {rebuilt}; records identical to the original: {ok}")
        except RuntimeError as e:
            print(f"  rebuild failed: {e}")
    finally:
        shutil.rmtree(root)

    print(f"\nPart B: {args.disks:,} disks, annual failure rate {args.afr:.0%}, repair {args.repair_hours:g} h")
    print("  scheme        extra storage  survives  expected data-loss events per year (whole hospital)")
    for name, (n, m, k) in SCHEMES.items():
        groups = args.disks // n
        rate = loss_rate_formula(n, m, args.afr, args.repair_hours) * groups
        print(f"  {name:12} {overhead(n, m, k):12.0%}  {m} disk{'s' if m > 1 else ' '}  {rate:.2e}  (one every {1 / rate:,.0f} years)")

    print("\n  Checking the formula against simulation for 4+1 parity, repair 72 h, 200,000 group-years each:")
    print("  AFR    formula   simulated  simulated / formula")
    for afr in CHECK_AFRS:
        f = loss_rate_formula(5, 1, afr, 72)
        s = loss_rate_simulated(5, 1, afr, 72, group_years=200_000)
        print(f"  {afr:4.0%}  {f:8.4f}  {s:10.4f}  {s / f:8.2f}")
