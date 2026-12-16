"""Checks for Chapters 15 to 17."""
import pytest

from labs.ch15_distributed_caching import sim_cache_lab as ch15
from labs.ch16_load_balancing import id_verify_lab as ch16
from labs.ch17_sql_vs_nosql import marketplace_lab as ch17


@pytest.fixture(scope="module")
def keys():
    return [ch15.h(k) for k in ch15.sim_keys(100_000)]


def test_ch15_moved_keys(keys):
    old = [f"cache-{i}" for i in range(4)]
    new = old + ["cache-4"]
    m = ch15.moved_fraction(keys, lambda k: ch15.modulo_owner(k, old), lambda k: ch15.modulo_owner(k, new))
    assert m == pytest.approx(0.80, abs=0.01)
    a, b = ch15.Ring(old, 100), ch15.Ring(new, 100)
    assert ch15.moved_fraction(keys, a.owner, b.owner) < 0.25


def test_ch15_virtual_nodes_even_the_load(keys):
    nodes = [f"cache-{i}" for i in range(5)]
    assert ch15.load_spread(keys, ch15.Ring(nodes, 1).owner, nodes) > 1.5
    assert ch15.load_spread(keys, ch15.Ring(nodes, 100).owner, nodes) < 1.15


def test_ch16_slow_server_breaks_round_robin_not_adaptive():
    rr = ch16.run("round robin", n=60_000)
    lc = ch16.run("least connections", n=60_000)
    p2 = ch16.run("power of two", n=60_000)
    assert rr["p99_ms"] > 10 * lc["p99_ms"]
    assert p2["p99_ms"] < 3 * lc["p99_ms"]


def test_ch17_rename_and_crash():
    coops, farmers, listings = ch17.generate()
    sql, doc = ch17.relational(coops, farmers, listings), ch17.documents(coops, farmers, listings)
    assert ch17.listing_page_sql(sql, 1234) == ch17.listing_page_doc(doc, 1234)
    assert ch17.rename_sql(sql, 7, "New") == 1
    assert ch17.rename_docs(doc, 7, "New") == (200, 200)
    doc = ch17.documents(coops, farmers, listings)
    ch17.rename_docs(doc, 7, "New", crash_after=80)
    assert dict(ch17.names_seen(doc, 7)) == {"Cooperative 07": 120, "New": 80}


def test_ch16_stale_counts_cause_herding():
    from solutions.ch16_load_balancing.stale_counts import run_stale
    _, p99_stale = run_stale(0.050, n=60_000)
    p2 = ch16.run("power of two", n=60_000)
    assert p99_stale > 3 * p2["p99_ms"]
