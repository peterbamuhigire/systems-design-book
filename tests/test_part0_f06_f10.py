"""Checks for the Part 0 labs F6 to F10 (written before the labs, K07-02)."""
import ast
import pathlib
import random
import subprocess
import sys

import pytest

from labs.f06_workshop import check as workshop
from labs.f07_python_first import prices, planted
from labs.f08_python_labs import sim
from labs.f09_running_labs import record
from labs.f10_maths import stats

ROOT = pathlib.Path(__file__).resolve().parent.parent
GOOD = {"cwd_has_repo_files": True, "python_version": (3, 12, 1), "git_version": "2.43.0", "venv_active": True}


# ---- F6: workshop check ----------------------------------------------------

def test_f6_good_setup_passes_every_step():
    r = workshop.check_setup(GOOD)
    assert [s["step"] for s in r] == workshop.STEPS
    assert all(s["ok"] for s in r)


@pytest.mark.parametrize("key,value,step", [
    ("cwd_has_repo_files", False, "folder"),
    ("python_version", (3, 8, 0), "python"),
    ("python_version", None, "python"),
    ("git_version", None, "git"),
    ("venv_active", False, "environment"),
])
def test_f6_each_broken_part_names_the_failed_step(key, value, step):
    r = workshop.check_setup(dict(GOOD, **{key: value}))
    assert [s["step"] for s in r if not s["ok"]] == [step]


def test_f6_report_names_first_failure_and_exit_code():
    ok_text, ok_code = workshop.report(workshop.check_setup(GOOD))
    bad_text, bad_code = workshop.report(workshop.check_setup(dict(GOOD, git_version=None)))
    assert ok_code == 0 and "PASS" in ok_text
    assert bad_code == 1 and "FAIL" in bad_text and "git" in bad_text


