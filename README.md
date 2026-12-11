# AI-232-Capstone
# Knight's Tour: Fast to Check, Slow to Solve

AI-232 Capstone. A knight's tour visits every open square of a board exactly once,
using only knight moves. Some squares can be blocked out. If someone hands you a tour,
it's quick to check. Finding one yourself takes much longer as the board grows.

## How to run

```
python3 knights_tour.py
```

1. **Play yourself? (y/n)**: `y` starts a game on a 4×4 board with some squares blocked.
   If the board has no possible tour, the game says so and offers a re-roll. If you get
   stuck, the game shows a tour from your starting square, or tells you none exists there.
2. **Board Display or Growth Table? (b/g)**:
   - `b` first shows a 3×3 board with the middle blocked, where brute force finds a real
     tour, then random boards (3×3 to 5×5). It runs both solvers on each.
   - `g` prints the growth table (about 30 seconds).

## The pieces

| Function | What it does |
|---|---|
| `check` | **CHECK.** Takes a board, a numbered board and a path, and answers yes or no, plus how many glances it took. A few glances per square; stops at the first problem. |
| `solve_brute_force` | **SOLVE.** Tries every ordering of the open squares (n! of them) and CHECKs each one. Stops with `OUT OF PATIENCE` when it hits the cap and never makes up an answer. |
| `solve_clever` | **Pruning (menu item).** Builds paths only from legal knight moves and backs up at dead ends. Much faster, but still exponential. |
| `play` | **Make it playable (menu item).** A terminal game. Type squares like `a1` or `c2`. When you run out of moves, CHECK decides whether you won. |
| `pick_board` | Makes random 4×4 boards and uses pruning to check whether each has a tour. Offers a re-roll when it doesn't. |
| `coach` | After a loss, shows a tour from the player's starting square, or says none exists there and suggests a square that works. |

### Board notation
Squares are named like a chessboard: the letter is the column and the number is the row,
with `a1` at the bottom-left. `#` is blocked, `.` is open, and numbers show the order squares
were visited.

```
3 |  3  8  5
2 |  6  #  2
1 |  1  4  7
  +---------
     a  b  c
```

## Growth table

Patience is 1,000,000 attempts for both solvers. About 10% of squares are blocked.

```
 board open_squares  reject  accept      brute force          pruning
   2x2            3       5       -                6                0
   2x3            4       7       -               24                0
   3x3            8      10       -           40,320               42
   3x4            9      13       -          362,880              108
   4x4           14      17       -  OUT OF PATIENCE            1,566
   4x5           20      21      60  OUT OF PATIENCE           11,690
   5x5           22      26      69  OUT OF PATIENCE           23,970
   5x6           28      31       ?  OUT OF PATIENCE  OUT OF PATIENCE
   6x6           31      37       ?  OUT OF PATIENCE  OUT OF PATIENCE
```

- **reject**: glances for CHECK to turn down a broken answer (the open squares in reading order).
- **accept**: glances for CHECK to approve a real tour. `-` means no tour exists; `?` means pruning gave up before finding one.
- **brute force / pruning**: attempts each solver needed.

**What it shows:**
- CHECK grows by a little: about 1 glance per square to reject and about 3 per square to accept.
- Brute force multiplies: 3! = 6, then 4! = 24, then 8! = 40,320, then out of patience from 14 open squares on.
- Pruning lasts much longer but still runs out of patience by 5×6.

## The costume

A knight's tour is a **Hamiltonian path** on the knight's-move graph: visit every node exactly
once. It's a relative of the traveling salesman problem. Hamiltonian path is NP-complete, so no
known method solves every board quickly. Pruning delays the explosion but doesn't stop it.