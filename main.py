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
from monster2 import Monster2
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
pygame.display.set_caption("Escape CIn Puder: Não é trivial")
clock = pygame.time.Clock()

# Define o menu como estado inicial do jogo
hud.estado = "menu"
audio = AudioManager()
audio.atualizar_estado(hud.estado, hud.fase)
controle = Gamepad()

# Cria as entidades e os renderizadores de uma nova partida
def criar_partida(qtd_moedas=MOEDAS_POR_FASE):
    # Carrega o mapa correspondente à fase atual
    map.carregar_fase(hud.fase)
    # Posiciona o jogador no centro do mapa
    player = Player(
        (COLS // 2 + 0.5) * TILESIZE,
        (ROWS // 2 + 0.5) * TILESIZE
    )
    # Lista dos monstros presentes na fase atual
    monstros = []
    # Cria o primeiro monstro, presente em todas as fases
    monstro1 = Monster(*sortear_spawn_monstro(map, player))
    monstros.append(monstro1)
    # Na fase IP, cria também o segundo monstro
    if hud.fase == 3:
        monstro2 = Monster2(
            *sortear_spawn_monstro(map, player, monstro1)
        )
        monstros.append(monstro2)
    # Vincula os renderizadores ao novo jogador
    raycaster = RayCaster(player, map)
    # Cria os coletáveis sorteados no mapa
    coletaveis = criar_coletaveis_fase(map, hud, qtd_moedas=qtd_moedas)
    # Carrega os sprites correspondentes à fase atual
    sprite_renderer = SpriteRenderer(player, raycaster, hud.fase)
    # Retorna todos os componentes da nova partida
    return player, monstros, raycaster, sprite_renderer, coletaveis

# Inicializa as entidades, os renderizadores e os coletáveis
player, monstros, raycaster, sprite_renderer, coletaveis = criar_partida()

# Controle da captura do mouse
mouse_capturado = False
janela_ativa = True
# Armazena a imagem do jogo no momento da pausa
tela_pausada = None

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
            # Evita alternâncias provocadas pela repetição da tecla
            if getattr(event, "repeat", False):
                continue
            # Pausa a partida
            if hud.estado == "jogando":
                # Guarda uma imagem do cenário atual
                tela_pausada = screen.copy()
                hud.estado = "pausa"
                hud.opcao_pausa = 0
                # Libera o mouse
                configurar_mouse(False)
                audio.tocar_menu(confirmar=True)
                continue
            # Retoma a partida
            elif hud.estado == "pausa":
                hud.estado = "jogando"
                tela_pausada = None
                audio.tocar_menu(confirmar=True)
                continue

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
            # Controla as opções do menu de pausa
            elif hud.estado == "pausa":
                opcao_anterior = hud.opcao_pausa
                escolha = hud.teclas_pausa(event)
                # Som de navegação
                if hud.opcao_pausa != opcao_anterior:
                    audio.tocar_menu()
                # Uma opção foi confirmada
                if escolha is not None:
                    audio.tocar_menu(confirmar=True)
                    # CONTINUAR
                    if escolha == 0:
                        hud.estado = "jogando"
                        tela_pausada = None
                    # VOLTAR AO MENU
                    elif escolha == 1:
                        hud.reiniciar_jogo()
                        tela_pausada = None
                        player, monstros, raycaster, sprite_renderer, coletaveis = criar_partida()
                    # SAIR DO JOGO
                    elif escolha == 2:
                        hud.rodando = False
            elif hud.estado == "dialogo":
                if event.key == pygame.K_RETURN:
                    audio.tocar_menu(confirmar=True)
                hud.teclas_dialogo(event)
            # Avança para a próxima fase, passando pelo diálogo dela
            elif hud.estado == "fase_concluida":
                if event.key == pygame.K_RETURN:
                    hud.teclas_telas(event)
                    # Recria a partida com os coletáveis da nova fase
                    player, monstros, raycaster, sprite_renderer, coletaveis = criar_partida()
            # Controla as opções da tela de derrota
            elif hud.estado == "derrota":
                opcao_anterior = hud.opcao_derrota
                escolha = hud.teclas_derrota(event)
                # Reproduz o som de navegação
                if hud.opcao_derrota != opcao_anterior:
                    audio.tocar_menu()
                # Recomeçar a fase atual
                if escolha == 0:
                    if hud.reiniciar_fase():
                        audio.tocar_menu(confirmar=True)
                        # Calcula as moedas ainda disponíveis na fase
                        moedas_restantes = MOEDAS_POR_FASE - hud.moedas
                        # Recria a fase com as moedas restantes
                        player, monstros, raycaster, sprite_renderer, coletaveis = criar_partida(
                            qtd_moedas=moedas_restantes
                        )
                # Voltar ao menu principal
                elif escolha == 1:
                    audio.tocar_menu(confirmar=True)
                    hud.reiniciar_jogo()
                    player, monstros, raycaster, sprite_renderer, coletaveis = criar_partida()
            # Controla o retorno ao menu após a vitória final
            elif hud.estado == "vitoria":
                if event.key == pygame.K_RETURN:
                    audio.tocar_menu(confirmar=True)
                    hud.reiniciar_jogo()
                    player, monstros, raycaster, sprite_renderer, coletaveis = criar_partida()

    configurar_mouse(hud.estado == "jogando" and janela_ativa)
    mouse_dx = pygame.mouse.get_rel()[0] if mouse_capturado else 0

    # Atualiza as entidades somente durante a partida
    if hud.estado == "jogando":
        # Movimenta o jogador e o monstro
        player.update(dt, map, mouse_dx=mouse_dx, controls_enabled=janela_ativa, gamepad=entrada_controle)
        map.minimapa.update(player)
        # Atualiza a velocidade de todos os monstros
        for monstro in monstros:
            monstro.atualizar_velocidade(
                player.moveSpeed, sum(hud.pegou)
            )
        # Movimenta os monstros da fase
        if len(monstros) == 1:
            monstros[0].movimentar(player, map, TILESIZE, dt)
        else:
            # Primeiro monstro: perseguição direta
            monstros[0].movimentar(
                player, map, TILESIZE, dt, monstros[1]
            )
            # Segundo monstro: antecipação e interceptação
            monstros[1].movimentar(
                player, map, TILESIZE, dt, monstros[0]
            )

        # Verifica se qualquer um dos monstros capturou o jogador
        if any(monstro.capturou_player(player) for monstro in monstros):
            hud.registrar_derrota()
            print("Jogador capturado!")
        else:
            # Guarda a quantidade de moedas antes da coleta
            moedas_anteriores = hud.moedas
            # Verifica a proximidade e a coleta dos objetos
            coletados = coletaveis.update(player, hud)
            # Calcula quantas moedas foram recolhidas neste frame
            novas_moedas = hud.moedas - moedas_anteriores
            # Acrescenta as novas moedas ao saldo acumulado
            hud.moedas_total += novas_moedas
            # Reproduz os sons das coletas
            audio.tocar_coletas(coletados)
            # Atualiza a velocidade após a coleta de objetos
            for monstro in monstros:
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
    audio.atualizar_estado(hud.estado, hud.fase)
    # Identifica o monstro mais próximo do jogador
    monstro_proximo = min(monstros,key=lambda m: ((m.x - player.x)**2 +(m.y - player.y)**2))

    # Atualiza a tensão sonora de acordo com o monstro mais próximo
    audio.atualizar_proximidade(player, monstro_proximo, dt)

    raycaster.atualizar_iluminacao(audio.proximidade)

    if hud.estado == "menu":
        hud.desenhar_menu(screen, hud.opcao)
    elif hud.estado == "dialogo":
        hud.desenhar_dialogo(screen, hud.fase, hud.fala)
    elif hud.estado == "pausa":
        # Exibe o cenário congelado
        screen.blit(tela_pausada, (0, 0))
        # Desenha o menu sobre o cenário
        hud.desenhar_pausa(screen)
    else:
        # Calcula os raios e renderiza o cenário
        raycaster.castAllRays()
        screen.fill((0, 0, 0))
        raycaster.render(screen)

        # Renderiza os coletáveis que ainda não foram recolhidos
        raycaster.render_sprites(screen, coletaveis.ativos())

        # Renderiza todos os monstros da fase
        sprite_renderer.render_monstros(screen, monstros)
        map.minimapa.draw(screen, player)
        hud.desenhar_hud(screen, hud.pegou, hud.coloridos,hud.silhuetas, hud.moedas_total)
        hud.desenhar_stamina(screen, player.stamina)
        hud.desenhar_telas(screen, hud.estado, hud.fase)
    pygame.display.update()

configurar_mouse(False)
controle.close()
audio.fechar()
pygame.quit()