---
title: "A move validator for a schools' chess league"
description: "One illegal move accepted can decide a game wrongly. Represent a game, generate moves and prove the count, then test it in a lab you run yourself."
chapter: 33
part: 4
needs: []
read_minutes: 90
lab_minutes: 90
updated: 2026-12-22
---

*Needs: nothing earlier; knowing how the chess pieces move helps. You will meet: Forsyth-Edwards Notation (FEN), pseudo-legal move, perft, perft divide. Time: about 1.5 hours to read, 1.5 hours for the lab.*

![Two pupils sit on either side of a chessboard. The pupil with the white pieces holds up one pawn, and an arbiter leans over the table to look at it. The other pupil watches, and a phone lies beside the board.](../images/ch33-opening.svg)

**Opening picture.** The raised pawn may take the black one that just moved beside it, but only on this move. Such a rare rule is easily missed.

## 33.1 The problem: One illegal move accepted can decide a game wrongly

A schools' chess league runs its games through a phone app. Players enter each move; the app accepts it only if it is legal, keeps the game record, and declares checkmate or stalemate. Arbiters settle disputes from the app's record, so a validator that accepts one illegal move, or refuses one legal move, decides games wrongly.

Most moves are easy. The rules that go wrong are the rare ones: castling, en passant, promotion, and moves that would leave one's own king in check. A test that plays a few ordinary games never reaches them. This chapter is about designing logic with many special cases, and about proving it correct. The question: how can we show the validator is right when its hardest rules fire only rarely?

## 33.2 Learning goals: Represent a game, generate moves and prove the count

By the end of this chapter you will be able to:

- represent a game state completely, including the rights and history that the board alone does not show;
- generate legal moves in two stages: every move the pieces allow, then a filter that removes moves leaving the king attacked;
- use a counting function (perft) and published counts as a test oracle;
- choose test inputs that reach the rare rules early;
- narrow a wrong count down to the move under which the bug lives.

## 33.3 Core ideas: Generate, then filter, and test by counting

*The state is more than the board.* Whether a move is legal depends on whose turn it is, whether each king and rook has moved (castling rights), and whether a pawn has just advanced two squares (the en passant square). A position therefore stores the board, the side to move, the castling rights and the en passant square.

**FEN.** FEN is the standard text form of a position: one line that holds the board, the side to move, the castling rights and the en passant square. It makes test positions easy to write down.

**Pseudo-legal move.** A pseudo-legal move is a move the piece's own rules allow, ignoring the safety of the mover's king. Writing one rule for "does this move leave my king in check?" is much easier than writing pin, discovered-check and king-safety rules for every piece. So the generator first makes every pseudo-legal move, then plays each one and rejects it if the mover's king is attacked afterwards. Castling adds its own conditions: the squares between king and rook are empty, and the king is not in check, does not cross an attacked square and does not land on one.

**Perft.** Perft(d) is the number of legal move sequences of length d from a position. Counts for standard positions are published and agreed by many independent programs. If a generator's counts match at several depths, it agrees with the rules everywhere those positions reach; one missing rule changes the number.

*Pick positions that reach the rules.* From the starting position, no castling, en passant capture or promotion can happen in the first three moves (White, Black, White), so its counts cannot catch those bugs at shallow depth. Test positions such as "Kiwipete" and "position 4" are built so that castling, en passant, promotion and pins appear within the first two or three moves.

**Perft divide.** Perft divide splits a count by first move. When a count is wrong, compare the split with a trusted program, then go down one level under the move that differs, until the wrong move is found.

This is drawn in Figure 33.1. The knight stands between its king and a rook, so the generator makes every knight move and the filter rejects them all.

![Two chessboards show the same position: a white king on e1, a white knight in front of it on e2 and a black rook on e8 that attacks down the file; the black king is on h8. On the left, dots mark the 10 pseudo-legal moves, 6 for the knight and 4 for the king. Between the boards is the filter: play each move and ask whether the king is attacked. On the right, crosses mark the 6 knight moves, which leave the king open to the rook, and dots mark the 4 legal moves. Below, three perft counts are set beside the published ones: 8,902 from the start position at depth 3 and 264 from position 4 at depth 2 both match, but position 4 with the promotion rule left out gives 228, not 264.](../images/ch33-figure-33-1.svg)

**Figure 33.1.** One filter on generated moves catches pins and checks, and counting against published values catches a missing rule. All six knight moves fall to the same question, which needs no special rule for pins. Source: section 33.3.

*Takeaway.* Generate every move the piece allows, filter out those that leave the king attacked, and test the generator by counting against published perft values from positions that reach the rules.

## 33.4 Worked example: The count of 400 is 20 times 20, and 8,902 has to be counted

