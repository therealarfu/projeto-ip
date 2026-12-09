import pygame
from settings import *
from maps import fase1, fase2, fase3, fase4

MAPAS = [
    fase1.GRID,
    fase2.GRID,
    fase3.GRID,
    fase4.GRID,
]

class Map:
    def __init__(self, fase=0):
        self.fase_atual = 0
        self.grid = []
        self.carregar_fase(fase)

    def carregar_fase(self, fase):
        self.fase_atual = fase
        self.grid = MAPAS[fase % len(MAPAS)]

        if len(self.grid) != ROWS:
            raise ValueError("Map is broken")
        for i in range(ROWS):
            if len(self.grid[i]) != COLS:
                raise ValueError("Map is broken")

    def __str__(self):
        return str(self.grid)

    def __getitem__(self, key):
        i, j = key
        return self.grid[i][j]

    def wall_type_at(self, x, y):
        if not (0 <= x < COLS * TILESIZE and 0 <= y < ROWS * TILESIZE):
            return 1
        return self.grid[int(y / TILESIZE)][int(x / TILESIZE)]

    def has_wall_at(self, x, y):
        return self.wall_type_at(x, y) != 0

    def render(self, screen):
        for i in range(ROWS):
            for j in range(COLS):
                tile_x = j * TILESIZE
                tile_y = i * TILESIZE
                if self.grid[i][j] == 0:
                    pygame.draw.rect(screen, (255, 255, 255), (tile_x, tile_y, TILESIZE - 1, TILESIZE - 1))
                else:
                    pygame.draw.rect(screen, (40, 40, 40), (tile_x, tile_y, TILESIZE - 1, TILESIZE - 1))