"""Checks for Chapters 21 to 23."""
import pytest

from labs.ch21_sharding import claims_shard_lab as ch21
from labs.ch22_indexing import plates_index_lab as ch22
from labs.ch23_proxy import results_proxy_lab as ch23


def test_ch21_hash_is_even_district_is_skewed():
    rows = ch21.run()
    assert rows["hash of member"]["data_spread"] < 1.05
    assert rows["by district"]["data_spread"] == pytest.approx(3.59, abs=0.01)
    assert rows["hash of member"]["district_report_shards"] == 8
    assert ch21.run(outbreak="Kampala")["by district"]["outbreak_spread"] == pytest.approx(6.66, abs=0.01)


def test_ch21_extension_answers():
    from solutions.ch21_sharding import extensions as ex
    pm = ex.packed_map()
    assert ex.spreads(lambda m, d: pm[d])[0] == pytest.approx(2.01, abs=0.01)
    assert ex.spreads(ex.compound_place()) == pytest.approx((1.21, 3.20), abs=0.01)
    assert ex.scatter_gather_p99(8)[0] > 1.8 * ex.scatter_gather_p99(1)[0]


@pytest.fixture(scope="module")
def keys():
    return ch22.plates()


def test_ch22_btree_height_and_lookups(keys):
    for order, height in ((4, 10), (64, 4), (256, 3), (1000, 2)):
        t = ch22.BTree(keys, order)
        assert t.height == height
        assert t.lookup(keys[123_456]) == (True, height)
    assert not ch22.BTree(keys, 64).lookup("UAA 000A0")[0]


def test_ch22_plans(keys):
    db = ch22.register(keys[:20_000])
    plans = {name: ch22.plan(db, sql) for name, sql in ch22.QUERIES}
    assert plans["one plate"].startswith("SEARCH")
    assert plans["plates starting UAB"].startswith("SEARCH")
    assert plans["plates ending 123C"].startswith("SCAN")
    assert plans["lower(plate) = ..."].startswith("SCAN")
    assert plans["make only"].startswith("SCAN")


def test_ch22_range_read(keys):
    from solutions.ch22_indexing.extensions import range_reads
    assert range_reads(ch22.BTree(keys, 64), "UAB", "UAC") == (1495, 27)


def test_ch23_proxy_caches_only_public_pages():
    sent, hits, wrong, xff = ch23.part_a()
    assert (hits["my-results"], hits["pass-list"], hits["logo.png"]) == (324, 48, 1)
    assert wrong == 0 and xff == "127.0.0.1"


def test_ch23_ignoring_cache_control_leaks_results():
    _, hits, wrong, _ = ch23.part_a(ignore_cache_control=True)
    assert wrong == 318 and hits["my-results"] == 5


def test_ch23_coalescing():
    # a slow origin, so that all 16 requests arrive before the first answer is cached, even on a busy machine
    assert ch23.part_b(coalesce=True, delay=2.0)[0] == 1
    assert ch23.part_b(coalesce=False, delay=2.0)[0] == 16


def test_ch23_extension_answers():
    from solutions.ch23_proxy import extensions as ex
    _, hits, wrong = ex.ex5()
    assert wrong == 0 and hits["my-results"] == 255
    assert ex.ex6()[1]["pass-list"] == 99
    assert ex.ex7() == {"plain proxy": 0, "stale-if-error proxy": 12}
