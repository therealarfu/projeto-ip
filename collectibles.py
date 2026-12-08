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

def sortear_posicoes_livres(game_map, quantidade, player_col, player_row, dist_min_palyer = 4):
    livres = []   
    for row, linha in enumerate(game_map.grid):
        for col, celula in enumerate(linha):
            if celula == 0:
                # evita spawnar encima do jogador, ou muito perto
                if abs(col - player_col) + abs (row - player_row) >= dist_min_palyer:
                    livres.append((col, row)) 

    return random.sample(livres, quantidade)                    



