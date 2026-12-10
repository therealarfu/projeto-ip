#================== FASE 0: comeco do hud ====================
from settings import COLS, MINIMAP_CELL_SIZE, MINIMAP_MARGIN, MINIMAP_PADDING
import pygame
from settings import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    MOEDAS_POR_FASE,
    PONTOS_POR_MOEDA,
    STAMINA_MAX,
    CUSTO_REINICIO_FASE
)
from pathlib import Path
pygame.init()
COR_DE_FUNDO = (30,30,40)  # cor de fundo, a gente pode trocar dps
rodando=True
ESCALA = WINDOW_WIDTH // 480  # 1 na janela pequena, 2 na janela nova (960x640)
#=================== FASE 1: fontes e cores ==================

fonte = pygame.font.SysFont('consolas', 20 * ESCALA, bold=True)
fonte_grande = pygame.font.SysFont('consolas', 36 * ESCALA, bold=True)
BRANCO = (235,235,240)

#================= FASE 2: funcao texto() ==================
def texto(tela, mensagem, fonte, cor, centro):
    imagem = fonte.render(mensagem, True, cor)
    retangulo = imagem.get_rect(center=centro)
    tela.blit(imagem, retangulo)
#================ FASE 3: barrinha===================
ROXO_ESCURO = (35,20,50)
ROXO = (120, 70 , 170)

BARRA_X = 10 * ESCALA
BARRA_Y = WINDOW_HEIGHT - 58 * ESCALA
BARRA_LARGURA = 162 * ESCALA
BARRA_ALTURA = 50 * ESCALA

def desenhar_barra(tela):
    caixa = (BARRA_X, BARRA_Y, BARRA_LARGURA, BARRA_ALTURA)
    pygame.draw.rect(tela, ROXO_ESCURO, caixa, border_radius=8 * ESCALA) # retangulo com a borda arredondada
    pygame.draw.rect(tela, ROXO, caixa, 2 * ESCALA, border_radius=8 * ESCALA) # aqui é só a borda, como se fosse um contorno 

#================= FASE 4: itens pegos==================
CINZA = (90,90,90)
pegou = [False, False, False]
def teclas_itens(evento):    # essa função basicamente preenche  lista com true se vc pegou o coletavel
    if evento.key == pygame.K_1:
        pegou[0] = True
    if evento.key == pygame.K_2:
        pegou[1] = True
    if evento.key == pygame.K_3:
        pegou[2] = True
    if evento.key == pygame.K_r:  ## se nao pegar nada cria um lista com tudo falso dnv 
        for i in range(3):
            pegou[i]=False
     
#===================== FASE 5 : IMAGENS E SILHEUTAS=============
def item_de_teste(cor):
    img = pygame.Surface((40,40) ,pygame.SRCALPHA) #cria uma imagem vazia de 40 por 40. O SRCALPHA faz o fundo ser transparente
    pygame.draw.circle(img, cor, (20,20) , 18 )
    pygame.draw.rect(img, cor, (16,0,8,10))
    return img 
def fazer_silhueta(img):
    mascara = pygame.mask.from_surface(img)
    return mascara.to_surface(setcolor=(90,90,90,255) , unsetcolor=(0,0,0,0))
def desenhar_itens(tela, pegou, coloridos, silhuetas):
    for i in range (3):
        x = BARRA_X + (10 + i * 50) * ESCALA
        y = BARRA_Y + 5 * ESCALA
        if pegou[i]:
            tela.blit(coloridos[i], (x,y))
        else:
            tela.blit(silhuetas[i], (x,y))
#===================== FASE 6: ITENS DE CADA FASE==========================
FASES = ["CAD" , "SD" , "MD", "IP"]

from pathlib import Path
PASTA_IMAGENS = Path(__file__).parent / 'imagens'  
ARQUIVOS_POR_FASE = [
    ['celular.png', 'computador.png', 'livro.png'],     # CAD
    ['and.png', 'or.png', 'not.png'],                   # SD
    ['tablito.png', 'primo41.png', 'santacruz.png'],    # MD
    ['teclado.png', 'github.png', 'vscode.png'],        # IP
    ]

