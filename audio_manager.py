"""Musica, efeitos de coleta e tensao de proximidade do perseguidor."""
import math
from pathlib import Path

import pygame
from settings import (
    AUDIO_MUSIC_VOLUME, AUDIO_COIN_VOLUME, AUDIO_ITEM_VOLUME,
    AUDIO_CLOSE_MAX_VOLUME, ENEMY_CLOSE_DISTANCE, ENEMY_FAR_DISTANCE,
    ENEMY_PROXIMITY_RESPONSE, AUDIO_MENU_VOLUME, AUDIO_RESULT_VOLUME,
    MOEDAS_POR_FASE, PHASE_MUSIC,
)


class AudioManager:
    def __init__(self):
        self.pasta = Path(__file__).resolve().parent / "soundtrack"
        self.estado = None
        self.fase = 0
        self.musica_atual = None
        self.proximidade = 0.0
        self.disponivel = False
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
        except pygame.error as error:
            print(f"Audio indisponivel: {error}. O jogo continuara sem som.")
            return

        # O canal 0 pertence ao loop close; coletas nunca o interrompem.
        pygame.mixer.set_num_channels(max(11, pygame.mixer.get_num_channels()))
        pygame.mixer.set_reserved(11)
        self.canal_close = pygame.mixer.Channel(0)
        self.canais_coin = [pygame.mixer.Channel(i) for i in range(1, 5)]
        self.canais_item = [pygame.mixer.Channel(i) for i in range(5, 8)]
        self.canal_select = pygame.mixer.Channel(8)
        self.canal_click = pygame.mixer.Channel(9)
        self.canal_resultado = pygame.mixer.Channel(10)
        self.efeitos = {
            nome: pygame.mixer.Sound(str(self.pasta / f"{nome}.ogg"))
            for nome in ("coin", "item", "close", "click", "select", "uau", "piorar")
        }
        self.disponivel = True

    def atualizar_estado(self, estado, fase=0):
        if estado == self.estado and fase == self.fase:
            return
        # Guarda o estado anterior
        estado_anterior = self.estado
        fase_anterior = self.fase
        self.fase = fase
        self.estado = estado
        # Pausa a trilha sonora e os efeitos da partida
        if estado == "pausa":
            if self.disponivel:
                pygame.mixer.music.pause()
                self.canal_close.pause()
                for canal in self.canais_coin + self.canais_item:
                    canal.pause()
            return
        # Retoma os sons do ponto em que foram pausados
        if estado_anterior == "pausa" and estado == "jogando" and fase_anterior == fase:
            if self.disponivel:
                pygame.mixer.music.unpause()
                self.canal_close.unpause()
                for canal in self.canais_coin + self.canais_item:
                    canal.unpause()
            return
        if estado != "jogando":
            self.proximidade = 0.0
            if self.disponivel:
                self.canal_close.stop()
                self.canal_close.set_volume(0.0)

        if not self.disponivel:
            return
        # Dialogos mantem a trilha de introducao; telas finais ficam sem trilha.
        musica = ("menu" if estado in ("menu", "dialogo")
                  else PHASE_MUSIC[fase % len(PHASE_MUSIC)] if estado == "jogando" else None)
        if musica != self.musica_atual:
            pygame.mixer.music.stop()
            if musica is not None:
                pygame.mixer.music.load(str(self.pasta / f"{musica}.ogg"))
                pygame.mixer.music.set_volume(AUDIO_MUSIC_VOLUME)
                pygame.mixer.music.play(loops=-1, fade_ms=400)
            self.musica_atual = musica

        if estado in ("menu", "dialogo", "derrota"):
            self.canal_resultado.stop()

        if estado in ("menu", "derrota"):
            for canal in self.canais_coin + self.canais_item:
                canal.stop()

    def tocar_menu(self, confirmar=False):
        if not self.disponivel:
            return
        nome = "click" if confirmar else "select"
        canal = self.canal_click if confirmar else self.canal_select
        if confirmar:
            self.canal_select.stop()
        canal.set_volume(AUDIO_MENU_VOLUME)
        canal.play(self.efeitos[nome])

    def menu_ocupado(self):
        # Permite concluir o clique de SAIR sem bloquear o loop de eventos.
        return self.disponivel and self.canal_click.get_busy()

    def tocar_resultado(self, moedas, ultima_fase=False):
        if not self.disponivel:
            return
        nome = "uau" if ultima_fase or moedas >= MOEDAS_POR_FASE else "piorar"
        self.canal_resultado.set_volume(AUDIO_RESULT_VOLUME)
        self.canal_resultado.play(self.efeitos[nome])

    def tocar_coletas(self, coletados):
        if not self.disponivel:
            return
        for item in coletados:
            if item.hud_index is not None:
                nome, canais, volume = "item", self.canais_item, AUDIO_ITEM_VOLUME
            elif item.tipo == "moeda":
                nome, canais, volume = "coin", self.canais_coin, AUDIO_COIN_VOLUME
            else:
                continue
            # Permite sobrepor coletas rapidas e mantem coin separado de item.
            canal = next((c for c in canais if not c.get_busy()), canais[0])
            canal.set_volume(volume)
            canal.play(self.efeitos[nome])

    def atualizar_proximidade(self, player, monstro, dt):
        if self.estado != "jogando":
            return
        distancia = math.hypot(monstro.x - player.x, monstro.y - player.y)
        alvo = max(0.0, min(1.0,
            (ENEMY_FAR_DISTANCE - distancia)
            / (ENEMY_FAR_DISTANCE - ENEMY_CLOSE_DISTANCE)
        ))
        # Suavizacao independente do FPS para nao dar saltos no volume.
        mistura = -math.expm1(-ENEMY_PROXIMITY_RESPONSE * max(0.0, dt))
        self.proximidade += (alvo - self.proximidade) * mistura
        if alvo == 0.0 and self.proximidade < 0.002:
            self.proximidade = 0.0
        if not self.disponivel:
            return
        if self.proximidade == 0.0:
            self.canal_close.stop()
            self.canal_close.set_volume(0.0)
        else:
            self.canal_close.set_volume(
                AUDIO_CLOSE_MAX_VOLUME * self.proximidade
            )
            if not self.canal_close.get_busy():
                self.canal_close.play(self.efeitos["close"], loops=-1)

    def fechar(self):
        self.proximidade = 0.0
        if self.disponivel:
            pygame.mixer.music.stop()
            pygame.mixer.stop()
