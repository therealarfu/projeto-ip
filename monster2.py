import math
from monster import Monster

class Monster2(Monster):
    def __init__(self, x, y):
        super().__init__(x, y)
        self.player_x_anterior = None
        self.player_y_anterior = None
        self.ultimo_vetor = None

    def definir_alvo(self, player, map, tilesize):

        if self.player_x_anterior is None:
            self.player_x_anterior = player.x
            self.player_y_anterior = player.y

        # Calcula o deslocamento real do jogador
        dx = player.x - self.player_x_anterior
        dy = player.y - self.player_y_anterior

        # Atualiza a posição anterior
        self.player_x_anterior = player.x
        self.player_y_anterior = player.y

        distancia = math.sqrt(dx**2 + dy**2)

        # NOVO: identifica as casas do jogador e do monstro
        casa_player = (int(player.y // tilesize),
                       int(player.x // tilesize))

        casa_monstro = (int(self.y // tilesize),
                        int(self.x // tilesize))

        # Atualiza o último vetor antes de definir o alvo
        if distancia > 0:
            self.ultimo_vetor = (dx/distancia, dy/distancia)

        # NOVO: calcula a distancia entre o monstro e o jogador
        distancia_player = math.sqrt(
            (player.x - self.x)**2 +
            (player.y - self.y)**2
        )

        # NOVO: se estiver perto, persegue diretamente o jogador
        if distancia_player <= 2 * tilesize:
            return casa_player

        # Caso o jogador ainda não tenha se movimentado
        if self.ultimo_vetor is None and distancia == 0:

            vizinhos = self.analisar_vizinhos(map, casa_player)

            menor_distancia = float("inf")
            melhor_vizinho = None

            for vizinho in vizinhos:
                distancia_vizinho = self.h_score(casa_monstro, vizinho)

                if distancia_vizinho < menor_distancia:
                    menor_distancia = distancia_vizinho
                    melhor_vizinho = vizinho

            if melhor_vizinho is None:
                return casa_player

            # NOVO: se ja chegou ao vizinho, persegue o jogador
            if melhor_vizinho == casa_monstro:
                return casa_player

            return melhor_vizinho

        antecipacao = 2 * tilesize
        passo = tilesize / 4
        distancia_testada = passo

        x_alvo = player.x
        y_alvo = player.y

        while distancia_testada <= antecipacao:
            x_teste = player.x + self.ultimo_vetor[0] * distancia_testada
            y_teste = player.y + self.ultimo_vetor[1] * distancia_testada

            if map.has_wall_at(x_teste, y_teste):
                break

            # NOVO: evita antecipacao atraves de cantos de paredes
            if map.has_wall_at(x_teste, y_alvo):
                break

            if map.has_wall_at(x_alvo, y_teste):
                break

            x_alvo = x_teste
            y_alvo = y_teste

            distancia_testada += passo

        goal = (int(y_alvo // tilesize), int(x_alvo // tilesize))

        # NOVO: se chegou ao alvo previsto, persegue o jogador
        if goal == casa_monstro:
            return casa_player

        return goal

    # NOVO: aumenta o custo das casas proximas ao primeiro monstro
    def custo_movimento(self, vizinho, tilesize):

        if self.outro_monstro is None:
            return 1

        casa_outro_monstro = (
            int(self.outro_monstro.y // tilesize),
            int(self.outro_monstro.x // tilesize))

        distancia = self.h_score(vizinho, casa_outro_monstro)

        custo = 1

        # Aumenta o custo das casas proximas ao outro monstro
        if distancia == 0:
            custo += 7

        elif distancia == 1:
            custo += 3

        elif distancia == 2:
            custo += 1

        # Aumenta o custo das casas que fazem parte
        # do caminho calculado pelo primeiro monstro
        if vizinho in self.outro_monstro.caminho_atual:
            custo += 8

        return custo