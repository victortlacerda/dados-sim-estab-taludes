# 08 — Limitações e próximos passos

## 8.1 O que o modelo não representa

| Limitação | Efeito esperado | Onde se discute |
|---|---|---|
| Deformação plana (2D) | despreza o efeito 3D, que aumenta o FS em taludes curtos | Artigo 4 (PLAXIS 3D) |
| Mohr-Coulomb elastoplástico perfeito | sem amolecimento nem ruptura progressiva; c′ e φ′ constantes | capítulo 03 |
| Análise drenada | não cobre carregamento rápido nem argilas moles não drenadas | extensão prevista (c = Su) |
| Poropressão hidrostática na vertical, sem fluxo | superestima u sob NA inclinado | capítulo 01, seção 1.3; extensão com percolação |
| Base rígida a 1,5 H | pode limitar rupturas profundas (λ alto) | capítulo 07, seção 7.6 |
| Coesão mínima de 0,1 kPa; c′ = 0 fora do PLAXIS | casos sem coesão só têm LEM e solução analítica | decisões D06 e D13 |
| Camadas horizontais | não cobre camadas inclinadas nem lentes | camada C atual |
| Slide 6.0 | versão antiga do motor de equilíbrio limite; resultados conferidos contra o talude infinito | decisão D10 |
| Malha fixa (fator 0,035) | convergência ainda não demonstrada | capítulo 07, seção 7.6 |
| Busca do Slide com parâmetros padrão (Auto Refine, 25 fatias) | o mínimo pode não ser o global em perfis complexos | conferir avisos de borda no banco |

## 8.2 Próximos passos

1. Terminar as camadas B (os dois programas) e B-sobol.
2. Fazer as verificações pendentes do capítulo 07 (benchmark, malha, fronteiras, Msf, fator F).
3. Comparar superfícies: ajustar a curva do FEM à faixa de Δγ_s e medir a distância à superfície do Slide.
4. Rodar a camada C (multicamadas) e depois a amostragem ativa.
5. Rodar a camada A no Slide (cerca de 4 dias).
6. Escrever os artigos 1 (LEM × FEM variando β) e 2 (ábacos FS–β–λ).
7. Publicar o banco com DOI (Zenodo), como artigo de dados.
