from math import radians
TILESIZE = 32
ROWS = 50
COLS = 50
MAP_WIDTH = COLS * TILESIZE
MAP_HEIGHT = ROWS * TILESIZE
WINDOW_WIDTH = 960
WINDOW_HEIGHT = 540
FOV = radians(60)
RES = 4
NUM_RAYS = WINDOW_WIDTH // RES
FPS = 60

WALL_HEIGHT = TILESIZE
WALL_WIDTH = TILESIZE
LIGHT_LEVEL = 60
# 0 = caminho livre. Todo ID positivo representa uma parede solida.
WALL_TEXTURES = {
    1: "wall0000.tga",   # Pedra cinza: corredores centrais.
    2: "wall0032.tga",   # Tijolo vermelho: ala antiga.
    3: "wall0046.tga",   # Pedra com musgo: ala abandonada.
    4: "wall0022.tga",   # Madeira: deposito.
    5: "wall0068.tga",   # Tijolo branco: enfermaria.
    6: "wall0024.tga",   # Metal rebitado: manutencao.
    7: "wall0028.tga",   # Paineis verdes: laboratorio.
    8: "wall0058.tga",   # Parede com sangue: marcas de perigo.
    9: "wall0066.tga",   # Caveira: pontos de referencia.
    10: "wall0106.tga",  # Rocha escura: porao.
    11: "wall0118.tga",  # Metal liso: portas seladas decorativas.
    12: "wall0054.tga",  # Aviso: acesso a areas perigosas.
        # Novas texturas do CIn
    13: "wall0126.tga",  # Parede de laboratorio
    14: "wall0127.tga",  # Porta enferrujada
    15: "wall0128.tga",  # Servidores
    16: "wall0129.tga",  # Monitor danificado
}
# Configurações do sistema de pontuação
MOEDAS_POR_FASE = 30
PONTOS_POR_MOEDA = 10
# Custo para recomeçar a fase após uma derrota
CUSTO_REINICIO_FASE = 10
# Audio: volumes de 0 (silencio) a 1 (maximo).
AUDIO_MUSIC_VOLUME = 0.30
AUDIO_COIN_VOLUME = 0.70
AUDIO_ITEM_VOLUME = 0.80
AUDIO_CLOSE_MAX_VOLUME = 0.65
# Distancias no mundo: a tensao cresce entre 12 e 2 blocos.
ENEMY_CLOSE_DISTANCE = 2 * TILESIZE
ENEMY_FAR_DISTANCE = 12 * TILESIZE
ENEMY_PROXIMITY_RESPONSE = 4.0
# Fracao da iluminacao normal quando o inimigo esta muito perto.
# LIGHT_LEVEL = 60 passa gradualmente a 24 com fator 0.40.
ENEMY_LIGHT_MIN_FACTOR = 0.40

# Efeitos de navegacao e de conclusao de fase.
AUDIO_MENU_VOLUME = 0.65
AUDIO_RESULT_VOLUME = 0.80

# Movimento, camera e stamina (valores por segundo, exceto a sensibilidade).
PLAYER_MOVE_SPEED = 200
PLAYER_SPRINT_MULTIPLIER = 1.20
MOUSE_SENSITIVITY = 0.003  # Radianos por pixel horizontal do mouse.
STAMINA_MAX = 100.0
STAMINA_DRAIN_RATE = 20.0
STAMINA_REGEN_RATE = 15.0
MONSTER_SPEED_FACTORS = (0.60, 0.70, 0.80)

# Controle: zona morta e velocidade horizontal da camera.
GAMEPAD_DEADZONE = 0.20
GAMEPAD_LOOK_SPEED = radians(180)
MONSTER_SPAWN_MIN_DISTANCE = 18 * TILESIZE
