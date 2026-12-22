"""Build the Chapter 3 figures (Figure 3.1 the split cluster, Figure 3.2 the lab counts) as SVG, standard library only.

Run from the repository root: python figures/part1/make_ch03.py
Data comes from labs/ch03_cap_theorem/cap_lab.py with its default partition.
Drawn with figures/draw.py; see figures/DRAWING.md.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import GREY, Canvas  # noqa: E402
from labs.ch03_cap_theorem import cap_lab as lab  # noqa: E402


def fig_3_1():
    c = Canvas(312, "Three-node cluster split into one node and two nodes",
               "The same cluster is drawn twice: node A alone in Mbarara, nodes B and C in Kampala, and the link between the two cities cut. A client writes on each side. "
               "In the CP design A sees 1 of 3 nodes and refuses, while C copies its write to B, a majority, and accepts. When the link heals there is no conflict: A copies the writes it missed. "
               "In the AP design both sides accept, so A holds one write and B and C hold another. When the link heals, last writer wins and the other side's writes are lost.")

    def panel(y, title, left_ok, left, right, heal):
        c.text(2, y + 12, title, 11.5, bold=True)
        top = y + 24
        c.boundary(92, top, 82, 78, "Mbarara")
        c.boundary(226, top, 114, 78, "Kampala")
        ny, ay = top + 22, top + 40
        a = c.store(104, ny, 58, 46, "A", "focus" if left_ok else "bad")
        b = c.store(234, ny, 40, 46, "B", "focus")
        d = c.store(292, ny, 40, 46, "C", "focus")
        c.copy((d.x - 2, ay + 5), (b.x + b.w, ay + 5))
        for x in (6, 392):
            c.icon("smartphone", x, top + 20, 38, None)
            c.text(x + 19, top + 14, "client", 10.5, "middle")
        c.request((38, ay - 4), (a.x, ay - 4))
        c.text(64, ay - 10, "write", 10.5, "middle")
        c.response((a.x, ay + 14), (38, ay + 14))
        c.text(64, ay + 28, "accepted" if left_ok else "refused", 10.5, "middle")
        c.request((398, ay - 4), (d.x + d.w, ay - 4))
        c.text(369, ay - 10, "write", 10.5, "middle")
        c.response((d.x + d.w, ay + 14), (398, ay + 14))
        c.text(369, ay + 28, "accepted", 10.5, "middle")
        c.line(174, ay + 5, 226, ay + 5, 1.6, GREY, "5 4")
        c.cross(200, ay + 5, 8)
        c.text(200, ay - 12, "link cut", 10.5, "middle")
        c.text(133, top + 93, left, 10.5, "middle")
        c.text(283, top + 93, right, 10.5, "middle")
        c.text(2, top + 114, "After the link heals:", 11, bold=True)
        c.text(118, top + 114, heal, 11)

    panel(0, "CP: refuse what cannot be made consistent", False, "1 of 3 nodes", "C copies to B: a majority", "no conflict; A copies the writes it missed.")
    c.line(2, 152, 430, 152, 0.9, GREY)
    panel(164, "AP: accept on every side, reconcile later", True, "holds A's write only", "C copies to B: C's write only", "last writer wins; the other side's writes are lost.")
    return c


def writes_by_phase(mode):
    """The lab's traffic, counted by phase and by the node written through: {(phase, via): (accepted, refused)}."""
    cl, out, n = lab.Cluster(mode), {}, 0
    for phase in range(3):
        if phase == 1:
            cl.partition("A", "BC")
        elif phase == 2:
            cl.heal()
        for _ in range(100):
            for via in "AC":
                n += 1
                ok = cl.write(via, f"{via}{n}")
                yes, no = out.get((phase, via), (0, 0))
                out[phase, via] = (yes + ok, no + (not ok))
                cl.read("C" if via == "A" else "A")
    run = lab.run(mode)
    assert {k: run[k] for k in cl.stats} == cl.stats
    return out, run


def fig_3_2():
    (cp, cs), (ap, as_) = writes_by_phase("CP"), writes_by_phase("AP")
    lost = as_["acked_writes_lost_at_heal"]
    assert cs["acked_writes_lost_at_heal"] == 0 and lost == ap[1, "A"][0]
    c = Canvas(218, "Writes accepted and refused by CP and AP clusters through a partition, from the lab",
               "Two grids, one for each design. The columns are the three phases: link healthy, link cut and link healed. The rows are writes sent through A and through C, and each cell stands for 100 writes. "
               f"The CP cluster accepts every cell but one: the {cs['writes_rejected']} writes through A while the link is cut are refused, so it accepts {cs['writes_ok']} and refuses {cs['writes_rejected']}. "
               f"The AP cluster accepts all {as_['writes_ok']} and refuses none, but the {lost} it accepted through A during the cut are lost when the link heals.")
    x0, w, h = 58, 88, 28
    for i, words in enumerate(("link healthy", "link cut", "link healed")):
        c.text(x0 + (i + 0.5) * w, 14, words, 11, "middle", True)
    for (cells, st, name), y in zip(((cp, cs, "CP"), (ap, as_, "AP")), (24, 100)):
        c.text(2, y + h + 4, name, 13, bold=True)
        for r, via in enumerate("AC"):
            c.text(x0 - 6, y + r * h + 18, f"via {via}", 10.5, "end")
            for p in range(3):
                yes, no = cells[p, via]
                gone = name == "AP" and (p, via) == (1, "A")
                c.tile(x0 + p * w, y + r * h, w, h, f"{no or yes}", "bad" if no else "plain" if gone else "focus")
        c.text(x0 + 3 * w + 12, y + 14, f"{st['writes_ok']} accepted", 11, bold=True)
        c.text(x0 + 3 * w + 12, y + 30, f"{st['writes_rejected'] or 'none'} refused", 11)
        if st["acked_writes_lost_at_heal"]:
            c.text(x0 + 3 * w + 12, y + 46, f"{lost} lost at heal", 11)
    c.key(x0, 184, [("focus", "accepted"), ("bad", "refused")])
    c.key(x0, 204, [("plain", "accepted, then lost when the link healed")])
    return c


FIGS = {"figure_3_1": fig_3_1, "figure_3_2": fig_3_2}


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print("wrote", f"figures/part1/{name}.svg")


if __name__ == "__main__":
    main()
