"""Checks for Chapters 1 and 3 to 11. Each test mirrors a 'Check your work'
item or a 'Results to expect' figure in the book."""
import copy
import math
import os
import tempfile

import pytest

# Chapter 1 -----------------------------------------------------------------------
from labs.ch01_scalability import usl_lab as ch1


def test_ch01_fit_recovers_true_parameters():
    ns = [1, 2, 4, 8, 16, 24, 32, 48, 64]
    _, sigma, kappa = ch1.fit_usl(ns, ch1.load_test(ns))
    assert sigma == pytest.approx(0.05, abs=0.01)
    assert kappa == pytest.approx(0.001, abs=0.0002)


def test_ch01_throughput_falls_past_peak():
    assert ch1.usl(64, 1000, 0.05, 0.001) < ch1.usl(32, 1000, 0.05, 0.001)
    assert ch1.peak_workers(0.05, 0.001) == pytest.approx(math.sqrt(950), rel=1e-9)


def test_ch01_bottleneck_ends_at_database():
    history, outcome = ch1.scale_out(copy.deepcopy(ch1.TIERS), 3000)
    assert outcome == "stuck: db cannot scale out"
    assert history[-1][1] == "db"


# Chapter 3 -----------------------------------------------------------------------
from labs.ch03_cap_theorem import cap_lab as ch3


def test_ch03_cp_refuses_minority_and_never_lies():
    s = ch3.run("CP")
    assert (s["writes_rejected"], s["reads_rejected"]) == (100, 100)
    assert s["stale_reads"] == 0 and s["acked_writes_lost_at_heal"] == 0


def test_ch03_loss_is_counted_from_the_writes_not_assumed():
    # A takes 5 writes while cut off, C takes 2, and A writes last: C's 2 are lost.
    c = ch3.Cluster("AP")
    c.write("A", "before")
    c.partition("A", "BC")
    for via in "AACCAAA":
        c.write(via, f"via {via}")
    c.heal()
    assert c.stats["acked_writes_lost_at_heal"] == 2
    assert {n.value for n in c.nodes.values()} == {"via A"}


def test_ch03_a_second_partition_counts_only_its_own_losses():
    c = ch3.Cluster("AP")
    c.partition("A", "BC")
    c.write("A", "lost")
    c.write("C", "kept")
    c.write("C", "kept 2")
    c.heal()
    c.partition("A", "BC")
    c.write("A", "last")
    c.heal()
    assert c.stats["acked_writes_lost_at_heal"] == 1


def test_ch03_cp_heal_copies_the_missed_writes_and_loses_none():
    c = ch3.Cluster("CP")
    c.partition("A", "BC")
    c.write("A", "refused")
    c.write("C", "kept")
    c.heal()
    assert c.stats["acked_writes_lost_at_heal"] == 0
    assert {n.value for n in c.nodes.values()} == {"kept"}


def test_ch03_ap_answers_everything_and_loses_writes():
    s = ch3.run("AP")
    assert s["writes_rejected"] == 0 and s["reads_rejected"] == 0
    assert s["stale_reads"] == 200
    assert s["acked_writes_lost_at_heal"] == 100


# Chapter 4 -----------------------------------------------------------------------
from labs.ch04_acid_transactions import acid_lab as ch4


@pytest.fixture
def bank():
    path = os.path.join(tempfile.mkdtemp(), "bank.db")
    ch4.new_bank(path)
    return path


def test_ch04_crash_without_transaction_destroys_money(bank):
    ch4.transfer(bank, 30, use_transaction=False, crash_midway=True)
    assert ch4.total(bank) == 170


def test_ch04_crash_with_transaction_rolls_back(bank):
    ch4.transfer(bank, 30, use_transaction=True, crash_midway=True)
    assert ch4.balances(bank) == {"savings": 100, "loan": 100}


def test_ch04_lost_update_without_transaction(bank):
    _, savings = ch4.interleave(bank, None)
    assert savings == 110


@pytest.mark.parametrize("begin", ["BEGIN", "BEGIN IMMEDIATE"])
def test_ch04_transactions_prevent_lost_update(bank, begin):
    log, savings = ch4.interleave(bank, begin)
    assert savings == 120
    assert any(result == "database is locked" for _, result in log)


def test_ch04_atomic_update(bank):
    ch4.atomic_deposits(bank)
    assert ch4.balances(bank)["savings"] == 120


# Chapter 5 -----------------------------------------------------------------------
from labs.ch05_rate_limiting import rate_limit_lab as ch5


