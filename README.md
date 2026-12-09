# PROJETO IP

## 12/11/2026 — Primeira reunião

- Definição do tema: Desafios do Primeiro Período.
- Algoritmo a ser implementado: Raycasting.
- Definição das disciplinas como fases do jogo.
- Ideia de enfrentar um desafio proposto pelo professor em cada fase.
- Na fase de Stefan, após vencer, o jogador visualizaria a ponte.

## 16/11/2026

- Implementação da primeira versão do raycasting.
- Vídeo utilizado: https://www.youtube.com/watch?v=E18bSJezaUE

## 25/11/2026

- Adição da colisão entre o jogador e as paredes.

## 29/11/2026

- Implementação do algoritmo A\* do monstro.
- Vídeo utilizado: https://www.youtube.com/watch?v=fTtYzHfGlyk&t=4198s

## 30/11/2026

- Implementação da movimentação do monstro em perseguição ao jogador.
- Adição do ambiente de testes 2D para visualização.

## 03/12/2026

- Adição das texturas das paredes.
- Implementação da iluminação.
- Desenvolvimento do novo mapa da fase 1.
- Aumento da resolução do jogo.

## 04/12/2026

- Implementação da detecção de colisão entre o monstro e o jogador.
- Atualização do ambiente de testes 2D.

## 05/12/2026 a 07/12/2026

- Implementação do HUD.
- Implementação do menu inicial.
- Definição do nome do jogo: Colete e corra: Não é trivial.
- Implementação da renderização do sprite do monstro.
- Implementação da perspectiva e da oclusão dos sprites pelas paredes.
- Otimização da renderização de sprites próximos ao jogador.
- Implementação da tela de derrota.
- Implementação da reinicialização da partida.
- Adição das imagens dos coletáveis das quatro fases.
- Implementação do sistema de coleta por proximidade.
- Integração das funcionalidades desenvolvidas nas diferentes branches.

## 08/12/2026

- Implementação e integração da distribuição aleatória dos coletáveis pelo labirinto.
- Adição de 30 moedas distribuídas aleatoriamente.
- Utilização da distância de Manhattan para estabelecer uma distância mínima entre os coletáveis e a posição inicial do jogador.
- Implementação do sorteio de posições sem repetição.
- Modularização do sistema de geração dos coletáveis.
- Adaptação do gerador para os objetos específicos das quatro fases.
- Implementação da conclusão da fase CAD após a coleta dos três objetos obrigatórios.
- Implementação da tela de vitória da fase.
- Implementação do sistema de pontuação, atribuindo 10 pontos por moeda coletada.
- Implementação do retorno ao menu após a vitória.
- Criação e implementação de uma moeda personalizada com o símbolo do CIn.
- Atualização do ícone de moedas no HUD.
- Implementação da animação de rotação das moedas utilizando funções trigonométricas.
- Correção da renderização das fatias dos sprites.
- Testes de funcionamento da fase CAD.
- Adicionado música para o MENU e para o jogo
- Adicionado efeitos sonoros para moedas, coletáveis, nivan e ao menu
- Adicionado efeito de nervosismo ao ficar perto do monstro
- Adicionado sistema de STAMINA
- Reformulação da movimentação do jogo (WASD + MOUSE)
- Adicionado suporte para controle
- Adicionado Tela Cheia
- Mudança na posição inicial do monstro
- Monstro fica mais rápido ao jogador pegar itens