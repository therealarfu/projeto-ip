import pygame, math
from settings import *
from ray import Ray
from pathlib import Path

class RayCaster:
    def __init__(self, player, map):
        assets_path = Path(__file__).parent / "assets"
        self.wall_textures = {
            wall_id: pygame.image.load(str(assets_path / filename)).convert()
            for wall_id, filename in WALL_TEXTURES.items()
        }
        self.rays = []
        self.player = player
        self.map = map

    def castAllRays(self):
        self.rays = []
        rayAngle = self.player.rotationAngle - FOV / 2
        da = FOV / (NUM_RAYS - 1)
        for i in range(NUM_RAYS):
            ray = Ray(rayAngle, self.player, self.map)
            ray.cast()
            self.rays.append(ray)
            rayAngle += da

    def render(self, screen):

        projection_distance = (
            0.5 * WINDOW_WIDTH / math.tan(0.5 * FOV)
        )

        for i, ray in enumerate(self.rays):
            texture = self.wall_textures[ray.wall_type]
            texture_width, texture_height = texture.get_size()
            distance = max(ray.distance, 0.0001)

            wall_height = max(
                1,
                int((WALL_HEIGHT / distance) * projection_distance)
            )

            if ray.hit_vertical:
                hit_position = ray.wall_hit_y
            else:
                hit_position = ray.wall_hit_x

            u = (hit_position % TILESIZE) / TILESIZE
            texture_x = min(int(u * texture_width), texture_width - 1)

            # Limita o desenho ao trecho da parede visivel na janela.
            screen_y = (WINDOW_HEIGHT - wall_height) // 2
            visible_top = max(0, screen_y)
            visible_bottom = min(WINDOW_HEIGHT, screen_y + wall_height)
            visible_height = visible_bottom - visible_top
            if visible_height <= 0:
                continue

            # Converte o intervalo visivel da tela para linhas da textura.
            texture_top = int(
                (visible_top - screen_y) * texture_height / wall_height
            )
            texture_bottom = min(
                texture_height,
                math.ceil(
                    (visible_bottom - screen_y) * texture_height / wall_height
                )
            )
            texture_top = min(texture_top, texture_height - 1)
            texture_bottom = max(texture_top + 1, texture_bottom)

            column = texture.subsurface(
                (texture_x, texture_top, 1, texture_bottom - texture_top)
            )
            column = pygame.transform.scale(column, (RES, visible_height))

            # A luz diminui com a distancia; mantem um pouco de luz ambiente.
            brightness = max(0.15, min(1.0, LIGHT_LEVEL / distance))
            if not ray.hit_vertical:
                brightness *= 0.75
            shade = round(255 * brightness)
            column.fill((shade, shade, shade), special_flags=pygame.BLEND_RGB_MULT)

            screen.blit(column, (i * RES, visible_top))
