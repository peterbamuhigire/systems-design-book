"""tools/build_all.py: the release build checks the house style of every finished PDF."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import build_all


def test_the_build_checks_the_house_style_of_every_pdf(monkeypatch, tmp_path):
    pdfs = tmp_path / "build" / "pdf"
    (pdfs / "part-1").mkdir(parents=True)
    (tmp_path / "build" / "master" / "pdf").mkdir(parents=True)
    for name in ("build/master/pdf/book.pdf", "build/pdf/book.pdf", "build/pdf/part-1/ch1.pdf"):
        (tmp_path / name).write_bytes(b"")
    steps = {}
    monkeypatch.setattr(build_all, "ROOT", tmp_path)
    monkeypatch.setattr(build_all, "extract_all", lambda: None)
    monkeypatch.setattr(build_all, "step", lambda name, args: steps.update({name: args}))
    build_all.main(["--final"])
    args = steps["house style"]
    assert args[0] == "tools/check_house_style.py"
    assert sorted(args[1:]) == ["build/pdf/book.pdf", "build/pdf/part-1/ch1.pdf"]


def test_the_build_sets_and_extracts_the_answers_book(monkeypatch, tmp_path):
    (tmp_path / "build" / "master" / "pdf").mkdir(parents=True)
    (tmp_path / "build/master/pdf/book.pdf").write_bytes(b"")
    calls = []

    def step(name, args):
        calls.append(args)
        if "--meta" in args:
            __import__("pathlib").Path(args[-1]).write_text("file\n" + name + "\n", encoding="utf-8")
    monkeypatch.setattr(build_all, "ROOT", tmp_path)
    monkeypatch.setattr(build_all, "step", step)
    monkeypatch.setattr(build_all.extract, "update_meta", lambda path, rows: None)
    build_all.main([])
    assert ["tools/answers.py"] in calls
    assert any(c[:4] == ["tools/extract.py", "--master", "build/master/pdf/answers.pdf", "--answers"] for c in calls)
