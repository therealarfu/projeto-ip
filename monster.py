import pygame
import math
from queue import PriorityQueue
from settings import *

class Monster:
    def __init__(self, x,y):
        self.x = x
        self.y = y
        self.velocidade = 80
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
        #enquanto existirem casas para explorar ele continua
        while not fila.empty():
            #retira a casa para analisar.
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
                    # Constrói o caminho do player até o monstro
                    caminho[vizinho] = casa
        #se nn tiver um caminho possível até o jogador ele evita o erro.
        if casa != goal:
            return {}
        caminho_final = {}
        casa_analisada = goal
        # Percorre o caminho inverso do jogador até o monstro.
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
            elif map.grid[vizinho[0]][vizinho[1]] == 1:
                continue
            #se for um caminho valido ele guarda
            elif map.grid[vizinho[0]][vizinho[1]] == 0:
                vizinhos.append(vizinho)
        return vizinhos
            