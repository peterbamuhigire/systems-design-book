"""Checks for Chapter 2. These mirror the lab's 'Check your work' list."""
import math

import pytest

from labs.ch02_latency_vs_throughput.queue_lab import report, simulate
from solutions.ch02_latency_vs_throughput.extensions import (
    simulate_fanout,
    simulate_shared_queue,
    simulate_with_shedding,
)

S = 0.010  # mean service time, seconds


def theory_p99_ms(rho):
    return math.log(100) * S / (1 - rho) * 1000


def test_simulation_is_reproducible():
    assert simulate(50, 100, n=1_000) == simulate(50, 100, n=1_000)


@pytest.mark.parametrize("rho", [0.5, 0.7, 0.8, 0.9])
def test_p99_matches_mm1_theory(rho):
    r = report(rho * 100, 100)
    assert r["p99_ms"] == pytest.approx(theory_p99_ms(rho), rel=0.10)


def test_p99_at_090_is_in_expected_band():
    assert 400 <= report(90, 100)["p99_ms"] <= 550


@pytest.mark.parametrize("rho", [0.5, 0.7, 0.8, 0.9, 0.95])
def test_littles_law(rho):
    r = report(rho * 100, 100)
    assert r["L_measured"] == pytest.approx(r["lambda_W"], rel=0.05)


def test_deterministic_service_halves_waiting():
    # Pollaczek-Khinchine: mean = S + rho*S/(2(1-rho)) = 10 + 45 = 55 ms
    assert report(90, 100, deterministic=True)["mean_ms"] == pytest.approx(55, rel=0.05)


def test_faster_server_halves_p99():
    slow = report(90, 100)["p99_ms"]
    fast = report(180, 200)["p99_ms"]
    assert fast == pytest.approx(slow / 2, rel=0.10)


def test_shared_queue_beats_single_server():
    single = report(90, 100)["p99_ms"]
    lat = sorted(simulate_shared_queue(180, 100, servers=2))
    assert lat[int(0.99 * len(lat))] * 1000 < single * 0.6


def test_shedding_keeps_tail_bounded_under_overload():
    lat, rejected = simulate_with_shedding(120, 100, max_queue=50)
    lat.sort()
    assert rejected > 0.10
    assert lat[int(0.99 * len(lat))] < 1.0  # seconds


def test_fanout_median_exceeds_single_server_median():
    single, user = simulate_fanout(70, 100, fanout=20, n=20_000)
    single.sort(); user.sort()
    assert user[len(user) // 2] > 3 * single[len(single) // 2]
