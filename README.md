# CLI-Tetris

<img width="1920" height="1039" alt="Screenshot_02-Sep_13-43-28_5846" src="https://github.com/user-attachments/assets/ce604a00-de12-4d62-9d73-3db69d2cfcbb" />

A small, fast, terminal Tetris clone written in Python using `curses`.
Plays like the classic Tetris but in plain ASCII (no colors by default), perfect for a terminal window on Linux, macOS or Windows (with `windows-curses`).

---

## Features

* Classic 10×20 playfield (configurable).
* All seven tetrominoes with pre-defined rotations.
* Gravity, soft drop, hard drop, rotation with a simple wall-kick.
* Score / level / lines display.
* Next-piece boxed UI rendered with borders.
* Controls shown in-game as: `↓←→ / ASD - move`
* Works cross-platform (see notes for Windows).

---

## Quick start

1. Make sure you have Python 3.8+ installed.
2. (Windows only) install the `windows-curses` package:

```bash
pip install windows-curses
```

3. Run the game from a real terminal (not an IDE run panel):

```bash
python main.py
```

> **Important:** this program requires a real terminal (TTY). If you see an error like:
>
> ```
> _curses.error: setupterm: could not find terminal
> ```
>
> run the script from your terminal emulator (xterm, GNOME Terminal, Alacritty, iTerm2, Windows Terminal, cmd.exe, PowerShell, etc.)

---

## Controls

* Move left: `←` or `A`
* Move right: `→` or `D`
* Soft drop: `↓` or `S`
* Rotate: `↑` or `W` or `Space`
* Hard drop: `X`
* Quit: `Q`

(These are the controls the game prints in the info panel; the exact help line reads: `↓←→ / ASD - move`.)

---

## Configuration (quick reference)

Open `main.py` and edit these globals at the top:

```py
tiles   = {"empty": " .", "full": "[]"}   # visual tile strings (each tile uses 2 chars)
borders = {"left": "<!", "right": "!>", "bottom": "=="}
WIDTH   = 10   # columns (default Tetris playfield width)
HEIGHT  = 20   # rows
```

You can also adjust gravity/levels by changing the `gravity_delay_for_level()` function in the code.

---

## How it works — internals (short)

* `PIECES` dictionary stores each tetromino and its rotations as small 2D arrays of `1`/`0`.
* The current falling piece is kept in a `current` dict: `{"name", "rot", "row", "col"}` so movement/rotation checks know what piece is being controlled.
* `check_collision()` tests the proposed piece position against the board and walls.
* `stamp_piece()` writes a piece into the board when it locks.
* `clear_full_lines()` removes completed rows and shifts everything down.
* `render_next_piece_box()` creates the small boxed UI for the next piece (top border + play area + bottom border).

---

## Troubleshooting

**`_curses.error: setupterm: could not find terminal`**
You tried to run the game in an environment that doesn't provide a terminal (for example: some IDE run consoles, notebooks, or certain remote execution panes). Run the script from a proper terminal emulator. On Windows, also ensure `windows-curses` is installed.

**`AttributeError: module 'curses' has no attribute 'wrapper'`**
This usually means `curses` isn't installed correctly (Windows without `windows-curses`)—install `windows-curses` and try again.

**Tiny/overlapping UI or drawing errors**
Resize your terminal to be larger. The renderer tries to center content and ignores drawing errors when the terminal is too small.

---

## Extending & customization ideas

* Add color support using `curses.init_pair()` and `stdscr.attron()` / `attroff()`.
* Implement SRS-style wall kicks for exact rotation behavior.
* Add ghost piece (shows where the piece will land).
* Save high scores to disk.
* Add music/sound via an external library (not possible in pure terminals).
* Make the tile characters configurable via command-line flags.

---

## Contributing

Contributions welcome. If you want to add features or fixes:

1. Fork the repo.
2. Make your change on a branch and test it in a real terminal.
3. Open a PR with a short description of the change.

If you're adding UI elements, test on Linux/macOS **and** Windows (with `windows-curses`) if possible.

---

## License

MIT — feel free to reuse and modify. Include attribution if you redistribute.
