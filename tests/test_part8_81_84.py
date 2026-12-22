"""Checks for the Chapter 81-84 labs (written before the labs, K15-03)."""
import pathlib
import random
import subprocess
import sys

import pytest

from labs.ch81_money import money as mn
from labs.ch82_tenancy import tenancy as tn
from labs.ch83_operations import operations as op
from labs.ch84_testing_design import testing_design as td

ROOT = pathlib.Path(__file__).resolve().parent.parent


# ---- Chapter 81: money that adds up ---------------------------------------

def test_81_every_posting_sums_to_zero_and_unbalanced_is_refused():
    led = mn.Ledger()
    led.post("p1", [("cash", 50000), ("contributions", -50000)])
    with pytest.raises(ValueError):
        led.post("p2", [("cash", 100), ("fees", -90)])
    assert led.invariant_holds()
    assert len(led.postings) == 1


def test_81_amounts_must_be_integers():
    led = mn.Ledger()
    with pytest.raises(TypeError):
        led.post("p1", [("cash", 10.5), ("fees", -10.5)])


def test_81_duplicate_idempotency_key_posts_nothing_new():
    led = mn.Ledger()
    first = led.post("k1", [("cash", 700), ("contributions", -700)])
    again = led.post("k1", [("cash", 700), ("contributions", -700)])
    assert first == again
    assert len(led.postings) == 1
    assert led.balance("cash") == 700


def test_81_reversal_is_a_new_entry_and_nothing_is_deleted():
    led = mn.Ledger()
    led.post("k1", [("cash", 900), ("fees", -900)])
    led.reverse("k1", "r1")
    assert len(led.postings) == 2
    assert led.balance("cash") == 0 and led.balance("fees") == 0
    assert led.postings[0]["entries"] == [("cash", 900), ("fees", -900)]
    assert led.invariant_holds()


def test_81_cannot_reverse_twice_or_reverse_unknown():
    led = mn.Ledger()
    led.post("k1", [("cash", 5), ("fees", -5)])
    led.reverse("k1", "r1")
    with pytest.raises(ValueError):
        led.reverse("k1", "r2")
    with pytest.raises(KeyError):
        led.reverse("nope", "r3")


def test_81_a_reversal_cannot_take_over_a_posting_that_exists():
    led = mn.Ledger()
    led.post("a", [("cash", 5), ("fees", -5)])
    led.post("b", [("cash", -5), ("fees", 5)])
    with pytest.raises(ValueError):
        led.reverse("a", "b")
    assert led.postings[1]["reverses"] is None


@pytest.mark.parametrize("seed", [1, 2, 3, 4, 5])
def test_81_invariant_holds_after_any_sequence(seed):
    rng = random.Random(seed)
    led = mn.Ledger()
    keys = []
    for i in range(60):
        op_ = rng.choice(["post", "post", "retry", "reverse"])
        if op_ == "post" or not keys:
            amt = rng.randint(1, 100000)
            led.post(f"k{i}", [("cash", amt), ("loans", -amt)])
            keys.append(f"k{i}")
        elif op_ == "retry":
            k = rng.choice(keys)
            amt = next(p for p in led.postings if p["key"] == k)["entries"][0][1]
            led.post(k, [("cash", amt), ("loans", -amt)])
        else:
            k = rng.choice(keys)
            try:
                led.reverse(k, f"r{i}")
            except ValueError:
                pass
        assert led.invariant_holds()


def test_81_month_ledger_and_statement_differ_by_exactly_the_planted_item():
    led = mn.savings_month()
    diff = mn.reconcile(led, mn.STATEMENT, "cash")
    assert diff == [{"ref": "m-07", "ledger": None, "statement": 2500, "kind": "missing in ledger"}] \
        or [d["ref"] for d in diff] == [mn.PLANTED_REF]
    assert len(diff) == 1


def test_81_reconcile_clean_statement_reports_nothing():
    led = mn.savings_month()
    clean = dict(mn.STATEMENT)
    clean.pop(mn.PLANTED_REF)
    assert mn.reconcile(led, clean, "cash") == []


def test_81_a_used_key_with_other_entries_is_refused():
    led = mn.Ledger()
    led.post("k1", [("cash", 700), ("contributions", -700)])
    with pytest.raises(ValueError):
        led.post("k1", [("cash", 900), ("contributions", -900)])
    assert led.balance("cash") == 700


