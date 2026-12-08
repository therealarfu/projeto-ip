import pygame
from settings import *
from map import Map
from player import Player
from raycaster import RayCaster
from itens.gerador import criar_coletaveis_fase
import hud


player = Player((COLS // 2 + 0.5) * TILESIZE, (ROWS // 2 + 0.5) * TILESIZE)
map = Map()
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
clock = pygame.time.Clock()
raycaster = RayCaster(player, map)

# Garante que o HUD reconheça a partida ativa para liberar a tela de fase concluída
hud.estado = "jogando"

coletaveis = criar_coletaveis_fase(map, hud)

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