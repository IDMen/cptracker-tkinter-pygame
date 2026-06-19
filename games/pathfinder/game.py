
import pygame
import math
import os
from constants import *
from grid import Grid
from ui import (Button, Particles, Flash,
                draw_panel, draw_glow_rect, text, text_glow,
                lerp_color, load_fonts)

S_MENU    = "menu"
S_PLAY    = "play"
S_BFS     = "bfs"
S_RESULT  = "result"
S_CODE    = "code"

class Game:
    def __init__(self, screen):
        self.screen = screen
        self.W, self.H = screen.get_size()

        self.fonts = load_fonts()
        self.particles = Particles(self.W, self.H)
        self.flash = Flash()

        import random
        self.stars = [
            (random.randint(0, self.W), random.randint(0, self.H),
             random.randint(1, 3), random.randint(35, 140))
            for _ in range(130)
        ]
        self.t = 0.0

        self._music_playing = False
        self._init_music()

        self.state = S_MENU
        self._init_level("Easy")
        self._build_ui()

    def _init_music(self):
        try:
            pygame.mixer.init()
            self._mixer_ok = True
        except Exception:
            self._mixer_ok = False

    def _play_bg_music(self):
        if not self._mixer_ok:
            return
        path = MUSIC_BG
        if not os.path.exists(path):
            path = os.path.join(os.path.dirname(__file__), MUSIC_BG)
        if os.path.exists(path):
            try:
                pygame.mixer.music.load(path)
                pygame.mixer.music.set_volume(0.45)
                pygame.mixer.music.play(-1)  
                self._music_playing = True
            except Exception:
                pass

    def _play_gameover_music(self):
        if not self._mixer_ok:
            return
        pygame.mixer.music.stop()
        path = MUSIC_GAMEOVER
        if not os.path.exists(path):
            path = os.path.join(os.path.dirname(__file__), MUSIC_GAMEOVER)
        if os.path.exists(path):
            try:
                pygame.mixer.music.load(path)
                pygame.mixer.music.set_volume(0.55)
                pygame.mixer.music.play(0)
            except Exception:
                pass

    def _stop_music(self):
        if self._mixer_ok:
            try:
                pygame.mixer.music.stop()
            except Exception:
                pass
        self._music_playing = False

    def _init_level(self, name):
        cfg = LEVELS[name]
        self.level_name = name
        self.grid_size  = cfg["grid_size"]
        self.grid = Grid(cfg["grid_size"], cfg["obstacles"], cfg["start"], cfg["end"])
        self.level_desc = cfg["description"]

        self.optimal_path, self.bfs_visited, _ = self.grid.bfs()
        self.optimal_len = len(self.optimal_path) - 1 if self.optimal_path else 0

        self.player_path  = [cfg["start"]]
        self.selected     = {cfg["start"]}
        self.timer        = float(cfg["timer"])
        self.steps        = 0
        self.hint_cells   = set()
        self.hint_idx     = 0

        self.bfs_shown    = set()
        self.bfs_anim_idx = 0
        self.bfs_anim_t   = 0.0

        self.result_msg   = ""
        self.result_color = TEXT_SUCCESS
        self.cell_pulse   = {} 

        self._compute_grid_rect()

    def _compute_grid_rect(self):
        self.W, self.H = self.screen.get_size()
        avail_w = self.W - LEFT_PANEL_W - RIGHT_PANEL_W - 24
        avail_h = self.H - TOP_BAR_H - BOTTOM_BAR_H - 16
        cs = min(avail_w // self.grid_size, avail_h // self.grid_size)
        self.cell_size = max(28, cs)
        gw = self.cell_size * self.grid_size
        gh = self.cell_size * self.grid_size
        self.grid_x = LEFT_PANEL_W + 12 + (avail_w - gw) // 2
        self.grid_y = TOP_BAR_H + 8  + (avail_h - gh) // 2

    def _build_ui(self):
        f = self.fonts
        W, H = self.W, self.H
        cx = W // 2

        self.btn_easy = Button((cx-110, 350, 220, 50), "EASY MODE",   NEON_GREEN,  f, "head")
        self.btn_adv  = Button((cx-110, 415, 220, 50), "ADVANCED",    NEON_ORANGE, f, "head")

        lx, lw = 10, LEFT_PANEL_W - 20
        self.btn_hint  = Button((lx, H-195, lw, 36), "HINT",     NEON_PURPLE, f, "label")
        self.btn_bfs   = Button((lx, H-150, lw, 36), "BFS VIZ",  NEON_CYAN,   f, "label")
        self.btn_reset = Button((lx, H-105, lw, 36), "RESET",    NEON_YELLOW, f, "label")
        self.btn_menu  = Button((lx, H-60,  lw, 36), "MENU",     NEON_PINK,   f, "label")

        self.btn_replay = Button((cx-215, H-90, 190, 44), "REPLAY",    NEON_GREEN, f, "head")
        self.btn_code   = Button((cx+25,  H-90, 190, 44), "VIEW CODE", NEON_CYAN,  f, "head")

        self.btn_back = Button((cx-105, H-60, 210, 40), "BACK",      NEON_PINK,  f, "label")
        self.btn_copy = Button((cx+115, H-60, 170, 40), "COPY CODE", NEON_GREEN, f, "label")

        self._all_btns = [
            self.btn_easy, self.btn_adv,
            self.btn_hint, self.btn_bfs, self.btn_reset, self.btn_menu,
            self.btn_replay, self.btn_code,
            self.btn_back, self.btn_copy,
        ]
    def handle_event(self, event):
        if event.type == pygame.VIDEORESIZE:
            self.W, self.H = event.size
            self._compute_grid_rect()
            self._build_ui()
            self.particles = Particles(self.W, self.H)

        for b in self._all_btns:
            b.handle_event(event)

        if self.state == S_MENU:
            if self.btn_easy.handle_event(event): self._start("Easy")
            if self.btn_adv.handle_event(event):  self._start("Advanced")

        elif self.state == S_PLAY:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._grid_click(event.pos)
            if self.btn_hint.handle_event(event):  self._hint()
            if self.btn_bfs.handle_event(event):   self._start_bfs()
            if self.btn_reset.handle_event(event):  self._reset()
            if self.btn_menu.handle_event(event):
                self._stop_music(); self.state = S_MENU

        elif self.state == S_BFS:
            if self.btn_reset.handle_event(event): self._reset(); self.state = S_PLAY
            if self.btn_menu.handle_event(event):
                self._stop_music(); self.state = S_MENU

        elif self.state == S_RESULT:
            if self.btn_replay.handle_event(event):
                self._init_level(self.level_name)
                self._build_ui()
                self._play_bg_music()
                self.state = S_PLAY
            if self.btn_code.handle_event(event): self.state = S_CODE
            if self.btn_menu.handle_event(event):
                self._stop_music(); self.state = S_MENU

        elif self.state == S_CODE:
            if self.btn_back.handle_event(event): self.state = S_RESULT
            if self.btn_copy.handle_event(event): self._copy_code()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and self.state == S_PLAY:   self._reset()
            if event.key == pygame.K_h and self.state == S_PLAY:   self._hint()
            if event.key == pygame.K_ESCAPE:
                if self.state in (S_PLAY, S_BFS, S_RESULT, S_CODE):
                    self._stop_music(); self.state = S_MENU

    def _start(self, name):
        self._init_level(name)
        self._build_ui()
        self._play_bg_music()
        self.state = S_PLAY

    def _grid_click(self, pos):
        r, c = self._px_to_cell(pos)
        if r is None: return
        if self.grid.is_obstacle(r, c):
            self.flash.show("Obstacle — can't go there!", TEXT_DANGER)
            return
        hr, hc = self.player_path[-1]
        if (r, c) in self.selected and (r, c) != self.player_path[-1]:
            idx = self.player_path.index((r, c))
            for cell in self.player_path[idx+1:]:
                self.selected.discard(cell)
            self.player_path = self.player_path[:idx+1]
            self.steps += 1
            return
        if abs(r - hr) + abs(c - hc) != 1:
            self.flash.show("Move one step at a time!", TEXT_WARNING)
            return
        if (r, c) in self.selected: return
        self.player_path.append((r, c))
        self.selected.add((r, c))
        self.steps += 1
        self.cell_pulse[(r, c)] = 1.0
        if (r, c) == self.grid.end:
            self._evaluate()

    def _px_to_cell(self, pos):
        x, y = pos
        c = (x - self.grid_x) // self.cell_size
        r = (y - self.grid_y) // self.cell_size
        if 0 <= r < self.grid_size and 0 <= c < self.grid_size:
            return r, c
        return None, None

    def _evaluate(self):
        pl = len(self.player_path) - 1
        if pl == self.optimal_len:
            self.result_msg   = "Perfect!  Optimal path found."
            self.result_color = TEXT_SUCCESS
        elif pl <= self.optimal_len + 3:
            self.result_msg   = f"Good job! {pl - self.optimal_len} extra step(s)."
            self.result_color = TEXT_WARNING
        else:
            self.result_msg   = f"You made it — but far from optimal."
            self.result_color = NEON_ORANGE
        self._stop_music()
        self.state = S_RESULT

    def _reset(self):
        self.player_path = [self.grid.start]
        self.selected    = {self.grid.start}
        self.steps       = 0
        self.hint_cells  = set()
        self.hint_idx    = 0
        self.bfs_shown   = set()
        self.timer       = float(LEVELS[self.level_name]["timer"])
        self.flash.show("Path reset.", TEXT_DIM, 1.2)

    def _hint(self):
        if not self.optimal_path:
            self.flash.show("No path exists!", TEXT_DANGER); return
        n = min(self.hint_idx + 3, len(self.optimal_path))
        for cell in self.optimal_path[:n]:
            self.hint_cells.add(cell)
        self.hint_idx = n
        self.flash.show(f"Hint: {n} optimal steps shown.", CELL_HINT)

    def _start_bfs(self):
        self.bfs_anim_idx = 0
        self.bfs_anim_t   = 0.0
        self.bfs_shown    = set()
        self.state = S_BFS

    def _copy_code(self):
        import subprocess
        for cmd in (['xclip', '-selection', 'clipboard'], ['xsel', '--clipboard', '--input']):
            try:
                subprocess.run(cmd, input=BFS_CODE.encode(), capture_output=True, timeout=2)
                self.flash.show("Code copied!", TEXT_SUCCESS); return
            except Exception:
                pass
        self.flash.show("Could not copy (install xclip).", TEXT_WARNING)

    def update(self, dt):
        self.t += dt
        self.particles.update(dt)
        self.flash.update(dt)
        for b in self._all_btns: b.update(dt)

        for k in list(self.cell_pulse):
            self.cell_pulse[k] = max(0, self.cell_pulse[k] - dt * 3)

        if self.state == S_PLAY:
            self.timer -= dt
            if self.timer <= 0:
                self.timer = 0
                self.result_msg   = "TIME'S UP!  Game Over."
                self.result_color = TEXT_DANGER
                self._stop_music()
                self._play_gameover_music()
                self.state = S_RESULT

        elif self.state == S_BFS:
            self.bfs_anim_t += dt
            target = int(self.bfs_anim_t * BFS_ANIM_SPEED)
            while self.bfs_anim_idx < target and self.bfs_anim_idx < len(self.bfs_visited):
                self.bfs_shown.add(self.bfs_visited[self.bfs_anim_idx])
                self.bfs_anim_idx += 1

    def draw(self):
        self.W, self.H = self.screen.get_size()
        self.screen.fill(BG_DEEP)
        self._draw_stars()
        self.particles.draw(self.screen)

        if self.state == S_MENU:
            self._draw_menu()
        elif self.state in (S_PLAY, S_BFS, S_RESULT):
            self._draw_hud()
        elif self.state == S_CODE:
            self._draw_code()

    def _draw_stars(self):
        for sx, sy, sz, sa in self.stars:
            tw = int(sa * (0.65 + 0.35 * math.sin(self.t * 1.8 + sx * 0.05)))
            s = pygame.Surface((sz*2+1, sz*2+1), pygame.SRCALPHA)
            pygame.draw.circle(s, (200, 220, 255, tw), (sz, sz), sz)
            self.screen.blit(s, (sx - sz, sy - sz))

    def _draw_menu(self):
        W, H = self.W, self.H
        cx = W // 2

        text_glow(self.screen, self.fonts, "title", "PATHFINDER ARENA",
                  NEON_CYAN, (cx, 130), center=True)
      
        pygame.draw.line(self.screen, BORDER_DIM, (cx - 180, 205), (cx + 180, 205), 1)

        self.btn_easy.rect.centerx = cx
        self.btn_easy.rect.top = 340
        self.btn_adv.rect.centerx  = cx
        self.btn_adv.rect.top  = 405
        self.btn_easy.draw(self.screen)
        self.btn_adv.draw(self.screen)

    def _draw_hud(self):
        self._draw_topbar()
        self._draw_left()
        self._draw_right()
        self._draw_grid_area()
        self._draw_bottombar()
        if self.state == S_RESULT:
            self._draw_result()
       
        mid_x = LEFT_PANEL_W + (self.W - LEFT_PANEL_W - RIGHT_PANEL_W) // 2
        self.flash.draw(self.screen, self.fonts, mid_x, TOP_BAR_H + 26)

    def _draw_topbar(self):
        bar = pygame.Rect(0, 0, self.W, TOP_BAR_H)
        pygame.draw.rect(self.screen, BG_PANEL, bar)
        pygame.draw.line(self.screen, BORDER_DIM,
                         (0, TOP_BAR_H - 1), (self.W, TOP_BAR_H - 1), 1)

        text(self.screen, self.fonts, "head", "PATHFINDER ARENA",
             NEON_CYAN, (self.W // 2, TOP_BAR_H // 2), center=True)

        lv_col = NEON_GREEN if self.level_name == "Easy" else NEON_ORANGE
        
        lv_s = self.fonts["label"].render(f"[ {self.level_name.upper()} ]", True, lv_col)
        self.screen.blit(lv_s, lv_s.get_rect(midleft=(LEFT_PANEL_W + 14, TOP_BAR_H // 2)))

        st_lbl = "BFS VISUALIZING" if self.state == S_BFS else "PATHFINDING"
        st_col = NEON_CYAN if self.state == S_BFS else NEON_GREEN
        st_s = self.fonts["small"].render(st_lbl, True, st_col)
        self.screen.blit(st_s, st_s.get_rect(
            midright=(self.W - RIGHT_PANEL_W - 14, TOP_BAR_H // 2)))

    def _draw_left(self):
        px, pw = 0, LEFT_PANEL_W
        panel = pygame.Rect(px, TOP_BAR_H, pw, self.H - TOP_BAR_H)
        draw_panel(self.screen, panel, BG_PANEL, BORDER_DIM, 0)
        pygame.draw.line(self.screen, BORDER_DIM,
                         (pw, TOP_BAR_H), (pw, self.H), 1)

        y  = TOP_BAR_H + 18
        mx = 12

        def section(title, color):
            nonlocal y
            s = self.fonts["label"].render(title, True, color)
            self.screen.blit(s, (mx, y))
            y += s.get_height() + 4
            pygame.draw.line(self.screen, color,
                             (mx, y), (pw - mx, y), 1)
            y += 8

        def kv(label, val, vc=TEXT_PRIMARY):
            nonlocal y
            ls = self.fonts["small"].render(label, True, TEXT_DIM)
            vs = self.fonts["small"].render(str(val), True, vc)
            self.screen.blit(ls, (mx, y))
            self.screen.blit(vs, (pw - vs.get_width() - mx, y))
            y += ls.get_height() + 4

        section("OBJECTIVE", NEON_CYAN)
        words = self.level_desc.split()
        line = ""
        for w in words:
            test = (line + " " + w).strip()
            if self.fonts["small"].size(test)[0] > pw - mx * 2:
                ls = self.fonts["small"].render(line, True, TEXT_DIM)
                self.screen.blit(ls, (mx, y)); y += ls.get_height() + 2
                line = w
            else:
                line = test
        if line:
            ls = self.fonts["small"].render(line, True, TEXT_DIM)
            self.screen.blit(ls, (mx, y)); y += ls.get_height() + 2
        y += 10

        section("STATUS", NEON_GREEN)
        t_col = TEXT_SUCCESS if self.timer > 30 else (TEXT_WARNING if self.timer > 10 else TEXT_DANGER)
        kv("Time",       f"{int(self.timer)}s",     t_col)
        kv("Steps",      self.steps)
        kv("Optimal",    self.optimal_len)
        diff = len(self.player_path) - 1 - self.optimal_len
        d_col = TEXT_SUCCESS if diff == 0 else (TEXT_WARNING if diff < 4 else TEXT_DANGER)
        kv("Difference", f"+{diff}" if diff > 0 else str(diff), d_col)
        y += 10

        section("CONTROLS", NEON_PURPLE)
        ctrls = [("[Click]", "move / build"),
                 ("[Click path]", "backtrack"),
                 ("[H]", "hint"),
                 ("[R]", "reset"),
                 ("[ESC]", "menu")]
        for kb, lbl in ctrls:
            ks = self.fonts["small"].render(kb,  True, NEON_YELLOW)
            ls = self.fonts["small"].render(lbl, True, TEXT_DIM)
            self.screen.blit(ks, (mx, y))
            self.screen.blit(ls, (mx + ks.get_width() + 6, y))
            y += ks.get_height() + 3
        lx, lw = 10, LEFT_PANEL_W - 20
        for btn, bot in [
            (self.btn_hint,  self.H - 185),
            (self.btn_bfs,   self.H - 140),
            (self.btn_reset, self.H - 95),
            (self.btn_menu,  self.H - 50),
        ]:
            btn.rect.x = lx
            btn.rect.width = lw
            btn.rect.top = bot

        if self.state == S_PLAY:
            for b in (self.btn_hint, self.btn_bfs, self.btn_reset, self.btn_menu):
                b.draw(self.screen)
        elif self.state == S_BFS:
            n, tot = len(self.bfs_shown), max(1, len(self.bfs_visited))
            pct = n / tot
            bar = pygame.Rect(10, self.H - 230, lw, 14)
            pygame.draw.rect(self.screen, BG_CARD, bar, border_radius=7)
            fill = pygame.Rect(10, self.H - 230, int(lw * pct), 14)
            pygame.draw.rect(self.screen, NEON_CYAN, fill, border_radius=7)
            pygame.draw.rect(self.screen, NEON_CYAN, bar, 1, border_radius=7)
            ps = self.fonts["small"].render(f"BFS: {n}/{tot} nodes", True, TEXT_DIM)
            self.screen.blit(ps, ps.get_rect(centerx=pw//2, bottom=bar.top - 3))
            self.btn_reset.draw(self.screen)
            self.btn_menu.draw(self.screen)

    def _draw_right(self):
        px = self.W - RIGHT_PANEL_W
        panel = pygame.Rect(px, TOP_BAR_H, RIGHT_PANEL_W, self.H - TOP_BAR_H)
        draw_panel(self.screen, panel, BG_PANEL, BORDER_DIM, 0)
        pygame.draw.line(self.screen, BORDER_DIM,
                         (px, TOP_BAR_H), (px, self.H), 1)

        y  = TOP_BAR_H + 18
        mx = px + 10
        rw = RIGHT_PANEL_W - 18

        def section(title, color):
            nonlocal y
            s = self.fonts["label"].render(title, True, color)
            self.screen.blit(s, (mx, y))
            y += s.get_height() + 4
            pygame.draw.line(self.screen, color, (mx, y), (px + rw, y), 1)
            y += 8

        def legend(color, label):
            nonlocal y
            r = pygame.Rect(mx, y + 2, 14, 13)
            pygame.draw.rect(self.screen, color, r, border_radius=3)
            ls = self.fonts["small"].render(label, True, TEXT_DIM)
            self.screen.blit(ls, (mx + 20, y))
            y += ls.get_height() + 4

        section("LEGEND", NEON_CYAN)
        legend(CELL_START,    "Start  (S)")
        legend(CELL_END,      "End    (E)")
        legend(CELL_EMPTY,    "Empty cell")
        legend(CELL_OBSTACLE, "Obstacle")
        legend(CELL_PLAYER,   "Your path")
        legend(CELL_HINT,     "Hint path")
        legend(CELL_BFS_VISIT,"BFS visited")
        legend(CELL_OPTIMAL,  "Optimal path")
        y += 8

        section("ALGORITHM", NEON_PURPLE)
        algo_lines = [
            "BFS = Breadth-First Search",
            "Explores nodes level by level.",
            "Guarantees shortest path",
            "in any unweighted graph.",
            "",
            "Time:   O(V + E)",
            "Space:  O(V)",
        ]
        for ln in algo_lines:
            if ln:
                col = NEON_YELLOW if ln.startswith("Time") or ln.startswith("Space") else TEXT_DIM
                ls = self.fonts["small"].render(ln, True, col)
                self.screen.blit(ls, (mx, y))
            y += 17

    def _draw_grid_area(self):
        cs = self.cell_size
        for r in range(self.grid_size):
            for c in range(self.grid_size):
                self._draw_cell(r, c, cs)

    def _draw_cell(self, r, c, cs):
        x = self.grid_x + c * cs
        y = self.grid_y + r * cs
        rect = pygame.Rect(x + CELL_PAD, y + CELL_PAD,
                           cs - CELL_PAD*2, cs - CELL_PAD*2)
        pos  = (r, c)
        pulse = self.cell_pulse.get(pos, 0)

        if self.grid.is_obstacle(r, c):
            pygame.draw.rect(self.screen, CELL_OBSTACLE, rect, border_radius=4)
            pygame.draw.rect(self.screen, CELL_OBS_LINE, rect, 1, border_radius=4)
            return

        if pos == self.grid.start:
            base = CELL_START
        elif pos == self.grid.end:
            base = CELL_END
        elif pos in self.selected:
            base = CELL_PLAYER
        elif self.state == S_BFS and pos in self.bfs_shown:
            base = CELL_OPTIMAL if (self.optimal_path and pos in self.optimal_path) else CELL_BFS_VISIT
        elif pos in self.hint_cells:
            base = CELL_HINT
        else:
            base = CELL_EMPTY

        if pulse > 0:
            base = lerp_color(base, CELL_PLAYER_LIT, pulse * 0.45)

        if pos == self.grid.start:
            gt = 0.5 + 0.5 * math.sin(self.t * 3.0)
            gc = lerp_color(CELL_START, CELL_START_GLOW, gt)
            draw_glow_rect(self.screen, gc, rect, radius=5, glow_r=6, alpha=55)
        elif pos == self.grid.end:
            gt = 0.5 + 0.5 * math.sin(self.t * 4.0 + 1)
            gc = lerp_color(CELL_END, CELL_END_GLOW, gt)
            draw_glow_rect(self.screen, gc, rect, radius=5, glow_r=6, alpha=55)

        pygame.draw.rect(self.screen, base, rect, border_radius=4)
        pygame.draw.rect(self.screen, CELL_EMPTY_LINE if base == CELL_EMPTY else (50, 50, 60),
                         rect, 1, border_radius=4)

        f = self.fonts["label"]
        if pos == self.grid.start:
            s = f.render("S", True, TEXT_BRIGHT)
            self.screen.blit(s, s.get_rect(center=rect.center))
        elif pos == self.grid.end:
            s = f.render("E", True, TEXT_BRIGHT)
            self.screen.blit(s, s.get_rect(center=rect.center))
        elif pos in self.selected and cs >= 38:
            idx = self.player_path.index(pos)
            s = self.fonts["small"].render(str(idx), True, (60, 50, 0))
            self.screen.blit(s, s.get_rect(center=rect.center))

    def _draw_bottombar(self):
        lx = LEFT_PANEL_W
        bw = self.W - LEFT_PANEL_W - RIGHT_PANEL_W
        bar = pygame.Rect(lx, self.H - BOTTOM_BAR_H, bw, BOTTOM_BAR_H)
        pygame.draw.rect(self.screen, BG_PANEL, bar)
        pygame.draw.line(self.screen, BORDER_DIM,
                         (lx, self.H - BOTTOM_BAR_H),
                         (lx + bw, self.H - BOTTOM_BAR_H), 1)

        cx = lx + bw // 2
        cy = self.H - BOTTOM_BAR_H // 2

        ratio = max(0, self.timer / float(LEVELS[self.level_name]["timer"]))
        bar_w = 280
        tb = pygame.Rect(cx - bar_w//2, cy - 7, bar_w, 14)
        pygame.draw.rect(self.screen, BG_CARD, tb, border_radius=7)
        tc = NEON_GREEN if ratio > 0.5 else (NEON_YELLOW if ratio > 0.2 else NEON_PINK)
        fill = pygame.Rect(cx - bar_w//2, cy - 7, int(bar_w * ratio), 14)
        pygame.draw.rect(self.screen, tc, fill, border_radius=7)
        pygame.draw.rect(self.screen, tc, tb, 1, border_radius=7)

        ts = self.fonts["small"].render(f"{int(self.timer)}s", True, tc)
        self.screen.blit(ts, ts.get_rect(midleft=(tb.right + 8, cy)))

        ss = self.fonts["small"].render(
            f"Steps: {self.steps}   Optimal: {self.optimal_len}", True, TEXT_DIM)
        self.screen.blit(ss, ss.get_rect(midright=(tb.left - 8, cy)))

    def _draw_result(self):
        lx = LEFT_PANEL_W
        bw = self.W - LEFT_PANEL_W - RIGHT_PANEL_W
        cx = lx + bw // 2
        cy = self.H // 2

        ov = pygame.Surface((bw, self.H - TOP_BAR_H), pygame.SRCALPHA)
        ov.fill((4, 7, 18, 210))
        self.screen.blit(ov, (lx, TOP_BAR_H))

        card = pygame.Rect(cx - 240, cy - 115, 480, 210)
        draw_panel(self.screen, card, BG_CARD, self.result_color, 14)
        draw_glow_rect(self.screen, self.result_color, card, radius=14, glow_r=12, alpha=45)

        text(self.screen, self.fonts, "head", self.result_msg,
             self.result_color, (cx, cy - 78), center=True)

        pl = len(self.player_path) - 1
        used = int(LEVELS[self.level_name]["timer"] - self.timer)
        for i, ln in enumerate([
            f"Your steps:  {pl}",
            f"Optimal:     {self.optimal_len}",
            f"Time used:   {used}s",
        ]):
            text(self.screen, self.fonts, "body", ln, TEXT_DIM,
                 (cx, cy - 38 + i * 26), center=True)

        
        self.btn_replay.rect.center = (cx - 120, cy + 72)
        self.btn_code.rect.center   = (cx + 120, cy + 72)
        self.btn_replay.draw(self.screen)
        self.btn_code.draw(self.screen)

    def _draw_code(self):
        W, H = self.W, self.H

        text_glow(self.screen, self.fonts, "head",
                  "BFS  ALGORITHM  CODE",
                  NEON_CYAN, (W // 2, 36), center=True)

        code_w  = W - 340
        card = pygame.Rect(30, 65, code_w, H - 130)
        draw_panel(self.screen, card, BG_CARD, NEON_CYAN, 10)

        lines = BFS_CODE.split("\n")
        y = 82
        for i, ln in enumerate(lines):
            s = ln.strip()
            col = (NEON_YELLOW  if s.startswith("def ") else
                   NEON_ORANGE  if s.startswith(("from ", "import ")) else
                   TEXT_DIM     if s.startswith("#") else
                   NEON_PINK    if s.startswith(("return", "yield")) else
                   NEON_CYAN    if s.startswith(("if ", "while ", "for ")) else
                   TEXT_PRIMARY)
            num = self.fonts["code"].render(f"{i+1:2d}", True, TEXT_DIM)
            self.screen.blit(num, (42, y))
            ls = self.fonts["code"].render(ln, True, col)
            self.screen.blit(ls, (70, y))
            y += 19
            if y > H - 95: break

        ex = code_w + 50
        ep = pygame.Rect(ex, 65, W - ex - 20, H - 130)
        draw_panel(self.screen, ep, BG_PANEL2, BORDER_DIM, 10)

        ey = 82
        text(self.screen, self.fonts, "label", "HOW IT WORKS",
             NEON_PURPLE, (ex + 10, ey)); ey += 24
        pygame.draw.line(self.screen, NEON_PURPLE,
                         (ex + 10, ey), (ep.right - 10, ey), 1); ey += 10

        explain = [
            ("Start", "Enqueue source node."),
            ("Loop",  "Dequeue front node."),
            ("Check", "Is it the end? Done!"),
            ("Expand","Enqueue valid"),
            ("",      "unvisited neighbors."),
            ("Track", "Mark as visited."),
            ("",""),
            ("Why optimal?",""),
            ("","BFS explores all nodes"),
            ("","at depth d before any"),
            ("","node at depth d+1."),
            ("","First reach = shortest!"),
        ]
        for kb, vb in explain:
            if kb and vb:
                ks = self.fonts["small"].render(kb + ":", True, NEON_YELLOW)
                vs = self.fonts["small"].render(vb,      True, TEXT_DIM)
                self.screen.blit(ks, (ex + 10, ey))
                self.screen.blit(vs, (ex + 10 + ks.get_width() + 6, ey))
            elif vb:
                vs = self.fonts["small"].render(vb, True, TEXT_DIM)
                self.screen.blit(vs, (ex + 10, ey))
            elif kb:
                ks = self.fonts["label"].render(kb, True, NEON_CYAN)
                self.screen.blit(ks, (ex + 10, ey))
            ey += 18

        cx = W // 2
        self.btn_back.rect.center = (cx - 110, H - 35)
        self.btn_copy.rect.center = (cx + 110, H - 35)
        self.btn_back.draw(self.screen)
        self.btn_copy.draw(self.screen)

        self.flash.draw(self.screen, self.fonts, cx, H - 80)