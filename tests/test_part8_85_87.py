"""Checks for the Chapter 85-87 labs (written before the labs, K15-04)."""
import pathlib
import subprocess
import sys

import pytest

from labs.ch85_design_review import design_review as dr
from labs.ch86_interfaces import interfaces as ui
from labs.ch87_legacy_change import legacy_change as lc

ROOT = pathlib.Path(__file__).resolve().parent.parent


# ---- Chapter 85: design reviews and walkthroughs ---------------------------

def test_85_review_finds_exactly_the_planted_gaps():
    assert sorted(dr.review(dr.FLAWED_DESIGN)) == sorted(dr.PLANTED_GAPS)
    assert set(dr.PLANTED_GAPS) == {"no alternative", "undeclared assumption", "no non-goal", "no failure plan"}


def test_85_clean_design_reports_none():
    assert dr.review(dr.CLEAN_DESIGN) == []


def test_85_a_hidden_assumption_is_a_phone_number_rule_not_listed():
    assert "phone numbers are Ugandan mobile numbers" in dr.FLAWED_DESIGN["hidden"]
    assert "phone numbers are Ugandan mobile numbers" not in dr.FLAWED_DESIGN["assumptions"]


def test_85_card_scoring_counts_found_missed_and_false_alarms():
    s = dr.score_card(["no non-goal", "no failure plan", "slow database"], dr.PLANTED_GAPS)
    assert s == {"found": 2, "missed": 2, "false_alarms": 1}
    assert dr.score_card(list(dr.PLANTED_GAPS), dr.PLANTED_GAPS) == {"found": 4, "missed": 0, "false_alarms": 0}


def test_85_walkthrough_needs_the_four_roles_once_each():
    assert dr.walkthrough_problems({"author": "A", "reader": "B", "scribe": "C", "chair": "D"}) == []
    assert "missing role: scribe" in dr.walkthrough_problems({"author": "A", "reader": "B", "chair": "D"})
    assert any("same person" in p for p in dr.walkthrough_problems({"author": "A", "reader": "A", "scribe": "C", "chair": "D"}))


def test_85_debt_register_needs_cost_and_trigger_and_ranks_by_cost():
    reg = [{"item": "no retry", "cost": 3, "trigger": "first lost reminder"},
           {"item": "copied code", "cost": 5, "trigger": ""},
           {"item": "hard-coded sender", "cost": 8, "trigger": "second school joins"}]
    assert dr.debt_problems(reg) == ["copied code: no trigger"]
    assert [r["item"] for r in dr.rank_debt(reg)] == ["hard-coded sender", "copied code", "no retry"]


def test_85_decisions_are_provisional_or_firm_only():
    with pytest.raises(ValueError):
        dr.record_decision("use queue", "maybe")
    assert dr.record_decision("use queue", "provisional")["status"] == "provisional"


# ---- Chapter 86: interfaces people can use ---------------------------------

def test_86_screen_over_the_limit_fails():
    assert ui.screen_problems("x" * 182) == []
    assert ui.screen_problems("x" * 183) == ["screen is 183 characters, limit 182"]


def test_86_sms_limit_depends_on_alphabet():
    assert ui.sms_parts("a" * 160) == 1
    assert ui.sms_parts("a" * 161) == 2
    assert ui.sms_parts("a" * 70 + "\u00e9") == 1  # e-acute is in the GSM alphabet
    assert ui.sms_parts("\u1200" * 70) == 1        # Ethiopic needs UCS-2, 70 per part
    assert ui.sms_parts("\u1200" * 71) == 2


def test_86_original_menu_has_a_dead_end_and_redesign_does_not():
    assert ui.dead_ends(ui.ORIGINAL_MENU) == ["bad_amount"]
    assert ui.dead_ends(ui.REDESIGNED_MENU) == []


def test_86_scripted_session_counts_steps_and_errors():
    r = ui.run_session(ui.ORIGINAL_MENU, ui.SCRIPT_OK)
    assert r["reached"] == "sent" and r["steps"] == 11 and r["errors"] == 0
    r = ui.run_session(ui.ORIGINAL_MENU, ui.SCRIPT_BAD_AMOUNT)
    assert r["reached"] is None and r["errors"] >= 1


def test_86_redesign_cuts_steps_and_errors_by_the_stated_margin():
    before, after = ui.compare(ui.ORIGINAL_MENU, ui.REDESIGNED_MENU, ui.USERS)
    assert after["steps"] <= before["steps"] * 65 // 100
    assert after["errors"] <= before["errors"] // 2
    assert after["completed"] > before["completed"]


