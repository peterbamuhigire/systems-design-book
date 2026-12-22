"""Chapter 64 answer key, exercises 5 to 7. Run: python -m solutions.ch64_tower_monitoring.extensions"""
from labs.ch64_tower_monitoring import monitor_lab as lab


def jitter(values=(0.0, 0.02, 0.20)):
    """ex5: bytes for the timestamps alone (all values equal), by how often the
    reporting clock is a second early or late."""
    out = []
    for j in values:
        pts = [(t, 0.0) for t, _ in lab.tower_day(jitter=j)]
        out.append((j, lab.encode(pts).n / 8))
    return out


def holds(values=(6, 30, 90)):
    """ex6: how long a reading must stay high before alerting (with hysteresis)."""
    feed = lab.temperature_feed()
    return [(h, *lab.alerts(feed, "hysteresis", hold=h)) for h in values]


def chart_points(days=30):
    """ex7: points read to draw one metric for the last 30 days."""
    return {"raw 10 s": days * 8640, "5-minute rollups": days * 288, "hourly rollups": days * 24}


if __name__ == "__main__":
    for j, b in jitter():
        print(f"ex5 clock off by a second on {j:.0%} of reports: timestamps take {b:,.0f} bytes a day")
    for h, before, after, delay in holds():
        print(f"ex6 hold {h * 10 // 60:2} min: {before} false alerts, {after} alert{'s' if after != 1 else ''} after the fault, first after {delay:.1f} min")
    for k, v in chart_points().items():
        print(f"ex7 30-day chart from {k}: {v:,} points")