From the starting position White has 20 legal moves: each of 8 pawns can move one or two squares (16 moves) and each knight has two squares (4 moves). After any of them Black also has 20, because no first move by White blocks or attacks anything of Black's yet: perft(2) = 20 × 20 = 400.

At depth 3 the moves start to interact. Some of White's second moves are only possible because of the first (a bishop can leave once a pawn has moved), and some are blocked. The count, 8,902, can no longer be worked out as a product; it has to be counted, and the published value is what the generator must reproduce.

*Steps to check the counts.*

1. Count White's first moves: 8 pawns × 2 squares is 16, and 2 knights × 2 squares is 4, so 20.
2. Black also has 20 replies to each, so perft(2) = 20 × 20 = 400.
3. At depth 3, count rather than multiply, and compare with the published 8,902.

*Try it with.* After White plays one pawn two squares, say why Black still has exactly 20 replies, and give one reason that perft(3) is 8,902 and not 20 × 20 × 20 = 8,000.

## 33.5 Trade-offs: Simple code is slow, and easy to prove

- *Simple and slow against fast and complex.* Copying the position for every move and testing the king afterwards is easy to get right. Engines that search millions of positions a second use bitboards and incremental updates, and need perft even more. Choose this when correctness matters more than speed, as in a schools' league app.
- *One generator for everything.* Validation, checkmate detection and stalemate detection all use the same legal-move list; there is one place for every rule.
- *Depth against time.* Deeper counts catch more, and grow about 14 to 50 times per level. Choose this when a rule is rare enough that depth 3 may miss it; stay at depth 3 for a quick check on every change. A suite of several positions at depth 3, with one at depth 4, runs in seconds.
- *Rules beyond the move.* Repetition, the fifty-move rule and time controls sit on top of the move generator, as game-level rules.

## 33.6 Common mistakes: Four ways a validator passes its tests and fails games

- *Testing only from the starting position.* It cannot reach the rare rules at depths a test can afford. Fix: add positions built to reach castling, en passant and promotion.
- *Checking pins piece by piece.* It misses en passant, which removes two pawns from a rank at once (exercise 7). Fix: play the move and test the king.
- *Forgetting state that the board does not show.* Castling rights and the en passant square are lost. Fix: make both part of the position.
- *Castling only out of check.* The king also may not pass through or land on an attacked square. Fix: test each square the king crosses.

## 33.7 The lab: Prove the validator by counting, then remove one rule

*Goal.* Run a legal-move generator against published perft counts for four standard positions. Then leave out one rule at a time and see which positions catch it.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch33_chess_validator/chess_lab.py` in the companion repository. The expected counts are the published values for the starting position, Kiwipete, and test positions 3 and 4. The option `--skip` leaves out one rule: castling through check, en passant, or promotion.

The legal-move filter and the count are short; the work is in the pseudo-legal generator:

```python
    def legal_moves(self):
        return [m for m in self.pseudo_moves() if not self.play(m).in_check(self.white)]

def perft(pos, depth):
    if depth == 0:
        return 1
    moves = pos.legal_moves()
    if depth == 1:
        return len(moves)
    return sum(perft(pos.play(m), depth - 1) for m in moves)