def test_f6_gather_changes_no_files(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    facts = workshop.gather()
    assert facts["cwd_has_repo_files"] is False
    assert list(tmp_path.iterdir()) == []


def test_f6_a_failed_step_does_not_print_the_message_for_a_good_one():
    good = {s["step"]: s["detail"] for s in workshop.check_setup(GOOD)}
    bad = {s["step"]: s["detail"] for s in workshop.check_setup(
        {"cwd_has_repo_files": False, "python_version": None, "git_version": None, "venv_active": False})}
    assert all(good[step] != bad[step] for step in workshop.STEPS)


@pytest.mark.parametrize("line,version", [
    ("git version 2.43.0", "2.43.0"),
    ("git version 2.45.1.windows.1", "2.45.1.windows.1"),
    ("git version 2.39.3 (Apple Git-146)", "2.39.3"),
    ("", None),
])
def test_f6_git_version_is_read_on_every_system(line, version):
    assert workshop.parse_git_version(line) == version


# ---- F7: market prices -----------------------------------------------------

PRICES = {"maize": 2500, "beans": 4200, "rice": 5000, "sugar": 4800}


def test_f7_cheapest_and_total():
    assert prices.cheapest(PRICES) == ("maize", 2500)
    assert prices.basket_total(PRICES, ["maize", "rice", "maize"]) == 10000


def test_f7_missing_price_is_flagged_not_guessed():
    assert prices.missing(PRICES, ["maize", "salt", "tea"]) == ["salt", "tea"]
    with pytest.raises(KeyError):
        prices.basket_total(PRICES, ["salt"])


def test_f7_prices_are_integers():
    with pytest.raises(TypeError):
        prices.basket_total({"maize": 25.5}, ["maize"])


def test_f7_empty_list_is_an_error():
    with pytest.raises(ValueError):
        prices.cheapest({})


def test_f7_five_planted_errors_one_per_kind():
    assert [p["kind"] for p in planted.PLANTED] == ["syntax", "name", "type", "index", "logic"]


@pytest.mark.parametrize("p", planted.PLANTED, ids=lambda p: p["kind"])
def test_f7_planted_error_fails_with_known_message_then_passes_fixed(p):
    msg = planted.run(p["broken"], p["call"])
    assert msg["error"] == p["error_type"], msg
    assert p["message"] in msg["text"]
    fixed = planted.run(p["fixed"], p["call"])
    assert fixed == {"error": None, "result": p["expected"]}


# ---- F8: queue simulation ----------------------------------------------------

def test_f8_same_seed_same_output_twice():
    assert sim.simulate(seed=3, customers=50) == sim.simulate(seed=3, customers=50)


def test_f8_different_seeds_differ():
    assert sim.simulate(seed=1, customers=50) != sim.simulate(seed=2, customers=50)


def test_f8_conserves_customers():
    r = sim.simulate(seed=5, customers=40, minutes=30)
    assert r["arrived"] == r["served"] + r["waiting"]


def test_f8_list_and_deque_give_the_same_answer():
    a = sim.simulate(seed=9, customers=60, container="list")
    b = sim.simulate(seed=9, customers=60, container="deque")
    assert {**a, "container": None} == {**b, "container": None}


def test_f8_priority_lane_serves_priority_first():
    order = sim.service_order([("a", 0), ("b", 1), ("c", 0), ("d", 1)])
    assert order == ["b", "d", "a", "c"]


def test_f8_help_works():
    out = subprocess.run([sys.executable, "-B", "-m", "labs.f08_python_labs.sim", "--help"],
                         cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    assert out.returncode == 0 and "--seed" in out.stdout


def test_f8_standard_library_only():
    _only_stdlib(ROOT / "labs" / "f08_python_labs" / "sim.py")


# ---- F9: record --------------------------------------------------------------

def test_f9_complete_record_has_no_problems():
    text = record.build_record("python -B -m labs.ch01_scalability.usl_lab", "peak at 31.8 workers", "abc1234")
    assert record.check_record(text) == []


def test_f9_missing_parts_are_named():
    assert "command" in record.check_record("Result: 5\nRevision: abc1234")
    assert "result" in record.check_record("Command: x\nRevision: abc1234")
    assert "revision" in record.check_record("Command: x\nResult: 5")


def test_f9_unrun_check_is_marked_not_assessed():
    text = record.build_record("pytest", None, "abc1234")
    assert "NOT ASSESSED" in text and record.check_record(text) == []


def test_f9_committed_result_block_matches_output():
    out = subprocess.run([sys.executable, "-B", "-m", "labs.ch01_scalability.usl_lab"], cwd=ROOT,
                         capture_output=True, text=True, encoding="utf-8")
    assert out.returncode == 0
    assert record.RESULT_LINE in out.stdout


def test_f9_lab_is_offline_and_stdlib_only():
    _only_stdlib(ROOT / "labs" / "f09_running_labs" / "record.py")


# ---- F10: percentiles and estimation ------------------------------------------

def test_f10_percentile_hand_cases():
    assert stats.percentile([7], 99) == 7
    assert stats.percentile([1, 2, 3, 4, 5], 50) == 3
    assert stats.percentile([1, 2, 3, 4], 50) == 2
    assert stats.percentile([5, 5, 5, 5], 99) == 5
    assert stats.percentile(list(range(1, 101)), 99) == 99
    assert stats.percentile([3, 1, 2], 100) == 3


def test_f10_percentile_rank_is_exact_for_every_whole_percent():
    for n in (1, 3, 10, 25, 28, 50, 100, 200, 1000):
        values = list(range(1, n + 1))
        for p in range(101):
            assert stats.percentile(values, p) == max(1, -(-p * n // 100)), (p, n)
    assert stats.percentile(list(range(1, 1001)), 99.9) == 999


def test_f10_percentile_rejects_bad_input():
    with pytest.raises(ValueError):
        stats.percentile([], 50)
    with pytest.raises(ValueError):
        stats.percentile([1], 101)


def test_f10_mean_hides_the_tail():
    data = stats.RESPONSE_TIMES_MS
    assert stats.mean(data) < 150 < stats.percentile(data, 99)


def test_f10_littles_law():
    assert stats.littles_law(rate_per_s=50, time_in_system_s=0.2) == 10


def test_f10_estimate_close_to_simulation():
    est = stats.estimate_capacity(workers=8, service_ms=40)
    sim_rate = stats.simulate_capacity(workers=8, service_ms=40, seed=1)
    assert est == 200
    assert abs(sim_rate - est) / est <= 0.05


def test_f10_independent_events_and_logs():
    assert stats.all_succeed([0.9, 0.9]) == pytest.approx(0.81)
    assert stats.doublings(1024) == 10


def test_f10_chart_traps():
    t = stats.truncated_axis_trap()
    assert t["visual_ratio"] > 5 > t["true_ratio"]
    s = stats.simpson_example()
    assert s["a_better_in_every_group"] and not s["a_better_overall"]


def test_f10_seeded_and_stdlib_only():
    assert stats.simulate_capacity(4, 20, seed=2) == stats.simulate_capacity(4, 20, seed=2)
    _only_stdlib(ROOT / "labs" / "f10_maths" / "stats.py")


def _only_stdlib(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            names |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
            names.add(n.module.split(".")[0])
    assert names <= set(sys.stdlib_module_names), names - set(sys.stdlib_module_names)


def test_f8_container_option_runs_one_container(capsys):
    sim.main(["--container", "list"])
    assert "deque" not in capsys.readouterr().out
    sim.main(["--seed", "2"])
    out = capsys.readouterr().out
    assert "list " in out and "deque" in out
