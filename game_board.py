from constants import *
from typing import List, Tuple, Optional


class GameBoard:

    def __init__(self, size: int = BOARD_SIZE):
        self.size = size
        self.board = [[EMPTY] * size for _ in range(size)]
        self.move_history = []
        self.winning_line = []

    def reset(self):
        self.board = [[EMPTY] * self.size for _ in range(self.size)]
        self.move_history = []
        self.winning_line = []

    def is_valid_move(self, row: int, col: int) -> bool:
        if row < 0 or row >= self.size:
            return False

        if col < 0 or col >= self.size:
            return False

        return self.board[row][col] == EMPTY

    def make_move(self, row: int, col: int, player: str) -> bool:
        if not self.is_valid_move(row, col):
            return False

        self.board[row][col] = player
        self.move_history.append((row, col, player))
        return True

    def undo_move(self) -> Optional[Tuple[int, int, str]]:
        if not self.move_history:
            return None

        row, col, player = self.move_history.pop()

        self.board[row][col] = EMPTY
        self.winning_line = []

        return (row, col, player)

    def get_last_move(self) -> Optional[Tuple[int, int]]:
        if not self.move_history:
            return None

        row, col, _ = self.move_history[-1]
        return (row, col)

    def get_cell(self, row: int, col: int) -> str:
        if 0 <= row < self.size and 0 <= col < self.size:
            return self.board[row][col]

        return EMPTY

    def check_winner(self, player: str) -> bool:
        for row in range(self.size):
            for col in range(self.size):
                if self.board[row][col] == player:
                    for dr, dc in DIRECTIONS:
                        if self._check_line(row, col, dr, dc, player):
                            return True

        return False

    def _check_line(
        self,
        row: int,
        col: int,
        dr: int,
        dc: int,
        player: str
    ) -> bool:

        count = 0
        positions = []

        for i in range(WIN_CONDITION):
            r = row + i * dr
            c = col + i * dc

            if r < 0 or r >= self.size:
                break

            if c < 0 or c >= self.size:
                break

            if self.board[r][c] != player:
                break

            count += 1
            positions.append((r, c))

        if count == WIN_CONDITION:
            self.winning_line = positions
            return True

        return False

    def is_full(self) -> bool:
        for row in range(self.size):
            for col in range(self.size):
                if self.board[row][col] == EMPTY:
                    return False

        return True

    def get_valid_moves(self) -> List[Tuple[int, int]]:
        moves = []

        for row in range(self.size):
            for col in range(self.size):
                if self.board[row][col] == EMPTY:
                    moves.append((row, col))

        return moves

    def get_smart_moves(
        self,
        max_moves: int = MAX_MOVES_TO_CONSIDER
    ) -> List[Tuple[int, int]]:

        if not self.move_history:
            center = self.size // 2
            return [(center, center)]

        candidate_set = set()

        for row in range(self.size):
            for col in range(self.size):
                if self.board[row][col] != EMPTY:

                    for dr in range(-SEARCH_RADIUS, SEARCH_RADIUS + 1):
                        for dc in range(-SEARCH_RADIUS, SEARCH_RADIUS + 1):

                            r = row + dr
                            c = col + dc

                            if (
                                0 <= r < self.size and
                                0 <= c < self.size and
                                self.board[r][c] == EMPTY
                            ):
                                candidate_set.add((r, c))

        if not candidate_set:
            return self.get_valid_moves()

        return list(candidate_set)[:max_moves]

    def copy(self):
        new_board = GameBoard(self.size)

        new_board.board = [row[:] for row in self.board]
        new_board.move_history = self.move_history[:]
        new_board.winning_line = self.winning_line[:]

        return new_board

    def __str__(self) -> str:
        header = "    " + "  ".join(f"{i:2d}" for i in range(self.size))

        lines = [header]

        for i, row in enumerate(self.board):
            cells = "  ".join('.' if c == EMPTY else c for c in row)
            lines.append(f"{i:3d}  {cells}")

        return "\n".join(lines)