def test_81_reconcile_reports_amount_mismatch():
    led = mn.savings_month()
    st = dict(mn.STATEMENT)
    st.pop(mn.PLANTED_REF)
    ref = next(iter(st))
    st[ref] += 1
    diff = mn.reconcile(led, st, "cash")
    assert [d["ref"] for d in diff] == [ref] and diff[0]["kind"] == "amount differs"


def test_81_document_numbers_contiguous_per_type_and_void_is_kept():
    nums = mn.DocNumbers()
    a = [nums.issue("receipt") for _ in range(3)]
    inv = nums.issue("invoice")
    nums.void("receipt", 2)
    nxt = nums.issue("receipt")
    assert a == [1, 2, 3] and inv == 1 and nxt == 4
    assert nums.records("receipt") == [(1, "issued"), (2, "void"), (3, "issued"), (4, "issued")]
    assert nums.gaps("receipt") == []


def test_81_void_unknown_number_refused():
    nums = mn.DocNumbers()
    nums.issue("receipt")
    with pytest.raises(KeyError):
        nums.void("receipt", 9)


@pytest.mark.parametrize("total,ways,expected", [
    (1000, 3, [334, 333, 333]),
    (100, 3, [34, 33, 33]),
    (1, 3, [1, 0, 0]),
    (0, 4, [0, 0, 0, 0]),
])
def test_81_split_sums_to_total_and_extra_goes_first(total, ways, expected):
    assert mn.split(total, ways) == expected
    assert sum(mn.split(total, ways)) == total


@pytest.mark.parametrize("n,d,expected", [(5, 2, 2), (3, 2, 2), (25, 10, 2), (35, 10, 4), (24, 10, 2), (-5, 2, -2)])
def test_81_round_half_to_even_on_ties(n, d, expected):
    assert mn.divide_round(n, d) == expected


# ---- Chapter 82: many customers, one system -------------------------------

def test_82_leaky_build_shows_school_a_list_to_school_b():
    sys_ = tn.ResultsSystem(leaky=True)
    sys_.pupil_list("school_a")
    seen = sys_.pupil_list("school_b")
    assert {p["tenant"] for p in seen} == {"school_a"}


def test_82_fixed_build_keeps_each_school_to_its_own_pupils():
    sys_ = tn.ResultsSystem(leaky=False)
    sys_.pupil_list("school_a")
    seen = sys_.pupil_list("school_b")
    assert seen and {p["tenant"] for p in seen} == {"school_b"}


def test_82_isolation_suite_fails_on_leaky_and_passes_on_fixed():
    leaky = tn.isolation_suite(tn.ResultsSystem(leaky=True))
    fixed = tn.isolation_suite(tn.ResultsSystem(leaky=False))
    assert leaky and all(isinstance(f, str) for f in leaky)
    assert fixed == []


@pytest.mark.parametrize("path", ["query", "cache", "job", "export"])
def test_82_suite_names_each_read_path_when_it_leaks(path):
    leaky = tn.isolation_suite(tn.ResultsSystem(leaky=True))
    assert any(path in f for f in leaky) or path in ("query", "job", "export")
    fixed = tn.isolation_suite(tn.ResultsSystem(leaky=False))
    assert not any(path in f for f in fixed)


def test_82_only_the_cache_path_leaks_in_the_leaky_build():
    leaky = tn.isolation_suite(tn.ResultsSystem(leaky=True))
    assert len(leaky) == 1 and "cache" in leaky[0]


def test_82_cache_key_includes_tenant():
    assert "school_a" in tn.cache_key("school_a", "pupil_list")
    assert tn.cache_key("school_a", "pupil_list") != tn.cache_key("school_b", "pupil_list")


def test_82_tenant_context_required():
    sys_ = tn.ResultsSystem(leaky=False)
    with pytest.raises(ValueError):
        sys_.pupil_list("")


def test_82_per_tenant_limit_stops_noisy_neighbour_only():
    lim = tn.TenantLimiter(per_tenant=3)
    noisy = [lim.allow("school_a") for _ in range(5)]
    quiet = lim.allow("school_b")
    assert noisy == [True, True, True, False, False]
    assert quiet is True


def test_82_numbering_contiguous_per_tenant():
    nums = tn.TenantNumbers()
    a = [nums.issue("school_a", "report") for _ in range(3)]
    b = [nums.issue("school_b", "report") for _ in range(2)]
    assert a == [1, 2, 3] and b == [1, 2]


