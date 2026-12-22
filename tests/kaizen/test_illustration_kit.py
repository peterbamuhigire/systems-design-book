"""Drawing rules shared by every opening picture: hands have the thumb on the right side, aprons do not cross themselves."""
import importlib.util
import os
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
KIT = pathlib.Path(os.environ.get("KIT_UNDER_TEST", ROOT / "figures" / "illustrations" / "kit.py"))


@pytest.fixture
def kit(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "figures" / "illustrations"))
    spec = importlib.util.spec_from_file_location("kit_under_test", KIT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def thumb_side(kit, monkeypatch, face, hand, kind="flat", view="profile"):
    """'far' when the thumb of a hand held out in front is drawn above the fingers, away from the reader."""
    seen = {}
    real = kit.hand
    monkeypatch.setattr(kit, "hand", lambda *a, **k: seen.setdefault(len(seen), a) and real(*a, **k))
    c = kit.Canvas("t", "d")
    ang = 0 if face == "right" else 180
    x = 700 if face == "right" else 300
    p = kit.Person(c, 500, 900, 800, view=view, face=face, who=3, **{hand: kit.at(x, 500, kind, angle=ang)})
    p._arm(hand)
    a = next(iter(seen.values()))
    mirror, (tx, ty) = a[11], kit.HANDS[kind]["over"][-1][0][-1]
    m = -1 if mirror else 1
    down = ty * m * (1 if ang == 0 else -1)
    return "near" if down > 0 else "far"


@pytest.mark.parametrize("face", ["right", "left"])
def test_near_palm_on_a_table_has_its_thumb_on_the_far_side(kit, monkeypatch, face):
    assert thumb_side(kit, monkeypatch, face, "near") == "far"


@pytest.mark.parametrize("face", ["right", "left"])
def test_far_palm_on_a_table_has_its_thumb_on_the_near_side(kit, monkeypatch, face):
    assert thumb_side(kit, monkeypatch, face, "far") == "near"


@pytest.mark.parametrize("face", ["right", "left"])
def test_apron_outline_does_not_cross_itself(kit, monkeypatch, face):
    c = kit.Canvas("t", "d")
    p = kit.Person(c, 500, 900, 800, view="tq", face=face, who=3, apron="#FFFFFF")
    got = []
    monkeypatch.setattr(c, "shape", lambda pts, *a, **k: got.append([q[:2] for q in pts]))
    p._apron()
    q = got[0]
    turn = lambda a, b, d: (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])
    n = len(q)
    for i in range(n):
        for j in range(i + 2, n - (i == 0)):
            a, b, d, e = q[i], q[(i + 1) % n], q[j], q[(j + 1) % n]
            assert not (turn(a, b, d) * turn(a, b, e) < 0 and turn(d, e, a) * turn(d, e, b) < 0), f"sides {i} and {j} cross"
