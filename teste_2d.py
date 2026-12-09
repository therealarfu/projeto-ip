import pygame
import math

from settings import *
from monster import Monster, sortear_spawn_monstro
from monster2 import Monster2

pygame.init()

# Configuracoes visuais
TAMANHO = 40
ESCALA = TAMANHO / TILESIZE

BRANCO = (255, 255, 255)
PRETO = (30, 30, 30)
ROXO = (160, 0, 255)
AZUL = (0, 80, 255)
AMARELO = (230, 180, 0)
VERMELHO = (255, 0, 0)


# ================= MAPA =================

class MapaTeste:
    def __init__(self):
        self.grid = [
            [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
            [1,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
            [1,0,1,1,1,0,0,0,1,1,0,0,0,0,1],
            [1,0,0,1,0,0,0,0,0,0,0,0,0,0,1],
            [1,0,0,1,0,0,0,0,1,1,0,0,0,0,1],
            [1,0,1,1,1,0,0,0,0,0,0,0,0,0,1],
            [1,0,0,0,0,0,0,0,1,1,0,0,0,0,1],
            [1,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
            [1,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
            [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
        ]

    def has_wall_at(self, x, y):
        linha = int(y // TILESIZE)
        coluna = int(x // TILESIZE)

        if linha < 0 or linha >= len(self.grid):
            return True

        if coluna < 0 or coluna >= len(self.grid[0]):
            return True

        return self.grid[linha][coluna] != 0

    def render(self, tela):
        for linha in range(len(self.grid)):
            for coluna in range(len(self.grid[0])):

                retangulo = pygame.Rect(
                    coluna * TAMANHO,
                    linha * TAMANHO,
                    TAMANHO,
                    TAMANHO
                )

                if self.grid[linha][coluna] == 1:
                    cor = PRETO
                else:
                    cor = BRANCO

                pygame.draw.rect(tela, cor, retangulo)
                pygame.draw.rect(tela, PRETO, retangulo, 1)


# ================= JOGADOR =================

class JogadorTeste:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 3
        self.moveSpeed = PLAYER_MOVE_SPEED

    def update(self, dt, mapa):
        teclas = pygame.key.get_pressed()

        dx = 0
        dy = 0

        if teclas[pygame.K_w] or teclas[pygame.K_UP]:
            dy -= 1

        if teclas[pygame.K_s] or teclas[pygame.K_DOWN]:
            dy += 1

        if teclas[pygame.K_a] or teclas[pygame.K_LEFT]:
            dx -= 1

        if teclas[pygame.K_d] or teclas[pygame.K_RIGHT]:
            dx += 1

        distancia = math.hypot(dx, dy)

        if distancia > 0:
            dx /= distancia
            dy /= distancia

        dx *= self.moveSpeed * dt
        dy *= self.moveSpeed * dt

        if not mapa.has_wall_at(self.x + dx, self.y):
            self.x += dx

        if not mapa.has_wall_at(self.x, self.y + dy):
            self.y += dy


# ================= CAMINHOS DOS MONSTROS =================

class MonsterTeste(Monster):
    def encontrar_player(self, player, mapa, tilesize):
        self.caminho_debug = super().encontrar_player(
            player, mapa, tilesize
        )
        return self.caminho_debug


class Monster2Teste(Monster2):
    def encontrar_player(self, player, mapa, tilesize):
        self.caminho_debug = super().encontrar_player(
            player, mapa, tilesize
        )
        return self.caminho_debug


def desenhar_caminho(tela, monstro, cor):
    caminho = getattr(monstro, "caminho_debug", {})

    for casa, proxima_casa in caminho.items():

        inicio = (
            int((casa[1] + 0.5) * TAMANHO),
            int((casa[0] + 0.5) * TAMANHO)
        )

        fim = (
            int((proxima_casa[1] + 0.5) * TAMANHO),
            int((proxima_casa[0] + 0.5) * TAMANHO)
        )

        pygame.draw.line(tela, cor, inicio, fim, 2)


# ================= RENDERIZACAO =================

def desenhar_entidade(tela, entidade, cor):
    pygame.draw.circle(
        tela,
        cor,
        (
            int(entidade.x * ESCALA),
            int(entidade.y * ESCALA)
        ),
        max(4, int(entidade.radius * ESCALA))
    )


# ================= INICIALIZACAO =================

mapa = MapaTeste()

LARGURA = len(mapa.grid[0]) * TAMANHO
ALTURA = len(mapa.grid) * TAMANHO

tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Teste 2D - Dois Monstros")

clock = pygame.time.Clock()


def criar_partida():

    player = JogadorTeste(
        6.5 * TILESIZE,
        4.5 * TILESIZE
    )

    monstro1 = MonsterTeste(
        *sortear_spawn_monstro(mapa, player)
    )

    monstro2 = Monster2Teste(
        *sortear_spawn_monstro(mapa, player, monstro1)
    )

    return player, monstro1, monstro2


player, monstro1, monstro2 = criar_partida()

rodando = True
derrota = False


# ================= LOOP PRINCIPAL =================

while rodando:

    dt = min(clock.tick(60) / 1000, 1 / 60)

    for evento in pygame.event.get():

        if evento.type == pygame.QUIT:
            rodando = False

        if evento.type == pygame.KEYDOWN:

            if evento.key == pygame.K_ESCAPE:
                rodando = False

            if evento.key == pygame.K_r:
                player, monstro1, monstro2 = criar_partida()
                derrota = False


    # Movimentacao
    if not derrota:

        player.update(dt, mapa)

        monstro1.movimentar(
            player, mapa, TILESIZE, dt, monstro2
        )

        monstro2.movimentar(
            player, mapa, TILESIZE, dt, monstro1
        )

        # Captura do jogador
        if monstro1.capturou_player(player):
            derrota = True
            print("Capturado pelo monstro 1!")

        elif monstro2.capturou_player(player):
            derrota = True
            print("Capturado pelo monstro 2!")


    # Desenha o mapa
    tela.fill(BRANCO)
    mapa.render(tela)

    # Desenha os caminhos
    desenhar_caminho(tela, monstro1, AZUL)
    desenhar_caminho(tela, monstro2, AMARELO)

    # Desenha os monstros
    desenhar_entidade(tela, monstro1, AZUL)
    desenhar_entidade(tela, monstro2, AMARELO)

    # Desenha o jogador
    if derrota:
        desenhar_entidade(tela, player, VERMELHO)
    else:
        desenhar_entidade(tela, player, ROXO)

    pygame.display.flip()

pygame.quit()