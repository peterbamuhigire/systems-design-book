"""Build Figure G.1, the drawn key to every diagram in the book, as SVG, standard library only.

Run from the repository root: python figures/appendix/make_appendix.py
Drawn with figures/draw.py, so the key shows the very shapes the diagrams use.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from draw import GREY, Canvas  # noqa: E402


def fig_g_1():
    c = Canvas(346, "The shapes and arrows of the book's diagrams",
               "A key in three groups. Things: a person is a head and shoulders, a client is a box with a slanted top-left corner, a service is a rounded box, a data store is a cylinder, "
               "a queue is a row of slots and an external system is a box with a double outline. States: a highlighted part is pale blue, a failed or slow part is pale orange with slanting lines and a boundary is a dashed box. "
               "Links: a request is a solid line with a filled head, a response a dashed line with an open head, an asynchronous message a solid line with an envelope, a data copy a double line, a failed link carries a cross, a tick marks something accepted and a numbered circle marks a step. A dashed line down from a box means that time runs down the page.")
    c.text(2, 12, "Things", 12, bold=True)
    c.person(36, 24)
    c.client(84, 26, 56, 30)
    c.service(158, 26, 56, 30)
    c.store(236, 20, 44, 40)
    c.queue(300, 30, 62, 24, 4)
    c.external(376, 26, 54, 30)
    for x, s in ((36, "person"), (112, "client"), (186, "service"), (258, "data store"), (331, "queue or log"), (403, "external")):
        c.text(x, 76, s, 10.5, "middle")
    c.line(2, 90, 430, 90, 0.6)
    c.text(2, 108, "States and edges", 12, bold=True)
    c.service(8, 120, 92, 34, "", "focus")
    c.service(170, 120, 92, 34, "", "bad")
    c.boundary(330, 120, 98, 34, "its name")
    for x, s in ((54, "the part to look at"), (216, "failed or slow"), (379, "boundary")):
        c.text(x, 170, s, 10.5, "middle")
    c.line(2, 184, 430, 184, 0.6)
    c.text(2, 202, "Links", 12, bold=True)
    links = [("request", c.request), ("response", c.response), ("asynchronous message", c.message), ("data copy", c.copy)]
    for i, (name, draw) in enumerate(links):
        y = 222 + i * 28
        draw((8, y), (92, y))
        c.text(104, y + 4, name, 10.5)
    c.request((248, 222), (332, 222))
    c.cross(286, 222)
    c.text(344, 226, "failed", 10.5)
    c.step(290, 250, 1)
    c.text(344, 254, "step 1", 10.5)
    c.tick(290, 278)
    c.text(344, 282, "accepted", 10.5)
    c.service(384, 212, 46, 20, "part")
    c.line(407, 232, 407, 300, 0.9, GREY, "3 3")
    c.text(430, 316, "time runs down", 10.5, "end")
    c.text(2, 340, "A label on the line says what travels along it.", 11)
    return c


if __name__ == "__main__":
    fig_g_1().save(HERE / "figure_g_1.svg")
    print("wrote figures/appendix/figure_g_1.svg")
