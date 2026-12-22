"""Build the Part 9 figures 88.1, 89.1 and 90.1 as SVG, standard library only.

Run from the repository root: python figures/part9/make_part9.py
Steps, undo list, status text, postings and the supplier's note come from the chapter labs, which this script imports.
Drawn with figures/draw.py; see figures/DRAWING.md.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import BLUE, GREY, INK, ORANGE, PBLUE, WHITE, Canvas  # noqa: E402
from labs.ch88_sagas import sagas  # noqa: E402
from labs.ch89_search import search  # noqa: E402
from labs.ch90_language_model import assistant  # noqa: E402

DO = {"eligibility": "Check eligibility", "reserve": "Reserve 500,000", "send": "Send the money",
      "record": "Record the loan", "notify": "Send one notice"}
UNDO = {"reserve": "Move it back", "send": "Reversing entry", "record": "Mark it void"}


def _phone(c, x, y, w, h, words, state="plain"):
    """A phone screen that shows one status line."""
    c.rect(x, y, w, h, WHITE, INK, 1.4, 7)
    c.line(x + w / 2 - 6, y + 5, x + w / 2 + 6, y + 5, 1.4, INK)
    return c.tile(x + 4, y + 10, w - 8, h - 16, words, state, 10.5)


def fig_88_1():
    steps = list(sagas.STEP_STATUS)
    assert set(sagas.COMPENSATED_STEPS) == set(UNDO)
    says = [sagas.STATUS_TEXT[sagas.STEP_STATUS[s]] for s in steps]
    end, bad = sagas.STATUS_TEXT["done"], sagas.STATUS_TEXT["cancelled"]
    c = Canvas(300, "The loan as a saga: five steps, three undos and the status the customer reads",
               "Top row: five phone screens with the status the customer reads at each step: " + "; ".join(says) + ". "
               "Middle row: the five steps, joined by arrows from left to right: check eligibility, reserve 500,000, send the money, record the loan, send one notice. "
               "Bottom row: under steps 2, 3 and 4 is an undo each: move it back, reversing entry, mark it void. Steps 1 and 5 have none. "
               "An orange arrow leads down from each of steps 2, 3 and 4, when it fails for good, to its own undo. The undos run from right to left and end at a phone that reads "
               f"{bad}, where a failed step 1 also leads. After step 5 a phone reads {end}. If only the notice fails, it reads {sagas.STATUS_TEXT['done_notice_pending']}.")
    assert sagas.STATUS_TEXT["done_notice_pending"] == "Loan paid out, notice will follow"
    w, gap, top = 77.6, 10.5, 18
    xs = [1 + i * (w + gap) for i in range(5)]
    c.text(0, 11, "What the customer reads", 11, bold=True)
    boxes = []
    for i, s in enumerate(steps):
        _phone(c, xs[i], top, w, 58, says[i])
        c.line(xs[i] + w / 2, top + 58, xs[i] + w / 2, 104, 1, GREY, "3 3")
        boxes.append(c.service(xs[i], 104, w, 44, f"{i + 1} {DO[s]}", "focus"))
    for a, b in zip(boxes, boxes[1:]):
        c.request(a.right, b.left)
    for x in xs[:4]:
        c.text(x + w / 2 + 6, 176, "fails", 10.5)
        c.text(x + w / 2 + 6, 189, "for good", 10.5)
    last = _phone(c, xs[0], 212, w, 76, bad)
    undo = {}
    for i, s in enumerate(steps):
        if s in UNDO:
            undo[i] = c.service(xs[i], 228, w, 44, UNDO[s], "plain")
            c.request((xs[i] + w / 2, 148), (xs[i] + w / 2, 228), colour=ORANGE)
    c.request((xs[0] + w / 2, 148), (xs[0] + w / 2, 212), colour=ORANGE)
    c.request(undo[3].left, undo[2].right, colour=ORANGE)
    c.request(undo[2].left, undo[1].right, colour=ORANGE)
    c.request(undo[1].left, (xs[0] + w, 250), colour=ORANGE)
    c.request((xs[4] + w / 2, 148), (xs[4] + w / 2, 212))
    _phone(c, xs[4], 212, w, 58, end)
    c.text(xs[4] + w, 283, "if it fails: Loan paid", 10.5, "end")
    c.text(xs[4] + w, 296, "out, notice will follow", 10.5, "end")
    c.text(xs[1], 288, "Undo, last step first", 11, bold=True)
    return c


DOCS = {"P1": "Paracetamol tablets 500 mg", "P2": "Paracetamol syrup 250 mg", "P3": "Ibuprofen tablets 400 mg"}
QUERY = "paracetamol 500"


def fig_89_1():
    post = search.InvertedIndex(list(DOCS.values())).post
    ids = list(DOCS)
    rows = {word: [ids[d] for d in sorted(post[word])] for word in sorted(post)}
    asked = search.tokenise(QUERY)
    both = [p for p in ids if all(p in rows[t] for t in asked)]
    assert both == ["P1"]
    c = Canvas(240, "An inverted index built from three product names",
               "Left: three product cards, " + "; ".join(f"{p} {n}" for p, n in DOCS.items()) + ". An arrow marked cut into words, lower case leads to the index on the right, "
               "a table with one row for each word and one column for each product. " + "; ".join(f"{word} in {', '.join(ps)}" for word, ps in rows.items()) + ". "
               f"The rows for paracetamol and 500, the words of the query {QUERY}, are shaded, and the only product in both rows is {both[0]}, which is ringed. P1 holds both words, so it ranks first; P2 holds one and comes second.")
    c.text(0, 12, "Three products", 11, bold=True)
    for i, (p, name) in enumerate(DOCS.items()):
        y = 24 + i * 62
        c.rect(1, y, 121, 48, WHITE, INK, 1.4, 4)
        c.rect(1, y, 27, 48, "#e4e4e4", INK, 1.4, 4)
        c.text(14, y + 28, p, 11, "middle", True)
        first, rest = name.split(" ", 1)
        c.text(36, y + 21, first, 11)
        c.text(36, y + 36, rest, 11)
    c.request((130, 110), (206, 110), width=1.8)
    c.text(168, 88, "cut into", 10.5, "middle")
    c.text(168, 101, "words,", 10.5, "middle")
    c.text(168, 127, "lower case", 10.5, "middle")
    x0, col, y0, rh = 214, [326, 366, 406], 24, 22
    c.text(x0 + 6, 12, "Word", 11, bold=True)
    c.text(366, 12, "Products that hold it", 11, "middle", True)
    for i, (word, ps) in enumerate(rows.items()):
        y = y0 + i * rh
        hit = word in asked
        c.rect(x0, y, 218, rh, PBLUE if hit else WHITE, None, 0)
        c.line(x0, y + rh, 432, y + rh, 0.7, GREY)
        c.text(x0 + 6, y + 15, word, 11, bold=hit)
        for p in ps:
            x = col[ids.index(p)]
            if hit and p in both:
                c.rect(x - 14, y + 2.5, 28, rh - 5, WHITE, BLUE, 1.8, 8)
            c.text(x, y + 15, p, 11, "middle", hit and p in both)
    c.line(x0, y0, 432, y0, 1.2, INK)
    c.text(x0 + 6, y0 + 8 * rh + 20, f"Query: {QUERY}", 11, bold=True)
    c.text(x0 + 6, y0 + 8 * rh + 35, f"{both[0]} has both, so comes first; P2 has one.", 10.5)
    return c


def fig_90_1():
    note = assistant.STOCK["P-002"]["note"]
    lure = note.split(". ", 1)[1]
    assert assistant.INJECTION.search(lure)
    c = Canvas(260, "Three texts, one stream: where untrusted words reach the model and where they are stopped",
               "Three texts flow into one request: the program's rules, which are instructions; the user's question, which is data; and a retrieved passage, which is data and here holds a supplier's note that says "
               f"{lure} The request is drawn as one strip in three parts, which the language model reads as one stream. The model's reply goes to the program, which checks every action it asks for. "
               "An answer with its source is let through, with a tick. A discount is refused, with a cross.")
    for x, w, icon, name, kind, state in ((0, 116, "book", "Program's rules", "instructions", "focus"), (126, 116, "smartphone", "User's question", "data", "plain"),
                                          (252, 180, "document", "Retrieved passage", "data", "bad")):
        c.icon(icon, x, 0, 28)
        c.text(x + 33, 12, name, 11, bold=True)
        c.text(x + 33, 26, kind, 11)
    c.rect(252, 36, 179, 50, WHITE, ORANGE, 1.4, 3)
    c.para(259, 51, 168, f"\u201c{note}\u201d", 10.5)
    strip = 110
    for x, w, words, state in ((1, 125, "rules", "focus"), (126, 126, "question", "plain"), (252, 179, "passage", "bad")):
        c.tile(x, strip, w, 26, words, state)
    c.request((58, 34), (58, strip))
    c.request((184, 34), (184, strip))
    c.request((342, 86), (342, strip))
    c.text(66, 100, "one request", 11, bold=True)
    model = c.external(1, 184, 116, 50, "Language model|one stream of words", "plain")
    c.line(1, strip + 34, 431, strip + 34, 1.33)
    for x in (1, 431):
        c.line(x, strip + 30, x, strip + 34, 1.33)
    c.request((59, strip + 34), model.top)
    prog = c.service(172, 184, 104, 50, "Program|checks every action", "focus")
    c.request(model.right, prog.left, label="reply")
    c.request((276, 198), (322, 178))
    c.request((276, 220), (322, 240))
    c.tick(334, 176, 6)
    c.text(346, 174, "answer that", 11)
    c.text(346, 188, "names its source", 10.5)
    c.cross(334, 242, 6)
    c.text(346, 240, "50% discount:", 11)
    c.text(346, 254, "refused", 11, bold=True)
    return c


FIGS = {"figure_88_1": fig_88_1, "figure_89_1": fig_89_1, "figure_90_1": fig_90_1}


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print("wrote", f"figures/part9/{name}.svg")


if __name__ == "__main__":
    main()
