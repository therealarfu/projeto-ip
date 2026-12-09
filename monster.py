import pygame
import math
from queue import PriorityQueue
from collections import deque
import random
from settings import *

def sortear_spawn_monstro(game_map, player):
    """Escolhe uma celula livre distante e conectada ao jogador."""
    start = (int(player.y // TILESIZE), int(player.x // TILESIZE))
    distances = {start: 0}
    queue = deque([start])
    while queue:
        row, col = queue.popleft()
        for y, x in ((row-1, col), (row+1, col), (row, col-1), (row, col+1)):
            if (0 <= y < len(game_map.grid) and 0 <= x < len(game_map.grid[y])
                    and game_map.grid[y][x] == 0 and (y, x) not in distances):
                distances[y, x] = distances[row, col] + 1
                queue.append((y, x))
    candidates = []
    reachable = []
    for (row, col), steps in distances.items():
        if steps == 0:
            continue
        x, y = (col + 0.5) * TILESIZE, (row + 0.5) * TILESIZE
        distance = math.hypot(x - player.x, y - player.y)
        reachable.append((distance, x, y))
        if distance >= MONSTER_SPAWN_MIN_DISTANCE:
            candidates.append((x, y))
    if candidates:
        return random.choice(candidates)
    # Mapas pequenos futuros: usa o ponto acessivel mais distante.
    if reachable:
        _, x, y = max(reachable)
        return x, y
    raise ValueError("O mapa nao possui outra celula livre para o monstro.")


class Monster:
    def __init__(self, x,y):
        self.x = x
        self.y = y
        self.radius = 3
        self.velocidade = PLAYER_MOVE_SPEED * MONSTER_SPEED_FACTORS[0]
    def atualizar_velocidade(self, velocidade_base_player, itens_coletados):
        indice = min(max(0, itens_coletados), len(MONSTER_SPEED_FACTORS) - 1)
        self.velocidade = velocidade_base_player * MONSTER_SPEED_FACTORS[indice]

    def encontrar_player(self, player, map, tilesize):
        start = (int(self.y//tilesize), int(self.x//tilesize))
        goal = (int(player.y//tilesize), int(player.x//tilesize))
        f_score = {}
        g_score = {}
        caminho = {}
        for linha in range(len(map.grid)):
            for coluna in range(len(map.grid[0])):
                f_score[(linha,coluna)] = float("inf")
                g_score[(linha,coluna)] = float("inf")
        g_score[start] = 0
        f_score[start] = g_score[start] + self.h_score(start, goal)

        
        fila = PriorityQueue()
        item = (f_score[start], self.h_score(start, goal), start)
        fila.put(item)
        while not fila.empty():
            casa = fila.get()[2]
            if casa == goal:
                break
            #analisa todos os vizinhos da casa e retira seus F_score
            for vizinho in self.analisar_vizinhos(map, casa):
                novo_G = g_score[casa] + 1
                novo_F = novo_G + self.h_score(vizinho, goal)
                if novo_F < f_score[vizinho]:
                    f_score[vizinho] = novo_F
                    g_score[vizinho] = novo_G
                    fila.put((novo_F, self.h_score(vizinho, goal), vizinho))
                    caminho[vizinho] = casa
        if casa != goal:
            return {}
        caminho_final = {}
        casa_analisada = goal
        while casa_analisada != start:
            caminho_final[caminho[casa_analisada]] = casa_analisada
            casa_analisada = caminho[casa_analisada]
        return caminho_final



    def h_score(self, start, goal):
        linha_start = start[0]
        coluna_start = start[1]
        linha_goal = goal[0]
        coluna_goal = goal[1]
        return abs(coluna_start - coluna_goal) + abs(linha_start - linha_goal)
    def analisar_vizinhos(self, map, atual):
        vizinhos = []
        direcoes = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        for direcao in direcoes:
            vizinho = (atual[0] + direcao[0], atual[1] + direcao[1])
            #se sair do mapa ele ignora
            if (vizinho[0] < 0 or vizinho[0] > (len(map.grid)) -1) or (vizinho[1] < 0 or vizinho[1] > len(map.grid[0]) - 1):
                continue
            #se encontrar parede ele ignora
            elif map.grid[vizinho[0]][vizinho[1]] != 0:
                continue
            #se for um caminho valido ele guarda
            elif map.grid[vizinho[0]][vizinho[1]] == 0:
                vizinhos.append(vizinho)
        return vizinhos
    def movimentar(self, player, map, tilesize, dt):
        casa_player = (int(player.y//tilesize), int(player.x//tilesize))
        caminho = self.encontrar_player(player, map, tilesize)
        casa_atual = (int(self.y//tilesize), int(self.x//tilesize))
        if casa_atual == casa_player:
            caminho_casa = (player.x,player.y)
        else:
            proxima_casa = caminho.get(casa_atual)
            if proxima_casa is None:
                return
            caminho_casa = (proxima_casa[1]*tilesize+tilesize//2, proxima_casa[0]*tilesize+tilesize//2)
        dx = (caminho_casa[0] - self.x)
        dy = (caminho_casa[1] - self.y)
        distancia = math.sqrt(dx**2 + dy**2)
        if distancia == 0:
            return
        vetor = (dx/distancia,dy/distancia)
        passo = min(self.velocidade*dt, distancia)
        deslocamento_x = vetor[0] * passo
        deslocamento_y = vetor[1] * passo
        #colisões
        if not map.has_wall_at(self.x + deslocamento_x, self.y):
            self.x += deslocamento_x

        if not map.has_wall_at(self.x, self.y + deslocamento_y):
            self.y += deslocamento_y    

    def capturou_player(self, player):
        dx1 = (self.x - player.x)
        dy1 = (self.y - player.y)
        distancia = math.sqrt(dx1**2 + dy1**2)
        derrota = False
        if distancia <= player.radius + self.radius:
            derrota = True
        return derrota
