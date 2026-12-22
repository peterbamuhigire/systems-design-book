"""Build the Part 4 figures 31.1 to 34.1 as SVG, standard library only.

Run from the repository root: python figures/part4/make_part4.py
Every number comes from the chapter labs, which this script imports and runs with their default seeds.
Drawn with figures/draw.py; see figures/DRAWING.md.
"""
import collections
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "figures")]
from draw import BLUE, GREY, INK, ORANGE, PORANGE, WHITE, Canvas  # noqa: E402
from labs.ch31_taxi_park import taxi_park_lab as park  # noqa: E402
from labs.ch32_savings_splitter import splitter_lab as splitter  # noqa: E402
from labs.ch33_chess_validator import chess_lab as chess  # noqa: E402
from labs.ch34_distributed_log import momo_log_lab as momo  # noqa: E402

MINUS = "\u2212"
SQUARE = "#e4e4e4"  # the dark squares of a chessboard


def fig_31_1():
    first = park.Park(strategy=park.FirstFit).arrive("boda-1").number
    best = park.Park(strategy=park.BestFit).arrive("boda-1").number
    bays = park.Park().bays
    c = Canvas(270, "The taxi park: one lock round choose and take, and a strategy that can be swapped",
               "Two attendants with phones ask the park for a bay for a boda-boda. Inside the park a dashed line marked one lock holds two steps, and the second attendant waits until the first has finished both: 1, choose a bay, and 2, mark it taken. "
               "Step 1 calls the Strategy interface, which has two methods, choose and released, and gets a bay back. Two classes fit behind the interface: first fit, order n, and best fit, order log n. "
               f"Step 2 leads to one bay, which one depending on the strategy, in the row at the bottom: {len(bays)} bays, 6 large, 20 medium and 30 small, with the large ones nearest the gate. "
               f"For the first boda-boda, first fit gives bay {first}, a large one, and best fit gives bay {best}, a small one.")
    for y in (18, 80):
        c.icon("smartphone", 2, y, 30)
        c.request((32, y + 15), (124 if y == 18 else 112, y + 15))
    c.text(0, 126, "two attendants", 10.5)
    c.text(72, 28, "a bay?", 10.5, "middle")
    c.text(72, 90, "waits", 10.5, "middle")
    c.boundary(112, 4, 122, 124, "One lock")
    one = c.service(124, 24, 98, 34, "1 Choose a bay", "focus")
    two = c.service(124, 82, 98, 34, "2 Mark it taken", "focus")
    c.request(one.bottom, two.top)
    strat = c.service(302, 12, 128, 52, "Strategy|choose(size) released(bay)", "plain")
    c.request((222, 34), (302, 34), label="size")
    c.response((302, 50), (222, 50), label="bay", side="below")
    ff = c.service(290, 90, 66, 44, "First fit|O(n)")
    bf = c.service(364, 90, 66, 44, "Best fit|O(log n)")
    c.line(ff.cx, 90, ff.cx, 64)
    c.line(bf.cx, 90, bf.cx, 64)
    c.text(360, 81, "or", 10.5, "middle")
    width = {park.Size.LARGE: 17, park.Size.MEDIUM: 7.2, park.Size.SMALL: 4.6}
    x, y, mid = 28, 206, {}
    groups = collections.OrderedDict()
    for b in bays:
        w = width[b.size]
        hot = b.number in (first, best)
        c.tile(x, y, w, 28, "", "focus" if hot else "plain")
        mid[b.number] = x + w / 2
        groups.setdefault(b.size, [x, x, b.number, b.number])
        groups[b.size][1], groups[b.size][3] = x + w, b.number
        x += w + (0 if b.number + 1 < len(bays) and bays[b.number + 1].size == b.size else 8)
    c.line(173, 116, 173, 172, 1.4)
    c.circle(173, 172, 2.4, INK, None, 0)
    c.request((173, 172), (mid[first], 172), (mid[first], 206))
    c.request((173, 172), (mid[best], 172), (mid[best], 206))
    c.text(180, 150, "for the first boda-boda of the day", 10.5)
    c.text(mid[first] + 8, 190, f"first fit: bay {first}", 11, "start", True)
    c.text(mid[best] + 8, 190, f"best fit: bay {best}", 11, "start", True)
    c.text(187, 169, "or", 10.5)
    c.text(0, 224, "gate", 10.5)
    for size, words in ((park.Size.LARGE, "large"), (park.Size.MEDIUM, "medium"), (park.Size.SMALL, "small")):
        a, b, lo, hi = groups[size]
        c.line(a, 239, b, 239, 1, GREY)
        c.text((a + b) / 2, 252, f"{hi - lo + 1} {words}", 11, "middle", True)
        c.text((a + b) / 2, 266, f"bays {lo} to {hi}", 10.5, "middle")
    return c


