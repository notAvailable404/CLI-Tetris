#!/usr/bin/env python3
import sys
import time
import random

# Try to import curses (on Windows install windows-curses)
try:
    import curses
except Exception as e:
    print("This program requires the 'curses' module.")
    print("On Windows: pip install windows-curses")
    sys.exit(1)

# Global tiles
tiles = {"empty": " .", "full": "[]"}

# Borders
borders = {"left": "<!", "right": "!>", "bottom": "=="}

# Screen dimensions (classic Tetris playfield)
WIDTH = 10   # columns (each uses 2 characters visually)
HEIGHT = 20  # rows

# Tetromino shapes (precomputed rotations)
PIECES = {
    "I": [
        [[1, 1, 1, 1]],
        [[1], [1], [1], [1]]
    ],
    "O": [
        [[1, 1],
         [1, 1]]
    ],
    "T": [
        [[0, 1, 0],
         [1, 1, 1]],
        [[1, 0],
         [1, 1],
         [1, 0]],
        [[1, 1, 1],
         [0, 1, 0]],
        [[0, 1],
         [1, 1],
         [0, 1]]
    ],
    "L": [
        [[0, 0, 1],
         [1, 1, 1]],
        [[1, 0],
         [1, 0],
         [1, 1]],
        [[1, 1, 1],
         [1, 0, 0]],
        [[1, 1],
         [0, 1],
         [0, 1]]
    ],
    "J": [
        [[1, 0, 0],
         [1, 1, 1]],
        [[1, 1],
         [1, 0],
         [1, 0]],
        [[1, 1, 1],
         [0, 0, 1]],
        [[0, 1],
         [0, 1],
         [1, 1]]
    ],
    "S": [
        [[0, 1, 1],
         [1, 1, 0]],
        [[1, 0],
         [1, 1],
         [0, 1]]
    ],
    "Z": [
        [[1, 1, 0],
         [0, 1, 1]],
        [[0, 1],
         [1, 1],
         [1, 0]]
    ],
}

PIECE_NAMES = list(PIECES.keys())


def create_empty_board():
    """Create empty board as HEIGHT x WIDTH matrix of zeros."""
    return [[0 for _ in range(WIDTH)] for _ in range(HEIGHT)]


def get_piece_matrix(name, rotation):
    """Return matrix for piece name at rotation index."""
    shapes = PIECES[name]
    return shapes[rotation % len(shapes)]


def piece_size(matrix):
    return len(matrix), len(matrix[0])


def check_collision(board, matrix, row, col):
    """
    Return True if placing matrix at (row, col) would collide with walls, floor, or filled cells.
    row, col are coordinates on the board (row 0..HEIGHT-1, col 0..WIDTH-1)
    """
    m_h, m_w = piece_size(matrix)
    for r in range(m_h):
        for c in range(m_w):
            if matrix[r][c]:
                br = row + r
                bc = col + c
                # out of vertical bounds
                if br < 0 or br >= HEIGHT:
                    return True
                # out of horizontal bounds
                if bc < 0 or bc >= WIDTH:
                    return True
                # overlap with filled cell
                if board[br][bc]:
                    return True
    return False


def stamp_piece(board, matrix, row, col):
    """Stamp piece into board (mutates board)."""
    m_h, m_w = piece_size(matrix)
    for r in range(m_h):
        for c in range(m_w):
            if matrix[r][c]:
                br = row + r
                bc = col + c
                if 0 <= br < HEIGHT and 0 <= bc < WIDTH:
                    board[br][bc] = 1


def clear_full_lines(board):
    """Remove full lines and return number of cleared lines."""
    new_board = [row for row in board if any(cell == 0 for cell in row)]
    cleared = HEIGHT - len(new_board)
    while len(new_board) < HEIGHT:
        new_board.insert(0, [0 for _ in range(WIDTH)])
    for r in range(HEIGHT):
        board[r] = new_board[r]
    return cleared


