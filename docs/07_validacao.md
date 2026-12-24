# 07 — Validação e controles

Este capítulo reúne as verificações feitas até agora, com os números medidos, e as que ainda faltam
antes de qualquer conclusão ir para um artigo.

## 7.1 Talude infinito (c′ ≈ 0, seco)

Para talude seco sem coesão, o FS exato é tan φ′ / tan β (capítulo 01, seção 1.4). Piloto, H = 10 m:

| β | φ′ | Talude infinito | Morgenstern-Price (circular) | PLAXIS ψ = 0 | PLAXIS ψ = φ′ |
|---|---|---|---|---|---|
| 15° | 35° | 2,61 | 2,66 | 2,65 | 2,66 |
| 30° | 35° | 1,21 | 1,25 | 1,21 | 1,26 |

Os dois programas ficam a até 4 % da solução exata. A pequena diferença para cima vem da coesão mínima
de 0,1 kPa (capítulo 03, seção 3.9) e de a superfície real ter profundidade finita. O caso de 15°
com ψ = 0 levou 738 s e motivou a decisão D13.

## 7.2 Mesma geometria nos dois programas

O contorno, as regiões de solo e o NA saem de uma única função (`geo/geometria.py`). O teste
automático confere que a soma das áreas das regiões é igual à área do contorno em 200 perfis
multicamadas sorteados, e o piloto foi conferido visualmente nas duas telas (PLAXIS e Slide).

## 7.3 Sensibilidade a E e ν (camada S)

8 taludes (β de 30° e 60°; dois solos; seco e NA a meia altura) × E = 10, 30 e 100 MPa ×
ν = 0,25; 0,30 e 0,35, nas duas variantes de ψ: 144 cálculos.

| Resultado | Valor |
|---|---|
| desvio máximo do FS em relação a E = 30 MPa, ν = 0,3 | **1,15 %** |
| desvio máximo com ψ = φ′ | 0,48 % |
| desvio máximo com ψ = 0 | 1,15 % (taludes de 60° com FS < 1) |

Conclusão: a escolha de E e ν não afeta as conclusões do banco (capítulo 05, seção 3).

## 7.4 Primeira comparação LEM × FEM (camada B, β = 15° a 18°, 206 casos)

Diferença relativa (FS_LEM − FS_FEM) / FS_FEM, com o FEM em ψ = 0:

| Método | Mediana | Média | Faixa |
|---|---|---|---|
| Morgenstern-Price, circular | 1,7 % | 3,1 % | −0,8 % a 16,2 % |
| Bishop simplificado | 1,8 % | 3,1 % | −1,0 % a 16,3 % |
| Fellenius | −4,9 % | −3,6 % | −9,8 % a 14,0 % |

Outras observações:

- A busca não circular dá FS igual ou até 3 % menor que a circular, como deve ser.
- ψ = φ′ dá FS em média 0,7 % maior que ψ = 0 (máximo 3,8 %).
- Nos taludes muito resistentes (λ = 2, FS de 8 a 11), o equilíbrio limite fica 11 % a 16 % acima do
  FEM. A hipótese é a ruptura profunda encostar na base rígida a 1,5 H (seção 7.6).

Esses números são preliminares (início da camada B) e servem para conferir a coerência do banco.

## 7.5 Casos com FS < 1 e resistência majorada

Num talude de 60°, c′ = 5 kPa, φ′ = 25° (FS < 1), o PLAXIS deu 0,555 com ψ = 0 e 0,624 com ψ = φ′:
12 % de diferença, bem acima dos demais casos. Pode ser efeito real da dilatância em talude íngreme
ou efeito do estado inicial calculado com a resistência majorada (capítulo 03, seção 3.5). A
verificação prevista é comparar com o Slide nesses casos e refazer alguns com outro fator F.

## 7.6 Verificações pendentes

| Verificação | Por quê | Como |
|---|---|---|
| Benchmark de Griffiths e Lane (1999) | confirmar o pipeline contra um caso publicado | reproduzir os exemplos homogêneos do artigo nos dois programas |
| Convergência da malha | o FS do FEM depende da malha | refinar até o FS variar menos de 1 % num conjunto de casos |
| Profundidade da base (D) e distâncias laterais | a base rígida pode limitar rupturas profundas (seção 7.4) | repetir casos de λ alto com D = 2,5 H e 4 H |
| Incremento de Msf de 0,5 (λ ≥ 1) | confirmar que muda só o tempo | refazer uma amostra com o padrão 0,1 |
| Fator F nos taludes com FS < 1 | confirmar que o FS não depende de F | refazer uma amostra com outro F |
| Redução adimensional com NA | γ_w/γ entra quando há água (capítulo 01, seção 1.5) | camada B-sobol |
| Superfície FEM × LEM | comparar mecanismos, não só o FS | ajustar curva à faixa de Δγ_s e medir distância à superfície do Slide |

## Malha, tamanho do modelo e tração na crista (camadas M e T, 14/12/2026)