def fig_32_1():
    exp = splitter.season()
    bal, wrong = splitter.balances(exp)
    moves = splitter.greedy_settle(bal)
    many = splitter.naive_count(exp)
    assert sum(bal) == 0 and wrong == 0 and splitter.optimal_count(bal) == len(moves)
    who = splitter.MEMBERS
    debt = ["Draru", "Ekwaro", "Chebet", "Gimei"]
    owed = ["Faraja", "Hadijah", "Byaruhanga", "Akello"]
    owe = -sum(b for b in bal if b < 0)
    said = "; ".join(f"{who[d]} pays {who[k]} {x:,}" for d, k, x in sorted(moves, key=lambda m: (debt.index(who[m[0]]), owed.index(who[m[1]]))))
    c = Canvas(250, "A season of expenses netted to eight balances and settled in seven transfers",
               f"Left: {len(exp)} expenses, which would take {many:,} transfers to settle share by share. An arrow leads to eight members' balances. "
               f"Four members owe {owe:,} shillings in all and stand on the left; four are owed the same {owe:,} and stand on the right, so the balances sum to zero. "
               f"{len(moves)} arrows from the first four to the others are the transfers: {said}.")
    c.icon("receipt", 6, 74, 34)
    c.icon("receipt", 22, 84, 34)
    c.icon("receipt", 38, 94, 34)
    c.text(0, 146, f"{len(exp)} expenses", 11, bold=True)
    c.para(0, 166, 84, f"Share by share: {many:,} transfers", 10.5)
    for k, words in enumerate(("Netted to", f"{len(bal)} balances:", f"{len(moves)} transfers")):
        c.text(0, 200 + 13 * k, words, 10.5)
    c.request((78, 108), (112, 108), width=1.8)
    c.text(155, 11, "Four owe, shillings", 11, "middle", True)
    c.text(430, 11, "Four are owed, shillings", 11, "end", True)
    c.text(268, 11, f"{len(moves)} transfers", 11, "middle", True)
    y0, gap, h = 22, 54, 38
    left = {m: c.tile(116, y0 + i * gap, 78, h, f"{m}|{MINUS}{-bal[who.index(m)]:,}", None) for i, m in enumerate(debt)}
    right = {m: c.tile(347, y0 + i * gap, 83, h, f"{m}|+{bal[who.index(m)]:,}", "focus") for i, m in enumerate(owed)}
    for d, k, x in moves:
        a, b = left[who[d]], right[who[k]]
        i, j = debt.index(who[d]), owed.index(who[k])
        assert j - i in (0, 1) or (i, j) == (3, 3), (d, k)
        p = a.at("right", 0.3 if i == j else 0.7) if i < 3 else a.at("right", 0.7)
        q = b.at("left", 0.7 if i == j else 0.3)
        c.request(p, (q[0], q[1]))
        c.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 4, f"{x:,}", 10.5, "middle", clear=True)
    y = y0 + 3 * gap + h + 20
    c.text(155, y, f"{MINUS}{owe:,}", 11, "middle", True)
    c.text(388, y, f"+{owe:,}", 11, "middle", True)
    c.text(268, y, "sum: 0", 11, "middle", True)
    c.line(116, y - 14, 194, y - 14, 1, INK)
    c.line(347, y - 14, 430, y - 14, 1, INK)
    return c