def board_with_piece(board, matrix, row, col):
    """Return a new board that is a copy of board with the piece overlaid (without mutating original)."""
    temp = [r[:] for r in board]
    m_h, m_w = piece_size(matrix)
    for r in range(m_h):
        for c in range(m_w):
            if matrix[r][c]:
                br = row + r
                bc = col + c
                if 0 <= br < HEIGHT and 0 <= bc < WIDTH:
                    temp[br][bc] = 1
    return temp


def render_screen_lines(board, current_piece=None):
    """Return list of strings that represent rows for printing.
       current_piece is a tuple (name, rotation, row, col) or None.
    """
    if current_piece:
        name, rot, prow, pcol = current_piece
        matrix = get_piece_matrix(name, rot)
        display_board = board_with_piece(board, matrix, prow, pcol)
    else:
        display_board = board

    lines = []
    # top padding (just to make it look nicer)
    lines.append("")

    # Playfield rows (we'll render top-to-bottom)
    for row in display_board:
        line = borders["left"]
        for cell in row:
            if cell == 0:
                line += tiles["empty"]
            else:
                line += tiles["full"]
        line += borders["right"]
        lines.append(line)

    # bottom border
    bottom = borders["left"] + (borders["bottom"] * WIDTH) + borders["right"]
    lines.append(bottom)
    return lines


def render_next_piece_box(next_piece, min_box_w=4, box_h=4):
    """
    Return list of strings representing a small boxed UI for the next piece.
    - min_box_w: ensure the box is at least this many cells wide
    - box_h: number of cell-rows inside the box (height)
    """
    # Build box cell width (in board columns)
    if not next_piece:
        m_w = 0
        m_h = 0
        matrix = []
    else:
        matrix = get_piece_matrix(next_piece["name"], next_piece["rot"])
        m_h, m_w = piece_size(matrix)

    box_w = max(min_box_w, m_w)  # in cells
    # character width of box content = box_w * len(tile string)
    # top border (a dedicated top border for next piece)
    top_line = borders["left"] + ("--" * box_w) + borders["right"]
    lines = [top_line]

    # cell rows (box_h rows)
    # center the piece vertically and horizontally inside the box
    v_offset = (box_h - m_h) // 2 if m_h else 0
    h_offset = (box_w - m_w) // 2 if m_w else 0

    for br in range(box_h):
        line = borders["left"]
        for bc in range(box_w):
            # map box cell coords to piece matrix coords
            pr = br - v_offset
            pc = bc - h_offset
            if matrix and 0 <= pr < m_h and 0 <= pc < m_w and matrix[pr][pc]:
                line += tiles["full"]
            else:
                line += tiles["empty"]
        line += borders["right"]
        lines.append(line)

    # bottom border (use bottom marker)
    bottom_line = borders["left"] + (borders["bottom"] * box_w) + borders["right"]
    lines.append(bottom_line)
    return lines