```

*Steps.*

1. Run `python -m labs.ch33_chess_validator.chess_lab`.
2. Check that every count matches the published one.
3. Go one level deeper where published counts allow: `--max-depth 4`.
4. Leave out one rule at a time: `--skip "castling through check"`, `--skip "en passant"`, `--skip promotion`. Note which positions catch each, and whether the starting position does.
5. Explain why the counts catch a missing rule that a few played games would not.
6. On paper, list what a position must store beyond the board (the rights and history that make a move legal), and which of the three skipped rules needs each item.

*Results to expect.* Table 33.1 gives the results (from the lab).

**Table 33.1.** Lab results: prove the validator by counting

| Run | Result |
| --- | --- |
| Default | all counts match: start 20, 400, 8,902; Kiwipete 48, 2,039, 97,862; position 3 14, 191, 2,812; position 4 6, 264, 9,467 |
| `--max-depth 4` | start 197,281 and position 3 43,238, both matching |
| `--skip "castling through check"` | Kiwipete 2,043 and 98,196 (expected 2,039 and 97,862) |
| `--skip "en passant"` | Kiwipete 2,038 and 97,766; position 3 depth 3 2,810; position 4 depth 3 9,463 |
| `--skip promotion` | position 4 228 and 8,093 (expected 264 and 9,467) |
| Any `--skip` | the starting position still gives 20, 400 and 8,902 |

Times depend on the machine; on the build machine the default run takes under a second, and depth 4 from the start about one more.

Every missing rule changes some count, and none changes the starting position's.

*When your result differs.* The counts are exact and do not depend on the machine, so each must match Table 33.1 and the published values; only the times vary. If a count differs, run perft divide, which lists the count under each first move, and compare it with a published divide to find the move at fault.

*Limits of the lab.* The lab tests move generation only. Repetition, the fifty-move rule and the clock are not tested, and published counts exist only for a few positions and depths, so a rule they never reach can still hide a fault.

*Check your work.*

- [ ] My counts match the table.
- [ ] I can say which test position catches each missing rule, and why the starting position does not.
- [ ] I can explain why the filter catches pins without a rule for pins.
- [ ] I can describe how divide narrows a wrong count to one move.

## 33.8 Exercises: Recall the pieces, count a position, extend the lab

The answers are under Chapter 33 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is perft, and why do matching counts show the generator is right?
2. How does generating pseudo-legal moves and then filtering them handle pins and checks?
3. What conditions must hold for castling, and for an en passant capture?

*Apply*

4. The generator reports 399 for perft(2) from the starting position. What should it report, and what does 399 say about the generator? How would you find the fault?

*Extend the lab*

5. With castling through check left out, divide Kiwipete's depth-2 count by White's first move. Under which moves is the count wrong, and why those?
6. How many checkmates are there among the positions reached after exactly 4 moves (plies) from the start?
7. In the position `8/8/8/KPp4r/8/8/8/6k1 w - c6 0 1`, is the en passant capture legal? How many legal moves does White have?

*Diagnose*

8. A team checks its move generator with perft to depth 3 from the starting position only. All counts match, so it ships, and players report castling through check and wrong captures. Find the error.

*Interview question*

9. "Design the move validation for an online chess app. Show how you represent a position, how you decide a move is legal including the special rules, and how you prove your code is right."

*Write your own*

10. Choose a small task with strict rules, such as a timetable, a seating plan or a board game other than chess. List and count every legal result for one small case. Then drop one rule, count again, and say whether that case would catch the mistake.

## 33.9 Design record: A test-plan record for the move validator

The artefact here is a test plan (template in Appendix A). Table 33.2 fills one from the lab results and the answer-key extensions.

**Table 33.2.** Test-plan record for the move validator

| Rule under test | Position that catches it | Evidence | Revisit when |
| --- | --- | --- | --- |
| Castling through check | Kiwipete | Counts 2,043 and 98,196 where 2,039 and 97,862 are published (from the lab) | Never; keep the position |
| En passant | Kiwipete, position 3, position 4 | Kiwipete 2,038 and 97,766; position 3 depth 3 2,810; position 4 depth 3 9,463 (from the lab) | Never; keep all three |
| Promotion | Position 4 | Counts 228 and 8,093 where 264 and 9,467 are published (from the lab) | Never; keep the position |
| En passant that exposes the king | `8/8/8/KPp4r/8/8/8/6k1 w - c6 0 1` | The capture is pseudo-legal but not legal; White has 4 legal moves (from `solutions/ch33_chess_validator/extensions.py`) | A new generator replaces the filter |
| The starting position | Not a test of the rare rules | Gives 20, 400 and 8,902 with any rule left out (from the lab) | Keep it as a baseline only |

Now do the same for your own system.

## 33.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Keep every published perft position as an automated test, and run the deeper counts in the nightly build, not on every save. Store each game as its list of moves and the starting position, so a dispute can be replayed. The game-level rules (threefold repetition, the fifty-move rule, a draw by agreement and the clock) are separate from the move generator; test them separately. If the app must run on cheap phones, measure how long a legal-move list takes on the slowest one.

*Review checklist.*

- Does the position hold the board, side to move, castling rights and en passant square?
- Are pseudo-legal moves generated first and filtered by testing the king?
- Do perft counts match the published values at depth 3 or deeper for at least four positions?
- Does one test position reach each of castling, en passant and promotion?
- Is there a test that removes each rule and sees a count change?
- Can a wrong count be divided by first move?
- Are game-level rules kept outside the move generator?

*Failure stories.* No outside incident is cited for this chapter. The evidence is the lab's own: each missing rule changes a published count, and the starting position never shows it. The counts are from the Chess Programming Wiki pages "Perft" and "Perft Results"; the first two counts were checked there in December 2026.

*Further reading.* FIDE, *Laws of Chess*, in force from 1 January 2023, Article 3. Chess Programming Wiki, "Perft".

## 33.11 Summary: Store all the state, filter after generating and prove by counting

- Store everything a rule depends on: board, side to move, castling rights, en passant square.
- Generate pseudo-legal moves, then reject any that leaves the king attacked: one rule covers pins and checks.
- Prove the generator by counting against published perft values, from positions that reach the rare rules.
- Divide a wrong count by first move to find the bug.

Further reading: Chess Programming Wiki, "Perft" and "Perft Results" (the published counts used in the lab). FIDE, *Laws of Chess*, in force from 1 January 2023, Article 3 (the moves of the pieces, including castling, en passant and promotion).
