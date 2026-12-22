# Chapter 33 answer key: A move validator for a schools' chess league

## Lab steps

- **Step 2.** Every count matches the published values: from the start, 20, 400 and 8,902; Kiwipete 48, 2,039 and 97,862; position 3, 14, 191 and 2,812; position 4, 6, 264 and 9,467.
- **Step 3.** With `--max-depth 4`, the start position gives 197,281 and position 3 gives 43,238, both matching, in about a second and a quarter of a second on the build machine.
- **Step 4.** With `--skip "castling through check"`, Kiwipete gives 2,043 and 98,196 instead of 2,039 and 97,862. With `--skip "en passant"`, Kiwipete, position 3 and position 4 all go wrong at depth 2 or 3. With `--skip promotion`, position 4 gives 228 instead of 264 at depth 2. In every case the start position still gives 20, 400 and 8,902: it cannot reach those rules in three moves.
- **Step 5.** A count of all legal move sequences is a test of every rule at once: one wrong rule changes the number. Test positions are chosen so that castling, en passant, promotion and pins appear early.
- **Step 6.** Beyond the board a position stores the side to move, the castling rights (whether each king and rook has moved) and the en passant square (a pawn that has just advanced two squares). Castling needs the rights; en passant needs the en passant square; promotion needs only the board, because a pawn on the last rank is visible. The side to move decides whose king the filter checks.

## Recall

1. perft(d) is the number of legal move sequences of length d from a position. Matching published counts at several depths and positions is strong evidence that the generator follows every rule those positions reach: a missing rule changes the number, and two faults would have to cancel exactly to hide.
2. A pseudo-legal generator makes every move the pieces allow; a legal-move filter then plays each and rejects any that leaves the mover's own king attacked. This catches pins, discovered checks and illegal king moves with one rule.
3. The king may not castle out of, through or into check; it and the rook must not have moved; the squares between must be empty. En passant is allowed only on the move right after the two-square pawn advance.

## Apply

4. perft(2) from the starting position is 20 x 20 = 400, so 399 means the generator is wrong, not nearly right. One of White's first moves leaves Black with 19 replies, or one first move is missing a reply. Divide the count by first move and compare each of the 20 with 20; the move that gives 19 shows where to look next, one level down. The common wrong answer is that 399 is close enough; a count is exact, and any difference is a missing or wrong rule.

## Extend the lab

5. Measured with `python -m solutions.ch33_chess_validator.extensions`: dividing Kiwipete's depth-2 count by first move, the broken generator differs after exactly four of White's moves: Ne5-c6 (42 instead of 41), Ne5xd7 (46, 45), Ne5xf7 (45, 44) and Ne5xg6 (43, 42). Each puts the knight where it attacks a square Black's king must cross to castle (d8 or f8), so exactly one castling move per line is illegal and the broken generator allows it. Divide down the tree until one move's count is wrong.
6. Measured: there are 8 checkmates among the positions reached in exactly 4 moves from the start, the published value.
7. Measured: in `8/8/8/KPp4r/8/8/8/6k1 w - c6`, en passant is among the pseudo-legal moves but not among the legal ones, because taking on c6 removes both pawns from the fifth rank and opens it from the rook on h5 to the king on a5. White has 4 legal moves in all. A validator that checks only whether the moving pawn is pinned accepts the illegal capture; playing the move and checking the king rejects it.

## Diagnose

8. From the starting position, shallow perft never reaches castling through check, pins or an en passant capture that exposes the king, so a match proves little about those rules. Test also on crowded positions such as Kiwipete (exercise 5 shows four of White's first moves going wrong) and on the special-case position of exercise 7.

## Interview question

9. Represent the position (board, side to move, castling rights, en-passant square, move counters) and generate pseudo-legal moves per piece, then filter by playing each move and checking whether the mover's king is attacked. Validate a submitted move by checking it is in the legal list; that covers castling, en passant, promotion, pins and checks with one test. Prove the generator with perft against published counts on standard positions, and keep those counts as automated tests. Add the game-level rules (checkmate, stalemate, repetition, the fifty-move rule) on top, using the same generator.

## Write your own

10. A good answer has the rules written down, a full list for one small case with its exact count, and a second count with one rule left out.

   Sample: Maths, English and Science fill three periods, and Science may not be first because the laboratory opens late. Three subjects have 3 x 2 x 1 = 6 orders, and 4 are legal: MES, MSE, EMS and ESM. Without the Science rule the count is 6, so this case catches the mistake. A rule about double periods would need a longer day, because no order here has one.

   The common mistake is to check only that each listed result is legal. That finds results that should not be there and misses the ones that are absent; the count finds both.
