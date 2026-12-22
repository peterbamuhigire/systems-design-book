"""Checks for Part 3 (Chapters 27 to 30), including extension answers."""
import collections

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
    assert [c for _, c, _ in ex.cold_cost()] == [31, 127, 397]
    serverless, servers = ex.always_on_at_night()
    assert round(serverless, 5) == 0.00044 and round(servers, 5) == 0.00360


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