def carregar_fase(numero):
    imagens = []
    sombras = []
    for arquivo in ARQUIVOS_POR_FASE[numero]:
        img = pygame.image.load(str(PASTA_IMAGENS / arquivo))
        img = pygame.transform.scale(img, (40 * ESCALA, 40 * ESCALA))  # aumenta o item junto com a janela
        imagens.append(img)
        sombras.append(fazer_silhueta(img))
    return imagens, sombras
fase = 0 
coloridos, silhuetas = carregar_fase(fase)
def proxima_fase():
    global fase, coloridos, silhuetas, moedas
    fase = fase + 1
    coloridos, silhuetas = carregar_fase(fase)
    for i in range(3):
        pegou[i] = False
    moedas = 0  # cada fase conta as moedas do zero

#================= FASE 7: MOEDAS=================
DOURADO = (255, 200, 60)
# Moedas recolhidas na fase atual
moedas = 0
# Saldo acumulado durante todo o jogo
moedas_total = 0
# Carrega a imagem da moeda personalizada
caminho_moeda = Path(__file__).parent / "imagens" / "moeda_cin.png"
sprite_moeda_hud = pygame.image.load(caminho_moeda)

# Redimensiona a moeda para o tamanho adequado ao HUD
sprite_moeda_hud = pygame.transform.smoothscale(
    sprite_moeda_hud,
    (20 * ESCALA, 20 * ESCALA)
)

def teclas_moedas(evento):
    global moedas
    if evento.key == pygame.K_m:
        moedas += 1 

def desenhar_moedas(tela, moedas):
    # Renderiza o saldo atual de moedas
    imagem_moedas = fonte.render(
        "x " + str(moedas), True, BRANCO
    )
    # Alinha o contador à direita da tela
    retangulo_texto = imagem_moedas.get_rect(
        topright=(
            WINDOW_WIDTH - 10 * ESCALA,
            MINIMAP_MARGIN + COLS * MINIMAP_CELL_SIZE + 2 * MINIMAP_PADDING + 10
        )
    )
    # Posiciona a moeda à esquerda do contador
    retangulo_moeda = sprite_moeda_hud.get_rect(
        midright=(
            retangulo_texto.left - 5 * ESCALA,
            retangulo_texto.centery
        )
    )
    # Desenha a imagem da moeda
    tela.blit(sprite_moeda_hud, retangulo_moeda)
    # Desenha a quantidade de moedas
    tela.blit(imagem_moedas, retangulo_texto)
#================== FASE 8 : MENU=================
VERDE_FANTASMA = (140, 255, 170)
estado = 'menu'
opcao = 0 
# Imagem de fundo do menu (o corredor com o nome do jogo)
fundo_menu = pygame.image.load(str(PASTA_IMAGENS / 'menu_fundo.png'))
fundo_menu = pygame.transform.smoothscale(fundo_menu, (WINDOW_WIDTH, WINDOW_HEIGHT))  # ocupa a tela inteira
PRETO = (0, 0, 0)

def texto_com_sombra(tela, mensagem, fonte, cor, centro):
    # desenha o texto preto um pouco deslocado e depois o colorido por cima
    texto(tela, mensagem, fonte, PRETO, (centro[0] + 2 * ESCALA, centro[1] + 2 * ESCALA))
    texto(tela, mensagem, fonte, cor, centro)

def desenhar_setas(tela, centro_y, largura_texto):
    # setinhas amarelas dos dois lados da opção escolhida
    tam = 6 * ESCALA
    esquerda = WINDOW_WIDTH//2 - largura_texto//2 - 12 * ESCALA
    direita = WINDOW_WIDTH//2 + largura_texto//2 + 12 * ESCALA
    pygame.draw.polygon(tela, DOURADO, [(esquerda - tam, centro_y - tam), (esquerda, centro_y), (esquerda - tam, centro_y + tam)])
    pygame.draw.polygon(tela, DOURADO, [(direita + tam, centro_y - tam), (direita, centro_y), (direita + tam, centro_y + tam)])

