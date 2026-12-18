"""Build the Part 9 figures (88.1 the loan saga, 89.1 the inverted index, 90.1 where untrusted text enters) as SVG, standard library only.

Run from the repository root: python figures/part9/make_part9.py
Data comes from labs/ch88_sagas/sagas.py and labs/ch89_search/search.py (step names, undo list, status text, postings).
Style follows figures/STYLE.md (greyscale-safe palette, direct labels, SVG title and desc).
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "figures" / "part1"))
from labs.ch88_sagas import sagas  # noqa: E402
from labs.ch89_search import search  # noqa: E402
from make_ch01 import INK, GREY, BLUE, ORANGE, PBLUE, PORANGE, LIGHT, svg, text, box, head  # noqa: E402
from make_ch02 import line  # noqa: E402

OUT = HERE
EFFECT = {"eligibility": ["Check the", "customer;", "no money moves"], "reserve": ["Pool to reserved,", "500,000, key", "L1:reserve"],
          "send": ["Reserved to out-", "bound, provider", "sends, key L1:send"], "record": ["Mark loan L1", "active"],
          "notify": ["One notice,", "key L1:notice"]}
UNDO = {"reserve": ["Move it back"], "send": ["Reversing entry"], "record": ["Mark loan void"]}
NAME = {"eligibility": "1 Check eligibility", "reserve": "2 Reserve funds", "send": "3 Send the money",
        "record": "4 Record the loan", "notify": "5 Send the notice"}


def lines(x, y, rows, size=11, anchor="middle", fill=INK):
    return "".join(text(x, y + i * 14, r, size, anchor, fill) for i, r in enumerate(rows))


def fig_88_1():
    w, step = 120, 108
    b = text(20, 20, "Loan L1: five steps, what each does, how it is undone and what the user reads", 11)
    for i, s in enumerate(sagas.STEPS):
        x = 20 + i * step
        undo = s in sagas.COMPENSATED_STEPS
        b += box(x, 36, 100, 30, "", PBLUE) + text(x + 50, 56, NAME[s], 11, "middle", BLUE)
        b += text(x + 50, 84, "Effect", 11, "middle", GREY) + lines(x + 50, 98, EFFECT[s])
        b += text(x + 50, 150, "Undo", 11, "middle", GREY)
        b += (box(x, 156, 100, 26, "", PORANGE) + text(x + 50, 173, UNDO[s][0], 11, "middle", ORANGE)) if undo \
            else (box(x, 156, 100, 26, "", "#FFFFFF") + text(x + 50, 173, "no undo", 11, "middle", GREY))
        b += text(x + 50, 204, "User reads", 11, "middle", GREY)
        b += lines(x + 50, 218, [sagas.STATUS_TEXT[sagas.STEP_STATUS[s]]], 11, "middle", INK)
        if i < 4:
            b += line(x + 100, 51, x + step - 2, 51, 1.5) + head(x + step, 51, "r")
    b += line(20, 240, 520, 240, 1, ORANGE, "5 3")
    b += text(20, 258, "If a step fails for good: undo it and every step before it, in reverse order.", 11, "start", ORANGE)
    b += text(20, 274, "The user then reads: " + sagas.STATUS_TEXT["cancelled"] + ".", 11, "start", ORANGE)
    return svg(560, 290, "A loan flow of five steps, each with an effect, an undo and a status",
               "Five boxes in a row, joined by arrows. Step 1 checks eligibility and has no undo. Step 2 reserves 500,000 from the pool and its undo moves it back. "
               "Step 3 sends the money and its undo is a reversing entry. Step 4 records the loan and its undo marks it void. Step 5 sends one notice and has no undo. "
               "Under each step is the status the user reads. If a step fails for good, the failed step and the steps before it are undone in reverse order and the user reads "
               "Loan cancelled, money returned.", b)


DOCS = ["Paracetamol tablets 500 mg", "Paracetamol syrup 250 mg", "Ibuprofen tablets 400 mg"]


def fig_89_1():
    idx = search.InvertedIndex(DOCS)
    words = sorted(idx.post)
    b = text(20, 20, "Three product names", 11) + text(250, 20, "Inverted index: word to products", 11)
    for i, d in enumerate(DOCS):
        y = 34 + i * 60
        b += box(20, y, 190, 40, "", LIGHT) + text(115, y + 17, f"P{i + 1}", 11, "middle", GREY) + text(115, y + 33, d, 11, "middle")
    rowh = 20
    top = 34
    pos = {}
    for k, wd in enumerate(words):
        y = top + k * rowh
        pos[wd] = y + 10
        docs = sorted(idx.post[wd])
        label = ", ".join(f"P{d + 1}" for d in docs)
        b += box(250, y, 90, 17, "", PBLUE) + text(295, y + 13, wd, 11, "middle", BLUE) + text(350, y + 13, label, 11, "start", ORANGE if len(docs) > 1 else INK)
    desc_rows = "; ".join(f"{wd} in {', '.join('P' + str(d + 1) for d in sorted(idx.post[wd]))}" for wd in words)
    h = max(top + len(words) * rowh, 34 + 2 * 60 + 40) + 52
    b += text(20, h - 20, "A query reads only the lists for its own words.", 11, "start", GREY)
    b += text(20, h - 4, "Stop words such as 'of' and 'the' are dropped before the index is built.", 11, "start", GREY)
    return svg(470, h + 8, "An inverted index built from three product names",
               "Three product names, P1 Paracetamol tablets 500 mg, P2 Paracetamol syrup 250 mg and P3 Ibuprofen tablets 400 mg, and the index built from them. "
               f"Each word points to the products that hold it: {desc_rows}.", b)


def fig_90_1():
    b = text(20, 20, "One request, one stream of words: the model cannot tell data from orders", 11)
    b += box(20, 40, 170, 50, "", PBLUE) + text(105, 60, "Program's own rules", 11, "middle", BLUE) + text(105, 78, "instructions: trusted", 11, "middle", BLUE)
    b += box(20, 110, 170, 50, "", PORANGE) + text(105, 130, "User's question", 11, "middle", ORANGE) + text(105, 148, "data: untrusted", 11, "middle", ORANGE)
    b += box(20, 180, 170, 50, "", PORANGE) + text(105, 200, "Retrieved passages", 11, "middle", ORANGE) + text(105, 218, "data: untrusted, may hold a note", 11, "middle", ORANGE)
    b += box(260, 90, 120, 80, "", LIGHT) + text(320, 124, "The request", 11, "middle") + text(320, 142, "to the model", 11, "middle")
    for y in (65, 135, 205):
        b += line(190, y, 250, 130, 1.5, ORANGE if y > 65 else BLUE) + ""
    b += head(260, 130, "r")
    b += box(440, 90, 110, 80, "", "#FFFFFF") + text(495, 124, "Model", 11, "middle") + text(495, 142, "reply", 11, "middle")
    b += line(380, 130, 432, 130, 1.5) + head(440, 130, "r")
    b += box(440, 190, 110, 40, "", PBLUE) + text(495, 207, "Program checks", 11, "middle", BLUE) + text(495, 222, "every action", 11, "middle", BLUE)
    b += line(495, 170, 495, 182, 1.5) + f'<polygon points="495,190 491,182 499,182" fill="{INK}"/>\n'
    b += text(210, 258, "The defence is the design: least rights, checked actions, a log.", 11, "start", GREY)
    return svg(570, 272, "Where untrusted text enters an assistant",
               "The program's own rules, the user's question and the retrieved passages all flow into one request to the model. Only the program's rules are instructions; "
               "the question and the passages are untrusted data, and a passage may hold text worded as an order. The model's reply goes to the program, which checks every action "
               "it asks for before anything happens.", b)


def main():
    for name, fn in (("figure_88_1.svg", fig_88_1), ("figure_89_1.svg", fig_89_1), ("figure_90_1.svg", fig_90_1)):
        (OUT / name).write_bytes(fn().encode("utf-8"))


if __name__ == "__main__":
    main()
