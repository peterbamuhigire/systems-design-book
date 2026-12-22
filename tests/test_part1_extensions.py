"""Answer-key checks for Part 1 'Extend the lab' exercises (review cycle 4).
Each test pins the measured result quoted in the chapter's ANSWERS.md."""
import pytest

from solutions.ch01_scalability import extensions as e1
from solutions.ch03_cap_theorem import extensions as e3
from solutions.ch04_acid_transactions import extensions as e4
from solutions.ch05_rate_limiting import extensions as e5
from solutions.ch06_api_design import extensions as e6
from solutions.ch07_consistency import extensions as e7
from solutions.ch08_distributed_tracing import extensions as e8
from solutions.ch09_sync_vs_async import extensions as e9
from solutions.ch10_batch_vs_stream import extensions as e10
from solutions.ch11_fault_tolerance import extensions as e11
from labs.ch10_batch_vs_stream import watermark_lab


def test_ch01():
    rows, _ = e1.gap_table()
    gaps = dict(rows)
    assert gaps[24] == pytest.approx(0.204, abs=0.001)
    assert next(n for n, g in rows if g > 0.20) == 24
    tiers, (caps, _), outcome = e1.with_cache()
    assert tiers["app"]["instances"] == 42 and outcome.startswith("stuck")
    assert e1.cheapest()[:4] == (2010, 3, 8, 1)


def test_ch03():
    assert e3.siblings_run()[0] == 1
    merged, lost, back = e3.set_union_run()
    assert not lost and back == {"market"}
    assert e3.read_your_writes("AP") == (True, "mine")
    assert e3.read_your_writes("CP") == (False, None)


def test_ch04():
    err, res = e4.check_constraint()
    assert "CHECK constraint failed" in err and res == {"savings": 100, "loan": 100}
    assert e4.deposits(True)[1] == 0
    assert e4.deposits(False)[1] > 0           # how many varies by run
    log, left = e4.write_skew()
    assert left == 1 and any("database is locked" in line for line in log)


def test_ch05():
    assert e5.shared_fixed_window(False) == 30
    assert e5.shared_fixed_window(True) == 10
    assert e5.per_client() == {"A": (39, 150), "B": (15, 15), "C": (15, 15)}
    ng, nb, same, wg, wb = e5.gcra_vs_bucket()
    assert (ng, nb, wg, wb) == (51, 51, 11, 11)


def test_ch06():
    assert e6.expiry() == ("replayed", "charged", 2)
    assert e6.crash_run(False)[2] == 2 and e6.crash_run(True)[2] == 1
    assert e6.cursor_paging(False) == (24, 1)
    assert e6.cursor_paging(True) == (25, 0)


def test_ch07():
    assert e7.read_repair(0.0) == pytest.approx(0.5510, abs=0.0005)
    assert e7.read_repair(0.5) == pytest.approx(0.2850, abs=0.0005)
    r, mean, three = e7.read_your_writes()
    assert r == pytest.approx(0.668, abs=0.001) and mean == pytest.approx(2.00, abs=0.005)
    assert sum(e7.push_pull_rounds(1000, s) for s in range(20)) / 20 == pytest.approx(9.1, abs=0.05)


def test_ch08():
    names = [s.name for s in e8.top_self_time(e8.decoy_trace())]
    assert "report.render" not in names
    roots = e8.from_otel(e8.to_otel(e8.lab.token_purchase_trace()), drop="payment.collect")
    assert len(roots) == 3
    base, extra, breach = e8.slow_endpoint_rule(window=1000)
    assert (base, extra) == (278, 524) and set(breach) == {"tariff.quote"}
    assert len(e8.slow_endpoint_rule(window=200)[2]) == 3


def test_ch09():
    assert e9.run(crash_rate=0.01)["duplicates"] == 13
    assert e9.run(crash_rate=0.01, dedupe=True)["duplicates"] == 0
    assert e9.queue_needed()[0] == 653
    blocked = e9.run(bad_share=0.001)
    dlq = e9.run(bad_share=0.001, dlq_after=3)
    assert blocked["left_in_queue"] == 1132 and dlq["sms_sent"] == 1799


def test_ch10():
    ev = watermark_lab.make_events()
    assert e10.sliding_memberships(ev)[6] == 5515
    assert (e10.sessions(ev), e10.sessions(ev, arrival_order=True)) == (1410, 1446)
    dropped, delay = e10.per_source(ev, 5)
    assert dropped == pytest.approx(0.0042, abs=0.0001) and delay == pytest.approx(50.3, abs=0.05)


def test_ch11():
    capped = e11.simulate("backoff+jitter", budget=0.10)
    assert (capped["peak"], capped["lost"]) == (88, 238)
    assert e11.simulate("breaker", fallback=0.70)["lost"] == 114
    assert sum(e11.metastable(False)[50:60]) == 800
    assert sum(e11.metastable(True)[25:60]) == 0


def test_ch06_race_and_deletes():
    from labs.ch06_api_design import api_lab as lab
    r = lab.race(20)
    assert r["with the lock"] == 1
    assert 1 < r["check, then charge"] <= 20   # 20 on a quiet machine, fewer on a busy one
    server, base = lab.start_server()
    try:
        assert lab.paging(base, "offset", "delete", 3) == (22, 0, [13, 14, 15])
        assert lab.paging(base, "cursor", "delete", 3) == (25, 0, [])
        assert lab.paging(base, "offset", "add", 3) == (28, 3, [])
    finally:
        server.shutdown()


def test_ch12_extension_plans():
    from labs.ch12_databases import registry_lab as lab
    from solutions.ch12_databases import extensions as ex
    rows = lab.make_parcels(20_000)
    (p0, _), (p1, _) = ex.count_by_district(rows)
    assert (p0, p1) == ("SCAN parcels", "SEARCH parcels USING COVERING INDEX idx_d (district=?)")
    (p0, _), (p1, _) = ex.covering_report(rows)
    assert (p0, p1) == ("SCAN parcels / USE TEMP B-TREE FOR GROUP BY", "SCAN parcels USING COVERING INDEX idx_cov")
    assert [n for n, _ in ex.insert_cost(rows, 1000)] == [0, 1, 3]


def test_ch06_serve_mode_answers_requests():
    import json
    import re
    import subprocess
    import sys
    import urllib.request
    p = subprocess.Popen([sys.executable, "-m", "labs.ch06_api_design.api_lab", "--serve"],
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    try:
        url = re.search(r"http://127\.0\.0\.1:\d+", p.stdout.readline()).group(0)
        req = urllib.request.Request(url + "/payments", data=json.dumps({"amount_ugx": 50000}).encode(),
                                     method="POST", headers={"Idempotency-Key": "k-1"})
        with urllib.request.urlopen(req) as r:
            assert r.status == 201 and json.loads(r.read())["id"] == 1
    finally:
        p.communicate("\n", timeout=30)
    assert p.returncode == 0