def test_86_error_message_must_name_the_next_action():
    assert ui.message_problems("Invalid input") == ["does not say what to do next"]
    assert ui.message_problems("Amount must be 500 to 500000 shillings. Enter it again.") == []


def test_86_validation_gives_a_message_per_failure():
    assert ui.validate_amount("") == "Enter the amount in shillings, for example 5000."
    assert ui.validate_amount("12a") == "Enter digits only, for example 5000."
    assert ui.validate_amount("100") == "Amount must be 500 to 500000 shillings. Enter it again."
    assert ui.validate_amount("5000") is None
    for bad in ("", "12a", "100"):
        assert ui.message_problems(ui.validate_amount(bad)) == []


# ---- Chapter 87: understanding and changing an existing system -------------

def test_87_coupling_map_reports_the_planted_hidden_dependency():
    m = lc.coupling_map(lc.PROGRAMS)
    assert m["results"]["readers"] == ["fees_report", "report_cards", "transcripts"]
    assert m["results"]["writers"] == ["marks_entry"]
    assert lc.hidden_dependencies(lc.PROGRAMS) == [("fees_report", "results")]


def test_87_characterisation_records_behaviour_before_change():
    assert lc.characterise(lc.legacy_system()) == lc.GOLDEN


@pytest.mark.parametrize("stage", [0, 1, 2])
def test_87_every_stage_keeps_the_characterisation_green(stage):
    assert lc.characterise(lc.staged_system(stage)) == lc.GOLDEN


def test_87_after_final_stage_nothing_reads_the_table_directly():
    assert lc.direct_table_readers(lc.staged_system(2)) == []
    assert lc.direct_table_readers(lc.staged_system(0)) != []


def test_87_stage_results_table_is_all_pass():
    rows = lc.stage_results()
    assert [r["stage"] for r in rows] == [0, 1, 2]
    assert all(r["passed"] == r["total"] for r in rows)


def test_87_outbox_delivers_each_event_exactly_once_even_with_retries():
    out = lc.simulate_outbox(events=5, failures={1, 3}, duplicates_from_network=True)
    assert out["delivered"] == [1, 2, 3, 4, 5]
    assert out["pending"] == 0


def test_87_an_undeclared_write_is_a_hidden_dependency_too():
    programs = {"nightly_fix": {"declared": {"writes": [], "reads": ["fees"]},
                                "actual": {"writes": ["fees"], "reads": ["fees"]}}}
    assert lc.hidden_dependencies(programs) == [("nightly_fix", "fees")]


def test_87_outbox_write_and_event_commit_together():
    box = lc.Outbox()
    with pytest.raises(RuntimeError):
        box.save({"id": 9}, fail_after_row=True)
    assert box.rows == [] and box.events == []
    box.save({"id": 9})
    assert len(box.rows) == 1 and len(box.events) == 1


def test_87_polling_misses_a_row_changed_twice_between_polls():
    assert lc.poll_changes([("a", 1), ("a", 2)]) == [("a", 2)]
    assert lc.cdc_changes([("a", 1), ("a", 2)]) == [("a", 1), ("a", 2)]


def test_87_conversion_strategy_advice():
    assert lc.choose_strategy(can_run_both=True, risk="high", users=5000) == "parallel run"
    assert lc.choose_strategy(can_run_both=False, risk="low", users=20) == "big bang"
    assert lc.choose_strategy(can_run_both=False, risk="high", users=5000) == "phased"
    assert lc.choose_strategy(can_run_both=False, risk="high", users=30) == "pilot"


# ---- all three: reproducible, offline, standard library --------------------

@pytest.mark.parametrize("module", ["labs.ch85_design_review.design_review", "labs.ch86_interfaces.interfaces",
                                    "labs.ch87_legacy_change.legacy_change"])
def test_labs_run_twice_with_same_output(module):
    runs = [subprocess.run([sys.executable, "-B", "-m", module], cwd=ROOT, capture_output=True, text=True,
                           encoding="utf-8").stdout for _ in range(2)]
    assert runs[0] == runs[1] and runs[0].strip()


@pytest.mark.parametrize("path", ["labs/ch85_design_review/design_review.py", "labs/ch86_interfaces/interfaces.py",
                                  "labs/ch87_legacy_change/legacy_change.py"])
def test_labs_import_only_the_standard_library(path):
    import ast
    tree = ast.parse((ROOT / path).read_text(encoding="utf-8"))
    names = {n.names[0].name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import)}
    names |= {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
    assert names <= set(sys.stdlib_module_names)
