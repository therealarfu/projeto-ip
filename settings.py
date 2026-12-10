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
    17: "wall0001.tga",
    18: "wall0108.tga",
    19: "wall0109.tga",
    20: "wall0012.tga",
    21: "wall0014.tga",
    22: "wall0008.tga",
    23: "wall0067.tga",
    24: "wall0125.tga",
    25: "wall0119.tga",
    26: "wall0069.tga",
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
STAMINA_REGEN_RATE = 30.0  # Parado: recupera tudo em cerca de 3,3 s.
STAMINA_WALK_REGEN_RATE = 6.0  # Caminhando: recupera tudo em cerca de 16,7 s.
MONSTER_SPEED_FACTORS = (0.60, 0.70, 0.80)

# Controle: zona morta e velocidade horizontal da camera.
GAMEPAD_DEADZONE = 0.20
GAMEPAD_LOOK_SPEED = radians(180)
MONSTER_SPAWN_MIN_DISTANCE = 18 * TILESIZE

# IDs usados por fase; os arquivos GRID originais mantem a mesma geometria.
PHASE_WALL_PALETTES = (
    (17, 2, 3, 18, 19),       # Fase 1: 0001, 0032, 0046, 0108, 0109.
    (13, 14, 15, 16),        # Fase 2: 0126, 0127, 0128, 0129.
    (20, 21, 22, 23, 24),    # Fase 3: 0012, 0014, 0008, 0067, 0125.
    (25, 26, 2, 7, 6, 4),   # Fase 4: 0119, 0069, 0032, 0028, 0024, 0022.
)

# Trilha especifica de cada fase (sem extensao).
PHASE_MUSIC = ("game", "fase2", "fase3", "fase4")
MINIMAP_CELL_SIZE = 4
MINIMAP_MARGIN = 16
MINIMAP_PADDING = 6
MINIMAP_REVEAL_RADIUS = 5
