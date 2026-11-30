import pygame
from monster import Monster
from player import Player
from map import Map
from settings import *

pygame.init()

screen = pygame.display.set_mode((COLS * TILESIZE, ROWS * TILESIZE))
pygame.display.set_caption("Teste de movimentação do monstro")

clock = pygame.time.Clock()

mapa = Map()
player = Player(112, 48)
monstro = Monster(48, 208)

running = True

while running:
    dt = clock.tick(FPS) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    player.update(dt, mapa)
    monstro.movimentar(player, mapa, TILESIZE, dt)

    screen.fill((0, 0, 0))
    mapa.render(screen)
    player.render(screen)

    pygame.draw.circle(
        screen,
        (150, 0, 255),
        (int(monstro.x), int(monstro.y)),
        6
    )

    pygame.display.flip()

pygame.quit()