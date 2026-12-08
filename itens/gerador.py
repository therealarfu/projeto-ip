import pygame
from settings import COLS, ROWS, MOEDAS_POR_FASE    
from collectibles import Collectible, CollectibleManager, sortear_posicoes_livres
from pathlib import Path

def carregar_sprite(caminho):
    return pygame.image.load(caminho).convert_alpha()

def criar_coletaveis_fase(
    game_map, hud_module, qtd_moedas=MOEDAS_POR_FASE
):
    # Localiza a pasta de imagens na raiz do projeto
    pasta_imagens = Path(__file__).resolve().parent.parent / "imagens"

    # Obtém os nomes dos arquivos da fase atual
    arquivos = hud_module.ARQUIVOS_POR_FASE[hud_module.fase]

    # Cria os coletáveis específicos da fase
    itens_unicos = []

    for i, arquivo in enumerate(arquivos):
        itens_unicos.append({
            "tipo": arquivo[:-4],
            "sprite": carregar_sprite(pasta_imagens / arquivo),
            "hud_index": i,
        })

    # Carrega a moeda personalizada com o símbolo do CIn
    sprite_moeda = carregar_sprite(pasta_imagens / "moeda_cin.png")

    # sorteia todas as posições de uma vez se repetição
    total_itens = len(itens_unicos) + qtd_moedas
    posicoes = sortear_posicoes_livres(game_map, total_itens, COLS // 2, ROWS // 2)

    lista_itens= []

    # posiciona os itens unicos
    for i, dados in enumerate(itens_unicos):
        col, row = posicoes[i]
        lista_itens.append(
            Collectible(
                col=col,
                row=row,
                tipo=dados["tipo"],
                sprite=dados["sprite"],
                hud_index=dados["hud_index"],
            )
        )

    # posiciona as moedas
    for col, row in posicoes[len(itens_unicos):]:
        lista_itens.append(
            Collectible(
                col=col,
                row=row,
                tipo="moeda",
                sprite=sprite_moeda,
                valor=1,altura_escala=0.25,
            )
        )
    return CollectibleManager(game_map, lista_itens)    
