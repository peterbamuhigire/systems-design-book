"""Answer-key checks for Part 2 'Extend the lab' exercises (review cycle 3).
Each test pins the measured result quoted in the chapter's ANSWERS.md."""
import pytest

from labs.ch14_caching import fare_cache_lab as fares
from solutions.ch13_scaling.cooldown import autoscale_actions
from solutions.ch14_caching import extensions as ch14
from solutions.ch15_distributed_caching.hot_keys import hot_key_shares
from solutions.ch16_load_balancing import extensions as ch16


def test_ch13_cooldown_changes_nothing_on_smooth_load():
    a, b = autoscale_actions(cooldown_min=0), autoscale_actions(cooldown_min=15)
    assert a["actions"] == b["actions"] == 22
    assert round(a["cost"]) == round(b["cost"]) == 194


def test_ch14_invalidation_costs_few_hits():
    hit = ch14.invalidation_run(fares.zipf_lookups(200_000), fares.fare_changes())
    assert hit == pytest.approx(0.719, abs=0.001)


def test_ch14_the_cache_the_record_chooses():
    """Table 14.4: 100 entries, LFU and a 5-minute TTL, measured together."""
    look, changes = fares.zipf_lookups(200_000), fares.fare_changes()
    hit, stale = ch14.lfu_ttl_run(300, look, changes)
    assert (hit, stale) == pytest.approx((0.540, 0.0033), abs=0.0005)
    # A TTL longer than the day never expires anything, so it must equal plain LFU.
    assert ch14.lfu_ttl_run(10**9, look, changes)[0] == fares.simulate("LFU", look, 100)


def test_ch14_lfu_recovers_slower_than_lru_after_shift():
    s = ch14.shifted()
    lru, lfu = ch14.windowed_hits("LRU", s), ch14.windowed_hits("LFU", s)
    assert min(lru[10:15]) > 0.45            # LRU barely notices the shift
    assert lfu[10] < 0.35 < lfu[9]           # LFU drops hard, then climbs back


def test_ch14_slru_resists_scans():
    look = fares.zipf_lookups(200_000)
    scanned = fares.with_scans(look)
    assert ch14.slru(scanned) > fares.simulate("LRU", scanned, 100) + 0.08


def test_ch15_hot_keys_spread_unless_few():
    _, ks, ls, _ = hot_key_shares()
    assert abs(ls - ks) < 0.01               # 1,000 hot keys spread like the rest
    _, ks, ls, _ = hot_key_shares(n_hot=10)
    assert ls > ks + 0.08                    # 10 hot keys overload their owner


def test_ch16_extension_results():
    assert ch16.simulate(ch16.weighted_rr, recover_at=60_000)[1] > ch16.simulate(ch16.least, recover_at=60_000)[1]
    lc1, lc3 = ch16.simulate(ch16.least)[1], ch16.simulate(ch16.least, balancers=3)[1]
    p1, p3 = ch16.simulate(ch16.p2c)[1], ch16.simulate(ch16.p2c, balancers=3)[1]
    assert lc3 < p3 and (p3 / p1) < (lc3 / lc1)
    rr, ej = ch16.simulate(ch16.plain_rr)[1], ch16.simulate(ch16.rr_with_ejection)[1]
    assert ej < rr / 4 and ej > 100 * lc1    # helps a lot, still far behind least connections


def test_ch19_arrivals_run_until_the_crash():
    from labs.ch19_data_replication import sacco_log_lab as lab
    r = lab.run("async", crash_at=90)
    assert r["transactions"] > 4000 and r["acknowledged_lost"] > 0


def test_ch17_row_keys():
    from solutions.ch17_sql_vs_nosql import row_keys
    for places, per_day, month in ((400, 96, 2880), (60, 24, 720)):
        total, r = row_keys.count(places, per_day)
        assert total == places * month
        assert r["place first"] == {"one place, all days": (month, 1), "all places, last slot": (places, places)}
        assert r["time first"] == {"one place, all days": (month, month), "all places, last slot": (places, 1)}
