#================== FASE 0: comeco do hud ====================
import pygame
from settings import WINDOW_WIDTH, WINDOW_HEIGHT, MOEDAS_POR_FASE, PONTOS_POR_MOEDA, STAMINA_MAX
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
moedas = 0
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
    # Define a posição da moeda no HUD
    moeda_x = WINDOW_WIDTH - 60 * ESCALA
    moeda_y = 20 * ESCALA

    # Centraliza o sprite na posição definida
    retangulo_moeda = sprite_moeda_hud.get_rect(
        center=(moeda_x, moeda_y)
    )

    # Desenha a moeda personalizada
    tela.blit(sprite_moeda_hud, retangulo_moeda)

    # Renderiza a quantidade de moedas coletadas
    imagem_moedas = fonte.render(
        'x ' + str(moedas), True, BRANCO
    )

    # Exibe o contador ao lado da moeda
    tela.blit(
        imagem_moedas,
        (moeda_x + 14 * ESCALA, 10 * ESCALA)
    )

#================== FASE 8 : MENU=================
VERDE_FANTASMA = (140, 255, 170)
estado = 'menu'
opcao = 0 
def desenhar_menu(tela , opcao):
    tela.fill(ROXO_ESCURO)
    texto(tela, 'ESCAPE-CIn PUDER', fonte_grande, VERDE_FANTASMA,
      (WINDOW_WIDTH//2, WINDOW_HEIGHT//3))
    texto(tela, 'Não é trivial', fonte, BRANCO,
      (WINDOW_WIDTH//2, WINDOW_HEIGHT//3 + 60))
    opcoes = ['JOGAR' , 'SAIR']
    for i in range(2):
        y = WINDOW_HEIGHT//2 + (20 + i * 40) * ESCALA
        if i == opcao:
            texto(tela, '> ' + opcoes[i] + ' <', fonte , DOURADO, (WINDOW_WIDTH//2 , y))
        else:
            texto(tela, opcoes[i], fonte, CINZA, (WINDOW_WIDTH//2 , y))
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
    # Informa como continuar o jogo
    texto(
        tela, 'ENTER para continuar',
        fonte, BRANCO,
        (centro_x, centro_y + 100 * ESCALA)
    )

def desenhar_vitoria(tela):
    escurecer(tela)
    texto(tela, 'VOCÊ ESCAPOU!' ,fonte_grande, DOURADO, (WINDOW_WIDTH//2 , WINDOW_HEIGHT//2 - 30 * ESCALA))
    texto(tela, "ENTER para voltar ao menu", fonte, BRANCO, (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 30 * ESCALA))
# Exibe a tela de derrota quando o jogador é capturado
def desenhar_derrota(tela):
    # Escurece o cenário
    escurecer(tela)
    # Exibe a mensagem de derrota
    texto(
        tela, 'VOCÊ FOI PEGO!', fonte_grande, VERMELHO,
        (WINDOW_WIDTH//2, WINDOW_HEIGHT//2 - 15*ESCALA)
    )
    # Informa como retornar ao menu inicial
    texto(
        tela, 'ENTER para voltar ao menu', fonte, BRANCO,
        (WINDOW_WIDTH//2, WINDOW_HEIGHT//2 + 30*ESCALA)
    )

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

def reiniciar_jogo ():
    global fase, coloridos, silhuetas , moedas , estado 
    fase = 0 
    coloridos, silhuetas = carregar_fase(fase)
    for i in range(3):
        pegou[i] = False
    moedas = 0 
    estado = 'menu'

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