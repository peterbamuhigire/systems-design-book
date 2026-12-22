"""Checks for the Chapter 77-80 labs (written before the labs, K15-02)."""
import pathlib
import subprocess
import sys

import pytest

from labs.ch77_requirements import requirements as rq
from labs.ch78_decisions import decisions as dc
from labs.ch79_threats import results_api as api
from labs.ch80_personal_data import retention as rt

ROOT = pathlib.Path(__file__).resolve().parent.parent


# ---- Chapter 77: requirements and quality scenarios ------------------------

def test_77_table_parses_and_clinic_quality_rows_are_complete():
    rows = rq.parse_table(rq.CLINIC_TABLE)
    assert len(rows) >= 4
    assert any(r["kind"] == "functional" for r in rows)
    assert rq.problems(rows) == []


@pytest.mark.parametrize("field", ["measure", "percentile", "unit", "planned"])
def test_77_quality_row_missing_a_part_fails(field):
    rows = rq.parse_table(rq.CLINIC_TABLE)
    q = next(r for r in rows if r["kind"] == "quality")
    q[field] = ""
    assert any(q["id"] in p and field in p for p in rq.problems(rows))


def test_77_fast_is_not_a_requirement():
    rows = rq.parse_table("| id | kind | statement | measure | percentile | unit | better | least | planned | best |\n"
                          "|---|---|---|---|---|---|---|---|---|---|\n"
                          "| Q9 | quality | The screen must be fast | | | | | | | |")
    assert len(rq.problems(rows)) >= 4


def test_77_least_planned_best_must_be_in_order():
    rows = rq.parse_table(rq.CLINIC_TABLE)
    q = next(r for r in rows if r["kind"] == "quality" and r["better"] == "lower")
    q["least"], q["best"] = "400", "1200"
    assert any("order" in p for p in rq.problems(rows))


def test_77_load_passes_planned_value_and_fails_planted_bad_value():
    good = rq.simulate_p95(rq.GOOD_SYSTEM)
    bad = rq.simulate_p95(rq.BAD_SYSTEM)
    assert good <= 800 < bad
    assert rq.verdict(good, 800) == "PASS" and rq.verdict(bad, 800) == "FAIL"


def test_77_simulation_is_seeded():
    assert rq.simulate_p95(rq.GOOD_SYSTEM) == rq.simulate_p95(rq.GOOD_SYSTEM)
    assert rq.simulate_p95(dict(rq.GOOD_SYSTEM, seed=2)) != rq.simulate_p95(rq.GOOD_SYSTEM)


# ---- Chapter 78: decisions and traceability --------------------------------

CLEAN = {
    "needs": ["N1", "N2"],
    "requirements": {"R1": "N1", "R2": "N2"},
    "design": {"D1": "R1", "D2": "R2"},
    "tests": {"T1": "R1", "T2": "R2"},
}


def test_78_clean_trace_has_no_orphans():
    assert dc.find_orphans(CLEAN) == {"requirements_without_test": [], "tests_without_requirement": [],
                                      "design_without_need": []}


def test_78_planted_orphans_are_reported_exactly():
    t = {
        "needs": ["N1", "N2"],
        "requirements": {"R1": "N1", "R2": "N2", "R3": "N2"},
        "design": {"D1": "R1", "D2": "R9", "D3": None},
        "tests": {"T1": "R1", "T2": "R2", "T3": "R7"},
    }
    assert dc.find_orphans(t) == {
        "requirements_without_test": ["R3"],
        "tests_without_requirement": ["T3"],
        "design_without_need": ["D2", "D3"],
    }


def test_78_weighted_scores_pick_the_expected_winner():
    s = dc.score(dc.OPTIONS, dc.WEIGHTS)
    assert s[0][0] == "managed queue"
    assert [n for n, _ in s] == sorted([n for n, _ in s], key=lambda n: -dict(s)[n])


def test_78_sensitivity_flags_a_planted_close_call():
    close = {"A": {"cost": 3, "risk": 4}, "B": {"cost": 4, "risk": 3}}
    flags = dc.sensitivity(close, {"cost": 0.5, "risk": 0.5})
    assert flags and flags[0]["flips_to"] in ("A", "B")


def test_78_sensitivity_is_quiet_for_a_clear_winner():
    clear = {"A": {"cost": 5, "risk": 5}, "B": {"cost": 1, "risk": 1}}
    assert dc.sensitivity(clear, {"cost": 0.5, "risk": 0.5}) == []


def test_78_decision_record_needs_every_field():
    assert dc.record_problems(dc.RECORD) == []
    bad = dict(dc.RECORD, assumptions=[])
    assert dc.record_problems(bad) == ["assumptions"]


# ---- Chapter 79: threats ---------------------------------------------------

ATTACKS = ["change_identifier", "replay_token", "read_other_school", "oversized_request"]


@pytest.mark.parametrize("name", ATTACKS)
def test_79_attack_succeeds_on_weak_build(name):
    assert api.run_attack(api.WeakAPI(), name) is True


@pytest.mark.parametrize("name", ATTACKS)
def test_79_attack_fails_on_fixed_build(name):
    assert api.run_attack(api.FixedAPI(), name) is False


