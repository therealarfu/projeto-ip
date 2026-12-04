import pygame
from settings import *
from map import Map
from player import Player
from raycaster import RayCaster
import hud 

player = Player((COLS // 2 + 0.5) * TILESIZE, (ROWS // 2 + 0.5) * TILESIZE)
map = Map()
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
clock = pygame.time.Clock()
raycaster = RayCaster(player, map)

while True:
    dt = clock.tick(FPS) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

    player.update(dt, map)
    raycaster.castAllRays()

    screen.fill((0, 0, 0))
    raycaster.render(screen)
    raycaster.render(screen)
    hud.desenhar_hud(screen, hud.pegou, hud.coloridos, hud.silhuetas, hud.moedas)
    pygame.display.update()
    pygame.display.update()