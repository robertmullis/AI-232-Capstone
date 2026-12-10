import copy
import random
import itertools

BLOCKED = -1
OPEN = 0


def check(board, tour_board, path):
    glances = 0
    n_open = 0
    for i in range(len(board)):
        for j in range(len(board[i])):
            glances += 1
            if board[i][j] == OPEN:
                n_open += 1
            if board[i][j] == BLOCKED and tour_board[i][j] != BLOCKED:
                return False, glances
            if tour_board[i][j] == OPEN:
                return False, glances

    for i in range(len(path)-1):
        glances += 1
        row_change = abs(path[i+1][0] - path[i][0])
        col_change = abs(path[i+1][1] - path[i][1])
        if sorted((row_change, col_change)) != [1, 2]:
            return False, glances

    glances += 1
    if len(path) != n_open:
        return False, glances

    for step, (i, j) in enumerate(path):
        glances += 1
        if not (0 <= i < len(board) and 0 <= j < len(board[0])):
            return False, glances
        if tour_board[i][j] != step + 1:
            return False, glances

    return True, glances


def number_path(board, path):
    tour_board = copy.deepcopy(board)
    for step, (i, j) in enumerate(path):
        tour_board[i][j] = step + 1
    return tour_board


def open_cells(board):
    return [(i, j) for i in range(len(board)) for j in range(len(board[i]))
            if board[i][j] == OPEN]


def solve_brute_force(board, patience):
    open_squares = open_cells(board)

    attempts = 0
    for path in itertools.permutations(open_squares):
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
    n_rows = len(tour_board)
    n_cols = len(tour_board[0])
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
    if n == n_open:
        return True, attempts
    
    for next_square in legal_moves(curr, tour_board):
        if attempts >= patience:
            return None, attempts
        attempts += 1

        next_i, next_j = next_square
        tour_board[next_i][next_j] = n + 1
        path.append(next_square)

        found, attempts = find_tour(next_square, n+1, tour_board, path, n_open, attempts, patience)
        if found is None or found:
            return found, attempts
        
        tour_board[next_i][next_j] = OPEN
        path.pop()

    return False, attempts


def solve_clever(board, patience):
    n_rows = len(board)
    n_cols = len(board[0])
    n_open_squares = len(open_cells(board))       

    attempts = 0
    for start_row in range(n_rows):
        for start_col in range(n_cols):     
            if board[start_row][start_col] == BLOCKED:
                continue

            tour_board = copy.deepcopy(board)
            tour_board[start_row][start_col] = 1
            path = [(start_row, start_col)]

            found, attempts = find_tour((start_row, start_col), 1, tour_board, path, n_open_squares, attempts, patience)
            if found is None:
                return False, "OUT OF PATIENCE", [], attempts
            if found:
                return True, path, tour_board, attempts

    return False, "NO POSSIBLE TOUR", [], attempts


def parse_square(text):
    text = text.strip().lower()
    if len(text) < 2 or not text[0].isalpha() or not text[1:].isdigit():
        return (None, None)
    col = ord(text[0]) - ord("a")
    row = int(text[1:]) - 1
    return (row, col)


def square_name(square):
    row, col = square
    return f"{chr(col + ord('a'))}{row + 1}"


def print_board(board):
    n_rows = len(board)
    n_cols = len(board[0])
    width = max(2, len(str(n_rows * n_cols)))
    label_width = len(str(n_rows))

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


def play(board):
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

    tour_board = copy.deepcopy(board)
    tour_board[start[0]][start[1]] = 1
    path = [start]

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
        tour_board[next[0]][next[1]] = len(path)
        curr = next
        available = legal_moves(curr, tour_board)

    # No moves left: the referee decides
    print_board(tour_board)
    ok, glances = check(board, tour_board, path)
    print(f"CHECK says: {ok} ({glances} glances)")
    print("You win!" if ok else "Loss: not every square was visited")
    return ok

if __name__ == "__main__":
    if input("Play yourself? (y/n): ").strip().lower() == "y":
        board = [[BLOCKED if random.random() <= .1 else OPEN for c in range(5)]
                 for r in range(5)]
        play(board)
        raise SystemExit

    display = input("Board Display or Growth Table? (b/g) ").strip().lower()
    if display == "b":
        for i in range(3, 6):
            for j in range(3, 6):
                board = [[BLOCKED if random.random() <= .1 else OPEN for c in range(j)]
                        for r in range(i)]
                print_board(board)

                print("### BRUTE FORCE ###")
                answer, path, tour_board, attempts = solve_brute_force(board, patience=1_000_000)
                if answer:
                    checker = check(board, tour_board, path)
                    print(f"Tour Found in {attempts} Attemps!")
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
        print(f"{'board':>6} {'squares':>8} {'reject':>7} {'accept':>7} "
              f"{'brute force':>16} {'pruning':>16}")
        for r, c in sizes:
            board = [[BLOCKED if random.random() <= .1 else OPEN for j in range(c)]
                        for i in range(r)]
            _, b_path, _, b_attempts = solve_brute_force(board, patience=1_000_000)
            found, c_path, c_board, c_attempts = solve_clever(board, patience=1_000_000)

            broken = open_cells(board)
            _, reject = check(board, number_path(board, broken), broken)

            if found:
                accept = check(board, c_board, c_path)[1]
            elif c_path == "OUT OF PATIENCE":
                accept = "?"
            else:
                accept = "-"

            brute = "OUT OF PATIENCE" if b_path == "OUT OF PATIENCE" else f"{b_attempts:,}"
            clever = "OUT OF PATIENCE" if c_path == "OUT OF PATIENCE" else f"{c_attempts:,}"
            print(f"{f'{r}x{c}':>6} {r*c:>8} {reject:>7} {accept:>7} {brute:>16} {clever:>16}",
                  flush=True)
                        