def test_82_tenant_export_holds_only_that_tenant():
    sys_ = tn.ResultsSystem(leaky=False)
    rows = sys_.export("school_a")
    assert rows and {r["tenant"] for r in rows} == {"school_a"}


def test_82_models_table_and_advice():
    assert set(tn.MODELS) == {"shared tables", "separate schemas", "separate databases"}
    assert tn.advise(customers=500, high_risk=False) == "shared tables"
    assert tn.advise(customers=30, high_risk=True) == "separate databases"
    assert tn.advise(customers=30, high_risk=False) == "separate schemas"


# ---- Chapter 83: running a live system ------------------------------------

@pytest.mark.parametrize("slo,days,minutes", [(99.5, 30, 216), (99.9, 30, 43), (99.0, 30, 432), (100.0, 30, 0)])
def test_83_error_budget_minutes_by_hand(slo, days, minutes):
    assert op.error_budget_minutes(slo, days) == minutes


def test_83_budget_used_fraction():
    assert op.budget_used(108, 216) == 0.5
    assert op.budget_used(0, 0) == 0.0


def test_83_any_failure_overspends_a_zero_budget():
    assert op.budget_used(108, 0) > 1


def test_83_incident_is_seeded_and_alert_fires_within_stated_minutes():
    a = op.simulate_incident()
    b = op.simulate_incident()
    assert a == b
    assert a["fault_minute"] == op.FAULT_MINUTE
    assert a["alert_minute"] is not None
    assert 0 <= a["alert_minute"] - a["fault_minute"] <= op.ALERT_WITHIN


def test_83_incident_burns_half_the_budget():
    a = op.simulate_incident(runbook=op.RUNBOOK)
    assert a["restored"] is True
    assert round(a["budget_used"], 2) == 0.5


def test_83_runbook_in_order_restores_service():
    assert op.follow_runbook(op.RUNBOOK)["restored"] is True


def test_83_skipping_any_runbook_step_does_not_restore():
    for i in range(len(op.RUNBOOK)):
        steps = op.RUNBOOK[:i] + op.RUNBOOK[i + 1:]
        assert op.follow_runbook(steps)["restored"] is False, i


def test_83_wrong_order_does_not_restore():
    assert op.follow_runbook(list(reversed(op.RUNBOOK)))["restored"] is False


def test_83_alert_fires_on_symptom_not_on_cause():
    assert op.should_alert({"error_rate": 0.05, "cpu": 0.2}) is True
    assert op.should_alert({"error_rate": 0.001, "cpu": 0.97}) is False


def test_83_review_template_validates_roles_timeline_and_owned_action():
    assert op.review_problems(op.REVIEW) == []


def test_83_review_missing_parts_are_reported():
    bad = {"roles": {}, "timeline": [], "actions": [{"what": "add alert", "owner": ""}]}
    problems = op.review_problems(bad)
    assert any("incident commander" in p for p in problems)
    assert any("timeline" in p for p in problems)
    assert any("owner" in p for p in problems)
    assert op.review_problems({"roles": op.REVIEW["roles"], "timeline": op.REVIEW["timeline"], "actions": []})


def test_83_review_is_blameless():
    bad = dict(op.REVIEW, summary="Juma caused the outage by mistake")
    assert any("blame" in p for p in op.review_problems(bad))


def test_83_safe_migration_has_expand_then_contract_order():
    assert op.MIGRATION == ["add column", "write both", "backfill", "read new", "drop old"]
    assert op.migration_safe(op.MIGRATION) is True
    assert op.migration_safe(["drop old", "add column"]) is False


# ---- Chapter 84: testing a design -----------------------------------------

def test_84_original_suite_passes_and_misses_the_planted_bug():
    assert td.run_suite(td.ORIGINAL_TESTS, td.discount) == []
    assert td.discount(td.THRESHOLD, 1000) != td.expected_discount(td.THRESHOLD, 1000)


def test_84_new_boundary_test_fails_on_the_planted_bug_and_passes_when_fixed():
    assert td.run_suite(td.NEW_TESTS, td.discount) != []
    assert td.run_suite(td.NEW_TESTS, td.discount_fixed) == []
    assert td.run_suite(td.ORIGINAL_TESTS, td.discount_fixed) == []