@pytest.mark.parametrize("name", ATTACKS)
def test_79_every_fixed_hole_leaves_an_audit_event(name):
    fixed = api.FixedAPI()
    api.run_attack(fixed, name)
    assert any(e["event"] == name for e in fixed.audit)


def test_79_legitimate_use_still_works_on_both_builds():
    for build in (api.WeakAPI(), api.FixedAPI()):
        assert api.legitimate_read(build) == {"student": "S1", "school": "A", "mark": 71}


def test_79_audit_events_hold_no_marks():
    fixed = api.FixedAPI()
    for name in ATTACKS:
        api.run_attack(fixed, name)
    assert all("mark" not in e for e in fixed.audit)


def test_79_report_table_is_before_and_after():
    r = api.report()
    assert [row["attack"] for row in r] == ATTACKS
    assert all(row["weak"] == "succeeds" and row["fixed"] == "blocked" for row in r)


# ---- Chapter 80: personal data ---------------------------------------------

def test_80_job_removes_expired_and_erased_and_keeps_required():
    kept, removed, report = rt.run_job(rt.ROWS, rt.TODAY, rt.ERASED, rt.RULES)
    reasons = {r["id"]: r["reason"] for r in report}
    assert reasons["r1"] == "expired"
    assert reasons["r2"] == "erased"
    assert reasons["r3"].startswith("kept: legal retention")
    assert reasons["r4"] == "kept: within retention"
    assert {r["id"] for r in removed} == {"r1", "r2"}
    assert {r["id"] for r in kept} == {"r3", "r4"}


def test_80_counts_before_and_after_add_up():
    kept, removed, _ = rt.run_job(rt.ROWS, rt.TODAY, rt.ERASED, rt.RULES)
    assert len(rt.ROWS) == 4
    assert (len(kept), len(removed)) == (2, 2)
    assert len(kept) + len(removed) == len(rt.ROWS)


def test_80_erasure_of_a_kept_legal_row_strips_the_personal_fields():
    kept, _, _ = rt.run_job(rt.ROWS, rt.TODAY, rt.ERASED, rt.RULES)
    inv = next(r for r in kept if r["id"] == "r3")
    assert inv["fields"].get("name") is None and inv["fields"]["amount"] == 5000


def test_80_job_does_not_change_its_input():
    import copy
    before = copy.deepcopy(rt.ROWS)
    rt.run_job(rt.ROWS, rt.TODAY, rt.ERASED, rt.RULES)
    assert rt.ROWS == before


def test_80_log_holds_no_personal_data():
    _, _, report = rt.run_job(rt.ROWS, rt.TODAY, rt.ERASED, rt.RULES)
    log = rt.log_lines(report)
    assert rt.scan_for_personal_data(log, rt.ROWS) == []
    assert rt.scan_for_personal_data(["erased Amina Nakato"], rt.ROWS) != []


def test_80_a_legal_row_goes_once_its_period_is_over():
    old = {"id": "r8", "subject": "u8", "category": "invoice", "created": "2019-12-01",
           "fields": {"name": "X Y", "amount": 700}}          # 2,574 days old; the rule keeps 2,555
    for erased, reason in ((set(), "expired"), ({"u8"}, "erased")):
        kept, removed, report = rt.run_job([old], rt.TODAY, erased, rt.RULES)
        assert (kept, removed, report[0]["reason"]) == ([], [old], reason)


def test_80_log_scan_finds_a_health_note():
    assert rt.scan_for_personal_data(["r2 erased cough"], rt.ROWS) == [0]


def test_80_unlisted_field_is_reported():
    rows = rt.ROWS + [{"id": "r9", "subject": "u9", "category": "visit", "created": "2026-12-01",
                       "fields": {"name": "X Y", "shoe_size": 41}}]
    assert rt.unlisted_fields(rows, rt.INVENTORY) == [("r9", "shoe_size")]
    assert rt.unlisted_fields(rt.ROWS, rt.INVENTORY) == []


# ---- reproducibility -------------------------------------------------------

@pytest.mark.parametrize("mod", ["ch77_requirements.requirements", "ch78_decisions.decisions",
                                 "ch79_threats.results_api", "ch80_personal_data.retention"])
def test_each_lab_prints_the_same_twice(mod):
    outs = [subprocess.run([sys.executable, "-B", "-m", f"labs.{mod}"], cwd=ROOT, capture_output=True,
                           text=True, encoding="utf-8").stdout for _ in range(2)]
    assert outs[0] == outs[1] and outs[0].strip()


def test_labs_use_only_the_standard_library():
    import ast
    std = set(sys.stdlib_module_names)
    for folder in ["ch77_requirements", "ch78_decisions", "ch79_threats", "ch80_personal_data"]:
        for p in (ROOT / "labs" / folder).glob("*.py"):
            for n in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
                names = [a.name for a in n.names] if isinstance(n, ast.Import) else \
                    [n.module] if isinstance(n, ast.ImportFrom) and n.level == 0 else []
                assert all(x.split(".")[0] in std or x.split(".")[0] == "labs" for x in names), (p, names)
