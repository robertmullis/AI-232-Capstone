import copy
import random
import itertools

BLOCKED = -1 # square the knight can't use
OPEN = 0 # square not visited yet; visited squares hold their step number (1,2,3,...)
random.seed(42)


def check(board, tour_board, path):
    """CHECK: someone hands you an answer. A few glances per square; stops at the first problem."""
    glances = 0
    n_open = 0

    # Check 1: every open square must be visited, and blocked squares left alone
    for i in range(len(board)):
        for j in range(len(board[i])):
            glances += 1
            if board[i][j] == OPEN:
                n_open += 1
            if board[i][j] == BLOCKED and tour_board[i][j] != BLOCKED:
                return False, glances
            if tour_board[i][j] == OPEN:
                return False, glances

    # Check 2: each step must be a knight move (1 and 2 squares apart)
    for i in range(len(path)-1):
        glances += 1
        row_change = abs(path[i+1][0] - path[i][0])
        col_change = abs(path[i+1][1] - path[i][1])
        if sorted((row_change, col_change)) != [1, 2]:
            return False, glances

    # Check 3: the path must cover exactly the number of open squares
    glances += 1
    if len(path) != n_open:
        return False, glances

    # Check 4: each square is on the board and holds its step number 
    for step, (i, j) in enumerate(path):
        glances += 1
        if not (0 <= i < len(board) and 0 <= j < len(board[0])):
            return False, glances
        if tour_board[i][j] != step + 1:
            return False, glances

    return True, glances


def number_path(board, path):
    """Number the squares on the tour board with the path."""
    tour_board = copy.deepcopy(board)
    for step, (i, j) in enumerate(path):
        tour_board[i][j] = step + 1
    return tour_board


def open_cells(board):
    """Return the squares that are not blocked out or already visited."""
    return [(i, j) for i in range(len(board)) for j in range(len(board[i]))
            if board[i][j] == OPEN]


def solve_brute_force(board, patience):
    """SOLVE: Try every possible ordering of paths on a board (n_open!) and CHECK each one."""
    open_squares = open_cells(board)

    attempts = 0
    # Every ordering of the open squares, in order: n_open! candidates
    for path in itertools.permutations(open_squares):
        # Stop before exceeding patience
        if attempts == patience:
            return False, "OUT OF PATIENCE", [], attempts
        attempts += 1

        path = list(path)
        tour_board = number_path(board, path)
        tour_found, _ = check(board, tour_board, path)
        if tour_found:
            return True, path, tour_board, attempts
        
    return False, "NO POSSIBLE TOUR", [], attempts


def legal_moves(curr, tour_board):
    """Return all legitimate knight moves possible with the current board."""
    n_rows = len(tour_board)
    n_cols = len(tour_board[0])
    # The 8 L-shaped jumps: 1 one way and 2 the other
    knight_moves = [(1,2), (1,-2), (2,1), (2,-1), (-1,2), (-1,-2), (-2,1), (-2,-1)]

    moves = []
    for i, j in knight_moves:
        next_i = curr[0] + i
        next_j = curr[1] + j

        on_board = 0<= next_i < n_rows and 0 <= next_j < n_cols
        if on_board and tour_board[next_i][next_j] == OPEN:
            moves.append((next_i,next_j))
    
    return moves


def find_tour(curr, n, tour_board, path, n_open, attempts, patience):
    """Recursively search for possible tours using DFS with legal-only move pruning."""
    # Every open square visited: tour found
    if n == n_open:
        return True, attempts

    for next_square in legal_moves(curr, tour_board):
        # Out of patience: return None, meaning "gave up," not "no tour"
        if attempts >= patience:
            return None, attempts
        attempts += 1

        # Try this move: mark the square and add it to the path
        next_i, next_j = next_square
        tour_board[next_i][next_j] = n + 1
        path.append(next_square)

        found, attempts = find_tour(next_square, n+1, tour_board, path, n_open, attempts, patience)
        # Found a tour or gave up
        if found is None or found:
            return found, attempts

        # Dead end: undo the move and try the next one
        tour_board[next_i][next_j] = OPEN
        path.pop()

    return False, attempts


