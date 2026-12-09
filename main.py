import ctypes
try:
    ctypes.windll.user32.SetProcessDPIAware()
except Exception:
    pass

import pygame
from settings import *
from map import Map
from player import Player
from raycaster import RayCaster
from sprite_renderer import SpriteRenderer
from monster import Monster, sortear_spawn_monstro
from itens.gerador import criar_coletaveis_fase
import hud
from audio_manager import AudioManager
from gamepad import Gamepad

# Inicializa o mapa, a janela e o relógio do jogo
map = Map()
screen = pygame.display.set_mode(
    (WINDOW_WIDTH, WINDOW_HEIGHT),
    pygame.SCALED | pygame.FULLSCREEN
)
tela_cheia = True
pygame.display.set_caption("Colete e corra: Não é trivial")
clock = pygame.time.Clock()

# Define o menu como estado inicial do jogo
hud.estado = "menu"
audio = AudioManager()
audio.atualizar_estado(hud.estado)
controle = Gamepad()

# Cria as entidades e os renderizadores de uma nova partida
def criar_partida():
    # Carrega o mapa correspondente à fase atual
    map.carregar_fase(hud.fase)
    # Posiciona o jogador no centro do mapa
    player = Player(
        (COLS // 2 + 0.5) * TILESIZE,
        (ROWS // 2 + 0.5) * TILESIZE
    )

    # Sorteia um ponto distante com caminho ate o jogador.
    monstro = Monster(*sortear_spawn_monstro(map, player))

    # Vincula os renderizadores ao novo jogador
    raycaster = RayCaster(player, map)

    # Cria os coletáveis sorteados no mapa
    coletaveis = criar_coletaveis_fase(map, hud)

    sprite_renderer = SpriteRenderer(player, raycaster)

    # Retorna todos os componentes da nova partida
    return player, monstro, raycaster, sprite_renderer, coletaveis

# Inicializa as entidades, os renderizadores e os coletáveis
player, monstro, raycaster, sprite_renderer, coletaveis = criar_partida()

# Captura o mouse so na partida; ESC libera, clique recaptura.
mouse_capturado = False
mouse_livre = False
janela_ativa = True

def configurar_mouse(capturar):
    global mouse_capturado
    if capturar != mouse_capturado:
        pygame.event.set_grab(capturar)
        pygame.mouse.set_visible(not capturar)
        pygame.mouse.get_rel()  # Descarta movimento acumulado nos menus.
        mouse_capturado = capturar

while hud.rodando or audio.menu_ocupado():
    dt = clock.tick(FPS) / 1000
    eventos = pygame.event.get()
    for event in eventos:
        controle.handle_event(event)
    entrada_controle = controle.read()
    eventos += controle.menu_events(
        entrada_controle, enabled=(hud.estado != "jogando" and janela_ativa)
    )
    for event in eventos:
        if event.type == pygame.QUIT:
            controle.close()
            audio.fechar()
            pygame.quit()
            exit()

        if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
            if not getattr(event, "repeat", False):
                tela_cheia = not tela_cheia
                # SCALED amplia a imagem preservando a resolucao logica do jogo.
                flags = pygame.FULLSCREEN | pygame.SCALED if tela_cheia else 0
                screen = pygame.display.set_mode(
                    (WINDOW_WIDTH, WINDOW_HEIGHT),
                    flags
                )
                pygame.event.set_grab(mouse_capturado)
                pygame.mouse.set_visible(not mouse_capturado)
                pygame.mouse.get_rel()
            continue

        if event.type == pygame.WINDOWFOCUSLOST:
            janela_ativa = False
        elif event.type == pygame.WINDOWFOCUSGAINED:
            janela_ativa = True
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if hud.estado == "jogando":
                mouse_livre = True
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if hud.estado == "jogando":
                mouse_livre = False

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

    if hud.estado != "jogando":
        mouse_livre = False
    configurar_mouse(hud.estado == "jogando" and janela_ativa and not mouse_livre)
    mouse_dx = pygame.mouse.get_rel()[0] if mouse_capturado else 0

    # Atualiza as entidades somente durante a partida
    if hud.estado == "jogando":
        # Movimenta o jogador e o monstro
        player.update(dt, map, mouse_dx=mouse_dx, controls_enabled=janela_ativa, gamepad=entrada_controle)
        monstro.atualizar_velocidade(player.moveSpeed, sum(hud.pegou))
        monstro.movimentar(player, map, TILESIZE, dt)
        # Verifica se o monstro capturou o jogador
        if monstro.capturou_player(player):
            hud.estado = "derrota"
            print("Jogador capturado!")
        else:
            # Verifica a proximidade e a coleta dos objetos
            coletados = coletaveis.update(player, hud)
            audio.tocar_coletas(coletados)
            monstro.atualizar_velocidade(player.moveSpeed, sum(hud.pegou))
            # Verifica se todos os objetos obrigatórios foram coletados
            hud.conferir_fim_de_fase()
            # Esta transicao ocorre uma unica vez, ao coletar o terceiro item.
            if hud.estado in ("fase_concluida", "vitoria"):
                audio.tocar_resultado(
                    hud.moedas, ultima_fase=(hud.fase == len(hud.FASES) - 1)
                )

    if hud.estado != "jogando":
        configurar_mouse(False)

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
        hud.desenhar_stamina(screen, player.stamina)
        hud.desenhar_telas(screen, hud.estado, hud.fase)
    pygame.display.update()

configurar_mouse(False)
controle.close()
audio.fechar()
pygame.quit()