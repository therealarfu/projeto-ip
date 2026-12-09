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
        # Carrega a imagem do monstro preservando a transparência
        self.image = pygame.image.load("monstro_cad.png").convert_alpha()
        # Obtém as dimensões originais da imagem
        self.image_width = self.image.get_width()
        self.image_height = self.image.get_height()
        # Calcula a proporção entre largura e altura
        self.aspect_ratio = self.image_width / self.image_height

    def render(self, screen, x, y, image=None, altura_escala=1.0):

        # Utiliza a imagem do monstro quando nenhuma imagem é informada
        if image is None:
            image = self.image

        # Obtém as dimensões do sprite que será renderizado
        image_width = image.get_width()
        image_height = image.get_height()

        # Calcula a proporção original do sprite
        aspect_ratio = image_width / image_height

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
        # Calcula a altura projetada considerando a escala da entidade
        sprite_height = int(
            TILESIZE * altura_escala / depth * self.projection_distance
        )
        # Preserva a proporção da imagem recebida
        sprite_width = int(sprite_height * aspect_ratio)
        # Evita renderizar imagens com dimensões inválidas
        if sprite_width < 1 or sprite_height < 1:
            return
        # Posicao do retangulo
        left = int(screen_x - sprite_width / 2)
        top = int(
            WINDOW_HEIGHT / 2 - sprite_height / 2
        )
        # Calcula os limites da parte visível do sprite
        visible_left = max(0, left)
        visible_right = min(WINDOW_WIDTH, left + sprite_width)
        visible_top = max(0, top)
        visible_bottom = min(WINDOW_HEIGHT, top + sprite_height)
        # Ignora sprites completamente fora da tela
        if visible_left >= visible_right or visible_top >= visible_bottom:
            return
        # Calcula as coordenadas do recorte na imagem recebida
        source_left = int(
            (visible_left - left) * image_width / sprite_width
        )
        source_right = math.ceil(
            (visible_right - left) * image_width / sprite_width
        )
        source_top = int(
            (visible_top - top) * image_height / sprite_height
        )
        source_bottom = math.ceil(
            (visible_bottom - top) * image_height / sprite_height
        )
        # Recorta somente a região necessária da imagem recebida
        cropped_image = image.subsurface(
            (
                source_left,
                source_top,
                source_right - source_left,
                source_bottom - source_top
            )
        )
        # Redimensiona somente a região visível na tela
        scaled_image = pygame.transform.scale(
            cropped_image,
            (
                visible_right - visible_left,
                visible_bottom - visible_top
            )
        )

        # Acompanha a reducao de luz do cenario sem alterar o sprite original.
        shade = round(255 * self.raycaster.light_factor)
        scaled_image.fill((shade, shade, shade), special_flags=pygame.BLEND_RGB_MULT)

        # Acompanha a reducao de luz do cenario sem alterar o sprite original.
        shade = round(255 * self.raycaster.light_factor)
        scaled_image.fill((shade, shade, shade), special_flags=pygame.BLEND_RGB_MULT)

        # Percorre as colunas visíveis do sprite
        for x in range(visible_left, visible_right):

            # Identifica o raio correspondente à coluna
            ray_index = x // RES

            if 0 <= ray_index < len(self.raycaster.rays):

                # Obtém a profundidade da parede
                wall_depth = self.raycaster.rays[ray_index].distance

                # Desenha somente se o sprite estiver à frente da parede
                if depth < wall_depth:
                    screen.blit(
                        scaled_image,
                        (x, visible_top),
                        (
                            x - visible_left,
                            0,
                            1,
                            scaled_image.get_height()
                        )
                    )