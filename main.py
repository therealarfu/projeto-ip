import pygame
from settings import *
from map import Map
from player import Player
from raycaster import RayCaster
from collectibles import Collectible, CollectibleManager
import hud


def criar_sprite_simples(cor, tamanho=32):
    surf = pygame.Surface((tamanho, tamanho), pygame.SRCALPHA)
    pygame.draw.circle(surf, cor, (tamanho // 2, tamanho // 2), tamanho // 3)
    return surf


player = Player((COLS // 2 + 0.5) * TILESIZE, (ROWS // 2 + 0.5) * TILESIZE)
map = Map()
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
clock = pygame.time.Clock()
raycaster = RayCaster(player, map)

# Garante que o HUD reconheça a partida ativa para liberar a tela de fase concluída
hud.estado = "jogando"

# Sprites provisórios para moeda e stamina
sprite_moeda = criar_sprite_simples(hud.DOURADO)
sprite_stamina = criar_sprite_simples((80, 255, 180))

# Itens posicionados em células livres (0) próximas ao centro (25, 25)
lista_itens = [
    Collectible(col=26, row=26, tipo="AND", sprite=hud.coloridos[0], hud_index=0),
    Collectible(col=28, row=25, tipo="OR",  sprite=hud.coloridos[1], hud_index=1),
    Collectible(col=22, row=25, tipo="NOT", sprite=hud.coloridos[2], hud_index=2),
    Collectible(col=25, row=22, tipo="moeda", sprite=sprite_moeda, valor=1),
    Collectible(col=25, row=28, tipo="stamina", sprite=sprite_stamina),
]
coletaveis = CollectibleManager(map, lista_itens)

while True:
    dt = clock.tick(FPS) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

    player.update(dt, map)
    coletaveis.update(player, hud)
    hud.conferir_fim_de_fase()
    raycaster.castAllRays()

    screen.fill((0, 0, 0))
    raycaster.render(screen)
    raycaster.render_sprites(screen, coletaveis.ativos())
    hud.desenhar_hud(screen, hud.pegou, hud.coloridos, hud.silhuetas, hud.moedas)
    hud.desenhar_telas(screen, hud.estado, hud.fase)
    pygame.display.update()