def solve_clever(board, patience):
    """SOLVE PRUNING: build paths only from legal moves and back up at dead ends (exponential)."""
    n_rows = len(board)
    n_cols = len(board[0])
    n_open_squares = len(open_cells(board))       

    attempts = 0
    # Look for a possible tour starting from each open square
    for start_row in range(n_rows):
        for start_col in range(n_cols):     
            if board[start_row][start_col] == BLOCKED:
                continue

            path = [(start_row, start_col)]
            tour_board = number_path(board, path)

            found, attempts = find_tour((start_row, start_col), 1, tour_board, path, n_open_squares, attempts, patience)
            if found is None:
                return False, "OUT OF PATIENCE", [], attempts
            if found:
                return True, path, tour_board, attempts

    return False, "NO POSSIBLE TOUR", [], attempts


def parse_square(text):
    """Turn user inputs from play() into squares. b3 --> (2,1)"""
    text = text.strip().lower()
    if len(text) < 2 or not text[0].isalpha() or not text[1:].isdigit():
        return (None, None)

    # Letter is the column (a = 0), number is the row (1 = 0), so a1 is (0, 0), bottom-left
    col = ord(text[0]) - ord("a")
    row = int(text[1:]) - 1
    return (row, col)


def square_name(square):
    """Turn squares into col/row name. (2,1) --> b3"""
    row, col = square
    return f"{chr(col + ord('a'))}{row + 1}"


def print_board(board):
    """Print board with blocked squares as '#', unvisited as '.', and visited as step."""
    n_rows = len(board)
    n_cols = len(board[0])
    width = max(2, len(str(n_rows * n_cols)))
    label_width = len(str(n_rows))

    # Print the top row first so row 1 ends up at the bottom to match a chessboard
    for i in reversed(range(n_rows)):
        cells = []
        for value in board[i]:
            if value == BLOCKED:
                cells.append("#".rjust(width))
            elif value == OPEN:
                cells.append(".".rjust(width))
            else:
                cells.append(str(value).rjust(width))
        print(f"{str(i + 1).rjust(label_width)} | " + " ".join(cells))

    print(" " * label_width + " +-" + "-" * ((width + 1) * n_cols - 1))
    files = " ".join(chr(j + ord("a")).rjust(width) for j in range(n_cols))
    print(" " * label_width + "   " + files)


def random_board(n_rows, n_cols):
    """Make a board where each square has a 1-in-10 chance of being blocked."""
    return [[BLOCKED if random.random() <= .1 else OPEN for c in range(n_cols)]
            for r in range(n_rows)]


def pick_board(n_rows, n_cols):
    """Make boards until one has a tour, or until the player chooses to play anyway."""
    board = random_board(n_rows, n_cols)
    while True:
        # Pruning answers instantly on small boards: is there a tour from any square?
        has_tour, _, _, _ = solve_clever(board, patience=1_000_000)
        if has_tour:
            print("This board has at least one tour. Your turn!")
            return board

        print_board(board)
        answer = input("This board has no possible tour. Re-roll? (y/n): ")
        if answer.strip().lower() != "y":
            print("Playing anyway. Good luck!")
            return board
        board = random_board(n_rows, n_cols)


def tour_from(board, start):
    """Search for a tour that begins on the start square. Returns the numbered board, or None."""
    path = [start]
    tour_board = number_path(board, path)
    found, _ = find_tour(start, 1, tour_board, path, len(open_cells(board)), 0, 1_000_000)
    if found:
        return tour_board
    return None


def coach(board, start):
    """After a loss: show a tour from the player's start square, or say there is none."""
    tour_board = tour_from(board, start)
    if tour_board is not None:
        print(f"Here's a tour that starts from {square_name(start)}:")
        print_board(tour_board)
        return

    # No tour from the player's start: suggest a square that has one
    print(f"No tour exists from {square_name(start)}.")
    for square in open_cells(board):
        if tour_from(board, square) is not None:
            print(f"But one does from {square_name(square)}. Try starting there next time!")
            return
    print("No square on this board has a tour.")


