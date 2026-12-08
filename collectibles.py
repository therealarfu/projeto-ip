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
        for item in self.itens:
            if item.collected:
                continue

            dist = math.hypot(player.x - item.x, player.y - item.y)
            if dist < self.raio_coleta:
                item.collected = True
                if item.hud_index is not None:
                    hud_module.pegou[item.hud_index] = True
                elif item.tipo == "moeda":
                    hud_module.moedas += item.valor
                elif item.tipo == "stamina":
                    pass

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



