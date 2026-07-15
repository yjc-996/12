"""
五子棋 — 双人对战 & 人机对战（三档难度，可选择执黑/执白）
"""
import pygame
import sys
import math
import random

# ===================== 常量定义 =====================
BOARD_SIZE    = 15
CELL_SIZE     = 36
RADIUS        = 14

BOARD_PADDING = 48
BOARD_FRAME   = 22
BOARD_OFFSET  = BOARD_PADDING + BOARD_FRAME

BOARD_GRID_W  = CELL_SIZE * (BOARD_SIZE - 1)
BOARD_GRID_H  = CELL_SIZE * (BOARD_SIZE - 1)

PANEL_WIDTH   = 210
PANEL_X       = BOARD_OFFSET + BOARD_GRID_W + BOARD_FRAME + 24

WINDOW_WIDTH  = PANEL_X + PANEL_WIDTH
WINDOW_HEIGHT = BOARD_OFFSET + BOARD_GRID_H + BOARD_FRAME + BOARD_PADDING

# ---- 颜色 ----
BG_CENTER = (252, 248, 238)
BG_EDGE   = (235, 228, 210)

BOARD_COLOR     = (226, 196, 140)
BOARD_SHADOW    = (0, 0, 0, 48)
LINE_COLOR      = (110, 80, 50)
STAR_COLOR      = (90, 60, 35)

BLACK_BASE  = (28,  28,  28)
BLACK_EDGE  = (10,  10,  10)
BLACK_MID1  = (42,  42,  42)
BLACK_MID2  = (35,  35,  35)
BLACK_SPOT  = (80,  80,  80)
BLACK_HOVER_ALPHA = 100

WHITE_BASE  = (248, 246, 240)
WHITE_EDGE  = (175, 170, 160)
WHITE_MID1  = (240, 238, 232)
WHITE_MID2  = (228, 224, 216)
WHITE_SPOT  = (255, 255, 253)
WHITE_HOVER_ALPHA = 100

FRAME_DARK  = (120, 80, 45)
FRAME_MID   = (180, 135, 85)
FRAME_LIGHT = (215, 175, 125)

PANEL_BG       = (255, 254, 248, 200)
PANEL_SHADOW   = (180, 160, 130, 45)
PANEL_TITLE    = (65,  45,  25)
PANEL_LABEL    = (150, 125, 90)
PANEL_VALUE    = (80,  55,  30)
PANEL_DIVIDER  = (210, 195, 170)

MODE_COLOR   = (90, 135, 90)
MODE_BG      = (218, 240, 215)
AI_MODE_COLOR = (70, 100, 165)
AI_MODE_BG    = (215, 225, 248)

# 难度标签配色
DIFF_EASY   = ((80, 160, 80),  (190, 235, 190))
DIFF_MEDIUM = ((200, 140, 30), (255, 235, 200))
DIFF_HARD   = ((200, 55,  45), (255, 210, 205))

# 先手标签
COLOR_BLACK_TAG = ((40, 40, 40),   (220, 215, 205))
COLOR_WHITE_TAG = ((160, 155, 145), (248, 246, 240))

WIN_BANNER_BG   = (248, 195, 50, 220)
WIN_BANNER_BDR  = (255, 215, 80)
WIN_TEXT_COLOR   = (255, 225, 100)
WIN_BORDER_COLOR = (240, 190, 60)
PARTICLE_COLORS  = [
    (255, 220, 80), (255, 200, 50), (255, 180, 30),
    (255, 240, 100), (255, 160, 40), (255, 200, 70),
]

WIN_LINE_COLOR   = (255, 80, 50, 200)
WIN_LINE_RING    = (255, 220, 60)

BTN_RESTART_N = (185, 142, 95)
BTN_RESTART_H = (210, 168, 118)
BTN_RESTART_T = (255, 252, 245)

BTN_UNDO_N = (168, 148, 108)
BTN_UNDO_H = (195, 175, 133)
BTN_UNDO_T = (255, 252, 245)

BTN_EXIT_N = (175, 98, 88)
BTN_EXIT_H = (200, 122, 112)
BTN_EXIT_T = (255, 252, 245)

BTN_AI_N    = (72, 112, 175)
BTN_AI_H    = (100, 142, 208)
BTN_AI_T    = (255, 255, 252)

BTN_PVP_N   = (95, 150, 95)
BTN_PVP_H   = (125, 180, 125)
BTN_PVP_T   = (255, 255, 252)

BTN_DISABLED_BG  = (190, 186, 178)
BTN_DISABLED_TXT = (220, 216, 208)

HIGH_COLOR      = (210, 60, 50)
LAST_MOVE_DOT   = (200, 55, 55)
LAST_MOVE_RING  = (255, 200, 180)

SHADOW_OFFSET = 4

DIFF_NAMES = ["简单", "中等", "困难"]


# ===================== 工具函数 =====================
def lerp_color(c1, c2, t):
    t = max(0, min(1, t))
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def ease_out_cubic(t):
    return 1 - (1 - t) ** 3


def draw_text_shadow(surf, text, font, color, shadow_color, pos):
    s = font.render(text, True, shadow_color)
    surf.blit(s, (pos[0] + 1, pos[1] + 2))
    m = font.render(text, True, color)
    surf.blit(m, pos)


