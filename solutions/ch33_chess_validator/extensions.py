"""Chapter 33 answer key, exercises 4 to 6. Run: python -m solutions.ch33_chess_validator.extensions"""
from labs.ch33_chess_validator import chess_lab as lab


def find_bug(rule="castling through check", fen=lab.KIWIPETE, depth=2):
    """ex4: compare divide() of the broken and the correct generator."""
    good = lab.divide(lab.Position(fen), depth)
    bad = lab.divide(lab.Position(fen, frozenset([rule])), depth)
    return {m: (bad.get(m, 0), good.get(m, 0)) for m in set(good) | set(bad) if bad.get(m, 0) != good.get(m, 0)}


def mates(pos, depth):
    """ex5: count checkmates among the positions reached in exactly `depth` moves."""
    if depth == 0:
        return int(not pos.legal_moves() and pos.in_check(pos.white))
    return sum(mates(pos.play(m), depth - 1) for m in pos.legal_moves())


PINNED_EP = "8/8/8/KPp4r/8/8/8/6k1 w - c6 0 1"     # b5xc6 e.p. would open the rank to the rook


def pinned_en_passant():
    """ex6: en passant that would expose the king along the rank."""
    pos = lab.Position(PINNED_EP)
    pseudo = [m for m in pos.pseudo_moves() if m[3] == "ep"]
    legal = [m for m in pos.legal_moves() if m[3] == "ep"]
    return len(pseudo), len(legal), len(pos.legal_moves())


if __name__ == "__main__":
    for move, (bad, good) in sorted(find_bug().items()):
        print(f"ex4 castling-through-check bug, kiwipete divide(2): after {move}: {bad} moves, should be {good}")
    print(f"ex5 checkmates after exactly 4 moves from the start: {mates(lab.Position(), 4)}")
    p, l, total = pinned_en_passant()
    print(f"ex6 {PINNED_EP}: en passant among pseudo-moves {p}, among legal moves {l}; legal moves in all {total}")
