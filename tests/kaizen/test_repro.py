"""check_repro runs labs twice and fails on any difference (AC-K02-01-2)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import check_repro  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]


def make_lab(tmp_path, folder, body):
    lab = tmp_path / "labs" / folder
    lab.mkdir(parents=True)
    (lab / "__init__.py").write_text("", encoding="utf-8")
    (lab / "run.py").write_text(body + '\nif __name__ == "__main__":\n    main()\n', encoding="utf-8")
    (tmp_path / "labs" / "__init__.py").write_text("", encoding="utf-8")
    return tmp_path / "labs"


def test_a_seeded_lab_is_reproducible(tmp_path):
    root = make_lab(tmp_path, "f01_demo", "import random\ndef main():\n    r = random.Random(1)\n    print(r.random())")
    assert check_repro.check(["f01"], root) == []


def test_an_unseeded_lab_fails(tmp_path):
    root = make_lab(tmp_path, "ch77_demo", "import random\ndef main():\n    print(random.random())")
    problems = check_repro.check(["ch77"], root)
    assert len(problems) == 1 and "differs" in problems[0]


def test_a_failing_lab_and_a_missing_id_fail(tmp_path):
    root = make_lab(tmp_path, "ch78_demo", "def main():\n    raise SystemExit(3)")
    assert "exited 3" in check_repro.check(["ch78"], root)[0]
    assert "no runnable lab" in check_repro.check(["f09"], root)[0]


def test_ids_find_the_real_part_one_lab():
    assert [m for m, _ in check_repro.lab_modules(ROOT / "labs", "ch02")] == [
        "labs.ch02_latency_vs_throughput.queue_lab"]