def test_84_expected_value_computed_without_calling_code_under_test():
    import inspect
    src = inspect.getsource(td.expected_discount)
    assert "discount(" not in src.replace("expected_discount(", "")
    for qty in range(0, 40):
        assert td.expected_discount(qty, 100) == td.discount_fixed(qty, 100)


def test_84_risk_table_ranks_and_every_risk_has_a_test():
    rows = td.RISKS
    assert len(rows) >= 4
    assert all(r["test"] and r["layer"] in td.LAYERS for r in rows)
    scores = [td.risk_score(r) for r in td.ranked(rows)]
    assert scores == sorted(scores, reverse=True)


def test_84_layers_are_unit_integration_end_to_end():
    assert td.LAYERS == ("unit", "integration", "end to end")


def test_84_schema_compatibility_fails_on_planted_breaking_change():
    assert td.schema_breaks(td.SCHEMA_V1, td.SCHEMA_V2_OK) == []
    broken = td.schema_breaks(td.SCHEMA_V1, td.SCHEMA_V2_BREAKING)
    assert any("price" in b for b in broken)


def test_84_load_test_is_seeded_with_stated_tolerance():
    a = td.load_test(seed=7)
    assert a == td.load_test(seed=7)
    assert abs(a["p95_ms"] - td.LOAD_EXPECTED_P95) <= td.LOAD_TOLERANCE_MS


def test_84_p95_takes_the_rounded_up_rank():
    rng = random.Random(7)
    times = sorted(80 + rng.expovariate(1 / 40) for _ in range(30))
    assert td.load_test(seed=7, requests=30)["p95_ms"] == round(times[28], 1)      # 28.5 rounds up to the 29th


def test_84_stress_and_volume_are_different_things():
    assert td.classify_test(users=5000, data_rows=100) == "stress test"
    assert td.classify_test(users=10, data_rows=5_000_000) == "volume test"


def test_84_golden_set_checks_unpredictable_output_by_properties():
    assert td.golden_check(td.GOLDEN, td.fake_answerer) == []
    assert td.golden_check(td.GOLDEN, lambda q: "I do not know") != []


def test_84_test_plan_and_report_validate():
    assert td.plan_problems(td.PLAN) == []
    assert td.plan_problems({"scope": "", "risks": [], "exit": ""}) != []
    rep = td.report(td.run_suite(td.ORIGINAL_TESTS, td.discount), td.run_suite(td.NEW_TESTS, td.discount))
    assert rep["before"] == "pass" and rep["after"] == "fail"


# ---- Every lab: standard library only, offline, same output twice ---------

@pytest.mark.parametrize("folder", ["ch81_money", "ch82_tenancy", "ch83_operations", "ch84_testing_design"])
def test_labs_import_only_standard_library_and_no_network(folder):
    allowed = set(sys.stdlib_module_names)
    banned = {"socket", "urllib", "http", "requests", "ftplib", "smtplib"}
    for path in (ROOT / "labs" / folder).glob("*.py"):
        text = path.read_text(encoding="utf-8")
        for line in text.splitlines():
            s = line.strip()
            if s.startswith("import ") or s.startswith("from "):
                mod = s.split()[1].split(".")[0]
                assert mod in allowed or mod == "labs", (path.name, line)
                assert mod not in banned, (path.name, line)


@pytest.mark.parametrize("folder", ["ch81_money", "ch82_tenancy", "ch83_operations", "ch84_testing_design"])
def test_each_lab_folder_has_answers(folder):
    assert (ROOT / "labs" / folder / "ANSWERS.md").is_file()


def test_check_repro_passes_for_the_four_labs():
    r = subprocess.run([sys.executable, "-B", "tools/check_repro.py", "ch81", "ch82", "ch83", "ch84"],
                       cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout + r.stderr


def test_review_timeline_follows_the_runbook():
    """The review's times are the alert minute plus the runbook's own step times."""
    import importlib
    ops = importlib.import_module("labs.ch83_operations.operations")
    times = dict((what, minute) for minute, what in ops.REVIEW["timeline"])
    steps = [m for _, m in ops.RUNBOOK]
    alert = times["alert fires"]
    assert times["commander named"] == alert + steps[0]
    assert times["rollback done"] == alert + sum(steps[:3])
    assert times["service restored"] == alert + sum(steps)