**Malha e tamanho do modelo (D27).** Com malha 0,015 (a camada B usa 0,035), o fator de segurança (FS)
do PLAXIS muda de −3 % a +1 % para λ ≥ 0,2, e quase sempre para baixo. Para λ = 0,05 (ruptura rasa)
a sensibilidade chega a −11 %. Com o modelo bem maior (D = 3H, Lp = 3H, Lc = 4H), −2 % a +2 % na
maioria dos casos. A diferença entre PLAXIS e equilíbrio limite nos taludes íngremes não é numérica.

**Tração na crista (D28).** Para β ≥ 60° e λ ≥ 0,65:

| Comparação (PLAXIS × Spencer circular) | Diferença |
|---|---|
| PLAXIS com corte de tração × Slide sem trinca (camada B) | −15 % a −22 % |
| PLAXIS sem corte de tração × Slide sem trinca | −7 % a −12 % |
| PLAXIS com corte de tração × Slide com trinca de Rankine | +2 % a +6 % |

O equilíbrio limite sem trinca aceita tensão normal negativa na base das fatias perto da crista e
superestima o FS dos taludes íngremes e coesivos; a maior parte da diferença em relação ao PLAXIS vem
daí. Com λ = 0,2 e β = 45°, os efeitos ficam abaixo de 5 %.

**Lei de fluxo (D29).** PLAXIS sem corte de tração, ψ = 0 × ψ = φ' (diferença em relação ao Spencer
circular sem trinca):

| Caso | ψ = 0 | ψ = φ' |
|---|---|---|
| λ = 0,2, β 45° a 75° | −3 % a 0 % | 0 % a +5 % |
| λ = 0,65 e 2, β 60° a 75° | −6 % a −12 % | −5 % a −12 % |

Para λ baixo, a dilatância explica a diferença que sobrava. Para λ alto, não: o resíduo de −5 % a
−12 % fica sem explicação nos testes feitos até aqui (malha, domínio, tração, lei de fluxo).

## Redução adimensional refeita e revisão das conclusões (21/12/2026)

Feita sobre `tabela_casos.csv` (D32), já com os casos de NA na crista e β ≥ 54° corrigidos (D30).

**Redução adimensional**, faixa foco, 256 casos da B-sobol por condição; erro absoluto mediano (p95):

| Condição | Spencer circular | Spencer mínimo | PLAXIS (ψ = 0) |
|---|---|---|---|
| Seco | 0,4 % (1,8 %) | 0,4 % (2,1 %) | 0,5 % (3,1 %) |
| NA no pé | 0,5 % (2,4 %) | 0,6 % (3,1 %) | 0,6 % (2,5 %) |
| NA a meia altura | 0,6 % (2,7 %) | 0,7 % (3,4 %) | 0,8 % (2,8 %) |
| NA na crista | 1,2 % (5,7 %) | 1,5 % (6,7 %) | 1,5 % (4,7 %) |

Com NA na crista, o erro cresce com γ (cerca de 1 % por kN/m³; correlação 0,47 no Slide e 0,59 no
PLAXIS): γw/γ explica parte do erro, não todo.

**Correções ao que foi registrado antes:**

1. *Taludes com β > 60°.* A diferença de −15 % em relação ao Spencer mínimo não prova que a forma da
   superfície não influi. A busca não circular deu FS maior que a circular em 38 % (seco), 54 % (NA no
   pé), 52 % (meia altura) e 86 % (NA na crista) desses casos, e aí o "mínimo" é só o circular. Nos
   casos secos em que ela funcionou (130 de 210) a diferença é a mesma (−16 %). Com NA na crista só 30
   de 210 funcionaram, com −7 %: não dá para concluir.
2. *Tração na crista.* A camada T só tem taludes secos. A explicação não foi testada com NA.
3. *Trinca no Slide.* Para β = 45° e λ = 0,2 a trinca não reduziu o FS circular (+1,6 %); nos outros
   14 casos reduziu de 2 % a 26 %.
4. *Resíduo para λ ≥ 0,65 e β ≥ 60°*, PLAXIS sem corte de tração: contra o Spencer mínimo é de −4 % a
   −9 % (contra o circular, −6 % a −12 %), e +2 % em β = 60°, λ = 2. A forma da superfície explica parte.
5. *β ≤ 45°.* A concordância de 1 % a 2 % vale seco e com NA até meia altura; com NA na crista a
   mediana é −4 % a −5 %.

> **Atenção (D33, 21/12/2026):** nos taludes com NA, o Slide das camadas B e B-sobol usou γ abaixo do NA
> e o PLAXIS usou γsat = γ + 2. As comparações entre os dois programas com NA acima não valem e serão
> refeitas. A verificação da redução adimensional continua válida dentro de cada programa.

## Rodada final e busca exaustiva de Bishop (23/12/2026, D36)

Substitui as comparações anteriores com NA. Faixa foco, camadas B e B-sobol; mediana [percentis 5 e 95].

**Busca do Slide.** (FS do Slide / FS do Bishop exaustivo − 1), sem trinca:

