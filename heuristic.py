from constants import *
from typing import List, Tuple


class HeuristicEvaluator:

    def __init__(self, board_size: int = BOARD_SIZE):
        self.board_size = board_size

    def evaluate(self, board: List[List[str]], ai_player: str) -> int:
        human_player = PLAYER_X if ai_player == PLAYER_O else PLAYER_O

        ai_score = self._evaluate_player(board, ai_player)
        human_score = self._evaluate_player(board, human_player)

        return ai_score - int(human_score * DEFENSE_MULTIPLIER)

    def _evaluate_player(self, board: List[List[str]], player: str) -> int:
        total_score = 0

        for row in range(self.board_size):
            for col in range(self.board_size):
                if board[row][col] == player:
                    for dr, dc in DIRECTIONS:
                        total_score += self._evaluate_direction(
                            board, row, col, dr, dc, player
                        )

        return total_score

    def _evaluate_direction(
        self,
        board: List[List[str]],
        row: int,
        col: int,
        dr: int,
        dc: int,
        player: str
    ) -> int:

        consecutive = 0
        open_ends = 0

        for i in range(WIN_CONDITION):
            r = row + i * dr
            c = col + i * dc

            if not self._in_bounds(r, c):
                break

            if board[r][c] != player:
                break

            consecutive += 1

        if consecutive == 0:
            return 0

        prev_r = row - dr
        prev_c = col - dc

        if self._in_bounds(prev_r, prev_c):
            if board[prev_r][prev_c] == EMPTY:
                open_ends += 1

        next_r = row + consecutive * dr
        next_c = col + consecutive * dc

        if self._in_bounds(next_r, next_c):
            if board[next_r][next_c] == EMPTY:
                open_ends += 1

        return self._pattern_score(consecutive, open_ends)

    def _pattern_score(self, consecutive: int, open_ends: int) -> int:

        if consecutive >= 5:
            return SCORE_FIVE

        if consecutive == 4:
            if open_ends == 2:
                return SCORE_FOUR_OPEN
            elif open_ends == 1:
                return SCORE_FOUR_SEMI
            else:
                return SCORE_FOUR_SEMI // 2

        if consecutive == 3:
            if open_ends == 2:
                return SCORE_THREE_OPEN
            elif open_ends == 1:
                return SCORE_THREE_SEMI
            else:
                return SCORE_THREE_SEMI // 2

        if consecutive == 2:
            if open_ends == 2:
                return SCORE_TWO_OPEN
            elif open_ends == 1:
                return SCORE_TWO_SEMI
            else:
                return SCORE_TWO_SEMI // 2

        if consecutive == 1:
            if open_ends > 0:
                return SCORE_ONE

        return 0

    def detect_winning_move(
        self,
        board: List[List[str]],
        player: str
    ) -> List[Tuple[int, int]]:

        winning_moves = []

        for row in range(self.board_size):
            for col in range(self.board_size):
                if board[row][col] == EMPTY:

                    board[row][col] = player

                    if self._check_win_at(board, row, col, player):
                        winning_moves.append((row, col))

                    board[row][col] = EMPTY

        return winning_moves

    def detect_threat_moves(
        self,
        board: List[List[str]],
        player: str
    ) -> List[Tuple[int, int]]:

        threat_moves = []

        for row in range(self.board_size):
            for col in range(self.board_size):
                if board[row][col] == EMPTY:

                    board[row][col] = player

                    if self._is_threat_at(board, row, col, player):
                        threat_moves.append((row, col))

                    board[row][col] = EMPTY

        return threat_moves

    def _check_win_at(
        self,
        board: List[List[str]],
        row: int,
        col: int,
        player: str
    ) -> bool:

        for dr, dc in DIRECTIONS:
            count = 1

            for i in range(1, WIN_CONDITION):
                r = row + i * dr
                c = col + i * dc

                if not self._in_bounds(r, c):
                    break

                if board[r][c] != player:
                    break

                count += 1

            for i in range(1, WIN_CONDITION):
                r = row - i * dr
                c = col - i * dc

                if not self._in_bounds(r, c):
                    break

                if board[r][c] != player:
                    break

                count += 1

            if count >= WIN_CONDITION:
                return True

        return False

    def _is_threat_at(
        self,
        board: List[List[str]],
        row: int,
        col: int,
        player: str
    ) -> bool:

        for dr, dc in DIRECTIONS:
            consecutive = 1
            open_ends = 0

            for i in range(1, WIN_CONDITION):
                r = row + i * dr
                c = col + i * dc

                if not self._in_bounds(r, c):
                    break

                if board[r][c] == player:
                    consecutive += 1
                elif board[r][c] == EMPTY:
                    open_ends += 1
                    break
                else:
                    break

            for i in range(1, WIN_CONDITION):
                r = row - i * dr
                c = col - i * dc

                if not self._in_bounds(r, c):
                    break

                if board[r][c] == player:
                    consecutive += 1
                elif board[r][c] == EMPTY:
                    open_ends += 1
                    break
                else:
                    break

            if consecutive >= 4:
                return True

            if consecutive >= 3 and open_ends == 2:
                return True

        return False

    def _in_bounds(self, row: int, col: int) -> bool:
        return 0 <= row < self.board_size and 0 <= col < self.board_size