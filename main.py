import pygame
from settings import *
from map import Map
from player import Player
from raycaster import RayCaster
import hud 
from sprite_renderer import SpriteRenderer
from monster import Monster

# Inicializa o mapa, a janela e o relógio do jogo
map = Map()
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Colete e corra: Não é trivial")
clock = pygame.time.Clock()

# Define o menu como estado inicial do jogo
hud.estado = "menu"

# Cria as entidades e os renderizadores de uma nova partida
def criar_partida():
    # Posiciona o jogador no centro do mapa
    player = Player(
        (COLS // 2 + 0.5) * TILESIZE,
        (ROWS // 2 + 0.5) * TILESIZE
    )

    # Posicao provisoria do monstro, proxima ao jogador
    monstro = Monster(
        player.x + 2 * TILESIZE,
        player.y + 2 * TILESIZE
    )

    # Vincula os renderizadores ao novo jogador
    raycaster = RayCaster(player, map)
    sprite_renderer = SpriteRenderer(player, raycaster)

    # Retorna os componentes da nova partida
    return player, monstro, raycaster, sprite_renderer

# Inicializa os componentes do jogo
player, monstro, raycaster, sprite_renderer = criar_partida()

while hud.rodando:
    dt = clock.tick(FPS) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
        if event.type == pygame.KEYDOWN:
            if hud.estado == "menu":
                hud.teclas_menu(event)
    if hud.estado == "jogando":
        player.update(dt, map)
        monstro.movimentar(player, map, TILESIZE, dt)
        if monstro.capturou_player(player):
            hud.estado = "derrota"
            print("Jogador capturado!")
    if hud.estado == "menu":
        hud.desenhar_menu(screen, hud.opcao)

    else:
        raycaster.castAllRays()
        screen.fill((0, 0, 0))
        raycaster.render(screen)
        sprite_renderer.render(screen, monstro.x, monstro.y)
        hud.desenhar_hud(
            screen, hud.pegou, hud.coloridos,
            hud.silhuetas, hud.moedas
        )
        hud.desenhar_telas(screen, hud.estado, hud.fase)

    pygame.display.update()

pygame.quit()