| Condição | β 15° a 30° | β 30° a 45° | β 45° a 60° | β 60° a 75° |
|---|---|---|---|---|
| Seco | +0,3 % [+0,1; +0,6] | +0,3 % [+0,2; +0,8] | +0,6 % [+0,2; +1,5] | +1,2 % [−3,4; +2,7] |
| NA no pé | +2,5 % [+0,2; +11,8] | +0,3 % [+0,2; +2,1] | +0,6 % [+0,2; +1,5] | +1,2 % [−3,4; +2,5] |
| NA a meia altura | +2,6 % [+1,2; +12,6] | +0,6 % [+0,2; +3,6] | +0,9 % [+0,2; +2,0] | +1,2 % [−3,4; +2,8] |
| NA na crista | +1,8 % [+0,6; +6,2] | +0,5 % [+0,3; +3,6] | +0,9 % [+0,4; +1,8] | +1,4 % [−3,3; +2,8] |

**Equilíbrio limite × elementos finitos.** (Bishop exaustivo, menor entre sem trinca e com trinca seca /
PLAXIS com ψ = φ' e corte de tração − 1):

| Condição | β 15° a 30° | β 30° a 45° | β 45° a 60° | β 60° a 75° |
|---|---|---|---|---|
| Seco | +0,7 % [−0,1; +1,8] | +0,8 % [−0,9; +2,2] | −0,7 % [−3,6; +2,0] | −3,2 % [−5,7; +0,6] |
| NA no pé | +1,3 % [+0,5; +2,5] | +1,0 % [−0,6; +2,5] | −0,7 % [−3,6; +1,8] | −3,2 % [−5,8; +0,5] |
| NA a meia altura | +1,1 % [+0,2; +2,2] | +1,6 % [−0,2; +2,6] | −0,7 % [−3,9; +1,7] | −3,4 % [−5,6; +0,8] |
| NA na crista | +1,8 % [+1,0; +3,3] | +2,9 % [+0,0; +4,7] | +0,3 % [−1,6; +3,7] | −1,9 % [−4,5; +2,3] |

Nos 4440 taludes da faixa foco, 96 % ficam a até ±5 % e 80 % a até ±3 % (extremos −6,6 % e +12,0 %).

**Dilatância.** FS com ψ = φ' em relação a ψ = 0: +13 % (λ ≤ 0,03), +8,7 % (0,03 a 0,08), +4,5 % (0,08 a 0,15),
+2,3 % (0,15 a 0,35), +0,6 % (0,35 a 0,7) e +0,1 % (λ > 0,7). Para λ baixo, parte vem da dispersão numérica do
ψ = 0: 81 pontos da camada B ainda fogem mais de 4 % da tendência em β, contra 4 com ψ = φ'.

**Redução adimensional** (B-sobol, 256 casos por condição), erro absoluto mediano (p95): PLAXIS ψ = φ' 0,4 % (1,8 %)
seco, 0,6 % (1,8 %) NA no pé, 0,6 % (2,3 %) meia altura, 1,3 % (4,0 %) crista.

## Slide com NA completo × PLAXIS (24/12/2026, D38)

Slide, menor FS entre sem trinca e com trinca seca de Rankine, em relação ao PLAXIS com ψ = φ' e corte de tração. Faixa
foco, 4440 taludes; mediana [percentis 5 e 95]. Bishop simplificado:

| Condição | β 15° a 30° | β 30° a 45° | β 45° a 60° | β 60° a 75° |
|---|---|---|---|---|
| Seco | +1,1 % [+0,1; +2,2] | +1,1 % [−0,7; +2,5] | −0,2 % [−3,4; +2,2] | −2,8 % [−5,6; +2,4] |
| NA no pé | +1,7 % [+0,8; +2,8] | +1,3 % [−0,4; +3,0] | −0,3 % [−3,4; +2,2] | −2,7 % [−5,7; +2,9] |
| NA a meia altura | +1,6 % [+0,6; +2,5] | +2,0 % [+0,0; +3,2] | −0,4 % [−3,6; +2,1] | −2,9 % [−5,5; +2,6] |
| NA na crista | +2,4 % [+1,4; +3,7] | +3,4 % [+0,4; +5,1] | +0,9 % [−1,2; +4,0] | −1,5 % [−4,2; +4,2] |

Por método, todos os taludes da faixa foco:

| Método | Mediana [p5; p95] | Até ±5 % |
|---|---|---|
| Bishop simplificado | +0,9 % [−4,6; +3,7] | 95,5 % |
| Spencer | +0,5 % [−5,1; +3,5] | 93,5 % |
| Morgenstern-Price (meio seno) | +0,5 % [−5,1; +3,5] | 93,6 % |
| Janbu corrigido | −2,4 % [−5,6; +0,9] | 88,8 % |
| Fellenius | −4,8 % [−7,2; −0,1] | 54,7 % |
| Janbu simplificado | −8,4 % [−11,3; −4,0] | 9,1 % |

Sem trinca, o Spencer fica +8,7 % a +12,5 % acima do PLAXIS (mediana) para β ≥ 60°. Os maiores desvios do Bishop (+8 % a +12,5 %)
estão em λ = 0,02 com β ≈ 70° e em λ = 2 com NA na crista (β = 55° e 72°, pontos do PLAXIS ainda fora da tendência).
