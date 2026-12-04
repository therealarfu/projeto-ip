import pygame
from monster import Monster
from player import Player
from map import Map
from settings import *

pygame.init()

screen = pygame.display.set_mode((COLS * TILESIZE, ROWS * TILESIZE))
pygame.display.set_caption("Teste de captura do jogador")

clock = pygame.time.Clock()
fonte = pygame.font.Font(None, 64)
fonte_menor = pygame.font.Font(None, 24)

mapa = Map()
player = Player(112, 48)
monstro = Monster(48, 208)

running = True
derrota = False

while running:
    dt = clock.tick(FPS) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Reinicia o teste ao pressionar R
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and derrota:
                player = Player(112, 48)
                monstro = Monster(48, 208)
                derrota = False

    if not derrota:
        player.update(dt, mapa)
        monstro.movimentar(player, mapa, TILESIZE, dt)

        # Verifica se o monstro capturou o jogador
        derrota = monstro.capturou_player(player)

    if derrota:
        # Exibe a tela de derrota
        screen.fill((180, 0, 0))

        texto = fonte.render("DERROTA", True, (255, 255, 255))
        texto_rect = texto.get_rect(center=screen.get_rect().center)
        screen.blit(texto, texto_rect)

        reiniciar = fonte_menor.render(
            "Pressione R para reiniciar", True, (255, 255, 255)
        )
        reiniciar_rect = reiniciar.get_rect(
            center=(screen.get_width() // 2, screen.get_height() // 2 + 50)
        )
        screen.blit(reiniciar, reiniciar_rect)

    else:
        screen.fill((0, 0, 0))
        mapa.render(screen)
        player.render(screen)

        pygame.draw.circle(
            screen,
            (150, 0, 255),
            (int(monstro.x), int(monstro.y)),
            monstro.radius
        )

    pygame.display.flip()

pygame.quit()