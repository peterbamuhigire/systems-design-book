"""Checks for Part 4 (Chapters 31 to 34), including extension answers."""
import subprocess
import sys

import pytest

from labs.ch31_taxi_park import taxi_park_lab as ch31
from labs.ch32_savings_splitter import splitter_lab as ch32
from labs.ch33_chess_validator import chess_lab as ch33
from labs.ch34_distributed_log import momo_log_lab as ch34


def test_ch31_strategies_and_locks():
    away_ff, _ = ch31.day(ch31.FirstFit)
    away_bf, _ = ch31.day(ch31.BestFit)
    assert (away_ff["bus"], away_ff["minibus"]) == (24, 22)
    assert (away_bf["bus"], away_bf["minibus"]) == (4, 0)
    assert ch31.gate_race(True) == (24, 24)
    vehicles, bays = ch31.gate_race(False)
    assert vehicles == 24 and bays < 24


def test_ch31_extensions():
    from solutions.ch31_taxi_park import extensions as ex
    away, _ = ch31.day(ex.ReservedFirstFit)
    assert (away["bus"], away["minibus"]) == (5, 42)
    assert ex.work_per_choice()[0] == pytest.approx(1000, abs=1)
    assert ex.per_bay_locks() == (24, 276)


def test_ch32_money():
    assert ch32.split(10000, 3) == [3334, 3333, 3333]
    for amount in range(1, 500):
        for n in range(1, 9):
            assert sum(ch32.split(amount, n, amount)) == amount
    bal, wrong = ch32.balances(ch32.season())
    assert sum(bal) == 0 and wrong == 0
    fbal, fwrong = ch32.balances(ch32.season(), ch32.float_split)
    assert fwrong == 381 and sum(fbal) == -36
    assert len(ch32.greedy_settle(bal)) == ch32.optimal_count(bal) == 7
    assert len(ch32.greedy_settle(ch32.TRICKY)) == 4 and ch32.optimal_count(ch32.TRICKY) == 3


def test_ch32_extensions():
    from solutions.ch32_savings_splitter import extensions as ex
    assert ex.extra_shillings(False) == [258, 198, 181, 151, 102, 68, 35, 0]
    assert ex.extra_shillings(True) == [138, 118, 123, 134, 124, 113, 106, 137]
    assert ex.weighted_split(10000, [3, 2, 2]) == [4286, 2857, 2857]
    assert ex.weighted_check()[:2] == (4318, 0)
    assert [(n, best, greedy) for n, best, greedy, _ in ex.optimal_cost()] == [(8, 6, 6), (10, 9, 9), (12, 9, 10), (14, 10, 11)]


def test_ch32_weighted_split_is_exact_for_large_amounts():
    """Past 2**53 a float cannot hold every whole number; the split still adds up and stays in proportion."""
    from solutions.ch32_savings_splitter import extensions as ex
    amount = 10**18 + 1
    assert ex.weighted_split(amount, [3, 2, 2]) == [428_571_428_571_428_572, 285_714_285_714_285_715, 285_714_285_714_285_714]


@pytest.mark.parametrize("label", list(ch33.EXPECTED))
def test_ch33_perft(label):
    fen, counts = ch33.EXPECTED[label]
    pos = ch33.Position(fen)
    for d, want in enumerate(counts[:3], start=1):
        assert ch33.perft(pos, d) == want


def test_ch33_missing_rules_are_caught_but_not_by_the_start_position():
    for rule in ch33.RULES:
        pos = ch33.Position(ch33.START, frozenset([rule]))
        assert [ch33.perft(pos, d) for d in (1, 2, 3)] == [20, 400, 8902]
        wrong = sum(ch33.perft(ch33.Position(fen, frozenset([rule])), d) != want
                    for fen, counts in ch33.EXPECTED.values() for d, want in enumerate(counts[:3], start=1))
        assert wrong >= 2


def test_ch33_refuses_an_unknown_rule():
    r = subprocess.run([sys.executable, "-B", "-m", "labs.ch33_chess_validator.chess_lab", "--skip", "en pasant"],
                       capture_output=True, text=True)
    assert r.returncode == 2 and "en pasant" in r.stderr


def test_ch33_extensions():
    from solutions.ch33_chess_validator import extensions as ex
    assert set(ex.find_bug()) == {"e5c6", "e5d7", "e5f7", "e5g6"}
    assert ex.pinned_en_passant() == (1, 0, 4)
    assert ex.mates(ch33.Position(), 3) == 0
    assert ex.mates(ch33.Position(), 4) == 8          # the published count; about 20 s


def test_ch34_log():
    log = ch34.produce()
    assert [len(p) for p in log.parts] == [2961, 2606, 6688, 2825, 2557, 2363]
    after = ch34.check(ch34.consume(log), 20_000)
    before = ch34.check(ch34.consume(log, commit="before"), 20_000)
    assert (after["missing"], after["repeated"]) == (0, 100)
    assert (before["missing"], before["repeated"]) == (100, 0)


def test_ch34_extensions():
    from solutions.ch34_distributed_log import extensions as ex
    v = ch34.check(ex.idempotent_view(ch34.consume(ch34.produce())), 20_000)
    assert (v["repeated"], v["account_order_breaks"], v["missing"]) == (0, 0, 0)
    assert ex.split_hot_key()[1] == pytest.approx(1.22, abs=0.005)
    assert ex.moved_on_failure(dead="c6") == (8, 2)
