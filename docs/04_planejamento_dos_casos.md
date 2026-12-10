# 04 — Planejamento dos casos

Este capítulo explica como os casos do banco são escolhidos: onde se usa o fatorial completo, onde
a grade adimensional basta e onde é preciso amostrar. Os valores de cada variável estão no
[capítulo 05](05_parametros.md).

## 4.1 O problema do fatorial completo

Num fatorial completo, cada variável recebe k níveis e todos os cruzamentos são calculados: são
k₁ × k₂ × … × k_d casos. O número cresce rápido demais com d. Exemplos do próprio banco:

| Espaço | Combinações | Tempo |
|---|---|---|
| Homogêneo, 6 variáveis, β de 1° em 1°, duas buscas no Slide | cerca de 656 mil cálculos | cerca de 35 dias |
| Mesmo espaço no PLAXIS, duas variantes de ψ | mais de 300 mil cálculos | mais de 200 dias |
| Multicamadas, cerca de 10 variáveis com 5 níveis | cerca de 10 milhões | inviável |

Por isso o banco combina três estratégias.

## 4.2 Redução adimensional (camada B)

Pelo [capítulo 01, seção 1.5](01_fundamentos_estabilidade.md), num talude homogêneo
FS / tan φ′ = G(β, λ, h_w/H, γ_w/γ). Em vez de variar H, γ, c′ e φ′ separadamente, a camada B
varia só β (61 níveis), λ (15 níveis) e o NA (4 situações), com γ fixo. São 3.660 casos que cobrem
o espaço inteiro dos taludes homogêneos, sem repetir casos equivalentes.

## 4.3 Fatorial completo onde ele cabe (camada A)

No Slide, cada cálculo circular leva cerca de 4 s. A camada A faz o fatorial completo das variáveis
dimensionais (H, β de 5° em 5°, γ, c′, φ′, NA), com a busca não circular numa amostra fixa de 10 %.
Ela serve a dois fins: conferir a redução adimensional com dados reais e oferecer um banco grande
para modelos de aprendizado de máquina.

A amostra de 10 % é sorteada de forma fixa pelo identificador do caso (resto da divisão do hash por
10), para ser reprodutível.

## 4.4 Sequência de Sobol (camada B-sobol)

A sequência de Sobol (1967) é uma sequência de **baixa discrepância**: seus pontos preenchem o
hipercubo [0, 1]^d de forma muito mais uniforme do que sorteios independentes, sem aglomerados nem
vazios. A discrepância (o maior desvio entre a fração de pontos dentro de uma caixa e o volume da
caixa) cai com n aproximadamente como (log n)^d / n, contra 1/√n do sorteio comum.

No banco, ela é usada para **testar uma hipótese no espaço inteiro**: os 2.048 pontos espalham
H, β, γ, c′, φ′ e NA, e a pergunta é se casos com o mesmo β e o mesmo λ dão o mesmo FS / tan φ′.
H é amostrado em escala logarítmica (de 2 a 40 m), para que taludes baixos não fiquem raros. O
gerador usa `scipy.stats.qmc.Sobol` com embaralhamento (*scramble*) e semente fixa.

## 4.5 Latin Hypercube (camada C)

No Latin Hypercube (McKay, Beckman e Conover, 1979), a faixa de cada variável é dividida em n
fatias de mesma probabilidade, e cada fatia recebe exatamente um ponto; as fatias das variáveis são
combinadas ao acaso. Com n pontos, cada variável fica coberta de ponta a ponta em n níveis, qualquer
que seja o número de variáveis. É a amostragem clássica de análises de confiabilidade e de
superfícies de resposta.

A camada C (multicamadas) usa Latin Hypercube em 10 dimensões: altura, inclinação, NA, tipo de
perfil, γ, resistência da camada forte, razão de resistência fraca/forte, profundidade da interface e
espessura da camada fraca. O gerador usa `scipy.stats.qmc.LatinHypercube` com semente fixa.

## 4.6 Amostragem ativa (próxima etapa)

Depois da primeira rodada da camada C, os casos seguintes serão escolhidos onde o equilíbrio limite
e os elementos finitos mais discordam (ou onde um modelo substituto treinado no banco é mais
incerto). Isso concentra o tempo de máquina onde está a informação nova.

## 4.7 Camada de sensibilidade (S)

Não é amostragem, e sim um teste de controle: 8 taludes de referência com E = 10, 30 e 100 MPa e
ν = 0,25; 0,30 e 0,35, para mostrar que o FS não depende da rigidez (capítulo 07, seção 7.3).

## 4.8 Reprodutibilidade

- Cada caso recebe um identificador igual aos 16 primeiros caracteres do SHA-1 dos seus parâmetros
  em JSON ordenado. O mesmo talude gera sempre o mesmo id, e gerar uma camada duas vezes não duplica
  casos.
- As sementes de Sobol e de Latin Hypercube são fixas no código (`geo/casos.py`).

## Faixa foco (D26)

O projeto se concentra nos solos mais comuns em taludes de corte e aterro:

| Parâmetro | Faixa foco |
|---|---|
| c' | 5 a 30 kPa |
| φ' | 25° a 35° |
| H | 2 a 20 m |
| γ | 16 a 21 kN/m³ |

Em termos adimensionais, essa caixa vai de **λ = 0,017** (H = 20 m, c' = 5 kPa, φ' = 35°) a
**λ = 2,0** (H = 2 m, c' = 30 kPa, φ' = 25°). Os taludes baixos são os que têm λ alto:

| H (m) | λ mínimo | λ máximo |
|---|---|---|
| 2 | 0,17 | 2,0 |
| 3 | 0,11 | 1,3 |
| 4 | 0,09 | 1,0 |
| 5 | 0,07 | 0,8 |
| 10 | 0,03 | 0,4 |
| 20 | 0,02 | 0,2 |

Por isso toda a grade de λ da camada B (0,02 a 2) está dentro da faixa foco: λ = 2 com H = 10 m
é numericamente c' = 208 kPa, mas pela redução adimensional representa um talude de 2 m com
c' = 30 kPa e φ' = 25°. A B-sobol serve justamente para provar essa equivalência.

Cada caso recebe uma etiqueta `faixa` (função `geo.casos.faixa`):

- **foco**: dentro da caixa acima (na camada B, todos os casos com c' > 0: 3416 de 3660);
- **referencia**: c' = 0, comparado com a solução do talude infinito;
- **estendida**: fora da caixa, só para completar curvas e testar a redução adimensional.

A B-sobol tem 1280 casos: 1024 na faixa foco (H log-uniforme de 2 a 20 m) e 256 na estendida
(H de 2 a 40 m, φ' de 15° a 45°, c' de 0 a 50 kPa, λ ≤ 2). A camada C tem H de 2 a 20 m e φ' da
camada forte de 25° a 35°; a camada fraca continua abaixo dessa faixa de propósito, porque
representa uma descontinuidade.