def desenhar_menu(tela , opcao):
    tela.blit(fundo_menu, (0, 0))  # o titulo ja vem na imagem
    opcoes = ['JOGAR' , 'SAIR']
    for i in range(2):
        y = WINDOW_HEIGHT * 470 // 640 + i * 29 * ESCALA  # mesma altura das opcoes da imagem
        if i == opcao:
            texto_com_sombra(tela, opcoes[i], fonte, DOURADO, (WINDOW_WIDTH//2 , y))
            desenhar_setas(tela, y, fonte.size(opcoes[i])[0])
        else:
            texto_com_sombra(tela, opcoes[i], fonte, BRANCO, (WINDOW_WIDTH//2 , y))
def teclas_menu(evento):
    global opcao, estado, rodando, fala
    if evento.key == pygame.K_UP or evento.key == pygame.K_DOWN:
        opcao= 1 - opcao 
    if evento.key == pygame.K_RETURN:
        if opcao == 0:
            fala = 0
            estado = 'dialogo'  # antes de jogar, o professor explica a fase (fase 11)
        else:
            rodando = False

#=================== FASE 9: TELAS==================
VERMELHO = (220, 40 , 60 )
def escurecer (tela):
    camada = pygame.Surface ((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    camada.fill((0,0,0,180))
    tela.blit(camada , (0,0))

# ================= MENU DE PAUSA =================
# Indica a opção selecionada no menu de pausa
opcao_pausa = 0

OPCOES_PAUSA = ["CONTINUAR","VOLTAR AO MENU","SAIR DO JOGO"]

def desenhar_pausa(tela):
    # Escurece o cenário sem esconder completamente a partida
    escurecer(tela)
    centro_x = WINDOW_WIDTH // 2
    centro_y = WINDOW_HEIGHT // 2
    # Título do menu de pausa
    texto(tela, "JOGO PAUSADO",fonte_grande, VERDE_FANTASMA,(centro_x, centro_y - 85 * ESCALA))
    # Desenha as opções disponíveis
    for i in range(len(OPCOES_PAUSA)):
        y = centro_y + (-25 + i * 35) * ESCALA
        if i == opcao_pausa:
            mensagem = "> " + OPCOES_PAUSA[i] + " <"
            cor = DOURADO
        else:
            mensagem = OPCOES_PAUSA[i]
            cor = BRANCO
        texto(
            tela, mensagem, fonte,
            cor, (centro_x, y)
        )

    # Exibe as instruções de navegação
    fonte_instrucoes = pygame.font.SysFont("consolas", 12 * ESCALA)

    texto(
        tela,
        "SETAS: navegar | ENTER: selecionar | ESC: continuar",
        fonte_instrucoes, BRANCO,
        (centro_x, WINDOW_HEIGHT - 20 * ESCALA)
    )

def teclas_pausa(evento):
    global opcao_pausa
    # Navega para a opção anterior
    if evento.key == pygame.K_UP:
        opcao_pausa = (
            opcao_pausa - 1
        ) % len(OPCOES_PAUSA)
    # Navega para a próxima opção
    elif evento.key == pygame.K_DOWN:
        opcao_pausa = (
            opcao_pausa + 1
        ) % len(OPCOES_PAUSA)
    # Retorna a opção selecionada
    elif evento.key == pygame.K_RETURN:
        return opcao_pausa
    return None

def desenhar_fase_concluida(tela, fase):
    # Escurece o cenário do jogo
    escurecer(tela)

    # Define o centro da janela
    centro_x = WINDOW_WIDTH // 2
    centro_y = WINDOW_HEIGHT // 2

    # Calcula a pontuação obtida
    pontuacao = moedas * PONTOS_POR_MOEDA
    pontuacao_maxima = MOEDAS_POR_FASE * PONTOS_POR_MOEDA

    # Exibe o título da tela
    texto(
        tela, 'FASE ' + FASES[fase] + ' CONCLUÍDA!',
        fonte_grande, VERDE_FANTASMA,
        (centro_x, centro_y - 100 * ESCALA)
    )
    # Exibe a quantidade de coletáveis obrigatórios
    texto(
        tela, 'Coletáveis encontrados: 3/3',
        fonte, BRANCO,
        (centro_x, centro_y - 45 * ESCALA)
    )
    # Exibe a quantidade de moedas recolhidas
    texto(
        tela, f'Moedas coletadas: {moedas}/{MOEDAS_POR_FASE}',
        fonte, DOURADO,
        (centro_x, centro_y - 15 * ESCALA)
    )
    # Exibe a pontuação obtida na fase
    texto(
        tela, f'Pontuação: {pontuacao}/{pontuacao_maxima}',
        fonte_grande, DOURADO,
        (centro_x, centro_y + 30 * ESCALA)
    )
    # Exibe o saldo acumulado nas fases
    texto(
        tela,
        f'Saldo acumulado: {moedas_total} moedas',
        fonte, DOURADO,
        (centro_x, centro_y + 70 * ESCALA)
    )
    # Informa como continuar o jogo
    texto(
        tela, 'ENTER para continuar',
        fonte, BRANCO,
        (centro_x, centro_y + 110 * ESCALA)
    )
def desenhar_vitoria(tela):
    escurecer(tela)
    centro_x = WINDOW_WIDTH // 2
    centro_y = WINDOW_HEIGHT // 2
    # Calcula a pontuação final
    pontuacao = moedas_total * PONTOS_POR_MOEDA
    pontuacao_maxima = (
        len(FASES) * MOEDAS_POR_FASE * PONTOS_POR_MOEDA
    )
    # Título da vitória
    texto(
        tela, "VOCÊ ESCAPOU!",
        fonte_grande, VERDE_FANTASMA,
        (centro_x, centro_y - 85 * ESCALA)
    )
    # Informa a conclusão das quatro fases
    texto(
        tela, "Todas as fases concluídas!",
        fonte, BRANCO,
        (centro_x, centro_y - 40 * ESCALA)
    )
    # Exibe o saldo final
    texto(
        tela,
        f"Moedas acumuladas: {moedas_total}",
        fonte, DOURADO,
        (centro_x, centro_y)
    )
    # Exibe a pontuação final
    texto(
        tela,
        f"{pontuacao}/{pontuacao_maxima} PONTOS",
        fonte_grande, DOURADO,
        (centro_x, centro_y + 40 * ESCALA)
    )
    # Retorno ao menu
    texto(
        tela, "ENTER para voltar ao menu",
        fonte, BRANCO,
        (centro_x, centro_y + 100 * ESCALA)
    )

# ================= SEGUNDA CHANCE =================
# Opção selecionada na tela de derrota
opcao_derrota = 0
def pode_reiniciar_fase():
    # Verifica se o jogador possui moedas suficientes
    return moedas_total >= CUSTO_REINICIO_FASE
def registrar_derrota():
    global estado, opcao_derrota
    estado = "derrota"
    # Seleciona a primeira opção disponível
    if pode_reiniciar_fase():
        opcao_derrota = 0
    else:
        opcao_derrota = 1
def reiniciar_fase():
    global moedas_total, estado
    # Impede o reinício sem saldo suficiente
    if not pode_reiniciar_fase():
        return False
    # Desconta as 10 moedas do saldo acumulado
    moedas_total -= CUSTO_REINICIO_FASE
    # Reinicia os coletáveis obrigatórios
    for i in range(len(pegou)):
        pegou[i] = False
    # Retoma a fase atual
    estado = "jogando"
    return True

def desenhar_derrota(tela):
    # Escurece o cenário do jogo
    escurecer(tela)
    centro_x = WINDOW_WIDTH // 2
    centro_y = WINDOW_HEIGHT // 2
    # Título da tela de derrota
    texto(
        tela, "VOCÊ FOI PEGO!",
        fonte_grande, VERMELHO,
        (centro_x, centro_y - 90 * ESCALA)
    )
    # Identifica a fase atual
    texto(
        tela, f"Fase {FASES[fase]}",
        fonte, BRANCO,
        (centro_x, centro_y - 50 * ESCALA)
    )
    # Exibe o saldo acumulado
    texto(
        tela, f"Saldo: {moedas_total} moedas",
        fonte, DOURADO,
        (centro_x, centro_y - 20 * ESCALA)
    )
    # Opções disponíveis
    opcoes = [
        f"RECOMEÇAR FASE ({CUSTO_REINICIO_FASE} MOEDAS)",
        "VOLTAR AO MENU"
    ]
    # Desenha as opções
    for i in range(len(opcoes)):
        y = centro_y + (20 + i * 35) * ESCALA
        # Desabilita o reinício quando não há saldo
        if i == 0 and not pode_reiniciar_fase():
            mensagem = opcoes[i]
            cor = CINZA
        # Destaca a opção selecionada
        elif i == opcao_derrota:
            mensagem = "> " + opcoes[i] + " <"
            cor = DOURADO
        else:
            mensagem = opcoes[i]
            cor = BRANCO
        texto(tela, mensagem, fonte, cor, (centro_x, y))
    # Fonte menor para as instruções
    fonte_instrucoes = pygame.font.SysFont(
        "consolas", 12 * ESCALA
    )
    # Avisa quando não há moedas suficientes
    if not pode_reiniciar_fase():
        texto(
            tela, "Moedas insuficientes para recomeçar",
            fonte_instrucoes, VERMELHO,
            (centro_x, centro_y + 85 * ESCALA)
        )
    # Instruções de navegação
    texto(
        tela, "SETAS: navegar | ENTER: selecionar",
        fonte_instrucoes, BRANCO,
        (centro_x, WINDOW_HEIGHT - 15 * ESCALA)
    )

def teclas_derrota(evento):
    global opcao_derrota
    # Navega entre as opções disponíveis
    if evento.key in (pygame.K_UP, pygame.K_DOWN):
        if pode_reiniciar_fase():
            opcao_derrota = 1 - opcao_derrota
        else:
            opcao_derrota = 1
    #Confirma a opção selecionada
    elif evento.key == pygame.K_RETURN:
        # Recomeçar a fase
        if opcao_derrota == 0:
            if pode_reiniciar_fase():
                return 0
        # Voltar ao menu principal
        elif opcao_derrota == 1:
            return 1
    return None

def desenhar_telas(tela, estado, fase):
    if estado == 'fase_concluida':
        desenhar_fase_concluida(tela, fase)
    elif estado == 'vitoria':
        desenhar_vitoria(tela)
    elif estado == 'derrota':
        desenhar_derrota(tela)

def conferir_fim_de_fase():
    global estado
    if estado == 'jogando' and all(pegou):
        if fase == len(FASES) - 1:
            estado='vitoria'
        else:
            estado = 'fase_concluida'

def teclas_monstro(evento):
    global estado 
    if evento.key == pygame.K_p:
        estado = 'derrota'

def reiniciar_jogo():
    global fase, coloridos, silhuetas
    global moedas, moedas_total, estado
    global opcao, fala, opcao_pausa, opcao_derrota
    # Retorna à primeira fase
    fase = 0
    coloridos, silhuetas = carregar_fase(fase)
    # Reinicia os coletáveis obrigatórios
    for i in range(len(pegou)):
        pegou[i] = False
    # Zera todas as moedas
    moedas = 0
    moedas_total = 0
    # Reinicia as opções dos menus e diálogos
    opcao = 0
    fala = 0
    opcao_pausa = 0
    opcao_derrota = 0
    # Retorna ao menu principal
    estado = "menu"

def teclas_telas (evento):
    global estado, fala
    if evento.key == pygame.K_RETURN:
        if estado == 'fase_concluida':
            proxima_fase()
            fala = 0
            estado  = 'dialogo'  # o professor da próxima fase explica antes de começar
        else:
            reiniciar_jogo()

#============= FASE 10 : pra gnt =============
def desenhar_stamina(tela, stamina):
    # Acima do inventario para nao cobrir moedas ou os tres itens-chave.
    x, y = BARRA_X, BARRA_Y - 40 * ESCALA
    largura, altura = BARRA_LARGURA, 12 * ESCALA
    proporcao = max(0.0, min(1.0, stamina / STAMINA_MAX))
    cor = (80, 210, 150) if proporcao > 0.25 else (230, 95, 75)
    pygame.draw.rect(tela, ROXO_ESCURO, (x, y, largura, altura), border_radius=4 * ESCALA)
    if proporcao > 0:
        pygame.draw.rect(tela, cor, (x, y, round(largura * proporcao), altura), border_radius=4 * ESCALA)
    pygame.draw.rect(tela, ROXO, (x, y, largura, altura), 2, border_radius=4 * ESCALA)

def desenhar_hud(tela, pegou, coloridos, silhuetas, moedas):
    desenhar_barra(tela)
    desenhar_itens(tela, pegou, coloridos, silhuetas)
    desenhar_moedas(tela, moedas)

#=================== FASE 11: DIALOGOS ==================
PASTA_DIALOGOS = PASTA_IMAGENS / 'dialogos'
ARQUIVOS_DIALOGOS = [
    ['cad_1.png', 'cad_2.png', 'cad_3.png'],                 # CAD - Professor Alex
    ['sd_1.png', 'sd_2.png', 'sd_3.png'],                    # SD - Professor Stephan
    ['md_1.png', 'md_2.png', 'md_3.png'],                    # MD - Professor Nivan
    ['ip_1.png', 'ip_2.png', 'ip_3.png', 'ip_4.png'],        # IP - Professores Ricardo e Márcio
]

def carregar_dialogos():
    todas = []
    for lista in ARQUIVOS_DIALOGOS:
        falas = []
        for arquivo in lista:
            img = pygame.image.load(str(PASTA_DIALOGOS / arquivo))
            img = pygame.transform.smoothscale(img, (WINDOW_WIDTH, WINDOW_HEIGHT))  # ocupa a tela inteira
            falas.append(img)
        todas.append(falas)
    return todas

dialogos = carregar_dialogos()  # dialogos[fase][fala] é a imagem de uma fala
fala = 0  # qual fala ta aparecendo agora (0 = primeira)

def desenhar_dialogo(tela, fase, fala):
    tela.blit(dialogos[fase][fala], (0, 0))

def teclas_dialogo(evento):
    global fala, estado
    if evento.key == pygame.K_RETURN:
        fala = fala + 1
        if fala == len(dialogos[fase]):  # passou da última fala: começa a fase
            fala = 0
            estado = 'jogando'

#==========LOOP===================
if __name__ == "__main__":  ## vem da fase 10, so roda quando abre o hud.py direto
    tela = pygame.display.set_mode((WINDOW_WIDTH,WINDOW_HEIGHT))
    relogio = pygame.time.Clock()
    while rodando:
        for evento in pygame.event.get():
            if evento.type==pygame.QUIT:
                rodando = False
            if evento.type== pygame.KEYDOWN:
                if estado=="menu":
                    teclas_menu(evento) ## vem da fase 8
                elif estado=="dialogo":
                    teclas_dialogo(evento) ## vem da fase 11
                elif estado=="jogando":
                    teclas_itens(evento) ## vem da fase 4
                    teclas_moedas(evento) ## vem da fase 7
                    teclas_monstro(evento) ## vem da fase 9
                else:
                    teclas_telas(evento) ## vem da fase 9
        conferir_fim_de_fase() ## vem da fase 9
        if estado=="menu":
            desenhar_menu(tela, opcao) ## vem da fase 8
        elif estado=="dialogo":
            desenhar_dialogo(tela, fase, fala) ## vem da fase 11
        else:
            tela.fill(COR_DE_FUNDO)
            desenhar_hud(tela, pegou, coloridos, silhuetas, moedas) ## vem da fase 10
            desenhar_telas(tela, estado, fase) ## vem da fase 9
        pygame.display.flip()
        relogio.tick(60)
    pygame.quit()