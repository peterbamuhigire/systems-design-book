"""Chapter 64 lab: monitoring a mobile network's cell towers.

Thousands of towers report temperature, power, traffic and errors every 10
seconds. Part A compresses a day of one metric with delta-of-delta
timestamps and XOR-encoded values. Part B plans how long to keep raw points
and rollups, and shows what an average hides. Part C compares alert rules on
a noisy temperature with one real overheating.
"""
import argparse
import math
import random
import struct

# ---------------------------------------------------------------- Part A: bits


class Bits:
    def __init__(self):
        self.value, self.n = 0, 0

    def write(self, x, width):
        self.value = (self.value << width) | (x & ((1 << width) - 1))
        self.n += width


class Reader:
    def __init__(self, bits):
        self.value, self.n, self.pos = bits.value, bits.n, 0

    def read(self, width):
        self.pos += width
        return (self.value >> (self.n - self.pos)) & ((1 << width) - 1)


def f2i(x):
    return struct.unpack(">Q", struct.pack(">d", x))[0]


def i2f(i):
    return struct.unpack(">d", struct.pack(">Q", i))[0]


def encode(points):
    """Delta-of-delta timestamps and XOR values, in the style of Gorilla."""
    out = Bits()
    t0, v0 = points[0]
    out.write(t0, 64)
    out.write(f2i(v0), 64)
    prev_t, prev_delta, prev_v = t0, 0, f2i(v0)
    lead, trail = 65, 65                               # no meaningful-bit window yet
    for t, v in points[1:]:
        delta = t - prev_t
        dod = delta - prev_delta
        if dod == 0:
            out.write(0, 1)
        elif -64 <= dod <= 63:
            out.write(0b10, 2), out.write(dod, 7)
        elif -256 <= dod <= 255:
            out.write(0b110, 3), out.write(dod, 9)
        elif -2048 <= dod <= 2047:
            out.write(0b1110, 4), out.write(dod, 12)
        else:
            out.write(0b1111, 4), out.write(dod, 32)
        prev_t, prev_delta = t, delta
        x = f2i(v) ^ prev_v
        if x == 0:
            out.write(0, 1)
        else:
            lz = min(64 - x.bit_length(), 31)
            tz = (x & -x).bit_length() - 1
            out.write(1, 1)
            if lz >= lead and tz >= trail:              # fits the previous window
                out.write(0, 1)
                out.write(x >> trail, 64 - lead - trail)
            else:
                lead, trail = lz, tz
                out.write(1, 1)
                out.write(lead, 5)
                out.write(64 - lead - trail - 1, 6)   # length - 1, so 64 fits
                out.write(x >> trail, 64 - lead - trail)
        prev_v = f2i(v)
    return out


def xor_bits(a, b):
    """The worked example: leading zeros, trailing zeros and meaningful bits of
    the XOR of two readings stored as 64-bit floats."""
    x = f2i(a) ^ f2i(b)
    lz, tz = 64 - x.bit_length(), (x & -x).bit_length() - 1
    return lz, tz, 64 - lz - tz


def _signed(x, width):
    return x - (1 << width) if x >= 1 << (width - 1) else x


def decode(bits, count):
    r = Reader(bits)
    t = r.read(64)
    v = r.read(64)
    points = [(t, i2f(v))]
    delta, lead, trail = 0, 0, 0
    for _ in range(count - 1):
        if r.read(1) == 0:
            dod = 0
        elif r.read(1) == 0:
            dod = _signed(r.read(7), 7)
        elif r.read(1) == 0:
            dod = _signed(r.read(9), 9)
        elif r.read(1) == 0:
            dod = _signed(r.read(12), 12)
        else:
            dod = _signed(r.read(32), 32)
        delta += dod
        t += delta
        if r.read(1) == 1:
            if r.read(1) == 1:
                lead = r.read(5)
                trail = 64 - lead - (r.read(6) + 1)
            v ^= r.read(64 - lead - trail) << trail
        points.append((t, i2f(v)))
    return points


def tower_day(seed=64, noisy=False, jitter=0.02):
    """A day of a tower's temperature every 10 s, read to 0.1 degree; the
    reporting clock jitters by a second now and then."""
    rng = random.Random(seed)
    points, t = [], 1_767_225_600
    for i in range(8640):
        base = 38 + 6 * math.sin(2 * math.pi * i / 8640)
        value = rng.uniform(0, 100) if noisy else round(base + rng.gauss(0, 0.3), 1)
        points.append((t, value))
        t += 10 + (rng.choice((-1, 1)) if rng.random() < jitter else 0)
    return points


