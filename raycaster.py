import pygame, math
from settings import *
from ray import Ray
from pathlib import Path

class RayCaster:
    def __init__(self, player, map):
        assets_path = Path(__file__).parent / "assets"
        # Carrega apenas os materiais presentes na fase atual.
        wall_ids = {value for row in map.grid for value in row if value != 0}
        self.wall_textures = {
            wall_id: pygame.image.load(str(assets_path / WALL_TEXTURES[wall_id])).convert()
            for wall_id in wall_ids
        }
        self.rays = []
        self.player = player
        self.map = map
        self.atualizar_iluminacao(0.0)

    def atualizar_iluminacao(self, proximidade):
        # Mantem LIGHT_LEVEL como base e varia somente o valor desta partida.
        proximidade = max(0.0, min(1.0, proximidade))
        self.light_factor = 1.0 - (1.0 - ENEMY_LIGHT_MIN_FACTOR) * proximidade
        self.light_level = LIGHT_LEVEL * self.light_factor

    def calcular_brilho(self, distancia):
        # Reduz tambem o piso e o teto de brilho: o efeito aparece perto e longe.
        return max(0.15 * self.light_factor,
                   min(self.light_factor,
                       self.light_level / max(distancia, 0.0001)))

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
            brightness = self.calcular_brilho(distance)
            if not ray.hit_vertical:
                brightness *= 0.75
            shade = round(255 * brightness)
            column.fill((shade, shade, shade), special_flags=pygame.BLEND_RGB_MULT)

            screen.blit(column, (i * RES, visible_top))
    
    def render_sprites(self, screen, itens):
        
        projection_distance = 0.5 * WINDOW_WIDTH / math.tan(0.5 * FOV)

        # Obtém o tempo transcorrido em segundos
        tempo = pygame.time.get_ticks() / 1000

        # Calcula o ângulo da rotação da moeda
        angulo_moeda = tempo * math.pi

        # Calcula a largura aparente durante a rotação
        fator_rotacao = max(0.12, abs(math.cos(angulo_moeda)))

        # Ordena do mais longe para o mais perto
        itens_ordenados = sorted(
            itens,
            key=lambda item: math.hypot(
                item.x - self.player.x,
                item.y - self.player.y
            ),
            reverse=True
        )
        for item in itens_ordenados:
            dx = item.x - self.player.x
            dy = item.y - self.player.y
            dist = math.hypot(dx, dy)

            # calcula o ângulo do item em relação à direção que o jogador olha
            sprite_angle = math.atan2(dy, dx)
            delta_angle =  sprite_angle - self.player.rotationAngle

            # normaliza o ângulo para ficar sempre em modulo de pi(-pi até +pi)
            delta_angle = (delta_angle + math.pi) % (2 * math.pi) - math.pi

            # se estiver muito fora do campo de visão, não precisa densenhar
            if abs(delta_angle) > FOV / 2+ 0.4:
                continue

            # distancia perpendicular (evita efeito fisheye, igual nas paredes)
            perp_dist = dist * math.cos(delta_angle)
            if perp_dist <= 0.1:
                continue

            # calcula a posição X e o tamnho do item na tela
            screen_x = ((delta_angle + FOV / 2) / FOV) * WINDOW_WIDTH
            proj_wall_h = (WALL_HEIGHT / perp_dist) * projection_distance
            sprite_h = max(1, int(proj_wall_h * item.altura_escala))

            # evita travamento se o sprite ficar gigante muito colado na câmera
            if sprite_h > WINDOW_HEIGHT * 3:
                continue

            orig_w, orig_h = item.sprite.get_size()
            sprite_w = max(1, int(sprite_h * (orig_w / orig_h)))
            # Simula a rotação apenas dos sprites das moedas
            if item.tipo == "moeda":
                sprite_w = max(1, int(sprite_w * fator_rotacao))
            left_x = int(screen_x - sprite_w / 2)
            top_y = int((WINDOW_HEIGHT - sprite_h) / 2)

            # redimensiona e aplica a mesma atenuação de luz das paredes
            scaled = pygame.transform.scale(item.sprite, (sprite_w, sprite_h))
            brightness = self.calcular_brilho(perp_dist)
            shade = round(255* brightness)
            scaled.fill((shade, shade, shade), special_flags=pygame.BLEND_RGB_MULT) 

            # Desenha em fatias, respeitando a oclusão pelas paredes
            start_ray = max(0, left_x // RES)
            end_ray = min(NUM_RAYS - 1, (left_x + sprite_w - 1) // RES)

            for ray_idx in range(start_ray, end_ray + 1):

                # Verifica se o objeto está à frente da parede
                if perp_dist < self.rays[ray_idx].distance:

                    # Calcula a região de interseção entre o raio e o sprite
                    inicio = max(ray_idx * RES, left_x)
                    fim = min((ray_idx + 1) * RES, left_x + sprite_w)

                    # Calcula a largura da fatia visível
                    slice_w = fim - inicio

                    if slice_w > 0:
                        slice_x = inicio - left_x

                        fatia = scaled.subsurface(
                            (slice_x, 0, slice_w, sprite_h)
                        )

                        screen.blit(fatia, (inicio, top_y))