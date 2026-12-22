"""Checks for the Part 0 labs F1 to F5 (written before the labs, K07-01)."""
import contextlib
import http.client
import io
import sqlite3
import time

import pytest

from labs.f01_system import transfer
from labs.f02_lifecycle import requirements as req
from labs.f03_computer import costs, races
from labs.f04_internet import exchange
from labs.f05_databases import savings


# ---- F1: trace a transfer ------------------------------------------------

def test_f1_normal_transfer_reaches_every_part():
    r = transfer.run_transfer(5000)
    assert r["outcome"] == "ok"
    assert [e["part"] for e in r["trace"]] == transfer.PARTS
    assert r["ledger_balance_change"] == 5000


def test_f1_trace_is_identical_twice():
    assert transfer.run_transfer(5000) == transfer.run_transfer(5000)


def test_f1_each_broken_part_gives_a_distinct_named_outcome():
    outcomes = {p: transfer.run_transfer(5000, failed=p)["outcome"] for p in transfer.PARTS}
    assert len(set(outcomes.values())) == len(transfer.PARTS)
    assert all(isinstance(o, str) and o and o != "ok" for o in outcomes.values())


def test_f1_failed_ledger_moves_no_money():
    assert transfer.run_transfer(5000, failed="ledger")["ledger_balance_change"] == 0


def test_f1_money_is_whole_minor_units():
    with pytest.raises(TypeError):
        transfer.run_transfer(50.5)
    with pytest.raises(ValueError):
        transfer.run_transfer(0)


def test_f1_unknown_part_is_rejected():
    with pytest.raises(ValueError):
        transfer.run_transfer(5000, failed="moon")


# ---- F2: requirements and a decision ---------------------------------------

def test_f2_five_requirements_each_with_measure_and_target():
    assert len(req.REQUIREMENTS) == 5
    for r in req.REQUIREMENTS:
        assert req.check_requirement(r) == []


@pytest.mark.parametrize("text", ["Make the system nice", "The payment page is fast", "Pay quickly"])
def test_f2_vague_wish_is_rejected(text):
    assert req.check_requirement({"id": "R0", "text": text}) != []


def test_f2_needs_a_number_and_a_verb():
    assert req.check_requirement({"id": "R0", "text": "Parents pay a fee in under 30 seconds"}) == []
    assert req.check_requirement({"id": "R0", "text": "30 seconds"}) != []
    assert req.check_requirement({"id": "R0", "text": "A parent pays quickly"}) != []


def test_f2_decision_has_two_options_plus_doing_nothing():
    assert req.check_decision(req.DECISION) == []
    d = dict(req.DECISION, options=req.DECISION["options"][:1])
    assert req.check_decision(d) != []
    no_nothing = dict(req.DECISION, options=[o for o in req.DECISION["options"] if o["name"] != "Do nothing"])
    assert req.check_decision(no_nothing) != []


# ---- F3: machine costs and a race ---------------------------------------------

def test_f3_memory_is_much_faster_than_disk_and_network():
    # Loopback never leaves the machine, so disk against network depends on the
    # machine and is not asserted; the nominal table carries the wire-network order.
    m = costs.measure(repeats=200)
    assert 0 < m["memory"]
    assert 10 * m["memory"] < m["disk"]
    assert 10 * m["memory"] < m["network"]


def test_f3_scaled_table_is_in_human_time():
    rows = dict(costs.scaled_table())
    assert rows["memory"] < rows["disk"] < rows["network"]


def test_f3_race_loses_updates_every_time():
    for _ in range(5):
        assert races.run(workers=2, increments=100, use_lock=False) < 200


def test_f3_lock_always_reaches_the_total():
    for _ in range(5):
        assert races.run(workers=2, increments=100, use_lock=True) == 200


# ---- F4: an HTTP exchange --------------------------------------------------------

@pytest.fixture()
def server():
    srv = exchange.start_server()
    yield srv
    srv.shutdown()
    srv.server_close()


def _get(srv, path):
    host, port = srv.server_address
    conn = http.client.HTTPConnection(host, port, timeout=5)
    conn.request("GET", path)
    resp = conn.getresponse()
    body = resp.read()
    conn.close()
    return resp, body