PIN = "4r2k/8/8/8/8/8/4N3/4K3 w - - 0 1"  # a knight pinned to its king by a rook


def fig_33_1():
    pos = chess.Position(PIN)
    pseudo, legal = pos.pseudo_moves(), pos.legal_moves()
    start, pub = chess.EXPECTED["start"]
    p4, pub4 = chess.EXPECTED["position 4"]
    got = [chess.perft(chess.Position(start), d) for d in (1, 2, 3)]
    full = chess.perft(chess.Position(p4), 2)
    cut = chess.perft(chess.Position(p4, rules=frozenset(["promotion"])), 2)
    assert got == pub[:3] and full == pub4[1]
    by = collections.Counter(pos.board[m[0]] for m in pseudo)
    assert {pos.board[m[0]] for m in legal} == {"K"} and len(legal) == by["K"]
    c = Canvas(284, "One filter for legal moves, and perft counts as the proof",
               "Two chessboards show the same position: a white king on e1, a white knight in front of it on e2 and a black rook on e8 that attacks down the file; the black king is on h8. "
               f"On the left, dots mark the {len(pseudo)} pseudo-legal moves, {by['N']} for the knight and {by['K']} for the king. Between the boards is the filter: play each move and ask whether the king is attacked. "
               f"On the right, crosses mark the {by['N']} knight moves, which leave the king open to the rook, and dots mark the {len(legal)} legal moves. "
               f"Below, three perft counts are set beside the published ones: {got[2]:,} from the start position at depth 3 and {full} from position 4 at depth 2 both match, "
               f"but position 4 with the promotion rule left out gives {cut}, not {pub4[1]}.")
    cell = 17
    fails = {m[1] for m in pseudo} - {m[1] for m in legal}

    def board(x0, y0, after):
        for r in range(8):
            for f in range(8):
                if (r + f) % 2:
                    c.rect(x0 + f * cell, y0 + r * cell, cell, cell, SQUARE, None, 0)
        c.rect(x0, y0, 8 * cell, 8 * cell, "none", INK, 1.2)

        def at(q):
            return x0 + (q % 8 + 0.5) * cell, y0 + (7 - q // 8 + 0.5) * cell
        rook, knight = at(60), at(12)
        c.request((rook[0], rook[1] + 7), (knight[0], knight[1] - 7), colour=ORANGE)
        for q, pc in enumerate(pos.board):
            if pc in "KNrk":
                x, y = at(q)
                c.circle(x, y, 7.2, PORANGE if pc in "rk" else WHITE, INK, 1.2)
                c.text(x, y + 3.8, pc.upper(), 10.5, "middle", True)
        for q in sorted({m[1] for m in pseudo}):
            if after and q in fails:
                c.cross(*at(q), 4)
            else:
                c.circle(*at(q), 3.6, BLUE, None, 0)
    board(4, 20, False)
    board(292, 20, True)
    c.text(72, 12, f"{len(pseudo)} pseudo-legal moves", 11, "middle", True)
    c.text(360, 12, f"{len(legal)} legal moves", 11, "middle", True)
    gate = c.service(166, 58, 100, 60, "Play the move.|Is the king attacked?", "focus")
    c.request((142, 88), gate.left)
    c.request(gate.right, (290, 88))
    c.text(216, 134, "if so, drop it", 10.5, "middle")
    c.text(4, 172, "K king, N knight, R rook. White is to move; the shaded pieces are Black's.", 10.5)
    c.line(0, 184, 432, 184, 1, GREY)
    c.text(4, 202, "The proof: count every line of play (perft)", 11, bold=True)
    c.text(292, 202, "Published", 11, "end", True)
    c.text(362, 202, "Ours", 11, "end", True)
    for y, words, want, ours in ((221, "Start position, depth 3", pub[2], got[2]), (240, "Position 4, depth 2", pub4[1], full),
                                 (259, "Position 4, depth 2, no promotion rule", pub4[1], cut)):
        c.text(4, y, words, 11)
        c.text(292, y, f"{want:,}", 11, "end")
        c.text(362, y, f"{ours:,}", 11, "end", True)
        (c.tick if want == ours else c.cross)(384, y - 4, 5)
    return c


def fig_34_1():
    log = momo.produce()
    sizes = [len(p) for p in log.parts]
    hot = sizes.index(max(sizes))
    agent = sum(1 for k, _ in log.parts[hot] if k == "agent-0001")
    owner = momo.assign(len(sizes), ["c1", "c2", "c3"])
    work = {m: sum(sizes[p] for p in ps) for m, ps in owner.items()}
    again = momo.check(momo.consume(log), sum(sizes))["repeated"]
    times = max(sizes) / (sum(sizes) / len(sizes))
    c = Canvas(242, "A log in six partitions, one of them hot, read by three consumers",
               f"Left: one super agent and 500 other accounts send events, and a hash of the account picks the partition. The super agent's events all go to partition p{hot}. "
               f"Middle: six bars, one per partition, drawn to scale: {', '.join(f'p{i} {s:,}' for i, s in enumerate(sizes))} events. "
               f"In p{hot} a hatched part of {agent:,} events is the super agent's, and the bar is {times:.2f} times the average. "
               f"Right: three consumers read two partitions each: {'; '.join(f'{m} reads ' + ' and '.join(f'p{p}' for p in ps) + f', {work[m]:,} events' for m, ps in owner.items())}. "
               f"A note under the bars says that if c2 dies before it commits, the last {again} events are read again.")
    k = 168 / max(sizes)
    x0, y0, gap, h = 184, 22, 34, 24
    c.icon("shop", 14, 28, 32)
    c.text(0, 74, "super agent", 11, bold=True)
    c.icon("smartphone", 14, 122, 32)
    c.text(0, 168, "500 other", 11, bold=True)
    c.text(0, 182, "accounts", 11, bold=True)
    pick = c.service(76, 74, 56, 62, "Hash the account", "plain")
    c.message((48, 46), (80, 74), colour=ORANGE)
    c.message((46, 140), (76, 122))
    c.text(76, 152, "every account", 10.5)
    c.text(x0, 12, "Partitions, and events in each", 11, bold=True)
    c.text(430, 12, "Consumers", 11, "end", True)
    mid = [y0 + i * gap + h / 2 for i in range(len(sizes))]
    for i, n in enumerate(sizes):
        y = y0 + i * gap
        extra = agent if i == hot else 0
        c.tile(x0, y, (n - extra) * k, h, "", "focus")
        if extra:
            c.tile(x0 + (n - extra) * k, y, extra * k, h, f"{extra:,} super agent", "bad", 10.5)
        c.text(x0 + 6, y + 16, f"p{i}", 11, bold=True)
        c.text(x0 + (n - extra) * k - 6, y + 16, f"{n - extra:,}", 11, "end")
        c.message((132, 105 + (i - 2.5) * 5), (x0, mid[i]), at=0.66, colour=ORANGE if i == hot else INK)
    for m, ps in owner.items():
        box = c.service(382, (mid[ps[0]] + mid[ps[1]]) / 2 - 21, 48, 42, f"{m}|{work[m]:,}", "plain")
        for p, dy in zip(ps, (-9, 9)):
            c.message((x0 + sizes[p] * k, mid[p]), (box.x, box.cy + dy))
    c.text(430, y0 + 6 * gap + 10, f"If c2 dies before it commits, {again} events are read again.", 10.5, "end")
    return c


FIGS = {"figure_31_1": fig_31_1, "figure_32_1": fig_32_1, "figure_33_1": fig_33_1, "figure_34_1": fig_34_1}


def main():
    for name, fn in FIGS.items():
        fn().save(HERE / f"{name}.svg")
        print("wrote", f"figures/part4/{name}.svg")


if __name__ == "__main__":
    main()
