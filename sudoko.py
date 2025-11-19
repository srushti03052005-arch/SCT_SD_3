#!/usr/bin/env python3
"""
sudoku_gui.py

Simple Sudoku solver with a Tkinter GUI.
- Enter digits (1-9) or leave cells empty for blanks.
- Click "Solve" to auto-fill the puzzle using backtracking.
- "Validate" checks for obvious rule violations.
- "Load Sample" inserts a sample puzzle.
- "Clear" resets the grid.

Fix for common NameError: make sure to use the correct
if _name_ == "_main": guard (not _name or similar).
"""

import tkinter as tk
from tkinter import messagebox

GRID_SIZE = 9
SUBGRID = 3
ENTRY_FONT = ("Helvetica", 16)
SOLUTION_COLOR = "blue"
FIXED_COLOR = "black"
INVALID_BG = "#ffcccc"
DEFAULT_BG = "white"

class SudokuGUI:
    def _init_(self, master):
        self.master = master
        master.title("Sudoku Solver")

        self.entries = [[None]*GRID_SIZE for _ in range(GRID_SIZE)]
        self.create_widgets()
        self.load_sample_puzzle()

    def create_widgets(self):
        # Board frame
        board_frame = tk.Frame(self.master, padx=10, pady=10)
        board_frame.grid(row=0, column=0, columnspan=4)

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                e = tk.Entry(board_frame, width=2, font=ENTRY_FONT, justify="center")
                e.grid(row=r, column=c, padx=(0 if c % SUBGRID else 2),
                       pady=(0 if r % SUBGRID else 2))
                self.entries[r][c] = e

                # restrict input to 1 char, digits 1-9
                e.bind("<KeyRelease>", lambda ev, rr=r, cc=c: self._on_key(ev, rr, cc))

        # Buttons
        solve_btn = tk.Button(self.master, text="Solve", width=12, command=self.solve_action)
        solve_btn.grid(row=1, column=0, pady=10)

        validate_btn = tk.Button(self.master, text="Validate", width=12, command=self.validate_action)
        validate_btn.grid(row=1, column=1, pady=10)

        sample_btn = tk.Button(self.master, text="Load Sample", width=12, command=self.load_sample_puzzle)
        sample_btn.grid(row=1, column=2, pady=10)

        clear_btn = tk.Button(self.master, text="Clear", width=12, command=self.clear_board)
        clear_btn.grid(row=1, column=3, pady=10)

        # Status label
        self.status_var = tk.StringVar()
        self.status_var.set("Enter puzzle and click Solve.")
        status = tk.Label(self.master, textvariable=self.status_var, anchor="w")
        status.grid(row=2, column=0, columnspan=4, sticky="we", padx=10, pady=(0,10))

    def _on_key(self, event, r, c):
        # Keep only one character and digit 1-9
        val = self.entries[r][c].get()
        if not val:
            self.entries[r][c].config(fg=FIXED_COLOR)
            self.entries[r][c].config(bg=DEFAULT_BG)
            return
        # Allow '0' or non-digit -> treated as blank
        if len(val) > 1:
            val = val[-1]  # keep last char typed
        if val not in "123456789":
            # clear invalid
            self.entries[r][c].delete(0, tk.END)
        else:
            self.entries[r][c].delete(0, tk.END)
            self.entries[r][c].insert(0, val)
            self.entries[r][c].config(fg=FIXED_COLOR)
            self.entries[r][c].config(bg=DEFAULT_BG)

    def read_board(self):
        board = [[0]*GRID_SIZE for _ in range(GRID_SIZE)]
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                txt = self.entries[r][c].get().strip()
                if txt == "" or txt == "0":
                    board[r][c] = 0
                else:
                    try:
                        val = int(txt)
                        if 1 <= val <= 9:
                            board[r][c] = val
                        else:
                            board[r][c] = 0
                    except ValueError:
                        board[r][c] = 0
        return board

    def write_board(self, board, solved_cells_only=False, original_board=None):
        """
        Write the board to GUI. If solved_cells_only True, only write values that
        were zero in original_board; keep originals unchanged.
        """
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                val = board[r][c]
                e = self.entries[r][c]
                e.delete(0, tk.END)
                if val != 0:
                    e.insert(0, str(val))
                    # color: if original had value -> black; else -> blue
                    if original_board and original_board[r][c] != 0:
                        e.config(fg=FIXED_COLOR)
                    else:
                        e.config(fg=SOLUTION_COLOR)
                else:
                    e.config(fg=FIXED_COLOR)
                e.config(bg=DEFAULT_BG)

    def clear_board(self):
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                e = self.entries[r][c]
                e.delete(0, tk.END)
                e.config(bg=DEFAULT_BG, fg=FIXED_COLOR)
        self.status_var.set("Cleared board.")

    def load_sample_puzzle(self):
        # A medium-hard sample puzzle (0 denotes blank)
        sample = [
            [0,0,0, 2,6,0, 7,0,1],
            [6,8,0, 0,7,0, 0,9,0],
            [1,9,0, 0,0,4, 5,0,0],

            [8,2,0, 1,0,0, 0,4,0],
            [0,0,4, 6,0,2, 9,0,0],
            [0,5,0, 0,0,3, 0,2,8],

            [0,0,9, 3,0,0, 0,7,4],
            [0,4,0, 0,5,0, 0,3,6],
            [7,0,3, 0,1,8, 0,0,0],
        ]
        self.write_board(sample)
        self.status_var.set("Sample puzzle loaded.")

    def validate_action(self):
        board = self.read_board()
        valid, message, bad_cells = self.validate_board(board)
        # highlight bad cells
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                e = self.entries[r][c]
                if (r,c) in bad_cells:
                    e.config(bg=INVALID_BG)
                else:
                    e.config(bg=DEFAULT_BG)
        if valid:
            self.status_var.set("Board is valid so far.")
            messagebox.showinfo("Validation", "Board is valid (no immediate conflicts).")
        else:
            self.status_var.set("Board has conflicts.")
            messagebox.showwarning("Validation", message)

    def validate_board(self, board):
        """Return (valid:bool, message:str, bad_cells:set of (r,c))."""
        bad = set()
        # check rows
        for r in range(GRID_SIZE):
            seen = {}
            for c in range(GRID_SIZE):
                v = board[r][c]
                if v == 0: continue
                if v in seen:
                    bad.add((r,c))
                    bad.add((r,seen[v]))
                else:
                    seen[v] = c
        # check cols
        for c in range(GRID_SIZE):
            seen = {}
            for r in range(GRID_SIZE):
                v = board[r][c]
                if v == 0: continue
                if v in seen:
                    bad.add((r,c))
                    bad.add((seen[v],c))
                else:
                    seen[v] = r
        # check subgrids
        for br in range(0, GRID_SIZE, SUBGRID):
            for bc in range(0, GRID_SIZE, SUBGRID):
                seen = {}
                for r in range(br, br+SUBGRID):
                    for c in range(bc, bc+SUBGRID):
                        v = board[r][c]
                        if v == 0: continue
                        if v in seen:
                            bad.add((r,c))
                            bad.add(seen[v])
                        else:
                            seen[v] = (r,c)
        if bad:
            return False, "Conflicts found in puzzle (highlighted).", bad
        return True, "No conflicts", bad

    # ------------------- Solver (backtracking) -------------------
    def solve_action(self):
        original = self.read_board()
        valid, message, _ = self.validate_board(original)
        if not valid:
            if not messagebox.askyesno("Conflicts", "There are conflicts in the current board. Try to solve anyway?"):
                self.status_var.set("Solve cancelled due to conflicts.")
                return

        board = [row[:] for row in original]
        self.status_var.set("Solving...")

        solved = self.solve_board(board)
        if solved:
            self.write_board(board, original_board=original)
            self.status_var.set("Solved!")
        else:
            self.status_var.set("No solution found.")
            messagebox.showerror("No solution", "The puzzle has no valid solution.")

    def find_empty(self, board):
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if board[r][c] == 0:
                    return (r, c)
        return None

    def is_valid_move(self, board, r, c, val):
        # row
        for col in range(GRID_SIZE):
            if board[r][col] == val:
                return False
        # col
        for row in range(GRID_SIZE):
            if board[row][c] == val:
                return False
        # subgrid
        sr = (r // SUBGRID) * SUBGRID
        sc = (c // SUBGRID) * SUBGRID
        for row in range(sr, sr + SUBGRID):
            for col in range(sc, sc + SUBGRID):
                if board[row][col] == val:
                    return False
        return True

    def solve_board(self, board):
        """
        Basic backtracking solver. Returns True if solved (board mutated), else False.
        Uses simple heuristics: choose first empty cell. For medium-hard puzzles this is fine.
        """
        empty = self.find_empty(board)
        if not empty:
            return True  # solved
        r, c = empty

        for val in range(1, 10):
            if self.is_valid_move(board, r, c, val):
                board[r][c] = val
                # optional: update GUI to show progress (commented out for speed)
                # self.write_board(board, original_board=original) 
                if self.solve_board(board):
                    return True
                board[r][c] = 0
        return False

def main():
    root = tk.Tk()
    app = SudokuGUI(root)
    root.resizable(False, False)
    root.mainloop()

if __name__ == "__main__":
    main()