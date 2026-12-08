from math import radians
TILESIZE = 32

ROWS = 50
COLS = 50

MAP_WIDTH = COLS * TILESIZE
MAP_HEIGHT = ROWS * TILESIZE

WINDOW_WIDTH = 960
WINDOW_HEIGHT = 640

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
}
# Configurações do sistema de pontuação
MOEDAS_POR_FASE = 30
PONTOS_POR_MOEDA = 10

