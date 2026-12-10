"""Minimapa com descoberta persistente e visibilidade bloqueada por paredes."""
import math
import pygame
from settings import (TILESIZE, MINIMAP_CELL_SIZE, MINIMAP_MARGIN,
                      MINIMAP_PADDING, MINIMAP_REVEAL_RADIUS)


class Minimap:
    def __init__(self, game_map):
        self.game_map = game_map
        self.rows = len(game_map.grid)
        self.cols = len(game_map.grid[0])
        self.revealed = set()
        self.last_cell = None
        self.surface = pygame.Surface((self.cols * MINIMAP_CELL_SIZE,
                                       self.rows * MINIMAP_CELL_SIZE))
        self.surface.fill((0, 0, 0))

    def _reveal(self, col, row):
        if (col, row) in self.revealed:
            return
        self.revealed.add((col, row))
        color = (122, 136, 147) if self.game_map.grid[row][col] else (34, 42, 51)
        pygame.draw.rect(self.surface, color,
                         (col * MINIMAP_CELL_SIZE, row * MINIMAP_CELL_SIZE,
                          MINIMAP_CELL_SIZE, MINIMAP_CELL_SIZE))

    def update(self, player):
        col, row = int(player.x // TILESIZE), int(player.y // TILESIZE)
        if not (0 <= col < self.cols and 0 <= row < self.rows):
            return
        if (col, row) == self.last_cell:
            return
        self.last_cell = (col, row)
        # DDA desde o centro da celula: revela a primeira parede, nunca alem dela.
        radius = MINIMAP_REVEAL_RADIUS
        for ty in range(max(0, row-radius), min(self.rows, row+radius+1)):
            for tx in range(max(0, col-radius), min(self.cols, col+radius+1)):
                dx, dy = tx-col, ty-row
                if dx*dx + dy*dy > radius*radius:
                    continue
                steps = max(1, math.ceil(math.hypot(dx, dy) * 5))
                for step in range(steps + 1):
                    x = int(col + 0.5 + dx * step / steps)
                    y = int(row + 0.5 + dy * step / steps)
                    self._reveal(x, y)
                    if self.game_map.grid[y][x] != 0:
                        break

    def draw(self, screen, player):
        width, height = self.surface.get_size()
        x = screen.get_width() - MINIMAP_MARGIN - width - 2*MINIMAP_PADDING
        y = MINIMAP_MARGIN
        pygame.draw.rect(screen, (13, 16, 23),
                         (x, y, width+2*MINIMAP_PADDING, height+2*MINIMAP_PADDING))
        pygame.draw.rect(screen, (93, 76, 116),
                         (x, y, width+2*MINIMAP_PADDING, height+2*MINIMAP_PADDING), 2)
        origin_x, origin_y = x+MINIMAP_PADDING, y+MINIMAP_PADDING
        screen.blit(self.surface, (origin_x, origin_y))
        px = origin_x + player.x / TILESIZE * MINIMAP_CELL_SIZE
        py = origin_y + player.y / TILESIZE * MINIMAP_CELL_SIZE
        angle = player.rotationAngle
        points = [(px+math.cos(angle)*5, py+math.sin(angle)*5),
                  (px+math.cos(angle+2.4)*4, py+math.sin(angle+2.4)*4),
                  (px+math.cos(angle-2.4)*4, py+math.sin(angle-2.4)*4)]
        pygame.draw.polygon(screen, (110, 255, 170), points)