def test_ch05_only_fixed_window_doubles_the_limit():
    r = ch5.race(ch5.boundary_burst())
    assert r["FixedWindow"]["worst_1s"] == 20
    assert r["SlidingLog"]["worst_1s"] == 10
    for name in ("SlidingWindowCounter", "TokenBucket"):
        assert r[name]["worst_1s"] <= 11
    assert r["LeakyBucket"]["worst_1s"] == 10


def test_ch05_steady_traffic_all_accepted():
    r = ch5.race(ch5.boundary_burst())
    for name, v in r.items():
        assert v["accepted"] - v["burst_accepted"] == 40, name


# Chapter 6 -----------------------------------------------------------------------
from labs.ch06_api_design import api_lab as ch6


@pytest.fixture(scope="module")
def api():
    server, base = ch6.start_server()
    yield base
    server.shutdown()


def test_ch06_retry_with_same_key_debits_once(api):
    ch6.reset()
    s1, b1, _ = ch6.call("POST", api + "/payments", {"amount_ugx": 50000}, {"Idempotency-Key": "t-1"})
    s2, b2, h2 = ch6.call("POST", api + "/payments", {"amount_ugx": 50000}, {"Idempotency-Key": "t-1"})
    assert (s1, s2) == (201, 201) and b1 == b2
    assert h2.get("Idempotent-Replayed") == "true"
    assert ch6.CHARGES["count"] == 1


def test_ch06_key_reuse_with_new_body_is_rejected(api):
    ch6.reset()
    ch6.call("POST", api + "/payments", {"amount_ugx": 50000}, {"Idempotency-Key": "t-2"})
    s, _, _ = ch6.call("POST", api + "/payments", {"amount_ugx": 90000}, {"Idempotency-Key": "t-2"})
    assert s == 422


@pytest.mark.parametrize("body", [
    {"amount_ugx": 50000.9}, {"amount_ugx": "50000"}, {"amount_ugx": True},
    {"amount_ugx": None}, {"amount_ugx": 0}, {"amount_ugx": -5}, {}, [50000]])
def test_ch06_amount_that_is_not_a_whole_positive_number_is_refused(api, body):
    ch6.reset()
    s, _, _ = ch6.call("POST", api + "/payments", body, {"Idempotency-Key": "t-3"})
    assert s == 422 and ch6.CHARGES["count"] == 0


def test_ch06_cursor_paging_is_stable_under_inserts(api):
    ch6.reset()
    for i in range(25):
        ch6.call("POST", api + "/payments", {"amount_ugx": 5000}, {"Idempotency-Key": f"s-{i}"})
    _, page1, _ = ch6.call("GET", api + "/payments?limit=10")
    for i in range(3):
        ch6.call("POST", api + "/payments", {"amount_ugx": 5000}, {"Idempotency-Key": f"n-{i}"})
    _, page2, _ = ch6.call("GET", f"{api}/payments?limit=10&cursor={page1['next_cursor']}")
    _, off2, _ = ch6.call("GET", api + "/payments?limit=10&offset=10")
    ids1 = {p["id"] for p in page1["items"]}
    assert not ids1 & {p["id"] for p in page2["items"]}
    assert len(ids1 & {p["id"] for p in off2["items"]}) == 3


# Chapter 7 -----------------------------------------------------------------------
from labs.ch07_consistency import consistency_lab as ch7


@pytest.mark.parametrize("r,w", [(2, 2), (1, 3), (3, 1)])
def test_ch07_overlapping_quorums_never_stale(r, w):
    stale, _ = ch7.experiment(r, w, n_reads=5_000)
    assert stale == 0


def test_ch07_single_replica_reads_are_often_stale():
    stale, _ = ch7.experiment(1, 1, n_reads=5_000)
    assert stale > 0.4


def test_ch07_gossip_close_to_formula():
    n = 10_000
    mean = sum(ch7.gossip_rounds(n, s) for s in range(10)) / 10
    assert 21 <= mean <= 26
    assert mean == pytest.approx(math.log2(n) + math.log(n), rel=0.15)


# Chapter 8 -----------------------------------------------------------------------
from labs.ch08_distributed_tracing import tracing_lab as ch8


