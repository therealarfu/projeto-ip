import pygame
from collections import Counter
from minimap import Minimap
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
        original = MAPAS[fase % len(MAPAS)]
        palette = PHASE_WALL_PALETTES[fase % len(PHASE_WALL_PALETTES)]
        if fase % len(MAPAS) == 0:
            # Materiais principais; antigas decoracoes herdam a parede local.
            bases = {1: 17, 2: 2, 3: 3, 4: 18, 5: 17, 6: 19, 7: 17, 10: 18}
            self.grid = []
            for y, row in enumerate(original):
                converted = []
                for x, value in enumerate(row):
                    if value == 0:
                        converted.append(0)
                        continue
                    source = value
                    if source not in bases:
                        for radius in range(1, 5):
                            neighbors = Counter(
                                original[ny][nx]
                                for ny in range(max(0, y-radius), min(len(original), y+radius+1))
                                for nx in range(max(0, x-radius), min(len(row), x+radius+1))
                                if original[ny][nx] in bases
                            )
                            if neighbors:
                                source = neighbors.most_common(1)[0][0]
                                break
                    converted.append(bases.get(source, 17))
                self.grid.append(converted)
        elif fase % len(MAPAS) == 1:
            # Laboratorio: quase tudo e 0126; poucas decoracoes localizadas.
            self.grid = [[13 if value else 0 for value in row] for row in original]
            exposed = [(y, x) for y in range(1, len(original)-1)
                       for x in range(1, len(original[y])-1)
                       if original[y][x] and any(original[ny][nx] == 0
                           for ny, nx in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)))]
            used = set()
            for cy, cx, material in [(7,10,14),(7,38,16),(16,24,15),
                                     (25,40,14),(33,12,16),(42,34,15)]:
                choices = [p for p in exposed if p not in used]
                if choices:
                    y, x = min(choices, key=lambda p: abs(p[0]-cy)+abs(p[1]-cx))
                    self.grid[y][x] = material
                    used.add((y,x))
        else:
            materials = sorted({value for row in original for value in row if value != 0})
            replacements = {value: palette[i % len(palette)]
                            for i, value in enumerate(materials)}
            self.grid = [[replacements[value] if value else 0
                          for value in row] for row in original]

        if len(self.grid) != ROWS:
            raise ValueError("Map is broken")
        for i in range(ROWS):
            if len(self.grid[i]) != COLS:
                raise ValueError("Map is broken")

        # Nova partida/fase inicia com o mapa oculto.
        self.minimapa = Minimap(self)

    def __str__(self):
        return str(self.grid)

    def __getitem__(self, key):
        i, j = key
        return self.grid[i][j]

    def wall_type_at(self, x, y):
        if not (0 <= x < COLS * TILESIZE and 0 <= y < ROWS * TILESIZE):
            return PHASE_WALL_PALETTES[self.fase_atual % len(PHASE_WALL_PALETTES)][0]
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