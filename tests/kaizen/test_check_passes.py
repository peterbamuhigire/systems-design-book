"""The three figure passes: missing, open, repeated reviewer and changed file are all caught."""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import check_passes as cp


def book(tmp_path, rows):
    fig = tmp_path / "figures"
    fig.mkdir()
    (fig / "a.svg").write_text("<svg/>", encoding="utf-8")
    with open(fig / "register.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerows([["label", "kind", "output_files"], ["Figure 1.1", "diagram", "figures/a.svg"], ["Table 1.1", "table", ""]])
    with open(fig / "passes.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, cp.FIELDS)
        w.writeheader()
        for n, who, opened in rows:
            w.writerow({"label": "Figure 1.1", "pass": n, "reviewer": who, "date": "2026-12-22",
                        "sha256": cp.digest(fig / "a.svg"), "found": 1, "open": opened, "notes": ""})
    return tmp_path


def test_three_clean_passes_by_three_reviewers(tmp_path):
    root = book(tmp_path, [(1, "maker", 0), (2, "second", 0), (3, "third", 0)])
    assert cp.findings(root, 3) == []


def test_problems_are_reported(tmp_path):
    root = book(tmp_path, [(1, "maker", 0), (2, "maker", 2)])
    text = " | ".join(cp.findings(root, 3))
    assert "no record of pass 3" in text and "2 open" in text and "same reviewer" in text


def test_a_change_after_the_last_pass_reopens_it(tmp_path):
    root = book(tmp_path, [(1, "a", 0), (2, "b", 0), (3, "c", 0)])
    (root / "figures" / "a.svg").write_text("<svg></svg>", encoding="utf-8")
    assert "changed since pass 3" in cp.findings(root, 3)[0]

def test_a_figure_improved_and_checked_by_a_later_pass_is_not_a_finding_for_an_earlier_one(tmp_path):
    root = book(tmp_path, [(1, "a", 0), (2, "b", 0)])
    path = root / "figures" / "passes.csv"
    rows = path.read_text(encoding="utf-8").replace(cp.digest(root / "figures" / "a.svg"), "0" * 64, 1)
    path.write_text(rows, encoding="utf-8")
    assert cp.findings(root, 1) == []
    (root / "figures" / "a.svg").write_text("<svg></svg>", encoding="utf-8")
    assert "changed since pass 2" in cp.findings(root, 1)[0]
