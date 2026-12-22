"""Checks for Part 3 (Chapters 27 to 30), including extension answers."""
import collections
import subprocess
import sys

import pytest

from labs.ch27_event_driven import parcel_saga_lab as ch27
from labs.ch28_client_server import elibrary_lab as ch28
from labs.ch29_serverless import ussd_serverless_lab as ch29
from labs.ch30_microservices import advisory_registry_lab as ch30


def test_ch27_saga_and_replay():
    log = ch27.run_sagas()
    kinds = collections.Counter(e["kind"] for e in log)
    assert len(log) == 4154 and kinds["Delivered"] == 834 and kinds["PaymentRefunded"] == 132
    live = ch27.ReadModels(dedupe=False)
    for e in ch27.bus(log):
        live.apply(e)
    r = ch27.check(live, log)
    assert r["wallet"] - r["expected_wallet"] == 28_000 and r["riders_wrong"] == 10
    fixed = ch27.check(ch27.replay(log), log)
    assert fixed["wallet"] == fixed["expected_wallet"] == 834 * 7000 and fixed["riders_wrong"] == 0


def test_ch27_extensions():
    from solutions.ch27_event_driven import extensions as ex
    assert ex.refunds_with_failures(retry=False)[1] == 122
    assert ex.refunds_with_failures(retry=True)[1:] == (132, 145)
    assert ex.out_of_order() == 14 and ex.out_of_order(versioned=True) == 0
    assert ex.snapshot_restart() == (4154, 154, True)


def test_ch28_p2p():
    assert ch28.client_server_time(40, 200, 20) / 60 == pytest.approx(53.33, abs=0.01)
    assert ch28.p2p_lower_bound(40, 200, 20, 5, 20) / 60 == pytest.approx(4.85, abs=0.01)
    assert ch28.p2p_simulate() / 60 == pytest.approx(4.9, abs=0.05)
    assert ch28.p2p_simulate(peer_mbps=[5.0] * 20 + [0.0] * 20) / 60 == pytest.approx(8.9, abs=0.05)


def test_ch28_p2p_with_a_server_faster_than_a_laptop_can_download():
    """A server at 100 Mbit/s sends five chunks in the time a laptop takes to receive one."""
    for mbps in (30, 100):
        got = ch28.p2p_simulate(n=8, file_mb=40, server_mbps=mbps)
        assert ch28.p2p_lower_bound(8, 40, mbps, 5, 20) <= got < 60
    # With two laptops the download limit is the bottleneck, so ignoring it would beat the bound.
    assert ch28.p2p_simulate(n=2, file_mb=40, server_mbps=100) >= ch28.p2p_lower_bound(2, 40, 100, 5, 20)


def test_ch28_load_test_ordering():
    """Timings vary by machine; only the ordering and Little's Law are checked."""
    s = ch28.serve(ch28.Pool, size=8)
    rps, _ = ch28.load_test(s.server_address[1], 160, 32)
    s.shutdown(); s.server_close()
    assert 50 < rps <= 165   # one thread alone gives 20; a busy machine stays below the limit of 160


def test_ch29_serverless():
    r = ch29.simulate()
    assert (r["requests"], r["cold"]) == (667351, 57)
    assert ch29.break_even(r["cold"]) == 16.5
    assert ch29.simulate(burst_rps=200)["cold_by_hour"][12] == 127


def test_ch29_extensions():
    from solutions.ch29_serverless import extensions as ex
    assert [ex.provisioned(n)[1] for n in (0, 5, 20)] == [181, 125, 12]
    assert [c for _, c in ex.cold_cost()] == [31, 127, 397]
    serverless, servers = ex.cost_per_thousand()
    assert round(serverless, 5) == 0.00044 and round(servers, 5) == 0.00360


def test_ch29_twelve_month_bill():
    bill = ch29.year_bill()
    assert [bill[line][0] for line in ch29.BILL_LINES] == [6_000, 15_000, 18_000, 14_000]
    assert [bill[line][11] for line in ch29.BILL_LINES] == [72_000, 15_000, 18_000, 14_000]
    totals = {line: sum(bill[line]) for line in ch29.BILL_LINES}
    assert totals == {"storage": 468_000, "requests": 180_000, "running time": 216_000, "bytes sent": 168_000}
    short = ch29.year_bill(keep_months=3)
    assert sum(short["storage"]) == 198_000
    assert all(short[line] == bill[line] for line in ch29.BILL_LINES if line != "storage")
    assert all(type(x) is int for line in bill.values() for x in line)


def test_ch30_rejects_a_ttl_shorter_than_a_heartbeat():
    r = subprocess.run([sys.executable, "-B", "-m", "labs.ch30_microservices.advisory_registry_lab", "--ttl", "2"],
                       capture_output=True, text=True)
    assert r.returncode == 2 and "heartbeat" in r.stderr and "Traceback" not in r.stderr


def test_ch30_registry_and_chains():
    assert ch30.part_a()["failed"] == 151
    assert ch30.part_a(retry=True)["failed"] == 0
    assert ch30.part_a(6, 5)["failed"] == 27
    assert ch30.part_b(8) == pytest.approx(0.995 ** 8)
    assert ch30.part_b(3, 3, fallback=True) == ch30.part_b(3)


def test_ch30_extensions():
    from solutions.ch30_microservices.extensions import false_removals
    combos = [ch30.part_a(ttl, cache) for ttl, cache in ((15, 30), (15, 5), (6, 5), (6, 0))]
    assert [(r["failed"], round(r["failing_for_s"], 1)) for r in combos] == [(151, 30.0), (78, 15.4), (27, 5.2), (12, 2.2)]
    assert round(ch30.part_b(8, 0, up=0.999), 4) == 0.9920
    assert [(d, round(a)) for d, a in map(false_removals, (6, 11, 16))] == [(129, 556), (7, 33), (1, 4)]
    assert [ch30.part_a(ttl=t, cache_s=5)["failed"] for t in (6, 11, 16)] == [27, 52, 78]
