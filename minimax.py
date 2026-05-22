import time
from typing import List, Tuple, Optional
from constants import *
from heuristic import HeuristicEvaluator


class MinimaxAI:

    def __init__(self, board_size: int = BOARD_SIZE):
        self.board_size = board_size
        self.evaluator = HeuristicEvaluator(board_size)

        self.nodes_evaluated = 0
        self.pruned_branches = 0
        self.start_time = 0.0
        self.time_limit = 5.0

    def find_best_move(
        self,
        board: List[List[str]],
        ai_player: str,
        depth: int,
        time_limit: float = 5.0
    ) -> Optional[Tuple[int, int]]:

        self.nodes_evaluated = 0
        self.pruned_branches = 0
        self.start_time = time.time()
        self.time_limit = time_limit

        human_player = PLAYER_X if ai_player == PLAYER_O else PLAYER_O

        winning_moves = self.evaluator.detect_winning_move(board, ai_player)
        if winning_moves:
            return winning_moves[0]

        block_moves = self.evaluator.detect_winning_move(board, human_player)
        if block_moves:
            return block_moves[0]

        candidates = self._get_candidate_moves(board, ai_player)

        if not candidates:
            return None

        best_move = None
        best_score = float('-inf')

        alpha = float('-inf')
        beta = float('+inf')

        for move in candidates:
            row, col = move

            if time.time() - self.start_time > self.time_limit:
                break

            board[row][col] = ai_player

            score = self._minimax(
                board,
                depth - 1,
                alpha,
                beta,
                False,
                ai_player,
                human_player
            )

            board[row][col] = EMPTY

            if score > best_score:
                best_score = score
                best_move = move

            alpha = max(alpha, score)

        return best_move

    def _minimax(
        self,
        board: List[List[str]],
        depth: int,
        alpha: float,
        beta: float,
        is_maximizing: bool,
        ai_player: str,
        human_player: str
    ) -> float:

        self.nodes_evaluated += 1

        if time.time() - self.start_time > self.time_limit:
            return 0

        if depth == 0:
            return self.evaluator.evaluate(board, ai_player)

        if self._check_winner(board, ai_player):
            return SCORE_FIVE + depth

        if self._check_winner(board, human_player):
            return -(SCORE_FIVE + depth)

        if self._is_full(board):
            return 0

        candidates = self._get_candidate_moves(board, ai_player)

        if not candidates:
            return self.evaluator.evaluate(board, ai_player)

        if is_maximizing:
            best = float('-inf')

            for move in candidates:
                row, col = move

                board[row][col] = ai_player

                val = self._minimax(
                    board,
                    depth - 1,
                    alpha,
                    beta,
                    False,
                    ai_player,
                    human_player
                )

                board[row][col] = EMPTY

                best = max(best, val)

                alpha = max(alpha, val)

                if beta <= alpha:
                    self.pruned_branches += 1
                    break

            return best

        else:
            best = float('+inf')

            for move in candidates:
                row, col = move

                board[row][col] = human_player

                val = self._minimax(
                    board,
                    depth - 1,
                    alpha,
                    beta,
                    True,
                    ai_player,
                    human_player
                )

                board[row][col] = EMPTY

                best = min(best, val)

                beta = min(beta, val)

                if beta <= alpha:
                    self.pruned_branches += 1
                    break

            return best

    def _get_candidate_moves(
        self,
        board: List[List[str]],
        ai_player: str
    ) -> List[Tuple[int, int]]:

        human_player = PLAYER_X if ai_player == PLAYER_O else PLAYER_O

        if self._is_empty(board):
            center = self.board_size // 2
            return [(center, center)]

        ai_threats = self.evaluator.detect_threat_moves(board, ai_player)

        human_threats = self.evaluator.detect_threat_moves(
            board,
            human_player
        )

        priority_set = set(ai_threats) | set(human_threats)

        if not priority_set:
            for row in range(self.board_size):
                for col in range(self.board_size):

                    if board[row][col] != EMPTY:

                        for dr in range(
                            -SEARCH_RADIUS,
                            SEARCH_RADIUS + 1
                        ):

                            for dc in range(
                                -SEARCH_RADIUS,
                                SEARCH_RADIUS + 1
                            ):

                                r = row + dr
                                c = col + dc

                                if (
                                    0 <= r < self.board_size
                                    and
                                    0 <= c < self.board_size
                                    and
                                    board[r][c] == EMPTY
                                ):
                                    priority_set.add((r, c))

        if not priority_set:
            return [
                (r, c)
                for r in range(self.board_size)
                for c in range(self.board_size)
                if board[r][c] == EMPTY
            ]

        center = self.board_size // 2

        candidates = sorted(
            priority_set,
            key=lambda m:
            abs(m[0] - center) + abs(m[1] - center)
        )

        return candidates[:MAX_MOVES_TO_CONSIDER]

    def _check_winner(
        self,
        board: List[List[str]],
        player: str
    ) -> bool:

        for row in range(self.board_size):
            for col in range(self.board_size):

                if board[row][col] == player:

                    for dr, dc in DIRECTIONS:

                        if self._check_line(
                            board,
                            row,
                            col,
                            dr,
                            dc,
                            player
                        ):
                            return True

        return False

    def _check_line(
        self,
        board: List[List[str]],
        row: int,
        col: int,
        dr: int,
        dc: int,
        player: str
    ) -> bool:

        for i in range(WIN_CONDITION):

            r = row + i * dr
            c = col + i * dc

            if r < 0 or r >= self.board_size:
                return False

            if c < 0 or c >= self.board_size:
                return False

            if board[r][c] != player:
                return False

        return True

    def _is_full(self, board: List[List[str]]) -> bool:

        for row in range(self.board_size):
            for col in range(self.board_size):

                if board[row][col] == EMPTY:
                    return False

        return True

    def _is_empty(self, board: List[List[str]]) -> bool:

        for row in range(self.board_size):
            for col in range(self.board_size):

                if board[row][col] != EMPTY:
                    return False

        return True