"""Checks for Chapters 12 to 14, matching the chapters' Results to expect."""
import os
import tempfile

import pytest

from labs.ch12_databases import registry_lab as ch12
from labs.ch13_scaling import salary_day_lab as ch13
from labs.ch14_caching import fare_cache_lab as ch14
from solutions.ch13_scaling.scheduled import autoscale_with_schedule


@pytest.fixture(scope="module")
def registry():
    rows = ch12.make_parcels(200_000)
    db = ch12.load_sqlite(rows, os.path.join(tempfile.mkdtemp(), "r.db"))
    return rows, db


def test_ch12_plans_change_with_index(registry):
    rows, db = registry
    a = ch12.part_a(db, rows[len(rows) // 2][0])
    assert a["before"][0] == "SCAN parcels"
    assert "USING INDEX idx_parcel_no" in a["after"][0]
    assert a["after"][1] * 100 < a["before"][1]


def test_ch12_column_store_reads_less_and_agrees(registry):
    rows, _ = registry
    b = ch12.part_b(rows)
    assert (b["row_bytes"], b["col_bytes"]) == (9_600_000, 1_800_000)
    assert b["same_answer"]


def test_ch13_designs():
    assert ch13.vertical("8x")["overloaded_min"] == 180
    assert ch13.vertical("16x")["cost"] == 576
    s = ch13.static_fleet()
    assert (s["machines"], s["cost"], s["overloaded_min"]) == (17, 408, 0)
    a = ch13.autoscale()
    assert round(a["cost"]) == 194 and a["overloaded_min"] == 10


def test_ch13_overload_equals_boot_time():
    for boot in (2, 5, 10):
        assert ch13.autoscale(boot_min=boot)["overloaded_min"] == boot


def test_ch13_scheduled_scaling_removes_overload():
    r = autoscale_with_schedule()
    assert r["overloaded_min"] == 0 and round(r["cost"]) == 196


@pytest.fixture(scope="module")
def searches():
    return ch14.zipf_lookups(200_000)


def test_ch14_policy_ranking(searches):
    hr = {p: ch14.simulate(p, searches, 100) for p in ["LRU", "LFU", "FIFO", "Random", "OPT"]}
    assert hr["OPT"] > hr["LFU"] > hr["LRU"] > hr["FIFO"]
    assert round(hr["LRU"], 3) == 0.506 and round(hr["LFU"], 3) == 0.632


def test_ch14_report_misses_lower_the_overall_ratio_but_hurt_only_lru_customers(searches):
    scanned = ch14.with_scans(searches)
    results = {}
    for p in ["LRU", "LFU"]:
        flags = ch14.hit_flags(p, scanned, 100)
        results[p] = (sum(flags) / len(flags), *ch14.customer_hits(flags))
    assert results["LRU"] == pytest.approx((0.461, 0.505, 0.424), abs=0.001)
    assert results["LFU"] == pytest.approx((0.581, 0.632, 0.634), abs=0.001)


def test_ch14_customer_hits_skips_the_report():
    # 4 searches, a 2-lookup report, 4 searches: the report's flags must not count
    flags = [True, True, False, False, True, True, False, True, True, True]
    assert ch14.customer_hits(flags, every=4, scan_len=2, first=1) == (5 / 8, 0.0)


def test_ch14_ttl_tradeoff(searches):
    changes = ch14.fare_changes()
    short = ch14.ttl_run(300, searches, changes)
    long = ch14.ttl_run(86400, searches, changes)
    assert short[0] < long[0] and short[1] < 0.01 < 0.3 < long[1]