def play(board):
    """Allow user to play legal moves on a board. Input next square until there are no more legal moves. 
    Use CHECK as referee for final board."""
    legal_start = open_cells(board)
    if not legal_start: 
        print("No open squares")
        return False
    
    print_board(board)

    move_text = input("Starting Square: ")
    start = parse_square(move_text)

    while start not in legal_start:
        print("---Invalid Start---")
        move_text = input("Starting Square: ")
        start = parse_square(move_text)

    path = [start]
    tour_board = number_path(board, path)

    curr = start
    available = legal_moves(curr, tour_board)
    while available:
        print_board(tour_board)
        print("Legal Moves:", ", ".join(square_name(sq) for sq in available))

        move_text = input("Move: ")
        next = parse_square(move_text)

        while next not in available:
            print("---Invalid Move---")
            move_text = input("Move: ")
            next = parse_square(move_text)

        path.append(next)
        # Mark the new square with its step number
        tour_board[next[0]][next[1]] = len(path)
        curr = next
        available = legal_moves(curr, tour_board)

    # No moves left: the referee decides
    print_board(tour_board)
    ok, glances = check(board, tour_board, path)
    print(f"CHECK says: {ok} ({glances} glances)")
    print("You win!" if ok else "Loss: not every square was visited")
    # The coach shows what could have happened from the same start
    if not ok:
        coach(board, start)
    return ok

if __name__ == "__main__":
    if input("Play yourself? (y/n): ").strip().lower() == "y":
        board = pick_board(4, 4)
        play(board)
        raise SystemExit

    display = input("Board Display or Growth Table? (b/g) ").strip().lower()
    if display == "b":
        # First a 3x3 with the middle blocked: it has a tour, so brute force finds a real answer
        boards = [[[OPEN, OPEN, OPEN], [OPEN, BLOCKED, OPEN], [OPEN, OPEN, OPEN]]]
        for i in range(3, 6):
            for j in range(3, 6):
                boards.append([[BLOCKED if random.random() <= .1 else OPEN for c in range(j)]
                               for r in range(i)])

        for board in boards:
            print_board(board)

            print("### BRUTE FORCE ###")
            answer, path, tour_board, attempts = solve_brute_force(board, patience=1_000_000)
            if answer:
                checker = check(board, tour_board, path)
                print(f"Tour Found in {attempts} Attempts!")
                print_board(tour_board)
                print("Checker says:", checker[0])
                print("Glances:", checker[1])
            else:
                print(f"{path} ({attempts} attempts)")
            print()

            print("### PRUNING ###")
            answer, path, tour_board, attempts = solve_clever(board, patience=1_000_000)
            if answer:
                checker = check(board, tour_board, path)
                print(f"Tour Found in {attempts} Attempts!")
                print_board(tour_board)
                print("Checker says:", checker[0])
                print("Glances:", checker[1])
            else:
                print(f"{path} ({attempts} attempts)")
            print()

    if display == "g":
        sizes = [(2, 2), (2, 3), (3, 3), (3, 4), (4, 4), (4, 5), (5, 5), (5, 6), (6, 6)]
        print(f"{'board':>6} {'open_squares':>8} {'reject':>7} {'accept':>7} "
              f"{'brute force':>16} {'pruning':>16}")
        for i, j in sizes:
            board = [[BLOCKED if random.random() <= .1 else OPEN for c in range(j)]
                        for r in range(i)]
            _, brute_path, _, brute_attempts = solve_brute_force(board, patience=1_000_000)
            found, clever_path, clever_board, clever_attempts = solve_clever(board, patience=1_000_000)

            # reject: glances to turn down a broken answer (open squares in reading order)
            broken = open_cells(board)
            _, reject = check(board, number_path(board, broken), broken)

            # accept: glances to approve a real tour; "?" = pruning gave up, "-" = no tour exists
            if found:
                accept = check(board, clever_board, clever_path)[1]
            elif clever_path == "OUT OF PATIENCE":
                accept = "?"
            else:
                accept = "-"

            brute = "OUT OF PATIENCE" if brute_path == "OUT OF PATIENCE" else f"{brute_attempts:,}"
            clever = "OUT OF PATIENCE" if clever_path == "OUT OF PATIENCE" else f"{clever_attempts:,}"
            
            n_open = len(open_cells(board))
            print(f"{f'{i}x{j}':>6} {n_open:>12} {reject:>7} {accept:>7} {brute:>16} {clever:>16}",
                  flush=True)
                        