# ===================== 按钮类 =====================
class Button:
    def __init__(self, x, y, w, h, text, color_normal, color_hover, color_text,
                 font, radius=12):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color_normal = color_normal
        self.color_hover  = color_hover
        self.color_text   = color_text
        self.font = font
        self.radius = radius
        self.hovered = False
        self.enabled = True
        self.hover_progress = 0.0

    def set_colors(self, cn, ch, ct):
        self.color_normal = cn
        self.color_hover  = ch
        self.color_text   = ct

    def update(self, mx, my):
        target = 1.0 if (self.enabled and self.rect.collidepoint(mx, my)) else 0.0
        self.hover_progress += (target - self.hover_progress) * 0.35
        self.hovered = self.hover_progress > 0.1

    def is_clicked(self, mx, my):
        return self.enabled and self.rect.collidepoint(mx, my)

    def draw(self, screen):
        if not self.enabled:
            bg = BTN_DISABLED_BG
            txt_color = BTN_DISABLED_TXT
        else:
            bg = lerp_color(self.color_normal, self.color_hover, self.hover_progress)
            txt_color = self.color_text
            bright = 1 + self.hover_progress * 0.08
            bg = tuple(min(255, int(c * bright)) for c in bg)

        shadow_rect = pygame.Rect(self.rect.x + 2, self.rect.y + 3, self.rect.w, self.rect.h)
        shadow = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        shadow.fill((0, 0, 0, 0))
        pygame.draw.rect(shadow, (0, 0, 0, 35), (0, 0, self.rect.w, self.rect.h),
                         border_radius=self.radius)
        screen.blit(shadow, shadow_rect.topleft)

        btn_surf = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        btn_surf.fill((0, 0, 0, 0))
        pygame.draw.rect(btn_surf, (*bg, 235), (0, 0, self.rect.w, self.rect.h),
                         border_radius=self.radius)
        pygame.draw.line(btn_surf, (255, 255, 255, 55),
                         (self.radius + 2, 3), (self.rect.w - self.radius - 2, 3), 1)
        pygame.draw.line(btn_surf, (0, 0, 0, 25),
                         (self.radius + 2, self.rect.h - 2),
                         (self.rect.w - self.radius - 2, self.rect.h - 2), 1)
        screen.blit(btn_surf, self.rect.topleft)

        scale = 1 + self.hover_progress * 0.06
        if abs(scale - 1) > 0.001:
            base = self.font.render(self.text, True, txt_color)
            w2, h2 = int(base.get_width() * scale), int(base.get_height() * scale)
            scaled = pygame.transform.smoothscale(base, (w2, h2))
            screen.blit(scaled, (self.rect.x + (self.rect.w - w2) // 2,
                                 self.rect.y + (self.rect.h - h2) // 2))
        else:
            txt = self.font.render(self.text, True, txt_color)
            screen.blit(txt, (self.rect.x + (self.rect.w - txt.get_width()) // 2,
                              self.rect.y + (self.rect.h - txt.get_height()) // 2))


# ===================== AI 引擎（三档难度） =====================
class GomokuAI:
    """五子棋AI：简单(随机)/中等(防守)/困难(攻守平衡)"""

    DIRS = [(1, 0), (0, 1), (1, 1), (1, -1)]

    @staticmethod
    def _scan_line(board, row, col, dr, dc, player):
        count = 0
        r, c = row + dr, col + dc
        while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == player:
            count += 1
            r += dr; c += dc
        open_end = (0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == 0)
        return count, open_end

    @classmethod
    def _get_candidates(cls, board):
        cand = set()
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if board[r][c] != 0:
                    for dr in range(-2, 3):
                        for dc in range(-2, 3):
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and board[nr][nc] == 0:
                                cand.add((nr, nc))
        return list(cand) if cand else [(BOARD_SIZE // 2, BOARD_SIZE // 2)]

    @classmethod
    def evaluate_position(cls, board, row, col, player):
        score = 0
        for dr, dc in cls.DIRS:
            pos_cnt, pos_open = cls._scan_line(board, row, col,  dr,  dc, player)
            neg_cnt, neg_open = cls._scan_line(board, row, col, -dr, -dc, player)
            cnt = pos_cnt + neg_cnt + 1
            open_ends = (1 if pos_open else 0) + (1 if neg_open else 0)

            if cnt >= 5:
                score += 100000
            elif cnt == 4:
                score += 50000 if open_ends == 2 else 5000 if open_ends == 1 else 500
            elif cnt == 3:
                score += 5000 if open_ends == 2 else 500 if open_ends == 1 else 50
            elif cnt == 2:
                score += 500 if open_ends == 2 else 50 if open_ends == 1 else 10
            else:
                score += 50 if open_ends == 2 else 10
        return score

    # ── 简单：随机落子 ──
    @classmethod
    def get_easy_move(cls, board):
        cand = cls._get_candidates(board)
        return random.choice(cand)

    # ── 中等：优先防守 ──
    @classmethod
    def get_medium_move(cls, board, ai_player, human_player):
        candidates = cls._get_candidates(board)
        best_score = -1
        best_move = candidates[0]
        for r, c in candidates:
            defense = cls.evaluate_position(board, r, c, human_player) * 1.5
            offense = cls.evaluate_position(board, r, c, ai_player) * 0.3
            total = defense + offense
            cr_bonus = 20 - abs(r - 7) - abs(c - 7)
            total += cr_bonus * 0.3
            if total > best_score:
                best_score = total
                best_move = (r, c)
        return best_move

    # ── 困难：攻守平衡 + 双活三检测 ──
    @classmethod
    def _count_live_threes(cls, board, row, col, player):
        cnt = 0
        for dr, dc in cls.DIRS:
            pos_cnt, pos_open = cls._scan_line(board, row, col,  dr,  dc, player)
            neg_cnt, neg_open = cls._scan_line(board, row, col, -dr, -dc, player)
            total = pos_cnt + neg_cnt + 1
            if total == 3 and pos_open and neg_open:
                cnt += 1
        return cnt

    @classmethod
    def _count_fours(cls, board, row, col, player):
        cnt = 0
        for dr, dc in cls.DIRS:
            pos_cnt, pos_open = cls._scan_line(board, row, col,  dr,  dc, player)
            neg_cnt, neg_open = cls._scan_line(board, row, col, -dr, -dc, player)
            total = pos_cnt + neg_cnt + 1
            open_ends = (1 if pos_open else 0) + (1 if neg_open else 0)
            if total >= 5 or (total == 4 and open_ends >= 1):
                cnt += 1
        return cnt

    @classmethod
    def get_hard_move(cls, board, ai_player, human_player):
        candidates = cls._get_candidates(board)
        best_score = -1
        best_move = candidates[0]

        urgent = []
        for r, c in candidates:
            ai_score = cls.evaluate_position(board, r, c, ai_player)
            human_score = cls.evaluate_position(board, r, c, human_player)
            if ai_score >= 100000 or human_score >= 100000:
                urgent.append((ai_score + human_score, (r, c)))
        if urgent:
            urgent.sort(key=lambda x: x[0], reverse=True)
            return urgent[0][1]

        for r, c in candidates:
            defense = cls.evaluate_position(board, r, c, human_player)
            offense = cls.evaluate_position(board, r, c, ai_player)

            human_lt = cls._count_live_threes(board, r, c, human_player)
            if human_lt >= 2:
                defense *= 3

            ai_lt = cls._count_live_threes(board, r, c, ai_player)
            ai_f4 = cls._count_fours(board, r, c, ai_player)
            if ai_lt >= 2:
                offense *= 2.5
            if ai_f4 >= 2:
                offense *= 3

            total = defense * 1.0 + offense * 1.05
            cr_bonus = 20 - abs(r - 7) - abs(c - 7)
            total += cr_bonus * 0.5
            if total > best_score:
                best_score = total
                best_move = (r, c)
        return best_move

    @classmethod
    def get_best_move(cls, board, difficulty, ai_player, human_player):
        if difficulty == 0:
            return cls.get_easy_move(board)
        elif difficulty == 1:
            return cls.get_medium_move(board, ai_player, human_player)
        else:
            return cls.get_hard_move(board, ai_player, human_player)


# ===================== 游戏核心 =====================
class Gomoku:
    def __init__(self):
        self.board = [[0] * BOARD_SIZE for _ in range(BOARD_SIZE)]
        self.current_player = 1
        self.winner = 0
        self.last_move = None
        self.move_count = 0
        self.move_history = []
        self.ai_mode = False
        self.ai_difficulty = 1      # 0=简单, 1=中等, 2=困难
        self.player_color = 1       # 1=执黑, 2=执白
        self.win_line = []

    @property
    def ai_player(self):
        return 3 - self.player_color

    @property
    def human_player(self):
        return self.player_color

    @property
    def black_count(self):
        return sum(1 for r in range(BOARD_SIZE) for c in range(BOARD_SIZE)
                   if self.board[r][c] == 1)

    @property
    def white_count(self):
        return sum(1 for r in range(BOARD_SIZE) for c in range(BOARD_SIZE)
                   if self.board[r][c] == 2)

    def set_mode(self, ai_on: bool):
        self.ai_mode = ai_on
        self.reset()

    def set_difficulty(self, diff: int):
        self.ai_difficulty = diff % 3

    def set_player_color(self, color: int):
        self.player_color = color
        self.reset()

    def cycle_difficulty(self):
        self.set_difficulty(self.ai_difficulty + 1)

    def cycle_player_color(self):
        """切换: 执黑(1) ⇄ 执白(2)"""
        self.player_color = 3 - self.player_color
        self.reset()

    def place_stone(self, row: int, col: int) -> bool:
        if self.winner != 0:
            return False
        if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
            return False
        if self.board[row][col] != 0:
            return False

        self.board[row][col] = self.current_player
        self.last_move = (row, col)
        self.move_count += 1
        self.move_history.append((row, col, self.current_player))

        win_line = self._get_win_line(row, col)
        if win_line:
            self.winner = self.current_player
            self.win_line = win_line
        else:
            self.current_player = 3 - self.current_player
        return True

    def undo(self) -> bool:
        steps = 2 if self.ai_mode else 1
        for _ in range(steps):
            if not self.move_history:
                return False
            row, col, player = self.move_history.pop()
            self.board[row][col] = 0
            self.current_player = player
            self.move_count -= 1
            self.winner = 0
            self.win_line = []
        self.last_move = (self.move_history[-1][0],
                          self.move_history[-1][1]) if self.move_history else None
        return True

    def _get_win_line(self, row: int, col: int):
        player = self.board[row][col]
        for dr, dc in [(1, 0), (0, 1), (1, 1), (1, -1)]:
            cells = [(row, col)]
            r, c = row + dr, col + dc
            while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and self.board[r][c] == player:
                cells.append((r, c))
                r += dr; c += dc
            r, c = row - dr, col - dc
            while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and self.board[r][c] == player:
                cells.insert(0, (r, c))
                r -= dr; c -= dc
            if len(cells) >= 5:
                return cells[:5]
        return None

    def reset(self):
        self.board = [[0] * BOARD_SIZE for _ in range(BOARD_SIZE)]
        self.current_player = 1
        self.winner = 0
        self.last_move = None
        self.move_count = 0
        self.move_history = []
        self.win_line = []


# ===================== 渲染绘制 =====================
class Renderer:
    def __init__(self, screen: pygame.Surface, game: Gomoku):
        self.screen = screen
        self.game = game
        self.origin_x = BOARD_OFFSET
        self.origin_y = BOARD_OFFSET

        self.frame_outer_rect = pygame.Rect(
            BOARD_PADDING - SHADOW_OFFSET, BOARD_PADDING - SHADOW_OFFSET,
            BOARD_GRID_W + BOARD_FRAME * 2 + SHADOW_OFFSET * 2,
            BOARD_GRID_H + BOARD_FRAME * 2 + SHADOW_OFFSET * 2)
        self.frame_rects = [
            pygame.Rect(BOARD_PADDING, BOARD_PADDING,
                        BOARD_GRID_W + BOARD_FRAME * 2, BOARD_GRID_H + BOARD_FRAME * 2),
            pygame.Rect(BOARD_PADDING + 6, BOARD_PADDING + 6,
                        BOARD_GRID_W + BOARD_FRAME * 2 - 12, BOARD_GRID_H + BOARD_FRAME * 2 - 12),
            pygame.Rect(BOARD_PADDING + BOARD_FRAME - 2, BOARD_PADDING + BOARD_FRAME - 2,
                        BOARD_GRID_W + 4, BOARD_GRID_H + 4)]
        self.board_rect = pygame.Rect(
            BOARD_OFFSET - 1, BOARD_OFFSET - 1, BOARD_GRID_W + 2, BOARD_GRID_H + 2)

        self.info_x = PANEL_X
        self.hover_row = None
        self.hover_col = None

        # Toast
        self.toast_message = ""
        self.toast_timer = 0
        self.toast_alpha = 0

        # 胜利动画
        self.win_anim_frame = 0
        self.win_particles = []
        self._particles_spawned = False
        self._prev_winner = 0

        # ── 面板内可点击区域 ──
        self.diff_rect = pygame.Rect(0, 0, 0, 0)
        self.color_rect = pygame.Rect(0, 0, 0, 0)

        # ── 字体 ──
        self.font_title    = pygame.font.SysFont("simhei", 30, bold=True)
        self.font_banner   = pygame.font.SysFont("simhei", 38, bold=True)
        self.font_subtitle = pygame.font.SysFont("simhei", 21, bold=True)
        self.font_body     = pygame.font.SysFont("simhei", 18)
        self.font_hint     = pygame.font.SysFont("simhei", 14)
        self.font_label    = pygame.font.SysFont("consolas", 13, bold=True)
        self.font_win      = pygame.font.SysFont("simhei", 44, bold=True)
        self.font_win_sub  = pygame.font.SysFont("simhei", 18)
        self.font_btn      = pygame.font.SysFont("simhei", 17, bold=True)
        self.font_ai_tip   = pygame.font.SysFont("simhei", 17, bold=True)
        self.font_tag_sm   = pygame.font.SysFont("simhei", 14, bold=True)

        # ── 按钮 ──
        btn_w = PANEL_WIDTH - 32
        btn_h = 38
        btn_x = PANEL_X + 10
        btn_gap = 7
        btn_start_y = WINDOW_HEIGHT - BOARD_PADDING - btn_h * 4 - btn_gap * 3 - 6

        self.btn_mode = Button(btn_x, btn_start_y, btn_w, btn_h, "双人模式",
                               BTN_PVP_N, BTN_PVP_H, BTN_PVP_T, self.font_btn)
        self.btn_restart = Button(btn_x, btn_start_y + btn_h + btn_gap,
                                  btn_w, btn_h, "再来一局",
                                  BTN_RESTART_N, BTN_RESTART_H, BTN_RESTART_T, self.font_btn)
        self.btn_undo = Button(btn_x, btn_start_y + (btn_h + btn_gap) * 2,
                               btn_w, btn_h, "悔  棋",
                               BTN_UNDO_N, BTN_UNDO_H, BTN_UNDO_T, self.font_btn)
        self.btn_exit = Button(btn_x, btn_start_y + (btn_h + btn_gap) * 3,
                               btn_w, btn_h, "退出游戏",
                               BTN_EXIT_N, BTN_EXIT_H, BTN_EXIT_T, self.font_btn)
        self.buttons = [self.btn_mode, self.btn_restart, self.btn_undo, self.btn_exit]

    # ═══════════════════ 主绘制 ═══════════════════
    def draw(self, ai_thinking=False):
        self._draw_background()
        self._draw_board()
        self._draw_stones()
        self._draw_hover()
        if self.game.winner != 0 and self.game.win_line:
            self._draw_win_line()
        self._draw_panel()
        self._draw_buttons()
        if ai_thinking:
            self._draw_ai_thinking()
        if self.game.winner != 0:
            self._draw_win_overlay()
        self._draw_toast()
        pygame.display.flip()

    def update_buttons(self, mx, my):
        self._update_mode_button()
        self.btn_undo.enabled = (len(self.game.move_history) > 0
                                 and self.game.winner == 0)
        for btn in self.buttons:
            btn.update(mx, my)

    def get_clicked_button(self, mx, my):
        if self.btn_mode.is_clicked(mx, my):
            return "mode"
        if self.btn_restart.is_clicked(mx, my):
            return "restart"
        if self.btn_undo.is_clicked(mx, my):
            return "undo"
        if self.btn_exit.is_clicked(mx, my):
            return "exit"
        if self.diff_rect.collidepoint(mx, my):
            return "difficulty"
        if self.color_rect.collidepoint(mx, my):
            return "color"
        return None

    def _update_mode_button(self):
        if self.game.ai_mode:
            self.btn_mode.text = "人机对战"
            self.btn_mode.set_colors(BTN_AI_N, BTN_AI_H, BTN_AI_T)
        else:
            self.btn_mode.text = "双人模式"
            self.btn_mode.set_colors(BTN_PVP_N, BTN_PVP_H, BTN_PVP_T)

    # ═══════════════════ 背景 ═══════════════════
    def _draw_background(self):
        w, h = WINDOW_WIDTH, WINDOW_HEIGHT
        bg = pygame.Surface((w, h))
        cx, cy = w * 0.35, h * 0.5
        max_dist = math.hypot(cx, cy)
        for x in range(0, w, 4):
            for y in range(0, h, 4):
                dist = math.hypot(x - cx, y - cy)
                t = min(dist / max_dist, 1.0)
                c = lerp_color(BG_CENTER, BG_EDGE, ease_out_cubic(t))
                pygame.draw.rect(bg, c, (x, y, 4, 4))
        self.screen.blit(bg, (0, 0))

    # ═══════════════════ 棋盘 ═══════════════════
    def _draw_board(self):
        shadow_surf = pygame.Surface(self.frame_outer_rect.size, pygame.SRCALPHA)
        shadow_surf.fill((0, 0, 0, 0))
        pygame.draw.rect(shadow_surf, BOARD_SHADOW,
                         (SHADOW_OFFSET, SHADOW_OFFSET,
                          self.frame_outer_rect.w - SHADOW_OFFSET,
                          self.frame_outer_rect.h - SHADOW_OFFSET), border_radius=8)
        self.screen.blit(shadow_surf, self.frame_outer_rect.topleft)

        for rect, color in zip(self.frame_rects, [FRAME_DARK, FRAME_MID, FRAME_LIGHT]):
            pygame.draw.rect(self.screen, color, rect, border_radius=4)

        hl_r = self.frame_rects[0]
        hl_x, hl_y = hl_r.x + 3, hl_r.y + 3
        hl_w, hl_h = hl_r.w - 6, hl_r.h - 6
        pygame.draw.line(self.screen, (248, 216, 165), (hl_x, hl_y), (hl_x + hl_w - 6, hl_y), 1)
        pygame.draw.line(self.screen, (248, 216, 165), (hl_x, hl_y), (hl_x, hl_y + hl_h - 6), 1)

        pygame.draw.rect(self.screen, BOARD_COLOR, self.board_rect)

        for i in range(BOARD_SIZE):
            pos = i * CELL_SIZE
            lw = 2 if i in (0, BOARD_SIZE - 1) else 1
            la = 220 if i in (0, BOARD_SIZE - 1) else 180
            x, y = self.origin_x + pos, self.origin_y + pos
            ls1 = pygame.Surface((lw, BOARD_GRID_H), pygame.SRCALPHA)
            ls1.fill((0, 0, 0, 0))
            ls1.fill((*LINE_COLOR, la), (0, 0, lw, BOARD_GRID_H))
            self.screen.blit(ls1, (x - lw // 2, self.origin_y))
            ls2 = pygame.Surface((BOARD_GRID_W, lw), pygame.SRCALPHA)
            ls2.fill((0, 0, 0, 0))
            ls2.fill((*LINE_COLOR, la), (0, 0, BOARD_GRID_W, lw))
            self.screen.blit(ls2, (self.origin_x, y - lw // 2))

        for r in [3, 7, 11]:
            for c in [3, 7, 11]:
                cx = self.origin_x + c * CELL_SIZE
                cy = self.origin_y + r * CELL_SIZE
                pygame.draw.circle(self.screen, STAR_COLOR, (cx, cy), 3)
                pygame.draw.circle(self.screen, (*STAR_COLOR, 120), (cx, cy), 5, 1)

        for i in range(BOARD_SIZE):
            lx = self.origin_x + i * CELL_SIZE
            lbl = self.font_label.render(chr(ord('A') + i), True, STAR_COLOR)
            self.screen.blit(lbl, (lx - 5, self.origin_y - 26))
            ly = self.origin_y + i * CELL_SIZE
            lbl = self.font_label.render(str(BOARD_SIZE - i), True, STAR_COLOR)
            self.screen.blit(lbl, (self.origin_x - 32, ly - 8))

    # ═══════════════════ 棋子 ═══════════════════
    def _draw_single_stone(self, cx, cy, player, alpha=255):
        if alpha == 255:
            shadow = pygame.Surface((RADIUS * 2 + 8, RADIUS * 2 + 8), pygame.SRCALPHA)
            shadow.fill((0, 0, 0, 0))
            for i in range(3):
                a = 50 - i * 14
                pygame.draw.circle(shadow, (0, 0, 0, a),
                                   (RADIUS + 4 + i, RADIUS + 4 + i), RADIUS - i)
            self.screen.blit(shadow, (cx - RADIUS - 2, cy - RADIUS - 2))

        if player == 1:
            base, edge = BLACK_BASE, BLACK_EDGE
            mid1, mid2 = BLACK_MID1, BLACK_MID2
            spot = BLACK_SPOT
            spot_off = (4, 3)
        else:
            base, edge = WHITE_BASE, WHITE_EDGE
            mid1, mid2 = WHITE_MID1, WHITE_MID2
            spot = WHITE_SPOT
            spot_off = (3, 2)

        if alpha < 255:
            surf = pygame.Surface((RADIUS * 2, RADIUS * 2), pygame.SRCALPHA)
            surf.fill((0, 0, 0, 0))
            pygame.draw.circle(surf, (*edge, alpha), (RADIUS, RADIUS), RADIUS)
            pygame.draw.circle(surf, (*mid1, alpha), (RADIUS, RADIUS), RADIUS - 1)
            pygame.draw.circle(surf, (*mid2, alpha), (RADIUS, RADIUS), RADIUS - 2)
            pygame.draw.circle(surf, (*base, alpha), (RADIUS, RADIUS), RADIUS - 4)
            pygame.draw.circle(surf, (*spot, alpha),
                               (RADIUS - spot_off[0], RADIUS - spot_off[1]), 4)
            self.screen.blit(surf, (cx - RADIUS, cy - RADIUS))
        else:
            pygame.draw.circle(self.screen, edge, (cx, cy), RADIUS)
            pygame.draw.circle(self.screen, mid1, (cx, cy), RADIUS - 1)
            pygame.draw.circle(self.screen, mid2, (cx, cy), RADIUS - 3)
            pygame.draw.circle(self.screen, base, (cx, cy), RADIUS - 5)
            pygame.draw.circle(self.screen, spot,
                               (cx - spot_off[0], cy - spot_off[1]), 5 if player == 1 else 4)

    def _draw_stones(self):
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if self.game.board[r][c] == 0:
                    continue
                self._draw_single_stone(
                    self.origin_x + c * CELL_SIZE,
                    self.origin_y + r * CELL_SIZE,
                    self.game.board[r][c])

        if self.game.last_move and self.game.winner == 0:
            r, c = self.game.last_move
            cx = self.origin_x + c * CELL_SIZE
            cy = self.origin_y + r * CELL_SIZE
            pygame.draw.circle(self.screen, LAST_MOVE_DOT, (cx, cy), 4)
            pygame.draw.circle(self.screen, LAST_MOVE_RING, (cx, cy), 5, 1)

    def _draw_hover(self):
        if self.hover_row is None:
            return
        if self.game.winner != 0:
            return
        if self.game.ai_mode and self.game.current_player == self.game.ai_player:
            return
        if not (0 <= self.hover_row < BOARD_SIZE and 0 <= self.hover_col < BOARD_SIZE):
            return
        if self.game.board[self.hover_row][self.hover_col] != 0:
            return
        cx = self.origin_x + self.hover_col * CELL_SIZE
        cy = self.origin_y + self.hover_row * CELL_SIZE
        alpha = BLACK_HOVER_ALPHA if self.game.current_player == 1 else WHITE_HOVER_ALPHA
        self._draw_single_stone(cx, cy, self.game.current_player, alpha=alpha)

    # ═══════════════════ 胜利连子高亮 ═══════════════════
    def _draw_win_line(self):
        """闪烁高亮胜利五子连线"""
        frame = self.win_anim_frame
        pulse = abs(math.sin(frame * 0.1))
        r_inner = RADIUS + 2 + int(pulse * 4)
        alpha = int(180 + pulse * 75)

        for rr, cc in self.game.win_line:
            cx = self.origin_x + cc * CELL_SIZE
            cy = self.origin_y + rr * CELL_SIZE
            glow = pygame.Surface((RADIUS * 3, RADIUS * 3), pygame.SRCALPHA)
            glow.fill((0, 0, 0, 0))
            pygame.draw.circle(glow, (255, 150, 60, int(alpha * 0.4)),
                               (RADIUS * 1.5, RADIUS * 1.5), r_inner + 4)
            self.screen.blit(glow, (cx - RADIUS * 1.5, cy - RADIUS * 1.5))
            pygame.draw.circle(self.screen, (255, 220, 60, alpha),
                               (cx, cy), r_inner, 2)

    # ═══════════════════ 右侧面板 ═══════════════════
    def _draw_panel(self):
        x = self.info_x
        panel_w = PANEL_WIDTH - 4
        g = self.game

        # 面板卡片位置
        card_top = self.origin_y - 6
        card_height = 516
        card_rect = pygame.Rect(x - 8, card_top, panel_w + 10, card_height)

        # 阴影
        shadow = pygame.Surface((card_rect.w + 6, card_rect.h + 6), pygame.SRCALPHA)
        shadow.fill((0, 0, 0, 0))
        pygame.draw.rect(shadow, PANEL_SHADOW, (3, 4, card_rect.w, card_rect.h), border_radius=12)
        self.screen.blit(shadow, (card_rect.x - 1, card_rect.y - 1))

        # 卡片背景
        card = pygame.Surface(card_rect.size, pygame.SRCALPHA)
        card.fill((0, 0, 0, 0))
        pygame.draw.rect(card, PANEL_BG, (0, 0, card_rect.w, card_rect.h), border_radius=12)
        pygame.draw.rect(card, (230, 220, 200, 100),
                         (1, 1, card_rect.w - 2, card_rect.h - 2), 1, border_radius=11)
        self.screen.blit(card, card_rect.topleft)

        y = card_top + 22

        # ── 标题 ──
        draw_text_shadow(self.screen, "五 子 棋",
                         self.font_title, PANEL_TITLE, (210, 190, 160), (x + 52, y))
        y += 46

        # ── 模式标签 ──
        if g.ai_mode:
            diff_name = DIFF_NAMES[g.ai_difficulty]
            self._draw_tag(x + 12, y, f"◈ 人机 · {diff_name}", AI_MODE_COLOR, AI_MODE_BG)
        else:
            self._draw_tag(x + 16, y, "◈ 双人对战", MODE_COLOR, MODE_BG)
        y += 36

        # ── 难度和先手选择（人机模式）──
        if g.ai_mode:
            y += 2
            # 难度选择
            label_d = self.font_hint.render("难度:", True, PANEL_LABEL)
            self.screen.blit(label_d, (x + 18, y + 3))
            diff_styles = [
                ((80, 160, 80),  (100, 210, 100),  (190, 235, 190)),
                ((200, 140, 30), (240, 170, 40), (255, 235, 200)),
                ((200, 55, 45),  (235, 75, 60),  (255, 210, 205)),
            ]
            c_d = diff_styles[g.ai_difficulty]
            mx, my = pygame.mouse.get_pos()
            self.diff_rect = pygame.Rect(x + 58, y - 1, 62, 22)
            hover_d = self.diff_rect.collidepoint(mx, my)
            bg_d = (c_d[2] if not hover_d else
                    tuple(min(255, c + 20) for c in c_d[2]))
            d_surf = pygame.Surface((60, 22), pygame.SRCALPHA)
            d_surf.fill((0, 0, 0, 0))
            pygame.draw.rect(d_surf, (*bg_d, 200), (0, 0, 60, 22), border_radius=7)
            pygame.draw.rect(d_surf, (*c_d[0], 120), (0, 0, 60, 22), 1, border_radius=7)
            self.screen.blit(d_surf, (x + 58, y - 1))
            dt = self.font_tag_sm.render(DIFF_NAMES[g.ai_difficulty], True, c_d[0])
            self.screen.blit(dt, (x + 62 + (56 - dt.get_width()) // 2, y + 2))
            tri = self.font_hint.render("▾", True, c_d[0])
            self.screen.blit(tri, (x + 120, y + 2))
            y += 28

            # 先手选择（执黑 ⇄ 执白）
            label_c = self.font_hint.render("先手:", True, PANEL_LABEL)
            self.screen.blit(label_c, (x + 18, y + 3))
            cc = COLOR_BLACK_TAG if g.player_color == 1 else COLOR_WHITE_TAG
            self.color_rect = pygame.Rect(x + 58, y - 1, 62, 22)
            hover_c = self.color_rect.collidepoint(mx, my)
            bg_c = (cc[1] if not hover_c else
                    tuple(min(255, v + 20) for v in cc[1]))
            c_surf = pygame.Surface((60, 22), pygame.SRCALPHA)
            c_surf.fill((0, 0, 0, 0))
            pygame.draw.rect(c_surf, (*bg_c, 200), (0, 0, 60, 22), border_radius=7)
            pygame.draw.rect(c_surf, (*cc[0], 130), (0, 0, 60, 22), 1, border_radius=7)
            self.screen.blit(c_surf, (x + 58, y - 1))
            cname = "执黑" if g.player_color == 1 else "执白"
            ct = self.font_tag_sm.render(cname, True, cc[0])
            self.screen.blit(ct, (x + 62 + (56 - ct.get_width()) // 2, y + 2))
            tri2 = self.font_hint.render("▾", True, cc[0])
            self.screen.blit(tri2, (x + 120, y + 2))
            y += 32

        # ── 分隔线 ──
        pygame.draw.line(self.screen, PANEL_DIVIDER, (x + 8, y), (x + panel_w - 12, y), 1)
        y += 16

        # ── 当前回合 ──
        if g.winner == 0:
            player = g.current_player
            stone_r = 24
            stone_cx = x + 12 + stone_r
            stone_cy = y + 33

            if player == 1:
                layers = [(BLACK_EDGE, stone_r), (BLACK_MID1, stone_r - 1),
                          (BLACK_MID2, stone_r - 3), (BLACK_BASE, stone_r - 5)]
                spot_clr, spot_off, spot_r = BLACK_SPOT, (4, 3), 5
            else:
                layers = [(WHITE_EDGE, stone_r), (WHITE_MID1, stone_r - 1),
                          (WHITE_MID2, stone_r - 3), (WHITE_BASE, stone_r - 5)]
                spot_clr, spot_off, spot_r = WHITE_SPOT, (3, 2), 4

            for clr, rad in layers:
                pygame.draw.circle(self.screen, clr, (stone_cx, stone_cy), rad)
            pygame.draw.circle(self.screen, spot_clr,
                               (stone_cx - spot_off[0], stone_cy - spot_off[1]), spot_r)

            if not g.ai_mode:
                turn_text = "黑棋回合" if player == 1 else "白棋回合"
            elif g.current_player == g.human_player:
                turn_text = "你的回合"
            else:
                turn_text = "AI 思考中..."

            turn_surf = self.font_subtitle.render(turn_text, True, PANEL_VALUE)
            self.screen.blit(turn_surf, (stone_cx + stone_r + 12, stone_cy - turn_surf.get_height() // 2))
            y += 66
        else:
            if g.ai_mode:
                win_txt = "你赢了 !" if g.winner == g.human_player else "AI 赢了 !"
            else:
                win_txt = "黑棋胜利" if g.winner == 1 else "白棋胜利"
            w = self.font_subtitle.render(win_txt, True, HIGH_COLOR)
            self.screen.blit(w, (x + (panel_w - w.get_width()) // 2 + 4, y + 8))
            y += 46

        # ── 分隔线 ──
        pygame.draw.line(self.screen, PANEL_DIVIDER, (x + 8, y), (x + panel_w - 12, y), 1)
        y += 14

        # ── 步数统计 ──
        bc = g.black_count
        wc = g.white_count
        self._draw_stat_row(x, y, "总步数", f"{g.move_count} 步", panel_w)
        y += 28
        self._draw_stat_color_row(x, y, "黑棋", f"{bc} 步",
                                  (55, 55, 55), panel_w)
        y += 28
        self._draw_stat_color_row(x, y, "白棋", f"{wc} 步",
                                  (160, 150, 140), panel_w)
        y += 22

        # ── 分隔线 ──
        pygame.draw.line(self.screen, PANEL_DIVIDER, (x + 8, y), (x + panel_w - 12, y), 1)
        y += 14

        # ── 提示文字 ──
        if g.ai_mode:
            tip = f"你执{'黑' if g.player_color == 1 else '白'} · 点击落子"
        else:
            tip = "点击交叉点落子"
        tip_s = self.font_hint.render(tip, True, PANEL_LABEL)
        self.screen.blit(tip_s, (x + 14, y))

    def _draw_stat_row(self, x, y, label, value, panel_w):
        lbl = self.font_body.render(label, True, PANEL_LABEL)
        self.screen.blit(lbl, (x + 18, y))
        val = self.font_subtitle.render(value, True, PANEL_VALUE)
        self.screen.blit(val, (x + panel_w - val.get_width() - 18, y))

    def _draw_stat_color_row(self, x, y, label, value, t_color, panel_w):
        dot_cx = x + 22
        pygame.draw.circle(self.screen, t_color, (dot_cx, y + 10), 6)
        pygame.draw.circle(self.screen, (255, 255, 255, 80), (dot_cx - 1, y + 8), 2)
        lbl = self.font_body.render(label, True, PANEL_LABEL)
        self.screen.blit(lbl, (x + 36, y + 1))
        val = self.font_subtitle.render(value, True, PANEL_VALUE)
        self.screen.blit(val, (x + panel_w - val.get_width() - 18, y + 1))

    def _draw_buttons(self):
        for btn in self.buttons:
            btn.draw(self.screen)

    # ═══════════════════ AI 思考提示 ═══════════════════
    def _draw_ai_thinking(self):
        frame = self.game.move_count
        dots = '.' * ((frame % 3) + 1)
        diff = DIFF_NAMES[self.game.ai_difficulty]
        msg = f"AI({diff}) 思考中{dots}"
        font = self.font_ai_tip
        text_surf = font.render(msg, True, (255, 240, 210))
        tw, th = text_surf.get_width(), text_surf.get_height()
        pad = 16
        bar_w, bar_h = tw + pad * 2, th + pad * 2
        cx = self.origin_x + BOARD_GRID_W // 2
        cy = self.origin_y + BOARD_GRID_H // 2
        bar = pygame.Surface((bar_w, bar_h), pygame.SRCALPHA)
        bar.fill((0, 0, 0, 0))
        pygame.draw.rect(bar, (30, 18, 6, 200), (0, 0, bar_w, bar_h), border_radius=10)
        pygame.draw.rect(bar, (180, 135, 70, 100), (0, 0, bar_w, bar_h), 1, border_radius=10)
        self.screen.blit(bar, (cx - bar_w // 2, cy - bar_h // 2))
        self.screen.blit(text_surf, (cx - tw // 2, cy - th // 2))

    # ═══════════════════ Toast ═══════════════════
    def show_toast(self, message: str):
        self.toast_message = message
        self.toast_timer = 90
        self.toast_alpha = 240

    def _draw_toast(self):
        if self.toast_timer <= 0:
            return
        if self.toast_timer < 30:
            self.toast_alpha = int(240 * self.toast_timer / 30)
        self.toast_timer -= 1

        msg = self.toast_message
        font = pygame.font.SysFont("simhei", 18, bold=True)
        text_surf = font.render(msg, True, (255, 246, 225))
        tw = text_surf.get_width()
        pad_x, pad_y = 22, 10
        bar_w = tw + pad_x * 2
        bar_h = text_surf.get_height() + pad_y * 2
        bar_x = self.origin_x + (BOARD_GRID_W - bar_w) // 2
        bar_y = self.origin_y + BOARD_GRID_H + BOARD_FRAME - bar_h // 2 + 10

        bar = pygame.Surface((bar_w, bar_h), pygame.SRCALPHA)
        bar.fill((0, 0, 0, 0))
        pygame.draw.rect(bar, (50, 32, 14, self.toast_alpha), (0, 0, bar_w, bar_h), border_radius=9)
        pygame.draw.rect(bar, (185, 140, 75, self.toast_alpha // 2),
                         (0, 0, bar_w, bar_h), 1, border_radius=9)
        self.screen.blit(bar, (bar_x, bar_y))
        self.screen.blit(text_surf, (bar_x + pad_x, bar_y + pad_y))

    # ═══════════════════ 胜利动画 ═══════════════════
    def _spawn_win_particles(self, center_x, center_y):
        self.win_particles = []
        for _ in range(45):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2.5, 8)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - random.uniform(1, 4)
            life = random.randint(40, 90)
            self.win_particles.append({
                'x': center_x, 'y': center_y,
                'vx': vx, 'vy': vy,
                'life': life, 'max_life': life,
                'color': random.choice(PARTICLE_COLORS),
                'size': random.randint(2, 5)
            })
        self._particles_spawned = True

    def _draw_win_particles(self):
        alive = []
        for p in self.win_particles:
            p['life'] -= 1
            if p['life'] <= 0:
                continue
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['vy'] += 0.08
            p['vx'] *= 0.99
            alpha = int(255 * p['life'] / p['max_life'])
            s = p['size'] * (0.6 + 0.4 * p['life'] / p['max_life'])
            surf = pygame.Surface((int(s * 3), int(s * 3)), pygame.SRCALPHA)
            surf.fill((0, 0, 0, 0))
            pygame.draw.circle(surf, (*p['color'], alpha),
                               (int(s * 1.5), int(s * 1.5)), int(s))
            self.screen.blit(surf, (int(p['x'] - s * 1.5), int(p['y'] - s * 1.5)))
            alive.append(p)
        self.win_particles = alive

    def _draw_win_overlay(self):
        game = self.game
        player = game.winner

        if game.winner != self._prev_winner:
            self._prev_winner = game.winner
            self.win_anim_frame = 0
            self._particles_spawned = False
            self.win_particles = []

        self.win_anim_frame += 1
        frame = self.win_anim_frame

        if game.ai_mode:
            winner_text = "你赢了 !" if player == game.human_player else "AI 赢了 !"
        else:
            winner_text = "黑棋胜利" if player == 1 else "白棋胜利"

        center_x = self.origin_x + BOARD_GRID_W // 2
        center_y = self.origin_y + BOARD_GRID_H // 2

        if not self._particles_spawned and frame > 10:
            self._spawn_win_particles(center_x, center_y)

        # 顶部横幅
        banner_h = 62
        slide_t = min(frame / 25, 1.0)
        slide_offset = int((1 - ease_out_cubic(slide_t)) * (-banner_h - 10))
        banner_y = slide_offset
        banner = pygame.Surface((WINDOW_WIDTH, banner_h + 4), pygame.SRCALPHA)
        banner.fill((0, 0, 0, 0))
        bg_c = (*WIN_BANNER_BG[:3], min(220, int(WIN_BANNER_BG[3] * min(frame / 20, 1))))
        pygame.draw.rect(banner, bg_c, (0, 0, WINDOW_WIDTH, banner_h))
        self.screen.blit(banner, (0, banner_y))
        glow_a = int(180 * min(frame / 30, 1))
        glow = pygame.Surface((WINDOW_WIDTH, 3), pygame.SRCALPHA)
        glow.fill((*WIN_BANNER_BDR[:3], glow_a))
        self.screen.blit(glow, (0, banner_y + banner_h - 1))
        if slide_t > 0.4:
            b_shadow = self.font_banner.render(winner_text, True, (20, 8, 2))
            b_txt = self.font_banner.render(winner_text, True, WIN_TEXT_COLOR)
            bx = (WINDOW_WIDTH - b_txt.get_width()) // 2
            by = banner_y + (banner_h - b_txt.get_height()) // 2 - 2
            self.screen.blit(b_shadow, (bx + 1, by + 2))
            self.screen.blit(b_txt, (bx, by))

        # 中央叠加层
        scale_t = min(max(frame - 8, 0) / 18, 1.0)
        scale = 0.5 + 0.5 * ease_out_cubic(scale_t)
        overlay_w, overlay_h = 340, 96
        overlay = pygame.Surface((overlay_w, overlay_h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 0))
        alpha = int(175 * scale)
        pygame.draw.rect(overlay, (10, 7, 3, alpha), (0, 0, overlay_w, overlay_h), border_radius=18)
        pygame.draw.rect(overlay, (*WIN_BORDER_COLOR, int(130 * scale)),
                         (0, 0, overlay_w, overlay_h), 3, border_radius=18)
        for i in range(3):
            ga = int(25 * (3 - i) * scale)
            pygame.draw.rect(overlay, (*WIN_BORDER_COLOR, ga),
                             (-i * 2, -i * 2, overlay_w + i * 4, overlay_h + i * 4),
                             border_radius=18 + i * 2)
        scaled_ol = pygame.transform.smoothscale(
            overlay, (int(overlay_w * scale), int(overlay_h * scale)))
        ox = center_x - scaled_ol.get_width() // 2
        oy = center_y - scaled_ol.get_height() // 2
        self.screen.blit(scaled_ol, (ox, oy))

        if scale_t > 0.3:
            pulse = 1 + math.sin(frame * 0.06) * 0.06
            w_text = "你赢了" if game.ai_mode and player == game.human_player else (
                "AI 赢了" if game.ai_mode else (
                    "黑棋胜利" if player == 1 else "白棋胜利"))
            from_w = int(44 * pulse)
            pfont = pygame.font.SysFont("simhei", from_w, bold=True)
            txt_surf = pfont.render(w_text, True, WIN_TEXT_COLOR)
            t_shadow = pfont.render(w_text, True, (20, 10, 0))
            tx = center_x - txt_surf.get_width() // 2
            ty = center_y - txt_surf.get_height() // 2 - 2
            self.screen.blit(t_shadow, (tx + 1, ty + 2))
            self.screen.blit(txt_surf, (tx, ty))

        if frame > 30:
            hint = "点击「再来一局」开始新对局"
            hint_alpha = min(255, int(255 * (frame - 30) / 20))
            hint_surf = self.font_win_sub.render(hint, True, (220, 200, 150))
            hint_rect = hint_surf.get_rect(
                center=(center_x, center_y + scaled_ol.get_height() // 2 + 28))
            h = pygame.Surface(hint_surf.get_size(), pygame.SRCALPHA)
            h.fill((0, 0, 0, 0))
            h.blit(hint_surf, (0, 0))
            h.set_alpha(hint_alpha)
            self.screen.blit(h, hint_rect.topleft)

        self._draw_win_particles()

    @staticmethod
    def _draw_tag(x, y, text, text_color, bg_color):
        font = pygame.font.SysFont("simhei", 15, bold=True)
        txt = font.render(text, True, text_color)
        pad_x, pad_y = 11, 5
        tag_w = txt.get_width() + pad_x * 2
        tag_h = txt.get_height() + pad_y * 2
        tag_surf = pygame.Surface((tag_w, tag_h), pygame.SRCALPHA)
        tag_surf.fill((0, 0, 0, 0))
        pygame.draw.rect(tag_surf, (*bg_color, 190), (0, 0, tag_w, tag_h), border_radius=11)
        pygame.draw.rect(tag_surf, (*text_color, 90), (0, 0, tag_w, tag_h), 1, border_radius=11)
        screen = pygame.display.get_surface()
        if screen:
            screen.blit(tag_surf, (x, y))
            screen.blit(txt, (x + pad_x, y + pad_y))
        return tag_w, tag_h


# ===================== 主程序入口 =====================
def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("五子棋")
    try:
        icon = pygame.Surface((32, 32))
        icon.fill((0, 0, 0, 0))
        pygame.draw.circle(icon, (30, 30, 30), (16, 16), 14)
        pygame.draw.circle(icon, (80, 80, 80), (13, 12), 4)
        pygame.display.set_icon(icon)
    except Exception:
        pass

    game = Gomoku()
    renderer = Renderer(screen, game)
    clock = pygame.time.Clock()

    running = True
    ai_timer = 0
    ai_delay = 15

    def reset_anim():
        nonlocal ai_timer
        ai_timer = 0
        renderer._prev_winner = 0
        renderer.win_anim_frame = 0
        renderer.win_particles = []
        renderer._particles_spawned = False

    # 人机模式下：如果玩家执白，AI先手
    if game.ai_mode and game.player_color == 2:
        ai_timer = ai_delay

    while running:
        mx, my = pygame.mouse.get_pos()

        # ── 悬停检测 ──
        if game.ai_mode and game.current_player == game.ai_player:
            renderer.hover_row = None
            renderer.hover_col = None
        else:
            col = round((mx - renderer.origin_x) / CELL_SIZE)
            row = round((my - renderer.origin_y) / CELL_SIZE)
            cx = renderer.origin_x + col * CELL_SIZE
            cy = renderer.origin_y + row * CELL_SIZE
            if (abs(mx - cx) <= CELL_SIZE // 2 and abs(my - cy) <= CELL_SIZE // 2
                    and 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
                renderer.hover_row = row
                renderer.hover_col = col
            else:
                renderer.hover_row = None
                renderer.hover_col = None

        renderer.update_buttons(mx, my)

        # ── AI 落子 ──
        ai_thinking = (game.ai_mode
                       and game.current_player == game.ai_player
                       and game.winner == 0)
        if ai_thinking and ai_timer == 0:
            ai_timer = ai_delay
        if ai_thinking and ai_timer > 0:
            ai_timer -= 1
            if ai_timer == 0:
                move = GomokuAI.get_best_move(
                    game.board, game.ai_difficulty,
                    game.ai_player, game.human_player)
                game.place_stone(move[0], move[1])
        if not ai_thinking:
            ai_timer = 0

        # ── 事件处理 ──
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    game.reset()
                    reset_anim()
                elif event.key == pygame.K_m:
                    game.set_mode(not game.ai_mode)
                    reset_anim()
                    if game.ai_mode and game.player_color == 2:
                        ai_timer = ai_delay
                elif event.key == pygame.K_1 and game.ai_mode:
                    game.set_difficulty(0)
                    reset_anim()
                    if game.player_color == 2:
                        ai_timer = ai_delay
                elif event.key == pygame.K_2 and game.ai_mode:
                    game.set_difficulty(1)
                    reset_anim()
                    if game.player_color == 2:
                        ai_timer = ai_delay
                elif event.key == pygame.K_3 and game.ai_mode:
                    game.set_difficulty(2)
                    reset_anim()
                    if game.player_color == 2:
                        ai_timer = ai_delay
                elif event.key == pygame.K_z \
                        and pygame.key.get_mods() & pygame.KMOD_CTRL:
                    if game.ai_mode:
                        for _ in range(2):
                            if not game.undo():
                                break
                    else:
                        game.undo()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    btn = renderer.get_clicked_button(mx, my)
                    if btn == "mode":
                        game.set_mode(not game.ai_mode)
                        reset_anim()
                        if game.ai_mode and game.player_color == 2:
                            ai_timer = ai_delay
                        mode_name = "人机对战" if game.ai_mode else "双人对战"
                        renderer.show_toast(f"已切换为「{mode_name}」")
                    elif btn == "difficulty" and game.ai_mode:
                        game.cycle_difficulty()
                        reset_anim()
                        if game.player_color == 2:
                            ai_timer = ai_delay
                        renderer.show_toast(f"难度切换为「{DIFF_NAMES[game.ai_difficulty]}」")
                    elif btn == "color" and game.ai_mode:
                        game.cycle_player_color()
                        reset_anim()
                        cname = "执黑" if game.player_color == 1 else "执白"
                        if game.player_color == 2:
                            ai_timer = ai_delay
                        renderer.show_toast(f"先后手切换为「{cname}」")
                    elif btn == "restart":
                        game.reset()
                        reset_anim()
                        if game.ai_mode and game.player_color == 2:
                            ai_timer = ai_delay
                        renderer.show_toast("新对局开始")
                    elif btn == "undo":
                        if game.ai_mode and game.move_history:
                            ok = game.undo()
                            if ok:
                                renderer.show_toast("已撤销")
                        elif game.undo():
                            renderer.show_toast("已撤销上一步")
                    elif btn == "exit":
                        running = False
                    elif renderer.btn_undo.rect.collidepoint(mx, my):
                        if game.winner != 0:
                            renderer.show_toast("游戏已结束，请点击「再来一局」")
                        else:
                            renderer.show_toast("棋盘为空，没有棋子可以悔棋")
                    else:
                        if game.ai_mode and game.current_player != game.human_player:
                            continue
                        col = round((mx - renderer.origin_x) / CELL_SIZE)
                        row = round((my - renderer.origin_y) / CELL_SIZE)
                        cx = renderer.origin_x + col * CELL_SIZE
                        cy = renderer.origin_y + row * CELL_SIZE
                        if (abs(mx - cx) <= CELL_SIZE // 2
                                and abs(my - cy) <= CELL_SIZE // 2
                                and 0 <= row < BOARD_SIZE
                                and 0 <= col < BOARD_SIZE):
                            if game.place_stone(row, col):
                                if game.ai_mode and game.winner == 0:
                                    ai_timer = ai_delay

        renderer.draw(ai_thinking=(ai_thinking and ai_timer > 0))
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
