import pygame
import os
from settings import (
    WIDTH, HEIGHT,
    BACKGROUND_COLOR,
    TOWER_COLOR,
    BASE_COLOR,
    DISK_COLORS,
    TEXT_COLOR
)

class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont("arial", 22)
        self.button_font = pygame.font.SysFont("arial", 20)
        self.ui_font = pygame.font.SysFont("arial", 22)

        self.reset_button_rect = pygame.Rect(WIDTH - 120, 20, 100, 40)
        self.disk_minus_rect = pygame.Rect(0, 0, 40, 40)
        self.disk_plus_rect  = pygame.Rect(0, 0, 40, 40)

       
        BASE_DIR = os.path.dirname(os.path.dirname(__file__))

        tower_path = os.path.join(BASE_DIR, "assets", "images", "tower.png")
        bg_path = os.path.join(BASE_DIR, "assets", "images", "background.jpg")

        self.tower_img = pygame.image.load(tower_path).convert_alpha()
        self.bg_img = pygame.image.load(bg_path).convert()

        self.bg_img = pygame.transform.smoothscale(self.bg_img, (WIDTH, HEIGHT))

        
        panel_left = 80
        panel_width = WIDTH - 160

        self.tower_positions = [
            panel_left + panel_width * 0.25,
            panel_left + panel_width * 0.5,
            panel_left + panel_width * 0.75
        ]

        self.base_y = HEIGHT - 120

    def draw_dragging_disk(self, game_state):
        if game_state.dragging_disk is None:
            return

        x, y = game_state.mouse_pos

        width = game_state.dragging_disk * 25
        height = 20

        rect = pygame.Rect(x - width // 2, y - height // 2, width, height)

        color = DISK_COLORS[game_state.dragging_disk - 1]

        pygame.draw.rect(self.screen, color, rect, border_radius=6)
    def draw(self, game_state):
        self.screen.blit(self.bg_img, (0, 0))
        self.draw_panel()
        self.draw_title()
        self.draw_towers()
        self.draw_disks(game_state)
        self.draw_text(game_state)
        self.draw_dragging_disk(game_state)
        self.draw_disk_controls(game_state)
        self.draw_reset_button()
        if game_state.won and game_state.win_state == "perfect":
            self.draw_perfect_win_screen(game_state)
        elif game_state.won and game_state.win_state == "normal":
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))

            font_big = pygame.font.Font(None, 80)
            you_win = font_big.render("YOU WIN!", True, (0, 255, 200))
            self.screen.blit(you_win, (WIDTH // 2 - you_win.get_width() // 2,
                                       HEIGHT // 2 - you_win.get_height() // 2))

            font_small = pygame.font.SysFont("Arial", 40, bold=True)
            surf = font_small.render(" WIN (Not Optimal)", True, (255, 200, 0))
            rect = surf.get_rect(center=(WIDTH // 2, 120))
            self.screen.blit(surf, rect)
            btn_w, btn_h = 140, 36
            self.replay_btn_rect = pygame.Rect(WIDTH // 2 - btn_w // 2,
                                                HEIGHT // 2 + 60,
                                                btn_w, btn_h)
            pygame.draw.rect(self.screen, (150, 0, 200), self.replay_btn_rect, border_radius=8)
            pygame.draw.rect(self.screen, (220, 100, 255), self.replay_btn_rect, 2, border_radius=8)

            btn_font = pygame.font.SysFont("Arial", 20, bold=True)
            replay_surf = btn_font.render("Play Again", True, (255, 255, 255))
            self.screen.blit(replay_surf, replay_surf.get_rect(center=self.replay_btn_rect.center))

        pygame.display.flip()
    def draw_towers(self):
        colors = [
            (255, 0, 200),  
            (255, 0, 150),  
            (0, 255, 255)    
        ]

        for i, x in enumerate(self.tower_positions):
            color = colors[i]

            pygame.draw.line(
                self.screen,
                color,
                (x - 70, self.base_y),
                (x + 70, self.base_y),
                4
            )

            for j in range(12):
                alpha = 40 - j * 3
                pygame.draw.line(
                    self.screen,
                    (*color, alpha),
                    (x - 70 - j*2, self.base_y + j),
                    (x + 70 + j*2, self.base_y + j),
                    6
                )


            rect = self.tower_img.get_rect(midbottom=(x, self.base_y -5))

            for glow in range(8):
                alpha = 40 - glow * 5
                glow_surface = pygame.Surface((rect.width + 40, rect.height + 40), pygame.SRCALPHA)

                pygame.draw.line(
                    glow_surface,
                    (*color, alpha),
                    (glow_surface.get_width() // 2, 0),
                    (glow_surface.get_width() // 2, glow_surface.get_height()),
                    10 + glow * 2
                )

                glow_rect = glow_surface.get_rect(center=rect.center)
                self.screen.blit(glow_surface, glow_rect)

            self.screen.blit(self.tower_img, rect)

    def draw_disks(self, game_state):
        for i, tower in enumerate(game_state.towers):
            x = self.tower_positions[i]

            for j, disk in enumerate(tower):
                width = disk * 25
                height = 20

                disk_x = int(x - width // 2)
                disk_y = int(self.base_y - (j + 1) * height)

                base_color = DISK_COLORS[disk - 1]

                shadow_rect = pygame.Rect(disk_x + 3, disk_y + 3, width, height)
                pygame.draw.rect(self.screen, (0, 0, 0, 80), shadow_rect, border_radius=8)

                rect = pygame.Rect(disk_x, disk_y, width, height)
                pygame.draw.rect(self.screen, base_color, rect, border_radius=8)

                highlight_rect = pygame.Rect(disk_x, disk_y, width, height // 2)
                highlight_color = (
                    min(base_color[0] + 40, 255),
                    min(base_color[1] + 40, 255),
                    min(base_color[2] + 40, 255),
                )
                pygame.draw.rect(self.screen, highlight_color, highlight_rect, border_radius=8)

                shade_rect = pygame.Rect(disk_x, disk_y + height // 2, width, height // 2)
                shade_color = (
                    max(base_color[0] - 40, 0),
                    max(base_color[1] - 40, 0),
                    max(base_color[2] - 40, 0),
                )
                pygame.draw.rect(self.screen, shade_color, shade_rect, border_radius=8)
    def draw_text(self, game_state):
        moves_text = self.font.render(f"Moves: {game_state.moves}", True, TEXT_COLOR)
        self.screen.blit(moves_text, (20, 20))

        min_moves = game_state.get_minimum_moves()
        min_text = self.font.render(f"Min Moves: {min_moves}", True, TEXT_COLOR)
        self.screen.blit(min_text, (20, 50))
    
    
    def draw_reset_button(self):
        pygame.draw.rect(self.screen, (30, 80, 150), self.reset_button_rect, border_radius=8)
        pygame.draw.rect(self.screen, (100, 200, 255), self.reset_button_rect, 2, border_radius=8)

        text = self.button_font.render("Reset", True, (255, 255, 255))
        text_rect = text.get_rect(center=self.reset_button_rect.center)
        self.screen.blit(text, text_rect)
    def draw_disk_controls(self, game_state):
    
        base_y = HEIGHT - 70

    
        label = self.ui_font.render("Disks:", True, (255, 255, 255))
        self.screen.blit(label, (20, base_y + 8))
        number_rect = pygame.Rect(90, base_y, 50, 40)
        pygame.draw.rect(self.screen, (60, 70, 110), number_rect, border_radius=8)

        number_text = self.ui_font.render(str(game_state.num_disks), True, (255, 255, 255))
        text_rect = number_text.get_rect(center=number_rect.center)
        self.screen.blit(number_text, text_rect)

      
        self.disk_minus_rect.topleft = (150, base_y)
        pygame.draw.rect(self.screen, (30, 80, 150), self.disk_minus_rect, border_radius=8)

        minus_text = self.ui_font.render("▼", True, (255, 255, 255))
        self.screen.blit(minus_text, minus_text.get_rect(center=self.disk_minus_rect.center))

  
        self.disk_plus_rect.topleft = (200, base_y)
        pygame.draw.rect(self.screen, (30, 80, 150), self.disk_plus_rect, border_radius=8)

        plus_text = self.ui_font.render("▲", True, (255, 255, 255))
        self.screen.blit(plus_text, plus_text.get_rect(center=self.disk_plus_rect.center))
    def draw_panel(self):
        panel_rect = pygame.Rect(80, 100, WIDTH - 160, HEIGHT - 180)

        panel_rect = pygame.Rect(80, 100, WIDTH - 160, HEIGHT - 180)

        panel_bg = self.bg_img.subsurface(panel_rect)

        dark_surface = pygame.Surface(panel_rect.size, pygame.SRCALPHA)
        dark_surface.fill((0, 0, 0, 160))  

        self.screen.blit(panel_bg, panel_rect.topleft)

        self.screen.blit(dark_surface, panel_rect.topleft)

        pygame.draw.rect(self.screen, (80, 200, 255), panel_rect, 2, border_radius=15)
    def draw_title(self):
        title = "TOWER OF HANOI"

        font = pygame.font.SysFont("arial", 42, bold=True)

        x = WIDTH // 2
        y = 50

        colors = [
            (255, 0, 200),   
            (180, 100, 255),
            (0, 255, 255)    
        ]

       
        for i, color in enumerate(colors):
            for glow in range(6):
                alpha = 40 - glow * 6

                glow_text = font.render(title, True, color)
                glow_surface = pygame.Surface(glow_text.get_size(), pygame.SRCALPHA)
                glow_surface.blit(glow_text, (0, 0))
                glow_surface.set_alpha(alpha)

                offset = glow * 2
                self.screen.blit(
                    glow_surface,
                    (x - glow_text.get_width() // 2 + offset,
                    y - glow_text.get_height() // 2)
                )

       
        text = font.render(title, True, (255, 255, 255))
        self.screen.blit(
            text,
            (x - text.get_width() // 2,
            y - text.get_height() // 2)
        )
    def draw_win_screen(self):
        pass   

    def draw_perfect_win_screen(self, game_state):
       
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 210))
        self.screen.blit(overlay, (0, 0))

        cx = WIDTH // 2

        font_big = pygame.font.SysFont("Arial", 52, bold=True)
        perfect_surf = font_big.render("PERFECT WIN!", True, (0, 255, 150))
        perfect_rect = perfect_surf.get_rect(center=(cx, 110))
        self.screen.blit(perfect_surf, perfect_rect)

        font_med = pygame.font.SysFont("Arial", 38, bold=True)
        youwin_surf = font_med.render("YOU WIN!", True, (0, 220, 255))
        youwin_rect = youwin_surf.get_rect(center=(cx, 165))
        self.screen.blit(youwin_surf, youwin_rect)

        n = game_state.num_disks
        algo_lines = [
            f"def hanoi(n, source, target, auxiliary):",
            f"    if n == 1:",
            f"        print(f'Move disk 1: {{source}} → {{target}}')",
            f"        return",
            f"    hanoi(n-1, source, auxiliary, target)",
            f"    print(f'Move disk {{n}}: {{source}} → {{target}}')",
            f"    hanoi(n-1, auxiliary, target, source)",
            f"",
            f"hanoi({n}, 'A', 'C', 'B')",
        ]

        box_x = cx - 340
        box_y = 195
        box_w = 680
        line_h = 22
        padding = 14
        box_h = len(algo_lines) * line_h + padding * 2

        box_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        box_surf.fill((15, 20, 50, 230))
        self.screen.blit(box_surf, (box_x, box_y))

        pygame.draw.rect(self.screen, (0, 200, 255),
                         pygame.Rect(box_x, box_y, box_w, box_h), 2, border_radius=8)

        code_font = pygame.font.SysFont("Courier New", 16)
        keyword_color  = (0, 200, 255)    
        string_color   = (255, 180, 80)   
        default_color  = (200, 230, 200)
        number_color   = (255, 255, 100)

        keywords = ("def ", "if ", "return", "print")

        for i, line in enumerate(algo_lines):
            ly = box_y + padding + i * line_h
            lx = box_x + padding + 10

            stripped = line.lstrip()
            indent   = len(line) - len(stripped)

            if indent:
                ind_surf = code_font.render(" " * indent, True, default_color)
                self.screen.blit(ind_surf, (lx, ly))
                lx += ind_surf.get_width()

            if any(stripped.startswith(k) for k in keywords):
                kw = next(k for k in keywords if stripped.startswith(k))
                kw_surf = code_font.render(kw, True, keyword_color)
                self.screen.blit(kw_surf, (lx, ly))
                rest_surf = code_font.render(stripped[len(kw):], True, default_color)
                self.screen.blit(rest_surf, (lx + kw_surf.get_width(), ly))
            elif "f'" in line or "'" in line:
                surf = code_font.render(stripped, True, string_color)
                self.screen.blit(surf, (lx, ly))
            elif stripped.startswith("hanoi("):
                surf = code_font.render(stripped, True, number_color)
                self.screen.blit(surf, (lx, ly))
            else:
                surf = code_font.render(stripped, True, default_color)
                self.screen.blit(surf, (lx, ly))

        btn_w, btn_h = 140, 36
        self.copy_btn_rect = pygame.Rect(cx - btn_w // 2,
                                         box_y + box_h + 12,
                                         btn_w, btn_h)

        btn_color = (0, 160, 100) if not getattr(self, '_copy_flash', False) else (0, 255, 150)
        pygame.draw.rect(self.screen, btn_color, self.copy_btn_rect, border_radius=8)
        pygame.draw.rect(self.screen, (0, 255, 180), self.copy_btn_rect, 2, border_radius=8)

        btn_font = pygame.font.SysFont("Arial", 20, bold=True)
        label = "Copied!" if getattr(self, '_copy_flash', False) else "Copy Code"
        btn_surf = btn_font.render(label, True, (255, 255, 255))
        self.screen.blit(btn_surf, btn_surf.get_rect(center=self.copy_btn_rect.center))

        self._algo_text = "\n".join(algo_lines)

        if getattr(self, '_copy_flash', False):
            self._copy_flash_timer -= 1
            if self._copy_flash_timer <= 0:
                self._copy_flash = False
        btn_w, btn_h = 140, 36
        self.replay_btn_rect = pygame.Rect(cx - btn_w // 2,
                                            self.copy_btn_rect.bottom + 10,
                                            btn_w, btn_h)
        pygame.draw.rect(self.screen, (150, 0, 200), self.replay_btn_rect, border_radius=8)
        pygame.draw.rect(self.screen, (220, 100, 255), self.replay_btn_rect, 2, border_radius=8)

        btn_font = pygame.font.SysFont("Arial", 20, bold=True)
        replay_surf = btn_font.render("Play Again", True, (255, 255, 255))
        self.screen.blit(replay_surf, replay_surf.get_rect(center=self.replay_btn_rect.center))