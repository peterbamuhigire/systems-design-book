"""kaizen_ac reruns commands of newly completed tasks (AC-K02-01-3)."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kaizen_ac  # noqa: E402
import kaizen_verify  # noqa: E402


def task(tid, state, command):
    return {"id": tid, "state": state, "acceptance": [
        {"id": f"AC-{tid}-1", "commands": [command], "cwd": "."}]}


PASS = ["python", "-c", "pass"]
FAIL = ["python", "-c", "raise SystemExit(1)"]


def test_only_newly_complete_tasks_are_selected():
    before = {"tasks": [task("A", "complete", PASS), task("B", "pending", PASS)]}
    now = {"tasks": [task("A", "complete", PASS), task("B", "complete", PASS), task("C", "pending", PASS)]}
    assert [t["id"] for t in kaizen_ac.select(now, before, False)] == ["B"]
    assert [t["id"] for t in kaizen_ac.select(now, before, True)] == ["A", "B"]
    assert [t["id"] for t in kaizen_ac.select(now, None, False)] == ["A", "B"]


def test_a_failing_command_fails_the_run(tmp_path):
    now = tmp_path / "now.json"
    base = tmp_path / "base.json"
    base.write_text(json.dumps({"tasks": [task("B", "pending", PASS)]}), encoding="utf-8")
    now.write_text(json.dumps({"tasks": [task("B", "complete", FAIL)]}), encoding="utf-8")
    assert kaizen_ac.main(["--contract", str(now), "--base-contract", str(base)]) == 1
    now.write_text(json.dumps({"tasks": [task("B", "complete", PASS)]}), encoding="utf-8")
    assert kaizen_ac.main(["--contract", str(now), "--base-contract", str(base)]) == 0


def test_gate_commands_are_skipped_not_recursed():
    ran, failed = kaizen_ac.run_commands([task("D", "complete", ["python", "-B", "tools/kaizen_verify.py"])])
    assert (ran, failed) == (0, [])


def test_it_joins_the_slice_gate():
    assert any("kaizen_ac" in " ".join(args) for _, args in kaizen_verify.EXTRA_CHECKS)
