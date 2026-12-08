import pygame
from settings import *
from map import Map
from player import Player
from raycaster import RayCaster
from sprite_renderer import SpriteRenderer
from monster import Monster
from itens.gerador import criar_coletaveis_fase
import hud
from audio_manager import AudioManager

# Inicializa o mapa, a janela e o relógio do jogo
map = Map()
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Colete e corra: Não é trivial")
clock = pygame.time.Clock()

# Define o menu como estado inicial do jogo
hud.estado = "menu"
audio = AudioManager()
audio.atualizar_estado(hud.estado)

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

    # Cria os coletáveis sorteados no mapa
    coletaveis = criar_coletaveis_fase(map, hud)

    sprite_renderer = SpriteRenderer(player, raycaster)

    # Retorna todos os componentes da nova partida
    return player, monstro, raycaster, sprite_renderer, coletaveis

# Inicializa as entidades, os renderizadores e os coletáveis
player, monstro, raycaster, sprite_renderer, coletaveis = criar_partida()

while hud.rodando or audio.menu_ocupado():
    dt = clock.tick(FPS) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            audio.fechar()
            pygame.quit()
            exit()

        # Processa os comandos do teclado conforme o estado do jogo
        if event.type == pygame.KEYDOWN:
            # Controla as opções do menu inicial
            if hud.estado == "menu":
                if hud.rodando:
                    opcao_anterior = hud.opcao
                    if event.key == pygame.K_RETURN:
                        audio.tocar_menu(confirmar=True)
                    hud.teclas_menu(event)
                    if hud.opcao != opcao_anterior:
                        audio.tocar_menu()
            # Passa as falas do diálogo de introdução da fase
            elif hud.estado == "dialogo":
                if event.key == pygame.K_RETURN:
                    audio.tocar_menu(confirmar=True)
                hud.teclas_dialogo(event)
            # Avança para a próxima fase, passando pelo diálogo dela
            elif hud.estado == "fase_concluida":
                if event.key == pygame.K_RETURN:
                    hud.teclas_telas(event)
                    # Recria a partida com os coletáveis da nova fase
                    player, monstro, raycaster, sprite_renderer, coletaveis = criar_partida()
            # Controla o retorno ao menu após derrota ou vitória
            elif hud.estado in ("derrota", "vitoria"):
                if event.key == pygame.K_RETURN:
                    # Reinicia os indicadores e retorna ao menu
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
            coletados = coletaveis.update(player, hud)
            audio.tocar_coletas(coletados)
            # Verifica se todos os objetos obrigatórios foram coletados
            hud.conferir_fim_de_fase()
            # Esta transicao ocorre uma unica vez, ao coletar o terceiro item.
            if hud.estado in ("fase_concluida", "vitoria"):
                audio.tocar_resultado(
                    hud.moedas, ultima_fase=(hud.fase == len(hud.FASES) - 1)
                )

    # Sincroniza tambem transicoes causadas por captura ou ultima coleta.
    audio.atualizar_estado(hud.estado)
    audio.atualizar_proximidade(player, monstro, dt)
    raycaster.atualizar_iluminacao(audio.proximidade)

    if hud.estado == "menu":
        hud.desenhar_menu(screen, hud.opcao)
    elif hud.estado == "dialogo":
        hud.desenhar_dialogo(screen, hud.fase, hud.fala)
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

audio.fechar()
pygame.quit()