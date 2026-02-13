import tkinter as tk
from tkinter import messagebox

# --- Constants ---
BOARD_SIZE = 15
WIN_COUNT = 5
CELL_SIZE = 40
MARGIN = 30

HUMAN = "human"
COMPUTER = "computer"

CANVAS_SIZE = MARGIN * 2 + CELL_SIZE * (BOARD_SIZE - 1)


# --- Win check: scan 4 directions from last move ---
def check_win(board, row, col):
    player = board[row][col]
    if player is None:
        return False
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    for dr, dc in directions:
        count = 1
        for sign in (1, -1):
            r, c = row + dr * sign, col + dc * sign
            while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == player:
                count += 1
                r += dr * sign
                c += dc * sign
        if count >= WIN_COUNT:
            return True
    return False


def is_draw(board):
    return all(board[r][c] is not None for r in range(BOARD_SIZE) for c in range(BOARD_SIZE))


# --- AI ---
def get_candidates(board):
    """Return empty positions within 2 cells of any existing stone."""
    has_stone = False
    neighbors = set()
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if board[r][c] is not None:
                has_stone = True
                for dr in range(-2, 3):
                    for dc in range(-2, 3):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and board[nr][nc] is None:
                            neighbors.add((nr, nc))
    if not has_stone:
        return [(BOARD_SIZE // 2, BOARD_SIZE // 2)]
    return list(neighbors) if neighbors else []


def score_direction(board, row, col, player, dr, dc):
    """Count consecutive stones and open ends for `player` starting from (row,col) in one direction pair."""
    count = 0
    open_ends = 0

    # positive direction
    r, c = row + dr, col + dc
    while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == player:
        count += 1
        r += dr
        c += dc
    if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] is None:
        open_ends += 1

    # negative direction
    r, c = row - dr, col - dc
    while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == player:
        count += 1
        r -= dr
        c -= dc
    if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] is None:
        open_ends += 1

    return count, open_ends


def score_pattern(count, open_ends):
    if count >= 4:
        if open_ends == 2:
            return 10000  # live four
        if open_ends == 1:
            return 5000   # dead four
    if count == 3:
        if open_ends == 2:
            return 3000   # live three
        if open_ends == 1:
            return 500    # dead three
    if count == 2:
        if open_ends == 2:
            return 200    # live two
        if open_ends == 1:
            return 50
    if count == 1:
        if open_ends == 2:
            return 10     # live one
        if open_ends == 1:
            return 3
    return 0


def evaluate_position(board, row, col, player):
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    total = 0
    for dr, dc in directions:
        count, open_ends = score_direction(board, row, col, player, dr, dc)
        if count >= WIN_COUNT - 1:  # placing here makes 5
            return 100000
        total += score_pattern(count, open_ends)
    return total


def computer_move(board):
    candidates = get_candidates(board)
    if not candidates:
        return BOARD_SIZE // 2, BOARD_SIZE // 2

    best_score = -1
    best_move = candidates[0]
    for r, c in candidates:
        attack = evaluate_position(board, r, c, COMPUTER)
        if attack >= 100000:
            return r, c
        defense = evaluate_position(board, r, c, HUMAN)
        score = max(attack, defense * 0.9)
        if score > best_score:
            best_score = score
            best_move = (r, c)
    return best_move


# --- GUI ---
class GomokuApp:
    def __init__(self, root):
        self.root = root
        self.root.title("五子棋 - Gomoku")
        self.root.resizable(False, False)

        self.status_var = tk.StringVar(value="你的回合（黑子）")
        status_label = tk.Label(root, textvariable=self.status_var, font=("Arial", 14))
        status_label.pack(pady=(8, 4))

        self.canvas = tk.Canvas(root, width=CANVAS_SIZE, height=CANVAS_SIZE, bg="#dcb35c")
        self.canvas.pack(padx=10)
        self.canvas.bind("<Button-1>", self.on_click)

        restart_btn = tk.Button(root, text="重新开始", font=("Arial", 12), command=self.restart)
        restart_btn.pack(pady=(4, 8))

        self.board = []
        self.game_over = False
        self.restart()

    def restart(self):
        self.board = [[None] * BOARD_SIZE for _ in range(BOARD_SIZE)]
        self.game_over = False
        self.status_var.set("你的回合（黑子）")
        self.draw_board()

    def draw_board(self):
        self.canvas.delete("all")
        # grid lines
        for i in range(BOARD_SIZE):
            x = MARGIN + i * CELL_SIZE
            y = MARGIN + i * CELL_SIZE
            self.canvas.create_line(x, MARGIN, x, MARGIN + CELL_SIZE * (BOARD_SIZE - 1), fill="#333")
            self.canvas.create_line(MARGIN, y, MARGIN + CELL_SIZE * (BOARD_SIZE - 1), y, fill="#333")
        # star points
        star_points = [3, 7, 11]
        for r in star_points:
            for c in star_points:
                cx = MARGIN + c * CELL_SIZE
                cy = MARGIN + r * CELL_SIZE
                self.canvas.create_oval(cx - 3, cy - 3, cx + 3, cy + 3, fill="#333")
        # stones
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if self.board[r][c] is not None:
                    self.draw_stone(r, c, self.board[r][c])

    def draw_stone(self, row, col, player):
        cx = MARGIN + col * CELL_SIZE
        cy = MARGIN + row * CELL_SIZE
        radius = CELL_SIZE // 2 - 2
        fill = "black" if player == HUMAN else "white"
        outline = "black"
        self.canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius,
                                fill=fill, outline=outline, width=1)

    def on_click(self, event):
        if self.game_over:
            return
        col = round((event.x - MARGIN) / CELL_SIZE)
        row = round((event.y - MARGIN) / CELL_SIZE)
        if row < 0 or row >= BOARD_SIZE or col < 0 or col >= BOARD_SIZE:
            return
        if self.board[row][col] is not None:
            return

        # Human move
        self.board[row][col] = HUMAN
        self.draw_stone(row, col, HUMAN)

        if check_win(self.board, row, col):
            self.game_over = True
            self.status_var.set("你赢了！")
            messagebox.showinfo("游戏结束", "你赢了！恭喜！")
            return
        if is_draw(self.board):
            self.game_over = True
            self.status_var.set("平局！")
            messagebox.showinfo("游戏结束", "平局！")
            return

        # Computer move
        self.status_var.set("电脑思考中...")
        self.root.update_idletasks()

        cr, cc = computer_move(self.board)
        self.board[cr][cc] = COMPUTER
        self.draw_stone(cr, cc, COMPUTER)

        if check_win(self.board, cr, cc):
            self.game_over = True
            self.status_var.set("电脑赢了！")
            messagebox.showinfo("游戏结束", "电脑赢了！再试一次吧。")
            return
        if is_draw(self.board):
            self.game_over = True
            self.status_var.set("平局！")
            messagebox.showinfo("游戏结束", "平局！")
            return

        self.status_var.set("你的回合（黑子）")


if __name__ == "__main__":
    root = tk.Tk()
    GomokuApp(root)
    root.mainloop()
