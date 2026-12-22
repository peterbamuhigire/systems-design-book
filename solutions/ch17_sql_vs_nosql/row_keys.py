"""Chapter 17: what a row key costs. Run: python -m solutions.ch17_sql_vs_nosql.row_keys

A wide-column store keeps rows sorted by key. We sort the keys of 30 days of
readings two ways, then count how many separate runs of neighbouring rows
each question touches. One run is one scan.
"""


def runs(positions):
    """Number of unbroken runs in a list of row positions."""
    p = sorted(positions)
    return sum(1 for i, x in enumerate(p) if i == 0 or x != p[i - 1] + 1)


def count(places, per_day, days=30, place=7):
    """For each key order, return (rows, scans) for two questions: one place
    over all the days, and every place at the last time slot."""
    slots = per_day * days
    readings = [(p, t) for p in range(places) for t in range(slots)]
    result = {}
    for name, key in (("place first", lambda r: r), ("time first", lambda r: (r[1], r[0]))):
        table = sorted(readings, key=key)
        month = [i for i, (p, _) in enumerate(table) if p == place]
        now = [i for i, (_, t) in enumerate(table) if t == slots - 1]
        result[name] = {"one place, all days": (len(month), runs(month)),
                        "all places, last slot": (len(now), runs(now))}
    return len(readings), result


if __name__ == "__main__":
    for title, places, per_day in (("Rain gauges: 400 stations, a reading every 15 minutes", 400, 96),
                                   ("Exercise 13: 60 clinic fridges, a reading every hour", 60, 24)):
        total, result = count(places, per_day)
        print(f"{title}; {total:,} rows in 30 days")
        for name, questions in result.items():
            for q, (rows, scans) in questions.items():
                print(f"  {name:11}  {q:21} {rows:5,} rows in {scans:5,} scan{'s' if scans > 1 else ''}")
        print(f"  writes a day: {places * per_day:,}; with a latest-reading table {2 * places * per_day:,}")