def movement_handler(stdscr):
    """
    The main game loop using curses. Handles gravity, input (WASD + arrows), rotation, collision,
    piece locking and spawning.
    """
    curses.curs_set(0)       # hide cursor
    stdscr.nodelay(True)     # non-blocking getch
    stdscr.keypad(True)      # enable special keys like arrows
    stdscr.timeout(0)

    board = create_empty_board()

    score = 0
    level = 1
    lines_cleared = 0

    # gravity timing (seconds between automatic drops) - gets faster with level
    def gravity_delay_for_level(l):
        return max(0.05, 0.6 - (l - 1) * 0.05)

    gravity_delay = gravity_delay_for_level(level)
    last_gravity = time.monotonic()

    # spawn first piece
    def spawn_piece():
        name = random.choice(PIECE_NAMES)
        rot = 0
        matrix = get_piece_matrix(name, rot)
        # initial col: centered
        _, m_w = piece_size(matrix)
        start_col = (WIDTH - m_w) // 2
        start_row = 0
        return {"name": name, "rot": rot, "row": start_row, "col": start_col}

    current = spawn_piece()
    next_piece = spawn_piece()

    game_over = False

    # Simple wall-kick: try offsets in order if rotation collides
    def try_rotate_with_kick(cur, direction=1):
        """direction=1 for +90deg, -1 for -90deg (we always do +1 here)."""
        name = cur["name"]
        new_rot = (cur["rot"] + direction) % len(PIECES[name])
        matrix = get_piece_matrix(name, new_rot)
        # try no kick, left 1, right 1, left 2, right 2
        kicks = [(0, 0), (0, -1), (0, 1), (0, -2), (0, 2)]
        for dr, dc in kicks:
            new_r = cur["row"] + dr
            new_c = cur["col"] + dc
            if not check_collision(board, matrix, new_r, new_c):
                cur["rot"] = new_rot
                cur["row"] = new_r
                cur["col"] = new_c
                return True
        return False

    # Controls mapping (safe for both arrows and WASD)
    KEY_QUIT = [ord('q'), ord('Q')]
    KEY_LEFT = [curses.KEY_LEFT, ord('a'), ord('A')]
    KEY_RIGHT = [curses.KEY_RIGHT, ord('d'), ord('D')]
    KEY_DOWN = [curses.KEY_DOWN, ord('s'), ord('S')]
    KEY_ROTATE = [curses.KEY_UP, ord('w'), ord('W'), ord(' ')]  # space or up or W
    KEY_HARD_DROP = [ord('x'), ord('X')]

    # Main loop
    while True:
        # Timing: gravity
        now = time.monotonic()
        if now - last_gravity >= gravity_delay:
            # try to move piece down
            matrix = get_piece_matrix(current["name"], current["rot"])
            if not check_collision(board, matrix, current["row"] + 1, current["col"]):
                current["row"] += 1
            else:
                # Collision when moving down -> lock piece in place
                stamp_piece(board, matrix, current["row"], current["col"])
                cleared = clear_full_lines(board)
                if cleared:
                    lines_cleared += cleared
                    score += 100 * cleared
                    # increase level every 10 lines for example
                    new_level = 1 + (lines_cleared // 10)
                    if new_level != level:
                        level = new_level
                        gravity_delay = gravity_delay_for_level(level)
                # spawn next piece
                current = next_piece
                next_piece = spawn_piece()
                # If the new piece immediately collides -> game over
                if check_collision(board, get_piece_matrix(current["name"], current["rot"]),
                                   current["row"], current["col"]):
                    game_over = True
            last_gravity = now

        # Input handling (non-blocking)
        try:
            key = stdscr.getch()
        except Exception:
            key = -1

        if key != -1:
            if key in KEY_QUIT:
                break
            elif key in KEY_LEFT:
                # attempt left
                matrix = get_piece_matrix(current["name"], current["rot"])
                if not check_collision(board, matrix, current["row"], current["col"] - 1):
                    current["col"] -= 1
            elif key in KEY_RIGHT:
                # attempt right
                matrix = get_piece_matrix(current["name"], current["rot"])
                if not check_collision(board, matrix, current["row"], current["col"] + 1):
                    current["col"] += 1
            elif key in KEY_DOWN:
                # soft drop (speed up one step)
                matrix = get_piece_matrix(current["name"], current["rot"])
                if not check_collision(board, matrix, current["row"] + 1, current["col"]):
                    current["row"] += 1
                    score += 1
                    last_gravity = now  # reset gravity timer so repeated auto-drops are spaced
            elif key in KEY_ROTATE:
                # rotate clockwise with simple kick
                try_rotate_with_kick(current, direction=1)
            elif key in KEY_HARD_DROP:
                # hard drop: move piece down until collision then lock
                matrix = get_piece_matrix(current["name"], current["rot"])
                drop = 0
                while not check_collision(board, matrix, current["row"] + 1, current["col"]):
                    current["row"] += 1
                    drop += 1
                score += 2 * drop
                # lock immediately (stamp & spawn next)
                stamp_piece(board, matrix, current["row"], current["col"])
                cleared = clear_full_lines(board)
                if cleared:
                    lines_cleared += cleared
                    score += 100 * cleared
                    new_level = 1 + (lines_cleared // 10)
                    if new_level != level:
                        level = new_level
                        gravity_delay = gravity_delay_for_level(level)
                current = next_piece
                next_piece = spawn_piece()
                if check_collision(board, get_piece_matrix(current["name"], current["rot"]),
                                   current["row"], current["col"]):
                    game_over = True
                last_gravity = now

        # Render to screen
        stdscr.erase()
        lines = render_screen_lines(board, current_piece=(current["name"], current["rot"], current["row"], current["col"]))
        # Centering: compute available space
        max_y, max_x = stdscr.getmaxyx()
        field_width_chars = len(lines[1]) if len(lines) > 1 else WIDTH * 2 + len(borders["left"]) + len(borders["right"])
        field_height = len(lines)
        start_y = max(0, (max_y - field_height) // 2)
        start_x = max(0, (max_x - field_width_chars) // 2)
        # Draw lines
        for i, ln in enumerate(lines):
            if start_y + i < max_y - 1:
                try:
                    stdscr.addstr(start_y + i, start_x, ln[:max_x - start_x - 1])
                except curses.error:
                    # small terminal area -> ignore drawing errors
                    pass

        # Draw side info
        info_x = start_x + field_width_chars + 4
        info_y = start_y
        try:
            stdscr.addstr(info_y, info_x, f"SCORE: {score}")
            stdscr.addstr(info_y + 1, info_x, f"LEVEL: {level}")
            stdscr.addstr(info_y + 2, info_x, f"LINES: {lines_cleared}")
            stdscr.addstr(info_y + 4, info_x, "Controls:")
            # replaced line as requested:
            stdscr.addstr(info_y + 5, info_x, "↓←→ / ASD - move")
            stdscr.addstr(info_y + 6, info_x, "Up / W / Space - rotate")
            stdscr.addstr(info_y + 7, info_x, "S / Down - soft drop")
            stdscr.addstr(info_y + 8, info_x, "X - hard drop")
            stdscr.addstr(info_y + 9, info_x, "Q - quit")
        except curses.error:
            pass

        # Render next piece boxed UI and draw it below the controls
        next_box = render_next_piece_box(next_piece, min_box_w=4, box_h=4)
        box_start_y = info_y + 11
        box_start_x = info_x
        for i, ln in enumerate(next_box):
            try:
                stdscr.addstr(box_start_y + i, box_start_x, ln[:max_x - box_start_x - 1])
            except curses.error:
                pass

        if game_over:
            mid_y = start_y + field_height // 2
            mid_x = start_x + (field_width_chars // 2) - 5
            try:
                stdscr.addstr(mid_y, mid_x, " GAME OVER ")
                stdscr.addstr(mid_y + 1, mid_x - 6, f" Final score: {score} ")
            except curses.error:
                pass
            stdscr.refresh()
            time.sleep(2)
            break

        stdscr.refresh()
        time.sleep(0.01)


def main():
    curses.wrapper(movement_handler)

if __name__ == "__main__":
    try:
        main()
    except curses.error:
        print(
            "This program requires a real terminal (TTY) to run.\n"
            "Please run it from a terminal emulator or console:\n"
            "- Linux / macOS: run in xterm, kitty, gnome-terminal, Alacritty, iTerm2, etc.\n"
            "- Windows: run in cmd.exe, PowerShell or Windows Terminal (and install 'windows-curses').\n\n"
            "If you're running this inside an IDE or an editor panel, open a real terminal and run:\n"
            "    python main.py")
    except Exception as e:
        # Unexpected errors: show the message so user can report/debug
        print(f"Unhandled error: {e!s}")
