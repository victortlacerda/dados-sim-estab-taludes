# Roadmap — dados-sim-estab-taludes

## Etapas (visão geral)

| # | etapa | situação | onde está |
|---|---|---|---|
| 1 | Geometria, casos e fila retomável | ✅ | `geo/`, docs/04 |
| 2 | Piloto e validação (talude infinito, E e ν) | ✅ | docs/07 |
| 3 | Camadas B, B-sobol, BE e BP nos dois programas | ✅ | `banco.sqlite` (fora do Git) |
| 4 | Verificações (solução teórica, malha, fronteiras, busca); falta o benchmark de Griffiths e Lane | ⚠️ | docs/07 §7.6 |
| 5 | Camadas C (multicamadas) e A | ⬜ | docs/08 |
| 6 | Artigo 1: rascunho v1 escrito; Artigo 2 (ábacos): rascunho v1 em `artigos/artigo2_abacos.md` | ⏳ | README |

## Próximos passos para fechar o artigo

- [x] Terminar a camada B e gerar as figuras do Artigo 1 em `figuras/`.
- [ ] Benchmark de Griffiths e Lane (1999); autores; modelo do congresso (lista no fim do README).
- [ ] Publicar o banco no Zenodo (DOI) e citar no artigo.

Legenda: ✅ feito · ⚠️ feito com pendência · ⏳ em andamento · ⬜ não iniciado

---

## Roadmap detalhado (histórico do projeto)

---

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

