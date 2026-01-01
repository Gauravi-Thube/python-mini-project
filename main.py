import tkinter as tk
from tkinter import messagebox
import random
import time


class Minesweeper:
    def __init__(self, root, rows=10, cols=10, mines=10):
        self.root = root
        self.rows = rows
        self.cols = cols
        self.mines = mines
        self.board = [[' ' for _ in range(cols)] for _ in range(rows)]
        self.display = [[' ' for _ in range(cols)] for _ in range(rows)]
        self.flags = set()
        self.game_over = False
        self.start_time = None
        self.first_click = True
        self.points = 10  # Start with 10 bonus points

        # Place mines randomly
        positions = [(r, c) for r in range(rows) for c in range(cols)]
        mine_positions = random.sample(positions, mines)
        for r, c in mine_positions:
            self.board[r][c] = '*'

        # Christmas-themed GUI (Fullscreen)
        self.root.title("❄️ Merry Minesweeper! ❄️")
        self.root.attributes('-fullscreen', True)  # Enable fullscreen
        self.root.configure(bg='#d4edda')  # Light green background
        self.root.bind('<Escape>', lambda e: self.root.attributes('-fullscreen', False))  # Exit fullscreen with Escape

        self.status_label = tk.Label(root, text=f"🎄 Mines: {mines} | ⏰ Time: 0s | ⭐ Points: {self.points}",
                                     font=("Comic Sans MS", 14, "bold"), bg='#d4edda',
                                     fg='#b91c1c')  # Larger font for fullscreen
        self.status_label.pack(pady=10)

        self.frame = tk.Frame(root, bg='#d4edda')
        self.frame.pack(expand=True)  # Center and expand the grid

        self.buttons = []
        for r in range(rows):
            row_buttons = []
            for c in range(cols):
                btn = tk.Button(self.frame, width=4, height=2, bg='#28a745', fg='white',
                                # Larger buttons for fullscreen
                                font=("Comic Sans MS", 12), relief=tk.RAISED, borderwidth=2,
                                command=lambda r=r, c=c: self.reveal(r, c))
                btn.bind("<Button-3>", lambda e, r=r, c=c: self.flag(r, c))  # Right-click
                btn.grid(row=r, column=c, padx=2, pady=2)  # More padding
                row_buttons.append(btn)
            self.buttons.append(row_buttons)

        self.restart_button = tk.Button(root, text="🎅 Restart", bg='#dc3545', fg='white',
                                        font=("Comic Sans MS", 12, "bold"), command=self.restart)
        self.restart_button.pack(pady=10)

        # Festive footer
        self.footer_label = tk.Label(root, text="🎁 Merry Christmas! 🎁", font=("Comic Sans MS", 12), bg='#d4edda',
                                     fg='#b91c1c')
        self.footer_label.pack(pady=10)

        self.update_timer()

    def count_adjacent_mines(self, r, c):
        directions = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
        count = 0
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols and self.board[nr][nc] == '*':
                count += 1
        return count

    def reveal(self, r, c):
        if self.game_over or self.display[r][c] != ' ':
            return
        if self.first_click:
            if self.board[r][c] == '*':
                self.board[r][c] = ' '
                positions = [(i, j) for i in range(self.rows) for j in range(self.cols) if
                             self.board[i][j] == ' ' and (i, j) != (r, c)]
                nr, nc = random.choice(positions)
                self.board[nr][nc] = '*'
            self.start_time = time.time()
            self.first_click = False

        if self.board[r][c] == '*':
            self.game_over = True
            self.points -= 50  # Penalty for hitting a mine
            # Penalize incorrect flags
            incorrect_flags = len(self.flags) - sum(1 for fr, fc in self.flags if self.board[fr][fc] == '*')
            self.points -= incorrect_flags * 5
            self.buttons[r][c].config(text='💣', bg='#dc3545', fg='white')
            messagebox.showinfo("❄️ Game Over ❄️",
                                f"Oh no! You hit a mine! 🎅 Incorrect Flags: {incorrect_flags}, Final Points: {self.points}")
            self.reveal_all()
            return

        # Reward for revealing a safe cell
        self.points += 1
        mines = self.count_adjacent_mines(r, c)
        self.display[r][c] = str(mines) if mines > 0 else '0'
        self.buttons[r][c].config(text=self.display[r][c], bg='white', fg='black', relief=tk.SUNKEN, state=tk.DISABLED)
        self.update_status()  # Update points immediately

        if mines == 0:
            directions = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    self.reveal(nr, nc)

        if self.check_win():
            self.game_over = True
            elapsed_time = int(time.time() - self.start_time)
            correct_flags = sum(1 for fr, fc in self.flags if self.board[fr][fc] == '*')
            time_bonus = max(0, 100 - elapsed_time)  # No negative from time
            flag_bonus = correct_flags * 5
            difficulty_bonus = self.mines // 2  # Extra for more mines
            self.points += time_bonus + flag_bonus + difficulty_bonus
            messagebox.showinfo("🎄 You Win! 🎄",
                                f"Ho Ho Ho! 🎅 Time: {elapsed_time}s, Correct Flags: {correct_flags}/{self.mines}, "
                                f"Breakdown: +{time_bonus} (time) +{flag_bonus} (flags) +{difficulty_bonus} (difficulty). Final Points: {self.points} ⭐")

    def flag(self, r, c):
        if self.game_over or self.display[r][c] != ' ':
            return
        if (r, c) in self.flags:
            self.flags.remove((r, c))
            self.buttons[r][c].config(text='', bg='#28a745')
        else:
            self.flags.add((r, c))
            self.buttons[r][c].config(text='🎁', bg='#ffc107', fg='black')
        self.update_status()  # Update immediately

    def reveal_all(self):
        for r in range(self.rows):
            for c in range(self.cols):
                if self.board[r][c] == '*':
                    self.buttons[r][c].config(text='💣', bg='#dc3545', fg='white')
                elif self.display[r][c] == ' ':
                    mines = self.count_adjacent_mines(r, c)
                    self.buttons[r][c].config(text=str(mines), bg='white', fg='black', relief=tk.SUNKEN,
                                              state=tk.DISABLED)

    def check_win(self):
        for r in range(self.rows):
            for c in range(self.cols):
                if self.board[r][c] != '*' and self.display[r][c] == ' ':
                    return False
        return True

    def update_status(self):
        flags_used = len(self.flags)
        elapsed = int(time.time() - self.start_time) if self.start_time else 0
        self.status_label.config(
            text=f"🎄 Mines: {self.mines - flags_used} | ⏰ Time: {elapsed}s | ⭐ Points: {self.points}")

    def update_timer(self):
        if not self.game_over:
            self.update_status()
        self.root.after(1000, self.update_timer)

    def restart(self):
        self.points = 10  # Reset to 10
        self.root.destroy()
        main()


def main():
    root = tk.Tk()
    game = Minesweeper(root)
    root.mainloop()


if __name__ == "__main__":
    main()