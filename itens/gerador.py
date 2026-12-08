import pygame
from settings import COLS, ROWS         
from collectibles import Collectible, CollectibleManager, sortear_posicoes_livres
from pathlib import Path


def carregar_sprite(caminho):
    return pygame.image.load(caminho).convert_alpha()

def criar_sprite_moeda(cor, tamanho=32):
    surf = pygame.Surface((tamanho, tamanho), pygame.SRCALPHA)
    pygame.draw.circle(surf, cor, (tamanho // 2, tamanho // 2), tamanho // 3)
    return surf

def criar_coletaveis_fase(game_map, hud_module, qtd_moedas=30):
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

    # sprite de uma moeda dourada
    sprite_moeda = criar_sprite_moeda(hud_module.DOURADO)

    # sorteia todas as posições de uma vez se repetição
    total_itens = len(itens_unicos) + qtd_moedas
    posicoes = sortear_posicoes_livres(game_map, total_itens, COLS // 2, ROWS // 2)

    lista_itens= []

    # posiciona os itens unicos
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
                valor=1,
            )
        )
    return CollectibleManager(game_map, lista_itens)    
