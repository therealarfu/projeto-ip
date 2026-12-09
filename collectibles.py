import math
from settings import TILESIZE
import random

class Collectible:
    def __init__(self, col, row, tipo, sprite, hud_index=None, valor=1, altura_escala = 0.6):
        self.x = (col + 0.5)* TILESIZE
        self.y = (row + 0.5)* TILESIZE
        self.tipo = tipo   # os coletaveis, como "AND", "OR"...
        self.sprite = sprite # pygame.Surface com transparencia (SRCALPHA)
        self.hud_index = hud_index # 0, 1 ou 2 para hud.pegou (ou None)
        self.valor = valor
        self.altura_escala = altura_escala 
        self.collected = False


class CollectibleManager:
    def __init__(self, game_map, itens):
        self.itens = []
        for item in itens:
            # Garante que o item nao nasce dentro de uma parede
            if not game_map.has_wall_at(item.x,item.y):
                self.itens.append(item)
        self.raio_coleta = TILESIZE * 0.6

    def update(self, player, hud_module):
        coletados = []

        # Percorre todos os coletáveis da fase
        for item in self.itens:

            # Ignora objetos já coletados
            if item.collected:
                continue

            # Calcula a distância entre o jogador e o objeto
            dist = math.hypot(
                player.x - item.x,
                player.y - item.y
            )

            # Verifica se o jogador está dentro do raio de coleta
            if dist < self.raio_coleta:

                # Marca o objeto como coletado
                item.collected = True
                coletados.append(item)

                # Registra o objeto no inventário do HUD
                if item.hud_index is not None:
                    hud_module.pegou[item.hud_index] = True

                # Incrementa o contador de moedas
                elif item.tipo == "moeda":
                    hud_module.moedas += item.valor

                # Sistema de stamina ainda não implementado
                elif item.tipo == "stamina":
                    pass

        # Eventos consumidos uma unica vez pelo sistema de audio.
        return coletados

    def ativos(self):
        return [item for item in self.itens if not item.collected]

def sortear_posicoes_livres(game_map, quantidade, player_col, player_row, dist_min_palyer=4, dist_min_itens=8, ocupadas=None):
    livres = []
    for row, linha in enumerate(game_map.grid):
        for col, celula in enumerate(linha):
            if celula == 0:
                # Evita spawnar em cima do jogador ou muito perto
                if abs(col - player_col) + abs(row - player_row) >= dist_min_palyer:
                    livres.append((col, row))

    bloqueadas = list(ocupadas) if ocupadas else []
    escolhidas = []
    usadas_set = set(bloqueadas)

    dist_atual = dist_min_itens
    while len(escolhidas) < quantidade and dist_atual >= 0:
        candidatos = livres[:]
        random.shuffle(candidatos)
        dist_sq = dist_atual * dist_atual

        for col, row in candidatos:
            if len(escolhidas) == quantidade:
                break
            if (col, row) in usadas_set:
                continue

            # Checa distancia para todos os itens ja sorteados e bloqueados
            longe_de_todos = True
            for c2, r2 in escolhidas:
                if (col - c2) ** 2 + (row - r2) ** 2 < dist_sq:
                    longe_de_todos = False
                    break

            if longe_de_todos:
                for c2, r2 in bloqueadas:
                    if (col - c2) ** 2 + (row - r2) ** 2 < dist_sq:
                        longe_de_todos = False
                        break

            if longe_de_todos:
                escolhidas.append((col, row))
                usadas_set.add((col, row))

        # Se nao couberam todos nessa distancia, diminui 1 tile e tenta completar
        dist_atual -= 1

    return escolhidas                  



