
import pygame
import math
from settings import *


class SpriteRenderer:
    def __init__(self, player,raycaster):
        self.player = player
        self.raycaster = raycaster
        self.projection_distance = (
            0.5 * WINDOW_WIDTH / math.tan(0.5 * FOV)
        )

    def render(self, screen, x, y):

        # Posicao relativa ao jogador
        dx = x - self.player.x
        dy = y - self.player.y

        # Profundidade e deslocamento lateral
        angle = self.player.rotationAngle

        depth = (
            dx * math.cos(angle)
            + dy * math.sin(angle)
        )

        lateral = (
            -dx * math.sin(angle)
            + dy * math.cos(angle)
        )

        # Ignora objetos atras do jogador
        # ou muito proximos da camera
        if depth <= 1:
            return

        # Posicao horizontal na tela
        screen_x = (
            WINDOW_WIDTH / 2
            + lateral / depth * self.projection_distance
        )

        # Dimensoes do sprite
        sprite_height = int(
            TILESIZE / depth * self.projection_distance
        )

        sprite_width = sprite_height // 2

        if sprite_width < 1:
            return

        # Posicao do retangulo
        left = int(screen_x - sprite_width / 2)
        top = int(
            WINDOW_HEIGHT / 2 - sprite_height / 2
        )

        # Ignora objetos completamente fora da tela
        if left + sprite_width <= 0:
            return

        if left >= WINDOW_WIDTH:
            return

        # Limites visiveis do sprite
        start_x = max(0, left)
        end_x = min(WINDOW_WIDTH, left + sprite_width)

        # Desenha o sprite em faixas verticais
        for x in range(start_x, end_x):

            ray_index = x // RES

            if ray_index < len(self.raycaster.rays):

                wall_depth = self.raycaster.rays[ray_index].distance

                # Desenha apenas se estiver na frente da parede
                if depth < wall_depth:

                    pygame.draw.line(
                        screen,
                        (200, 30, 50),
                        (x, top),
                        (x, top + sprite_height - 1)
                    )