import random
import time
from typing import List, Tuple, Optional
from constants import *
from minimax import MinimaxAI
from heuristic import HeuristicEvaluator


class AIPlayer:
    """
    CLASS: AIPlayer – Controller điều khiển AI trong game Caro
    """

    def __init__(self, difficulty: str = DIFFICULTY_EASY, board_size: int = BOARD_SIZE):
        self.difficulty    = difficulty
        self.board_size    = board_size
        self.player_symbol = PLAYER_O

        self.minimax_ai = MinimaxAI(board_size)
        self.evaluator  = HeuristicEvaluator(board_size)

        self.depth = self._get_depth(difficulty)

        print(f"[AIPlayer] Khởi tạo: symbol={self.player_symbol}, "
              f"difficulty={self.difficulty}, depth={self.depth}")

    def get_move(self, board: List[List[str]]) -> Optional[Tuple[int, int]]:
        print(f"\n{'─'*55}")
        print(f"[AI] ĐẾN LƯỢT AI – Độ khó: {self.difficulty} | Depth: {self.depth}")
        print(f"{'─'*55}")

        start = time.time()

        # EASY: 30% random, 70% Minimax
        if self.difficulty == DIFFICULTY_EASY:
            if random.random() < 0.3:
                move = self._get_random_move(board)
                elapsed = time.time() - start
                print(f"[AI] Chế độ: RANDOM  → {move}  ({elapsed:.3f}s)")
                print(f"{'─'*55}\n")
                return move

        # HARD: 100% Minimax depth=3
        move = self.minimax_ai.find_best_move(
            board=board,
            ai_player=self.player_symbol,
            depth=self.depth,
            time_limit=5.0
        )

        elapsed = time.time() - start
        print(f"[AI] Nước đi cuối cùng: {move}  (tổng {elapsed:.3f}s)")
        print(f"{'─'*55}\n")

        return move

    def get_hint(self, board: List[List[str]], player: str) -> Optional[Tuple[int, int]]:
        print(f"\n{'─'*55}")
        print(f"[HINT] Đang tính gợi ý cho {player}...")
        print(f"{'─'*55}")

        hint = self.minimax_ai.find_best_move(
            board=board,
            ai_player=player,
            depth=2,
            time_limit=3.0
        )

        if hint:
            print(f"[HINT] ✓ Gợi ý: Đặt quân tại {hint}")
        else:
            print("[HINT] Không tìm thấy gợi ý phù hợp.")

        print(f"{'─'*55}\n")
        return hint

    def set_difficulty(self, difficulty: str):
        old_diff  = self.difficulty
        old_depth = self.depth

        self.difficulty = difficulty
        self.depth      = self._get_depth(difficulty)

        print(f"[AIPlayer] Độ khó: {old_diff} → {self.difficulty} "
              f"| Depth: {old_depth} → {self.depth}")

    def analyze_position(self, board: List[List[str]]) -> dict:
        score = self.evaluator.evaluate(board, self.player_symbol)
        ai_threats    = self.evaluator.detect_threat_moves(board, self.player_symbol)
        human_threats = self.evaluator.detect_threat_moves(board, PLAYER_X)
        ai_win    = self.evaluator.detect_winning_move(board, self.player_symbol)
        human_win = self.evaluator.detect_winning_move(board, PLAYER_X)

        pieces = sum(1 for r in range(self.board_size)
                       for c in range(self.board_size)
                       if board[r][c] != EMPTY)
        total = self.board_size * self.board_size
        ratio = pieces / total

        if ratio < 0.1:
            phase = 'opening'
        elif ratio < 0.5:
            phase = 'midgame'
        else:
            phase = 'endgame'

        if score > 5000:
            advantage = 'AI'
        elif score < -5000:
            advantage = 'Human'
        else:
            advantage = 'Even'

        return {
            'score'        : score,
            'phase'        : phase,
            'advantage'    : advantage,
            'ai_threats'   : len(ai_threats),
            'human_threats': len(human_threats),
            'ai_can_win'   : len(ai_win) > 0,
            'human_can_win': len(human_win) > 0,
        }

    def _get_depth(self, difficulty: str) -> int:
        depth_map = {
            DIFFICULTY_EASY: DEPTH_EASY,   # Easy → depth=2
            DIFFICULTY_HARD: DEPTH_HARD,   # Hard → depth=3
        }
        return depth_map.get(difficulty, DEPTH_EASY)

    def _get_random_move(self, board: List[List[str]]) -> Optional[Tuple[int, int]]:
        near_moves = set()
        for row in range(self.board_size):
            for col in range(self.board_size):
                if board[row][col] != EMPTY:
                    for dr in range(-SEARCH_RADIUS, SEARCH_RADIUS + 1):
                        for dc in range(-SEARCH_RADIUS, SEARCH_RADIUS + 1):
                            r, c = row + dr, col + dc
                            if (0 <= r < self.board_size and
                                0 <= c < self.board_size and
                                board[r][c] == EMPTY):
                                near_moves.add((r, c))

        if not near_moves:
            near_moves = {(r, c) for r in range(self.board_size)
                          for c in range(self.board_size)
                          if board[r][c] == EMPTY}

        if not near_moves:
            return None

        return random.choice(list(near_moves))

    def __str__(self) -> str:
        return (f"AIPlayer("
                f"symbol={self.player_symbol}, "
                f"difficulty={self.difficulty}, "
                f"depth={self.depth})")