def test_f4_binds_only_to_loopback_on_a_free_port(server):
    assert server.server_address[0] == "127.0.0.1"
    assert server.server_address[1] > 0


def test_f4_ok_balance(server):
    import json
    resp, body = _get(server, "/balance/amina")
    assert resp.status == 200
    assert json.loads(body) == {"student": "amina", "balance_minor": 120000}


@pytest.mark.parametrize("path,status", [("/balance/nobody", 404), ("/nowhere", 404),
                                         ("/limited", 429), ("/down", 503)])
def test_f4_provoked_errors_give_json(server, path, status):
    import json
    resp, body = _get(server, path)
    assert resp.status == status
    assert "error" in json.loads(body)


def test_f4_429_says_when_to_retry(server):
    resp, _ = _get(server, "/limited")
    assert int(resp.getheader("Retry-After")) > 0


def test_f4_two_servers_never_clash():
    a, b = exchange.start_server(), exchange.start_server()
    try:
        assert a.server_address[1] != b.server_address[1]
    finally:
        for s in (a, b):
            s.shutdown()
            s.server_close()


def test_f4_printed_status_line_carries_the_version_the_server_sent(server):
    resp, _ = _get(server, "/balance/amina")
    assert resp.version == 11
    _, lines = exchange.exchange(server, "/balance/amina")
    assert "HTTP/1.1 200 OK" in lines


# ---- F5: savings group SQL ---------------------------------------------------------

@pytest.fixture()
def db():
    conn = savings.build()
    yield conn
    conn.close()


def test_f5_database_is_in_memory_and_fixed(db):
    assert db.execute("select count(*) from members").fetchone()[0] == 5
    assert db.execute("select count(*) from deposits").fetchone()[0] == 20


def test_f5_no_float_in_money_columns(db):
    for table in ("deposits", "accounts"):
        for name, typ in [(r[1], r[2]) for r in db.execute(f"pragma table_info({table})")]:
            if name.endswith("_minor"):
                assert typ.upper() == "INTEGER"
    assert db.execute("select count(*) from deposits where typeof(amount_minor) != 'integer'").fetchone()[0] == 0


def test_f5_six_questions_match_the_answer_key(db):
    assert len(savings.QUESTIONS) == 6
    for q in savings.QUESTIONS:
        assert db.execute(q["sql"]).fetchall() == q["answer"], q["ask"]


def test_f5_failed_transfer_rolls_back(db):
    before = savings.balances(db)
    with pytest.raises(savings.TransferError):
        savings.transfer(db, "amina", "juma", 10_000_000)   # more than she has
    assert savings.balances(db) == before


def test_f5_half_finished_transfer_leaves_both_balances_unchanged(db):
    before = savings.balances(db)
    with pytest.raises(savings.TransferError):
        savings.transfer(db, "amina", "juma", 1000, crash_after_debit=True)
    assert savings.balances(db) == before


def test_f5_good_transfer_moves_money_and_keeps_total(db):
    before = savings.balances(db)
    savings.transfer(db, "amina", "juma", 1000)
    after = savings.balances(db)
    assert after["amina"] == before["amina"] - 1000
    assert after["juma"] == before["juma"] + 1000
    assert sum(after.values()) == sum(before.values())


@pytest.mark.parametrize("amount,error", [(-1000, ValueError), (0, ValueError), (10.5, TypeError), (True, TypeError)])
def test_f5_transfer_refuses_an_amount_that_is_not_a_whole_number_above_zero(db, amount, error):
    before = savings.balances(db)
    with pytest.raises(error):
        savings.transfer(db, "amina", "juma", amount)
    assert savings.balances(db) == before


# ---- every lab prints the same text twice ---------------------------------------------

@pytest.mark.parametrize("mod", [transfer, req, costs, exchange, savings])
def test_labs_print_the_same_twice(mod):
    outs = []
    for _ in range(2):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.main([])
        outs.append(buf.getvalue())
    assert outs[0] == outs[1] and outs[0].strip()
