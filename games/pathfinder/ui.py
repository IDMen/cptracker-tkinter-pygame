import pygame
import math
import random
from constants import *


def lerp_color(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def load_fonts():
    sizes = {
        "title":  ("freesans", 40, True),
        "head":   ("freesans", 21, True),
        "body":   ("freesans", 15, False),
        "small":  ("freesans", 13, False),
        "code":   ("dejavusansmono", 13, False),
        "label":  ("freesans", 14, True),
    }
    fonts = {}
    for key, (name, size, bold) in sizes.items():
        fonts[key] = pygame.font.SysFont(name, size, bold=bold)
    return fonts


def draw_glow_rect(surf, color, rect, radius=8, glow_r=10, alpha=70):
    glow = pygame.Surface((rect.width + glow_r*2, rect.height + glow_r*2), pygame.SRCALPHA)
    for i in range(glow_r, 0, -1):
        a = int(alpha * (i / glow_r) ** 1.5)
        pygame.draw.rect(glow, (*color[:3], a),
                         (glow_r - i, glow_r - i,
                          rect.width + i*2, rect.height + i*2),
                         border_radius=radius + i)
    surf.blit(glow, (rect.x - glow_r, rect.y - glow_r))
    pygame.draw.rect(surf, color, rect, border_radius=radius)


def draw_panel(surf, rect, bg=BG_PANEL, border=BORDER_DIM, radius=10):
    pygame.draw.rect(surf, bg, rect, border_radius=radius)
    pygame.draw.rect(surf, border, rect, 1, border_radius=radius)


def text(surf, fonts, key, txt, color, pos, center=False):
    f = fonts[key]
    s = f.render(txt, True, color)
    r = s.get_rect(center=pos) if center else s.get_rect(topleft=pos)
    surf.blit(s, r)
    return r


def text_glow(surf, fonts, key, txt, color, pos, center=False):
    f = fonts[key]
    s_shadow = f.render(txt, True, lerp_color(color, (0, 0, 0), 0.7))
    s_main   = f.render(txt, True, color)
    r = s_main.get_rect(center=pos) if center else s_main.get_rect(topleft=pos)
    surf.blit(s_shadow, (r.x + 2, r.y + 2))
    surf.blit(s_main, r)
    return r


class Button:
    def __init__(self, rect, label, color=NEON_CYAN, fonts=None, fkey="body"):
        self.rect   = pygame.Rect(rect)
        self.label  = label
        self.color  = color
        self.fonts  = fonts
        self.fkey   = fkey
        self.hovered = False
        self._flash  = 0.0

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self._flash = 0.15
                return True
        return False

    def update(self, dt):
        if self._flash > 0:
            self._flash = max(0, self._flash - dt)

    def draw(self, surf):
        c = self.color
        if self._flash > 0:
            bg = tuple(min(255, int(x * 0.55)) for x in c)
        elif self.hovered:
            bg = tuple(int(x * 0.22) for x in c)
            draw_glow_rect(surf, c, self.rect, radius=8, glow_r=7, alpha=55)
        else:
            bg = tuple(int(x * 0.10) for x in c)

        pygame.draw.rect(surf, bg, self.rect, border_radius=8)
        pygame.draw.rect(surf, c,  self.rect, 2, border_radius=8)

        if self.fonts:
            s = self.fonts[self.fkey].render(self.label, True,
                                             TEXT_BRIGHT if self.hovered else c)
            surf.blit(s, s.get_rect(center=self.rect.center))


class Particles:
    def __init__(self, w, h, n=55):
        self.w, self.h = w, h
        self.pts = [self._new() for _ in range(n)]

    def _new(self):
        return {
            'x': random.random() * self.w,
            'y': random.random() * self.h,
            'vx': (random.random() - 0.5) * 14,
            'vy': (random.random() - 0.5) * 14,
            'r':  random.random() * 1.6 + 0.4,
            'a':  random.randint(25, 110),
            'c':  random.choice([NEON_CYAN, NEON_PINK, NEON_PURPLE]),
        }

    def update(self, dt):
        for p in self.pts:
            p['x'] += p['vx'] * dt
            p['y'] += p['vy'] * dt
            if p['x'] < 0: p['x'] = self.w
            if p['x'] > self.w: p['x'] = 0
            if p['y'] < 0: p['y'] = self.h
            if p['y'] > self.h: p['y'] = 0

    def draw(self, surf):
        for p in self.pts:
            sz = int(p['r'])
            if sz < 1: sz = 1
            s = pygame.Surface((sz*4, sz*4), pygame.SRCALPHA)
            pygame.draw.circle(s, (*p['c'], p['a']), (sz*2, sz*2), sz)
            surf.blit(s, (int(p['x']) - sz*2, int(p['y']) - sz*2))


class Flash:
    def __init__(self):
        self.msg   = ""
        self.color = TEXT_SUCCESS
        self.t     = 0.0
        self.dur   = 2.0

    def show(self, msg, color=TEXT_SUCCESS, dur=2.0):
        self.msg, self.color, self.t, self.dur = msg, color, dur, dur

    def update(self, dt):
        if self.t > 0: self.t -= dt

    def draw(self, surf, fonts, cx, y):
        if self.t <= 0 or not self.msg:
            return
        alpha = min(1.0, self.t / 0.35)
        col = lerp_color(self.color, BG_DEEP, 1 - alpha)
        s = fonts["body"].render(self.msg, True, col)
        surf.blit(s, s.get_rect(center=(cx, y)))