"""Chapter 33 lab: a move validator for a schools' chess league, proved by perft.

The league's app must accept every legal move and refuse every illegal one,
including castling, en passant and promotion. We encode the rules once, as
a legal-move generator, and test it by counting: perft(d) is the number of
move sequences of length d from a position. Published counts for standard
test positions catch almost any rule mistake.
"""
import argparse
import time

START = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
KIWIPETE = "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1"
POSITION3 = "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1"
POSITION4 = "r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1"

# Published perft counts (chessprogramming wiki, "Perft Results").
EXPECTED = {
    "start": (START, [20, 400, 8902, 197281]),
    "kiwipete": (KIWIPETE, [48, 2039, 97862]),
    "position 3": (POSITION3, [14, 191, 2812, 43238]),
    "position 4": (POSITION4, [6, 264, 9467]),
}

RULES = ("castling through check", "en passant", "promotion")       # the rules --skip can leave out

KNIGHT = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
KING = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
ROOK_DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
BISHOP_DIRS = [(1, 1), (1, -1), (-1, 1), (-1, -1)]


def sq(f, r):
    return r * 8 + f


def name(s):
    return "abcdefgh"[s % 8] + str(s // 8 + 1)


class Position:
    """board[0] is a1, board[63] is h8. White pieces upper case."""

    def __init__(self, fen=START, rules=frozenset()):
        parts = fen.split()
        self.board = ["."] * 64
        for r, row in enumerate(parts[0].split("/")):
            f = 0
            for ch in row:
                if ch.isdigit():
                    f += int(ch)
                else:
                    self.board[sq(f, 7 - r)] = ch
                    f += 1
        self.white = parts[1] == "w"
        self.castling = "" if parts[2] == "-" else parts[2]
        self.ep = None if parts[3] == "-" else sq("abcdefgh".index(parts[3][0]), int(parts[3][1]) - 1)
        self.skip = rules                  # rules left out on purpose (--skip)

    def copy(self):
        p = Position.__new__(Position)
        p.board, p.white, p.castling, p.ep, p.skip = self.board[:], self.white, self.castling, self.ep, self.skip
        return p

    def own(self, piece):
        return piece != "." and piece.isupper() == self.white

    # ---- attacks ----
    def attacked(self, s, by_white):
        """Is square s attacked by the side `by_white`?"""
        b, f, r = self.board, s % 8, s // 8
        pawn = "P" if by_white else "p"
        dr = -1 if by_white else 1                      # a white pawn attacks from the rank below
        for df in (-1, 1):
            ff, rr = f + df, r + dr
            if 0 <= ff < 8 and 0 <= rr < 8 and b[sq(ff, rr)] == pawn:
                return True
        for steps, kinds in ((KNIGHT, "N"), (KING, "K")):
            want = kinds if by_white else kinds.lower()
            for df, d in steps:
                ff, rr = f + df, r + d
                if 0 <= ff < 8 and 0 <= rr < 8 and b[sq(ff, rr)] == want:
                    return True
        for dirs, kinds in ((ROOK_DIRS, "RQ"), (BISHOP_DIRS, "BQ")):
            want = kinds if by_white else kinds.lower()
            for df, d in dirs:
                ff, rr = f + df, r + d
                while 0 <= ff < 8 and 0 <= rr < 8:
                    p = b[sq(ff, rr)]
                    if p != ".":
                        if p in want:
                            return True
                        break
                    ff, rr = ff + df, rr + d
        return False

    def in_check(self, white):
        k = self.board.index("K" if white else "k")
        return self.attacked(k, not white)

    # ---- moves: (from, to, promotion piece or None, flag) ----
    def pseudo_moves(self):
        b, out = self.board, []
        for s, p in enumerate(b):
            if not self.own(p):
                continue
            f, r, kind = s % 8, s // 8, p.upper()
            if kind == "P":
                d, start, last = (1, 1, 7) if self.white else (-1, 6, 0)
                one = sq(f, r + d)
                if b[one] == ".":
                    self._pawn_to(out, s, one, last)
                    two = sq(f, r + 2 * d)
                    if r == start and b[two] == ".":
                        out.append((s, two, None, "double"))
                for df in (-1, 1):
                    if 0 <= f + df < 8:
                        t = sq(f + df, r + d)
                        if b[t] != "." and not self.own(b[t]):
                            self._pawn_to(out, s, t, last)
                        elif t == self.ep and "en passant" not in self.skip:
                            out.append((s, t, None, "ep"))
            elif kind in "NK":
                for df, d in (KNIGHT if kind == "N" else KING):
                    ff, rr = f + df, r + d
                    if 0 <= ff < 8 and 0 <= rr < 8 and not self.own(b[sq(ff, rr)]):
                        out.append((s, sq(ff, rr), None, ""))
                if kind == "K":
                    self._castles(out, s)
            else:
                dirs = {"R": ROOK_DIRS, "B": BISHOP_DIRS, "Q": ROOK_DIRS + BISHOP_DIRS}[kind]
                for df, d in dirs:
                    ff, rr = f + df, r + d
                    while 0 <= ff < 8 and 0 <= rr < 8:
                        t = sq(ff, rr)
                        if self.own(b[t]):
                            break
                        out.append((s, t, None, ""))
                        if b[t] != ".":
                            break
                        ff, rr = ff + df, rr + d
        return out

    def _pawn_to(self, out, s, t, last):
        if t // 8 == last and "promotion" not in self.skip:
            for q in "QRBN":
                out.append((s, t, q if self.white else q.lower(), ""))
        else:
            out.append((s, t, None, ""))

    def _castles(self, out, s):
        b, them = self.board, not self.white
        home = 0 if self.white else 56
        if s != home + 4:
            return
        rights = ("K", "Q") if self.white else ("k", "q")
        through_check_ok = "castling through check" in self.skip
        if rights[0] in self.castling and b[home + 5] == b[home + 6] == ".":
            if through_check_ok or not any(self.attacked(home + i, them) for i in (4, 5, 6)):
                out.append((s, home + 6, None, "castle"))
        if rights[1] in self.castling and b[home + 1] == b[home + 2] == b[home + 3] == ".":
            if through_check_ok or not any(self.attacked(home + i, them) for i in (4, 3, 2)):
                out.append((s, home + 2, None, "castle"))

    def play(self, m):
        """Return the position after move m (the old one is unchanged)."""
        s, t, promo, flag = m
        p = self.copy()
        b, piece = p.board, p.board[s]
        b[t], b[s] = promo or piece, "."
        if flag == "ep":
            b[t - 8 if self.white else t + 8] = "."
        if flag == "castle":
            if t % 8 == 6:
                b[t - 1], b[t + 1] = b[t + 1], "."
            else:
                b[t + 1], b[t - 2] = b[t - 2], "."
        p.ep = (s + t) // 2 if flag == "double" else None
        lost = {0: "Q", 4: "KQ", 7: "K", 56: "q", 60: "kq", 63: "k"}
        for x in (s, t):                                   # a king or rook moved, or a rook was taken
            for c in lost.get(x, ""):
                p.castling = p.castling.replace(c, "")
        p.white = not self.white
        return p

    def legal_moves(self):
        return [m for m in self.pseudo_moves() if not self.play(m).in_check(self.white)]


def perft(pos, depth):
    if depth == 0:
        return 1
    moves = pos.legal_moves()
    if depth == 1:
        return len(moves)
    return sum(perft(pos.play(m), depth - 1) for m in moves)


def divide(pos, depth):
    """perft split by first move: how to find which move a bug lives under."""
    return {name(m[0]) + name(m[1]) + (m[2] or "").lower(): perft(pos.play(m), depth - 1)
            for m in pos.legal_moves()}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 33 lab")
    ap.add_argument("--max-depth", type=int, default=3, help="deepest perft to run (default 3)")
    ap.add_argument("--skip", choices=RULES, help="leave one rule out")
    args = ap.parse_args()
    rules = frozenset([args.skip]) if args.skip else frozenset()

    total_bad = 0
    print("perft against published counts" + (f" (rule left out: {args.skip})" if rules else ""))
    for label, (fen, counts) in EXPECTED.items():
        pos = Position(fen, rules)
        for d, want in enumerate(counts[: args.max_depth], start=1):
            t = time.perf_counter()
            got = perft(pos, d)
            ok = got == want
            total_bad += not ok
            print(f"  {label:10} depth {d}: {got:9,}  expected {want:9,}  {'ok' if ok else 'WRONG'}"
                  f"  ({time.perf_counter() - t:5.2f} s)")
    print(f"{total_bad} wrong count{'s' if total_bad != 1 else ''}")
