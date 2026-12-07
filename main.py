import pygame
from settings import *
from map import Map
from player import Player
from raycaster import RayCaster
from collectibles import Collectible, CollectibleManager
from sprite_renderer import SpriteRenderer
from monster import Monster
import hud

# Cria imagens provisórias para moedas e outros coletáveis
def criar_sprite_simples(cor, tamanho=32):
    surf = pygame.Surface((tamanho, tamanho), pygame.SRCALPHA)
    pygame.draw.circle(surf, cor, (tamanho // 2, tamanho // 2), tamanho // 3)
    return surf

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
        # Cria os sprites provisórios de moeda e stamina
    sprite_moeda = criar_sprite_simples(hud.DOURADO)
    sprite_stamina = criar_sprite_simples((80, 255, 180))

    # Obtém os nomes dos objetos da fase atual
    arquivos = hud.ARQUIVOS_POR_FASE[hud.fase]

    # Posiciona os coletáveis no labirinto
    lista_itens = [
        Collectible(col=26, row=26, tipo=arquivos[0][:-4],
                    sprite=hud.coloridos[0], hud_index=0),

        Collectible(col=28, row=25, tipo=arquivos[1][:-4],
                    sprite=hud.coloridos[1], hud_index=1),

        Collectible(col=22, row=25, tipo=arquivos[2][:-4],
                    sprite=hud.coloridos[2], hud_index=2),

        Collectible(col=25, row=22, tipo="moeda",
                    sprite=sprite_moeda, valor=1),

        Collectible(col=25, row=28, tipo="stamina",
                    sprite=sprite_stamina),
    ]

    # Inicializa o gerenciador de coletáveis
    coletaveis = CollectibleManager(map, lista_itens)

    sprite_renderer = SpriteRenderer(player, raycaster)

    # Retorna todos os componentes da nova partida
    return player, monstro, raycaster, sprite_renderer, coletaveis

# Inicializa as entidades, os renderizadores e os coletáveis
player, monstro, raycaster, sprite_renderer, coletaveis = criar_partida()

while hud.rodando:
    dt = clock.tick(FPS) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
    # Processa os comandos do teclado conforme o estado do jogo
        if event.type == pygame.KEYDOWN:
            # Controla as opções do menu inicial
            if hud.estado == "menu":
                hud.teclas_menu(event)
            # Permite retornar ao menu após a derrota
            elif hud.estado == "derrota":
                if event.key == pygame.K_RETURN:
                    # Reinicia os dados do HUD e o estado do jogo
                    hud.reiniciar_jogo()
                    # Recria as entidades, os renderizadores e os coletáveis
                    player, monstro, raycaster, sprite_renderer, coletaveis = criar_partida()
    # Atualiza as entidades somente durante a partida
    if hud.estado == "jogando":
        # Movimenta o jogador e o monstro
        player.update(dt, map)
        monstro.movimentar(player, map, TILESIZE, dt)
        # Verifica se o monstro capturou o jogador
        if monstro.capturou_player(player):
            hud.estado = "derrota"
            print("Jogador capturado!")
        else:
            # Verifica a proximidade e a coleta dos objetos
            coletaveis.update(player, hud)
    if hud.estado == "menu":
        hud.desenhar_menu(screen, hud.opcao)
    else:
        # Calcula os raios e renderiza o cenário
        raycaster.castAllRays()
        screen.fill((0, 0, 0))
        raycaster.render(screen)

        # Renderiza os coletáveis que ainda não foram recolhidos
        raycaster.render_sprites(screen, coletaveis.ativos())

        # Renderiza o monstro
        sprite_renderer.render(screen, monstro.x, monstro.y)
        hud.desenhar_hud(
            screen, hud.pegou, hud.coloridos,
            hud.silhuetas, hud.moedas
        )
        hud.desenhar_telas(screen, hud.estado, hud.fase)
    pygame.display.update()
pygame.quit()