def test_ch08_critical_path_and_self_times():
    root = ch8.token_purchase_trace()
    path = ch8.critical_path(root)
    assert [s.name for s in path] == [
        "gateway POST /tokens", "meter.lookup", "redis GET meter:42", "postgres SELECT meter",
        "tariff.quote", "subsidy.lookup", "payment.collect", "fraud.score",
        "mobile_money.debit"]
    assert "auth.verify_token" not in {s.name for s in path}
    assert [s.self_time() for s in path] == [15, 6, 3, 45, 12, 46, 10, 36, 238]
    assert max(path, key=lambda s: s.self_time()).name == "mobile_money.debit"


def test_ch08_tail_sampling_keeps_all_errors():
    traces = ch8.make_traces()
    lat = sorted(t["latency"] for t in traces)
    p99 = lat[int(0.99 * len(lat))]
    errors = sum(t["error"] for t in traces)
    tail = ch8.tail_sample(traces, p99, 0.01)
    head = ch8.head_sample(traces, 0.01)
    assert sum(t["error"] for t in tail) == errors
    assert sum(t["error"] for t in head) < errors / 10
    assert len(tail) < 3 * len(head)


# Chapter 9 -----------------------------------------------------------------------
from labs.ch09_sync_vs_async import outage_lab as ch9


def test_ch09_sync_fails_orders_queue_does_not():
    assert ch9.synchronous()["bookings_failed"] == 600
    a = ch9.asynchronous()
    assert a["bookings_failed"] == 0 and a["sms_dropped"] == 0
    assert a["max_queue_depth"] == 600


def test_ch09_drain_time_matches_formula():
    expected = ch9.BOOKING_RATE * (ch9.OUTAGE[1] - ch9.OUTAGE[0]) / (
        ch9.SMS_CAPACITY - ch9.BOOKING_RATE)
    assert ch9.asynchronous()["back_to_normal_s_after_outage"] == pytest.approx(expected, abs=2)


def test_ch09_bounded_queue_drops():
    a = ch9.asynchronous(300)
    assert a["max_queue_depth"] == 300 and a["sms_dropped"] == 302


# Chapter 10 ----------------------------------------------------------------------
from labs.ch10_batch_vs_stream import watermark_lab as ch10


def test_ch10_more_lateness_fewer_drops_more_delay():
    events = ch10.make_events()
    scores = [ch10.score(events, L) for L in (0, 5, 30, 120)]
    drops = [s["dropped"] for s in scores]
    delays = [s["median_delay"] for s in scores]
    assert drops == sorted(drops, reverse=True)
    assert delays == sorted(delays)
    assert scores[0]["dropped"] == pytest.approx(0.10, abs=0.01)


def test_ch10_delay_tracks_lateness():
    events = ch10.make_events()
    for L in (5, 30):
        assert ch10.score(events, L)["median_delay"] == pytest.approx(L, abs=1.0)


# Chapter 11 ----------------------------------------------------------------------
from labs.ch11_fault_tolerance import retry_lab as ch11


def test_ch11_immediate_retries_quadruple_load():
    assert ch11.simulate("immediate")["peak_load_per_s"] == 4 * ch11.NEW_RATE


def test_ch11_backoff_and_jitter_save_requests():
    none = ch11.simulate("none")["requests_lost"]
    backoff = ch11.simulate("backoff")["requests_lost"]
    jitter = ch11.simulate("backoff+jitter")["requests_lost"]
    assert jitter < backoff < none


def test_ch11_breaker_protects_dependency_and_recovers():
    r = ch11.simulate("breaker")
    assert r["calls_during_outage"] < 60
    assert r["recovery_s"] is not None and r["recovery_s"] <= 3


def test_ch11_jitter_flattens_synchronised_retry_waves():
    plain = ch11.simulate("backoff", burst_at=10.0, burst_size=300)["load_per_tick"]
    jitter = ch11.simulate("backoff+jitter", burst_at=10.0, burst_size=300)["load_per_tick"]
    assert max(plain[101:]) > 300
    assert max(jitter[101:]) < 100


def test_ch11_shared_failure_caps_redundancy():
    assert ch11.availability(3) > 0.9999
    assert ch11.availability(3, p_shared=0.005) < 0.996


def test_ch06_race_result_does_not_depend_on_how_fast_the_clients_arrive(monkeypatch):
    import itertools
    import time
    from labs.ch06_api_design import api_lab
    order, real_call = itertools.count(), api_lab.call

    def late_call(*args, **kwargs):
        time.sleep(0.15 * (next(order) % 4))      # a busy machine: clients arrive over 450 ms
        return real_call(*args, **kwargs)

    monkeypatch.setattr(api_lab, "call", late_call)
    assert api_lab.race(4) == {"with the lock": 1, "check, then charge": 4}
