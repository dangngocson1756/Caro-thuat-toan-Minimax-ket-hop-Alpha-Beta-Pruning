import pygame
from constants import *
from game_board import GameBoard
from ai_player import AIPlayer
from game_ui import GameUI


class GameManager:
    def __init__(self):
        self.board = GameBoard()
        self.ai_player = AIPlayer(difficulty=DIFFICULTY_EASY)
        self.ui = GameUI()

        self.current_player = PLAYER_X
        self.game_state = STATE_PLAYING
        self.winner = None
        self.difficulty = DIFFICULTY_EASY

        self.ai_thinking = False
        self.show_hint = False
        self.hint_position = None

    def run(self):
        running = True

        while running:
            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        running = self._handle_click(event.pos)

                elif event.type == pygame.MOUSEMOTION:
                    self.ui.update_hover(event.pos)

            if (
                self.current_player == PLAYER_O
                and self.game_state == STATE_PLAYING
                and not self.ai_thinking
            ):
                self._ai_make_move()

            self._draw()
            self.ui.update()

        self.ui.quit()

    def _handle_click(self, pos):
        button = self.ui.get_clicked_button(pos)

        if button == 'new_game':
            self._new_game()
            return True

        elif button == 'difficulty':
            self._change_difficulty()
            return True

        elif button == 'exit':
            return False

        if (
            self.game_state == STATE_PLAYING
            and self.current_player == PLAYER_X
            and not self.ai_thinking
        ):
            cell = self.ui.get_cell_from_mouse(pos)

            if cell:
                self._player_make_move(*cell)

        return True

    def _player_make_move(self, row, col):
        if not self.board.is_valid_move(row, col):
            return

        self.board.make_move(row, col, PLAYER_X)

        self.show_hint = False
        self.hint_position = None

        if self.board.check_winner(PLAYER_X):
            self._game_over(PLAYER_X)
            return

        if self.board.is_full():
            self._game_over(None)
            return

        self.current_player = PLAYER_O

    def _ai_make_move(self):
        self.ai_thinking = True

        move = self.ai_player.get_move(self.board.board)

        if move is None:
            self.ai_thinking = False
            return

        row, col = move

        self.board.make_move(row, col, PLAYER_O)

        if self.board.check_winner(PLAYER_O):
            self._game_over(PLAYER_O)
            self.ai_thinking = False
            return

        if self.board.is_full():
            self._game_over(None)
            self.ai_thinking = False
            return

        self.current_player = PLAYER_X
        self.ai_thinking = False

    def _game_over(self, winner):
        self.game_state = STATE_GAME_OVER
        self.winner = winner

    def _new_game(self):
        self.board.reset()

        self.current_player = PLAYER_X
        self.game_state = STATE_PLAYING
        self.winner = None

        self.show_hint = False
        self.hint_position = None
        self.ai_thinking = False

    def _undo_move(self):
        if self.game_state != STATE_PLAYING:
            return

        if not self.board.move_history:
            return

        if (
            self.board.move_history
            and self.board.move_history[-1][2] == PLAYER_O
        ):
            self.board.undo_move()

        if (
            self.board.move_history
            and self.board.move_history[-1][2] == PLAYER_X
        ):
            self.board.undo_move()

        self.current_player = PLAYER_X
        self.show_hint = False
        self.hint_position = None

    def _show_hint(self):
        if self.game_state != STATE_PLAYING:
            return

        if self.current_player != PLAYER_X:
            return

        if self.ai_thinking:
            return

        hint = self.ai_player.get_hint(
            self.board.board,
            PLAYER_X
        )

        if hint:
            self.hint_position = hint
            self.show_hint = True

    def _change_difficulty(self):
        order = [
            DIFFICULTY_EASY,
            DIFFICULTY_HARD
        ]

        idx = order.index(self.difficulty)

        self.difficulty = order[
            (idx + 1) % len(order)
        ]

        self.ai_player.set_difficulty(
            self.difficulty
        )

    def _draw(self):
        self.ui.draw_board()

        self.ui.draw_all_pieces(
            self.board.board,
            self.board.winning_line
        )

        last = self.board.get_last_move()

        if last:
            self.ui.draw_last_move(*last)

        if self.show_hint and self.hint_position:
            self.ui.draw_hint(*self.hint_position)

        self.ui.draw_info_panel(
            self._get_game_info()
        )

        self.ui.draw_buttons()

        if self.game_state == STATE_GAME_OVER:

            if self.winner == PLAYER_X:
                msg = MSG_PLAYER_WIN

            elif self.winner == PLAYER_O:
                msg = MSG_AI_WIN

            else:
                msg = MSG_DRAW

            self.ui.draw_game_over(
                self.winner,
                msg
            )

    def _get_game_info(self):
        info = {}

        if self.game_state == STATE_PLAYING:

            if self.current_player == PLAYER_X:
                info['turn'] = "Lượt: Người chơi"

            else:
                info['turn'] = "Lượt: AI"

        else:
            info['turn'] = "Kết thúc"

        if self.ai_thinking:
            info['status'] = "AI đang suy nghĩ..."

        elif self.show_hint:
            info['status'] = "Hint"

        elif self.game_state == STATE_GAME_OVER:

            if self.winner == PLAYER_X:
                info['status'] = "Người chơi thắng"

            elif self.winner == PLAYER_O:
                info['status'] = "AI thắng"

            else:
                info['status'] = "Hòa"

        else:
            info['status'] = "Đang chơi"

        info['difficulty'] = self.difficulty
        info['moves'] = len(self.board.move_history)
        return info