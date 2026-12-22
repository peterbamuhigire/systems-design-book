"""Checks for Chapters 24 to 26, including their extension answers."""
import pytest

from labs.ch24_websockets import auction_ws_lab as ch24
from labs.ch25_api_gateway import eservices_gateway_lab as ch25
from labs.ch26_message_queues import reminder_queue_lab as ch26


def test_ch24_rfc_examples():
    assert ch24.accept_key("dGhlIHNhbXBsZSBub25jZQ==") == "s3pPLMBiTxaQ9kYGzzhZRbK+xOo="
    assert ch24.encode_frame(b"Hello") == bytes.fromhex("810548656c6c6f")
    assert len(ch24.encode_frame(b"x" * 200)) == 2 + 2 + 200
    assert len(ch24.encode_frame(b"x" * 70000)) == 2 + 8 + 70000


def test_ch24_live_push():
    ok, counts, size = ch24.live_demo()
    assert all(ok) and counts == [20] * 5 and size == 30


def test_ch24_polling_vs_push():
    sp, ws = ch24.simulate("short polling"), ch24.simulate("WebSocket")
    assert sp["requests"] == 150_000 and ws["requests"] == 500
    assert sp["lag_p50"] == pytest.approx(1.00, abs=0.01) and ws["lag_p99"] < 0.07


def test_ch24_extensions():
    from solutions.ch24_websockets import extensions as ex
    assert ex.resume(buffer=0) == (8634, 52000)
    assert ex.resume(buffer=10)[0] == 266
    n, _ = ex.slow_client()
    assert n > 100                               # varies with kernel buffers


def test_ch25_pipeline():
    status, served, ids = ch25.gateway(ch25.morning())
    assert (status[200], status[401], status[429], status[404]) == (5987, 200, 2706, 107)
    assert len(set(ids)) == 9000
    assert ch25.verify(ch25.sign("client-01")) == "client-01"
    assert ch25.verify("client-01.0000000000000000") is None


def test_ch25_dashboard_and_bulkheads():
    assert ch25.dashboard("parallel", 300)[2] == pytest.approx(0.1381, abs=0.0001)
    shared = ch25.bulkhead(None)
    split = ch25.bulkhead(20)
    assert min(shared.values()) > 0.7
    assert split["permits"] == 0 and split["business registration"] == 0
    assert ch25.bulkhead(20, slow_ms=500)["land search"] == pytest.approx(0.265, abs=0.001)


def test_ch25_extensions():
    from solutions.ch25_api_gateway import extensions as ex
    assert ex.per_service_timeouts()[3] == pytest.approx(0.0303, abs=0.0001)
    assert ex.rotation(False)[0] == 812 and ex.rotation(True)[0] == 0
    assert ex.two_instances() == (309, 618)


def test_ch26_queue():
    r = ch26.run()
    assert (r["reminders_sent"], r["dead_lettered"], r["duplicates"]) == (1994, 6, 12)
    assert ch26.run(visibility=120)["duplicates"] == 0
    assert ch26.run(dedupe=True)["sms_sent"] == 1994
    assert ch26.run(max_receives=None)["drained_min"] is None


def test_ch26_extensions():
    both = ch26.run(workers=20, heartbeat=True)          # Table 26.3: the two choices together
    assert (both["duplicates"], both["reminders_sent"]) == (0, 1994)
    assert both["drained_min"] == pytest.approx(8.1, abs=0.05)
    assert ch26.run(heartbeat=True)["duplicates"] == 0
    assert ch26.run(workers=19)["drained_min"] <= 10 < ch26.run(workers=18)["drained_min"]
    assert ch26.run(visibility=300, crash_rate=0.10)["drained_min"] == pytest.approx(25.9, abs=0.05)
