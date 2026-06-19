
BG_DEEP      = (4,   7,  18)
BG_PANEL     = (8,  13,  30)
BG_PANEL2    = (12,  18,  40)
BG_CARD      = (16,  24,  52)

CELL_EMPTY      = (14,  24,  58)
CELL_EMPTY_LINE = (22,  42,  88)
CELL_OBSTACLE   = (18,  18,  22)
CELL_OBS_LINE   = (38,  38,  42)
CELL_START      = (20,  210, 80)
CELL_START_GLOW = (40,  255, 110)
CELL_END        = (230, 45,  70)
CELL_END_GLOW   = (255, 80,  100)
CELL_PLAYER     = (255, 210, 0)
CELL_PLAYER_LIT = (255, 240, 100)
CELL_BFS_VISIT  = (0,   190, 240)
CELL_OPTIMAL    = (0,   240, 150)
CELL_HINT       = (160, 90,  255)

NEON_CYAN   = (0,   210, 255)
NEON_PINK   = (255, 55,  170)
NEON_GREEN  = (0,   240, 110)
NEON_YELLOW = (255, 220, 0)
NEON_PURPLE = (170, 75,  255)
NEON_ORANGE = (255, 135, 0)

TEXT_PRIMARY = (210, 228, 255)
TEXT_DIM     = (90,  120, 170)
TEXT_BRIGHT  = (255, 255, 255)
TEXT_SUCCESS = (0,   240, 110)
TEXT_WARNING = (255, 195, 0)
TEXT_DANGER  = (255, 75,  75)

BORDER_GLOW = (0,   170, 255)
BORDER_DIM  = (28,  45,  90)


LEFT_PANEL_W  = 200
RIGHT_PANEL_W = 220
TOP_BAR_H     = 52
BOTTOM_BAR_H  = 48
CELL_PAD      = 2


BFS_ANIM_SPEED = 20

LEVELS = {
    "Easy": {
        "grid_size": 10,
        "timer": 120,
        "obstacles": [
            (2,1),(2,2),(2,3),(2,4),
            (4,5),(4,6),(4,7),
            (6,2),(6,3),
            (7,5),(7,6),(7,7),(7,8),
            (1,7),(1,8),
            (3,0),(3,1),
            (8,1),(8,2),(8,3),
        ],
        "start": (0, 0),
        "end":   (9, 9),
        "description": "Navigate from S to E with minimal obstacles.",
    },
    "Advanced": {
        "grid_size": 14,
        "timer": 90,
        "obstacles": [
            (1,1),(1,2),(1,3),(1,4),(1,5),(1,6),
            (2,1),(3,1),(4,1),(5,1),(6,1),
            (3,3),(3,4),(3,5),(3,6),(3,7),
            (5,3),(6,3),(7,3),(8,3),
            (5,5),(5,6),(5,7),(5,8),(5,9),
            (7,5),(8,5),(9,5),(10,5),
            (7,7),(7,8),(7,9),(7,10),(7,11),
            (9,7),(10,7),(11,7),
            (9,9),(9,10),(9,11),(9,12),
            (11,9),(12,9),(12,10),(12,11),
            (2,8),(2,9),(2,10),(2,11),(2,12),
            (4,10),(4,11),(4,12),
            (6,12),(6,11),(6,10),
            (10,1),(10,2),(10,3),(11,1),(12,1),
            (12,3),(12,4),(12,5),(12,6),
        ],
        "start": (0, 0),
        "end":   (13, 13),
        "description": "Complex maze — only the optimal BFS path works!",
    },
}

BFS_CODE = '''\
from collections import deque

def bfs(grid, start, end):
    rows, cols = len(grid), len(grid[0])
    queue = deque([(start, [start])])
    visited = {start}

    while queue:
        (r, c), path = queue.popleft()

        if (r, c) == end:
            return path  

        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r + dr, c + dc
            if (0 <= nr < rows and
                0 <= nc < cols and
                grid[nr][nc] != 1 and
                (nr, nc) not in visited):
                visited.add((nr, nc))
                queue.append(
                    ((nr, nc), path + [(nr, nc)])
                )
    return None  
'''


MUSIC_BG       = "interstellar.mp3"  
MUSIC_GAMEOVER = "gameover.mp3"       