# ---------------------------------------------------------------- Part B: retention

def storage_gb(towers=5000, metrics=20, bytes_per_point=1.4, plan="raw"):
    """Gigabytes kept, at 1.4 bytes a point after compression. 'raw' keeps 10-second points for 2 years; 'tiered' keeps
    them for 7 days, 5-minute rollups (min, max, sum, count) for 90 days and
    hourly rollups for 2 years."""
    series = towers * metrics
    per_day_raw = 8640 * bytes_per_point
    if plan == "raw":
        return series * per_day_raw * 730 / 1e9
    rollup_point = 4 * bytes_per_point
    return series * (per_day_raw * 7 + 288 * rollup_point * 90 + 24 * rollup_point * 730) / 1e9


def spike_hidden(seed=640):
    """A 30-second power spike to 95% load in one 5-minute window that otherwise
    sits near 40%. Returns (average, maximum) for that window."""
    rng = random.Random(seed)
    window = [40 + rng.gauss(0, 2) for _ in range(30)]
    window[12:15] = [95.0, 96.0, 95.0]
    return sum(window) / len(window), max(window)


# ---------------------------------------------------------------- Part C: alerts

def temperature_feed(seed=641):
    """A day at 10 s; normal around 62 degrees with noise; from 15:00 a cooling
    fan fails and the temperature climbs 13 degrees over 20 minutes and stays,
    hovering just above a 70-degree threshold."""
    rng = random.Random(seed)
    out = []
    for i in range(8640):
        base = 62 + 3 * math.sin(2 * math.pi * i / 8640)
        if i >= 5400:
            base += min(13, (i - 5400) * 13 / 120)
        out.append(base + rng.gauss(0, 2.0))
    return out


def alerts(values, rule, high=70, low=66, hold=30):
    """'instant': alert whenever a reading is above `high`. 'sustained': only
    after `hold` readings in a row above it (5 minutes). 'hysteresis':
    sustained, and the alert clears only when readings fall below `low`.
    Returns (alerts raised before the fault, alerts raised after it, minutes
    from the fault to the first alert after it)."""
    firing, run, raised = False, 0, []
    for i, x in enumerate(values):
        run = run + 1 if x > high else 0
        if not firing:
            if (rule == "instant" and x > high) or (rule != "instant" and run >= hold):
                firing = True
                raised.append(i)
        else:
            clear = x < low if rule == "hysteresis" else x <= high
            if clear:
                firing = False
    before = sum(i < 5400 for i in raised)
    after = [i for i in raised if i >= 5400]
    return before, len(after), (after[0] - 5400) * 10 / 60 if after else None


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 64 lab")
    ap.add_argument("--high", type=float, default=70, help="alert threshold in degrees in Part C (default 70)")
    ap.add_argument("--hold", type=int, default=30, help="readings in a row for a sustained alert (default 30 = 5 min)")
    args = ap.parse_args()

    print("Part A: one tower's temperature for a day, every 10 s (8,640 points)")
    day = tower_day()
    rows = (("degrees as floats", day), ("tenths as integers", [(t, float(round(v * 10))) for t, v in day]),
            ("random numbers", tower_day(noisy=True)))
    for label, pts in rows:
        bits = encode(pts)
        assert decode(bits, len(pts)) == pts
        print(f"  {label:18}: {len(pts) * 16:,} bytes raw; {bits.n / 8:,.0f} bytes encoded "
              f"({bits.n / 8 / len(pts):.2f} bytes a point); decodes exactly")

    print("\nPart B: 5,000 towers x 20 metrics")
    print(f"  raw 10 s points for 2 years             : {storage_gb(plan='raw'):5.0f} GB")
    print(f"  raw 7 days + 5-min 90 days + hourly 2 y : {storage_gb(plan='tiered'):5.0f} GB")
    avg, mx = spike_hidden()
    print(f"  a 30 s spike in a 5-minute window: average {avg:.1f}%, maximum {mx:.1f}%")

    feed = temperature_feed()
    print(f"\nPart C: a day of tower temperature; a fan fails at 15:00; alert above {args.high:g} degrees")
    for rule in ("instant", "sustained", "hysteresis"):
        before, after, delay = alerts(feed, rule, high=args.high, low=args.high - 4, hold=args.hold)
        first = "never" if delay is None else f"{delay:.1f} minutes after it"
        print(f"  {rule:10}: {before:3} false alerts before the fault; {after:3} alerts after it; first {first}")
