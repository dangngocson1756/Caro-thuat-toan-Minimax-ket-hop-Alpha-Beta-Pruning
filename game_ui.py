import math
import pygame
from typing import Optional, Tuple, List
from constants import *


class GameUI:
    def __init__(self, board_size: int = BOARD_SIZE):
        self.board_size = board_size

        pygame.init()

        pygame.display.set_caption(
            "Cờ Caro AI - Minimax & Alpha-Beta"
        )

        self.screen = pygame.display.set_mode(
            (WINDOW_WIDTH, WINDOW_HEIGHT)
        )

        self.clock = pygame.time.Clock()

        # Font hỗ trợ tiếng Việt (Windows / macOS / Linux)
        font_name = pygame.font.match_font(
            'segoeui,arial,helvetica,dejavusans,liberationsans'
        )
        self.font_title  = pygame.font.Font(font_name, FONT_TITLE)
        self.font_large  = pygame.font.Font(font_name, FONT_LARGE)
        self.font_medium = pygame.font.Font(font_name, FONT_MEDIUM)
        self.font_small  = pygame.font.Font(font_name, FONT_SMALL)

        self.buttons = self._create_buttons()
        self.hovered_button = None

        self.hint_position = None
        self._hint_tick = 0

        self.board_surface = pygame.Surface(
            (BOARD_WIDTH, WINDOW_HEIGHT)
        )

        self._render_board()

    def _render_board(self):
        self.board_surface.fill(COLOR_BG)

        for i in range(self.board_size):
            y = BOARD_MARGIN_Y + i * CELL_SIZE
            x_start = BOARD_MARGIN_X
            x_end = BOARD_MARGIN_X + (self.board_size - 1) * CELL_SIZE

            pygame.draw.line(
                self.board_surface,
                COLOR_LINE,
                (x_start, y),
                (x_end, y),
                1
            )

        for i in range(self.board_size):
            x = BOARD_MARGIN_X + i * CELL_SIZE
            y_start = BOARD_MARGIN_Y
            y_end = BOARD_MARGIN_Y + (self.board_size - 1) * CELL_SIZE

            pygame.draw.line(
                self.board_surface,
                COLOR_LINE,
                (x, y_start),
                (x, y_end),
                1
            )

        board_rect = pygame.Rect(
            BOARD_MARGIN_X,
            BOARD_MARGIN_Y,
            (self.board_size - 1) * CELL_SIZE,
            (self.board_size - 1) * CELL_SIZE
        )

        pygame.draw.rect(
            self.board_surface,
            COLOR_LINE,
            board_rect,
            2
        )

    def draw_board(self):
        self.screen.blit(self.board_surface, (0, 0))

    def draw_piece(
        self,
        row: int,
        col: int,
        player: str,
        highlight: bool = False
    ):
        px = BOARD_MARGIN_X + col * CELL_SIZE
        py = BOARD_MARGIN_Y + row * CELL_SIZE

        radius = CELL_SIZE // 2 - 5
        offset = CELL_SIZE // 3

        # Highlight nền vàng cho 5 quân thắng
        if highlight:
            pygame.draw.circle(
                self.screen,
                COLOR_HINT,
                (px, py),
                CELL_SIZE // 2 - 2
            )

        if player == PLAYER_X:
            color = COLOR_RED if highlight else COLOR_BLUE

            pygame.draw.line(
                self.screen,
                color,
                (px - offset, py - offset),
                (px + offset, py + offset),
                5
            )

            pygame.draw.line(
                self.screen,
                color,
                (px + offset, py - offset),
                (px - offset, py + offset),
                5
            )

        elif player == PLAYER_O:
            color = COLOR_RED if highlight else COLOR_BLACK

            pygame.draw.circle(
                self.screen,
                color,
                (px, py),
                radius,
                4
            )

    def draw_all_pieces(
        self,
        board: List[List[str]],
        winning_line: Optional[List[Tuple[int, int]]] = None
    ):
        winning_set = set(winning_line) if winning_line else set()

        for row in range(self.board_size):
            for col in range(self.board_size):
                cell = board[row][col]

                if cell != EMPTY:
                    self.draw_piece(
                        row,
                        col,
                        cell,
                        (row, col) in winning_set
                    )

    def draw_last_move(self, row: int, col: int):
        pass

    def draw_hint(self, row: int, col: int):
        pass

    def draw_info_panel(self, info: dict):
        panel_x = BOARD_WIDTH
        panel_w = INFO_PANEL_WIDTH

        pygame.draw.rect(
            self.screen,
            COLOR_PANEL,
            (panel_x, 0, panel_w, WINDOW_HEIGHT)
        )

        pygame.draw.line(
            self.screen,
            COLOR_LINE,
            (panel_x, 0),
            (panel_x, WINDOW_HEIGHT),
            2
        )

        cx = panel_x + panel_w // 2
        y = 25

        self._draw_text_center(
            "CỜ CARO AI",
            cx,
            y,
            self.font_large
        )

        y += 35

        turn_text = info.get("turn", "")

        turn_color = (
            COLOR_BLUE
            if "Người" in turn_text
            else COLOR_BLACK
        )

        self._draw_text_center(
            turn_text,
            cx,
            y,
            self.font_medium,
            turn_color
        )

        y += 30

        self._draw_text_center(
            info.get("status", ""),
            cx,
            y,
            self.font_small,
            (80, 120, 80)
        )

        y += 40

        lx = panel_x + 25

        self._draw_text(
            f"Độ khó : {info.get('difficulty', '-')}",
            lx,
            y,
            self.font_small
        )

        y += 45

        for key, btn in self.buttons.items():
            rect = btn["rect"]
            text = btn["text"]
            enabled = btn["enabled"]

            rect.y = y

            if not enabled:
                bg_color = (160, 160, 160)

            elif self.hovered_button == key:
                bg_color = COLOR_BUTTON_HOVER

            else:
                bg_color = COLOR_BUTTON

            pygame.draw.rect(
                self.screen,
                bg_color,
                rect,
                border_radius=10
            )

            pygame.draw.rect(
                self.screen,
                (60, 100, 150),
                rect,
                2,
                border_radius=10
            )

            txt_surface = self.font_medium.render(
                text,
                True,
                COLOR_WHITE
            )

            txt_rect = txt_surface.get_rect(
                center=rect.center
            )

            self.screen.blit(txt_surface, txt_rect)

            y += BUTTON_HEIGHT + 12

    def draw_buttons(self):
        pass

    def draw_game_over(
        self,
        winner: Optional[str],
        message: str
    ):
        overlay = pygame.Surface(
            (WINDOW_WIDTH, WINDOW_HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill((0, 0, 0, 190))

        self.screen.blit(overlay, (0, 0))

        box_w = 560
        box_h = 280

        box_x = (WINDOW_WIDTH - box_w) // 2
        box_y = (WINDOW_HEIGHT - box_h) // 2

        pygame.draw.rect(
            self.screen,
            COLOR_WHITE,
            (box_x, box_y, box_w, box_h),
            border_radius=22
        )

        pygame.draw.rect(
            self.screen,
            COLOR_LINE,
            (box_x, box_y, box_w, box_h),
            4,
            border_radius=22
        )

        cx = box_x + box_w // 2

        msg_color = (
            (200, 0, 0)
            if winner
            else (0, 120, 0)
        )

        msg_surface = self.font_title.render(
            message,
            True,
            msg_color
        )

        msg_rect = msg_surface.get_rect(
            centerx=cx,
            y=box_y + 40
        )

        self.screen.blit(msg_surface, msg_rect)

    def get_cell_from_mouse(
        self,
        pos: Tuple[int, int]
    ) -> Optional[Tuple[int, int]]:
        mx, my = pos

        x_min = BOARD_MARGIN_X - CELL_SIZE // 2
        x_max = BOARD_MARGIN_X + (
            (self.board_size - 1) * CELL_SIZE
        ) + CELL_SIZE // 2

        y_min = BOARD_MARGIN_Y - CELL_SIZE // 2
        y_max = BOARD_MARGIN_Y + (
            (self.board_size - 1) * CELL_SIZE
        ) + CELL_SIZE // 2

        if not (
            x_min <= mx <= x_max
            and
            y_min <= my <= y_max
        ):
            return None

        col = round(
            (mx - BOARD_MARGIN_X) / CELL_SIZE
        )

        row = round(
            (my - BOARD_MARGIN_Y) / CELL_SIZE
        )

        if (
            0 <= row < self.board_size
            and
            0 <= col < self.board_size
        ):
            return row, col

        return None

    def get_clicked_button(
        self,
        pos: Tuple[int, int]
    ) -> Optional[str]:
        for key, btn in self.buttons.items():
            if (
                btn["enabled"]
                and
                btn["rect"].collidepoint(pos)
            ):
                return key

        return None

    def update_hover(self, pos: Tuple[int, int]):
        self.hovered_button = None

        for key, btn in self.buttons.items():
            if (
                btn["enabled"]
                and
                btn["rect"].collidepoint(pos)
            ):
                self.hovered_button = key
                break

    def set_hint_position(
        self,
        position: Optional[Tuple[int, int]]
    ):
        self.hint_position = position

    def update(self):
        pygame.display.flip()
        self.clock.tick(FPS)

    def quit(self):
        pygame.quit()

    def _create_buttons(self):
        buttons = {}

        bx = BOARD_WIDTH + (
            INFO_PANEL_WIDTH - BUTTON_WIDTH
        ) // 2

        by = 220

        configs = [
            ("new_game", "New Game"),
            ("difficulty", "Difficulty"),
            ("exit", "Exit"),
        ]

        for i, (key, label) in enumerate(configs):
            y = by + i * (
                BUTTON_HEIGHT + BUTTON_SPACING
            )

            buttons[key] = {
                "rect": pygame.Rect(
                    bx,
                    y,
                    BUTTON_WIDTH,
                    BUTTON_HEIGHT
                ),
                "text": label,
                "enabled": True
            }

        return buttons

    def _draw_text(
        self,
        text: str,
        x: int,
        y: int,
        font,
        color=COLOR_TEXT
    ):
        surface = font.render(
            str(text),
            True,
            color
        )

        self.screen.blit(surface, (x, y))

    def _draw_text_center(
        self,
        text: str,
        cx: int,
        y: int,
        font,
        color=COLOR_TEXT
    ):
        surface = font.render(
            str(text),
            True,
            color
        )

        rect = surface.get_rect(
            centerx=cx,
            y=y
        )

        self.screen.blit(surface, rect)

    def _draw_divider(
        self,
        x: int,
        y: int,
        width: int
    ):
        pygame.draw.line(
            self.screen,
            (180, 180, 180),
            (x, y),
            (x + width, y),
            1
        )