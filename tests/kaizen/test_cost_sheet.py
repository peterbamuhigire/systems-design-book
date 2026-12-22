"""SK-30: infrastructure cost sheet; method in F10, prices in Table D.3, drill in Ch 85, Ch 29."""
from pathlib import Path

from labs.f10_maths import cost_sheet as cs

ROOT = Path(__file__).resolve().parents[2]


def test_cost_sheet_cells():
    good = cs.video_service()
    assert good == {"requests": 480_000, "storage": 8_000_000, "egress": 240_000_000, "total": 248_480_000}
    assert cs.dollars(good["total"]) == "$248.48"
    assert cs.dollars(cs.wrong_model()["total"]) == "$40.48"


def test_book_carries_the_sheet():
    app = (ROOT / "book/appendices.md").read_text(encoding="utf-8")
    assert "**Table D.3.**" in app and "$248.48" in app and "20 Dec 2026" in app
    assert "$248.48" in (ROOT / "book/part0.md").read_text(encoding="utf-8")
    assert "*Cost drill.*" in (ROOT / "book/part8.md").read_text(encoding="utf-8")
    assert "Price a pay-per-request bill" in (ROOT / "book/part3.md").read_text(encoding="utf-8")
    assert "cost line" in (ROOT / "docs/plans/kaizen/TEMPLATE.md").read_text(encoding="utf-8")
