# dados-sim-estab-taludes — banco sintético de estabilidade de taludes: equilíbrio limite × elementos finitos

> Série **artigos-dados** · pasta local `C:\Users\User\artigos-dados\dados-sim-estab-taludes` · situação em 24/12/2026: **cálculos do Artigo 1 concluídos; primeira versão do rascunho escrita (abaixo)**

## Tema

Banco sintético de estabilidade de taludes com **equilíbrio limite (Slide 6.0)** e **elementos finitos (PLAXIS 2D,
redução de resistência)**, gerado numa fila que roda sozinha no PC com as licenças.

## Artigos previstos com este banco

| artigo | tema | situação |
|---|---|---|
| **1** | equilíbrio limite × elementos finitos em taludes homogêneos, secos e com nível d'água | **rascunho neste README** |
| 2 | ábacos e equação do fator de segurança em função de β e λ | **[rascunho](artigos/artigo2_abacos.md)** |
| 3 | taludes com várias camadas | piloto concluído (D43); falta o banco de cálculo |
| 4 | efeito 3D (PLAXIS 3D) | não iniciado |
| de dados | publicação do banco com DOI | não iniciado |

Cada artigo terá o próprio repositório quando for escrito; o Artigo 1 fica aqui, junto dos dados.

## Principais resultados

- 4440 taludes na faixa de solos usuais (c′ 5 a 30 kPa, φ′ 25° a 35°, H 2 a 20 m), secos e com nível d'água.
- Bishop simplificado, Spencer e Morgenstern-Price ficam a até ±5 % do PLAXIS (ψ = φ′) em 93 % a 96 % deles.
- Em taludes íngremes, isso só vale com trinca de tração na crista.
- Detalhes e verificações: [docs/07](docs/07_validacao.md) e [DECISOES.md](DECISOES.md).

## Organização do repositório

| caminho | conteúdo |
|---|---|
| `README.md` | introdução e rascunho do Artigo 1 |
| `ROADMAP.md` | etapas e próximos passos |
| `DECISOES.md` | registro das decisões, D01 a D39 |
| `geo/, controle.py, progresso.py` | código da fila |
| `docs/` | capítulos 00–09 e manual técnico anterior |
| `windows/` | atalhos .bat |
| `figuras/` | `artigo1/`: figuras do Artigo 1 e o script que as gera |
| `validacao/` | Bishop com busca exaustiva, usado para conferir o Slide |
| `referencias/` | referências ABNT |

## Relação com outros repositórios

- Automação: `victortlacerda/slide2-automacao` e `victortlacerda/plaxis2d-automacao` (em `vendor/` no PC, fora do Git).
- **dados-sim-forca-horizontal** segue o mesmo raciocínio para estacas.

---

# Rascunho do artigo 1

> Versão 1, de 24/12/2026. Texto entre **[colchetes]** é o que falta. Números gerados por
> `figuras/artigo1/figuras_artigo1.py` a partir de `tabela_casos.csv`.

**Título:** Equilíbrio limite e elementos finitos em taludes homogêneos secos e com nível d'água: fator de segurança em 4440 casos

**Title:** Limit equilibrium and finite elements in dry and wet homogeneous slopes: factor of safety in 4440 cases

**Autores:** [AUTORES — nome completo, filiação, cidade, e-mail; coautores, se houver]

## RESUMO

O fator de segurança (FS) de taludes é calculado na prática por métodos de equilíbrio limite, e o uso de elementos finitos com redução de resistência é crescente. As comparações entre os dois costumam usar poucos taludes. Este artigo compara nove métodos de equilíbrio limite (Slide 6.0) com a redução de resistência (PLAXIS 2D) em 4440 taludes homogêneos com inclinação de 15° a 75°, secos e com nível d'água (NA) no pé, a meia altura e na crista, em solos com coesão de 5 a 30 kPa e ângulo de atrito de 25° a 35°. Os métodos de Bishop simplificado, Spencer e Morgenstern-Price ficaram a até ±5 % dos elementos finitos em 93 % a 96 % dos taludes, com ou sem água, desde que se considere uma trinca de tração na crista. Sem a trinca, o Spencer superestimou o FS em 10,9 % (mediana) nos taludes de 60° ou mais. Fellenius e Janbu simplificado ficaram, na mediana, 4,8 % e 8,4 % abaixo. A dilatância só foi relevante com coesão relativa baixa: usar ψ = φ′ em vez de ψ = 0 aumentou o FS em 13 % para λ = 0,02 e em menos de 1 % para λ ≥ 0,4.

**PALAVRAS-CHAVE:** Estabilidade de taludes; equilíbrio limite; elementos finitos; redução de resistência; trinca de tração.

## ABSTRACT

In practice, the factor of safety (FS) of slopes is calculated with limit equilibrium methods, while finite element strength reduction is increasingly used. Comparisons between the two usually rely on a few slopes. This paper compares nine limit equilibrium methods (Slide 6.0) with strength reduction (PLAXIS 2D) in 4440 homogeneous slopes inclined from 15° to 75°, dry and with the water table at the toe, at mid-height and at the crest, in soils with cohesion of 5 to 30 kPa and friction angle of 25° to 35°. The simplified Bishop, Spencer and Morgenstern-Price methods were within ±5% of the finite elements in 93% to 96% of the slopes, with or without water, provided that a tension crack at the crest was considered. Without the crack, Spencer overestimated the FS by 10.9% (median) in slopes of 60° or steeper. Fellenius and simplified Janbu were, in the median, 4.8% and 8.4% lower. Dilatancy only mattered for low relative cohesion: using ψ = φ′ instead of ψ = 0 increased the FS by 13% for λ = 0.02 and by less than 1% for λ ≥ 0.4.

**KEYWORDS:** Slope stability; limit equilibrium; finite elements; strength reduction; tension crack.

## 1 INTRODUÇÃO

A verificação de estabilidade de taludes é feita, em geral, por métodos de equilíbrio limite: escolhe-se uma superfície de ruptura, divide-se a massa em fatias e calcula-se o fator de segurança (FS) pelo equilíbrio. Cada método difere nas hipóteses sobre as forças entre fatias, e o resultado depende da busca pela superfície crítica. Na análise por elementos finitos com redução de resistência, a superfície não é imposta: a resistência é reduzida até o modelo não encontrar mais equilíbrio (GRIFFITHS; LANE, 1999; DAWSON; ROTH; DRESCHER, 1999).

Estudos comparativos indicam boa concordância entre os dois procedimentos em taludes homogêneos simples, com exceções em situações particulares (CHENG; LANSIVAARA; WEI, 2007). O papel da lei de fluxo é discutido por Tschuchnigg et al. (2015) e por Oberhollenzer, Tschuchnigg e Schweiger (2018), que mostram instabilidades numéricas da redução de resistência com fluxo não associado. Essas comparações usam, em geral, um número pequeno de taludes, o que dificulta dizer onde, no espaço de geometrias e solos usuais, a diferença deixa de ser desprezável.

Este artigo procura responder a três perguntas: (a) quanto cada método de equilíbrio limite se afasta dos elementos finitos em taludes homogêneos usuais; (b) onde a diferença cresce, em função da inclinação, da coesão relativa e do nível d'água (NA); e (c) qual é o efeito da trinca de tração e da dilatância. Para isso foi calculado um banco de taludes com a mesma geometria e os mesmos parâmetros nos dois programas.

## 2 FUNDAMENTAÇÃO TEÓRICA

### 2.1 Fator de segurança

Nos dois procedimentos, o FS é o número que divide a resistência para levar o talude ao limite do equilíbrio (BISHOP, 1955):

$$
\tau_m = \frac{c'}{FS} + \sigma'_n\,\frac{\tan\varphi'}{FS}
\tag{1}
$$

em que $\tau_m$ é a tensão cisalhante mobilizada, $c'$ a coesão efetiva, $\varphi'$ o ângulo de atrito efetivo e $\sigma'_n$ a tensão normal efetiva. Por usarem a mesma definição, os dois valores são diretamente comparáveis.

### 2.2 Métodos de equilíbrio limite

O método de Fellenius despreza as forças entre fatias; o de Bishop simplificado satisfaz o equilíbrio de momentos, com forças entre fatias horizontais; o de Janbu simplificado satisfaz o equilíbrio de forças, com um fator de correção na versão corrigida. Spencer (1967) e Morgenstern e Price (1965) satisfazem os dois equilíbrios. Lowe-Karafiath e os dois métodos do Corps of Engineers fixam a inclinação das forças entre fatias e satisfazem só o equilíbrio de forças. Fredlund e Krahn (1977) mostram a formulação comum a esses métodos.

### 2.3 Redução de resistência e lei de fluxo

No PLAXIS, $c'$ e $\tan\varphi'$ são divididos por um multiplicador crescente até a ruptura, e o FS é o valor em que ele se estabiliza. Com dilatância $\psi = \varphi'$, o fluxo é associado, hipótese dos teoremas da análise limite; com $\psi = 0$, o solo cisalha a volume constante, o que é mais próximo do comportamento de grande parte dos solos.

### 2.4 Redução adimensional

Num talude homogêneo com dimensões proporcionais à altura $H$, a Equação (1) e a análise dimensional levam a:

$$
\frac{FS}{\tan\varphi'} = G\left(\beta,\ \lambda,\ \frac{h_w}{H},\ \frac{\gamma_w}{\gamma}\right), \qquad \lambda = \frac{c'}{\gamma\,H\,\tan\varphi'}
\tag{2}
$$

em que $\beta$ é a inclinação, $\gamma$ o peso específico do solo, $\gamma_w$ o da água e $h_w$ a altura do NA acima do pé. O parâmetro $\lambda$, inverso do $\lambda_{c\varphi}$ de Janbu (1954), mede a coesão relativa: valores baixos levam a rupturas rasas e valores altos, a rupturas profundas. Um talude de 10 m com $\lambda = 2$ equivale, por exemplo, a um de 2 m com $c'$ = 30 kPa e $\varphi'$ = 25°.

## 3 METODOLOGIA

### 3.1 Casos calculados

A Figura 1 mostra a geometria, igual nos dois programas. O NA fica no nível do pé à esquerda, sobe em linha reta até $h_w$ a uma distância $H$ atrás da crista e segue horizontal. A poropressão é hidrostática na vertical, sem fluxo, e o solo tem $\gamma_{sat} = \gamma + 2$ kN/m³ abaixo do NA.

![Figura 1](figuras/artigo1/fig1_geometria.png)

**Figura 1.** Geometria dos modelos, posições do nível d'água e trinca de tração.

Foram usados dois conjuntos de casos (Tabela 1). A grade varia $\beta$, $\lambda$ e o NA com $H$, $\gamma$ e $\varphi'$ fixos, apoiada na Equação (2). O segundo conjunto, com 256 pontos de uma sequência de Sobol em cada posição do NA, varia todos os parâmetros e serve para testar essa redução.

**Tabela 1.** Conjuntos de casos.

| Parâmetro | Grade adimensional | Sequência de Sobol |
|---|---|---|
| Inclinação β | 15° a 75°, de 1° em 1° | 15° a 75° |
| Coesão relativa λ | 14 valores, de 0,02 a 2 | consequência dos demais |
| Altura H | 10 m | 2 a 20 m |
| Peso específico γ | 18 kN/m³ | 16 a 21 kN/m³ |
| Ângulo de atrito φ′ | 30° | 25° a 35° |
| Coesão c′ | λγH tan φ′ | 5 a 30 kPa |
| NA | seco; h_w/H = 0; 0,5; 1 | seco; h_w/H = 0; 0,5; 1 |
| Taludes | 3416 | 1024 |

### 3.2 Equilíbrio limite

Foi usado o Slide 6.0, com superfícies circulares, busca Auto Refine, 25 fatias e nove métodos. Cada talude foi calculado sem trinca e com uma trinca de tração seca na crista, com a profundidade de Rankine limitada a metade da altura:

$$
z = \frac{2c'}{\gamma}\tan\left(45^\circ + \frac{\varphi'}{2}\right) \le \frac{H}{2}
\tag{3}
$$

O FS adotado é o menor dos dois. A escolha é necessária porque a trinca imposta pode ser mais funda que a crítica, o que aumenta o FS em taludes suaves.

### 3.3 Elementos finitos

No PLAXIS 2D 2024.2, o solo é elastoplástico perfeito com critério de Mohr-Coulomb, drenado, em deformação plana, com elementos de 15 nós. As tensões iniciais vêm do carregamento por gravidade. Usou-se corte de tração nula e duas leis de fluxo, ψ = 0 e ψ = φ′. Quando o talude tem FS < 1, a resistência inicial é multiplicada por um fator (2, 4 ou 8), e o FS é corrigido por ele. O módulo de elasticidade (30 MPa) e o coeficiente de Poisson (0,3) foram fixados: variá-los de 10 a 100 MPa e de 0,25 a 0,35 mudou o FS em no máximo 1,15 %.

### 3.4 Verificações

- **Solução teórica.** Em 15 taludes secos, sem corte de tração, o PLAXIS com ψ = φ′ ficou a +0,6 % (mediana; faixa de −0,3 % a +2,3 %) da análise limite com superfície em espiral logarítmica (CHEN, 1975).
- **Exemplo publicado.** Nos exemplos 1 e 2 de Griffiths e Lane (1999), taludes secos de inclinação 2:1 (horizontal:vertical), φ′ = 20° e c′/(γH) = 0,05, sem e com fundação de 0,5H, o PLAXIS deu FS = 1,35 e 1,34 (ψ = 0) e 1,37 e 1,36 (ψ = φ′); o Bishop simplificado, 1,38 e 1,36. Os valores publicados para o exemplo 1 são 1,4 por elementos finitos e 1,380 pelos ábacos de Bishop e Morgenstern (1960) [conferir no original].
- **Busca da superfície.** Um programa próprio de Bishop simplificado, com busca exaustiva em cerca de 55 mil círculos por talude, ficou a até 1,8 % do Slide na mediana de todas as faixas de inclinação e posições do NA.
- **Malha.** Reduzir o fator de malha de 0,035 para 0,015 mudou o FS de −3 % a +1 % para λ ≥ 0,2 e em até −11 % para λ = 0,05.
- **Redução adimensional.** O FS dos casos de Sobol previsto pela grade teve erro absoluto mediano de 0,4 % (seco) a 1,3 % (NA na crista) no PLAXIS com ψ = φ′.

As diferenças são expressas por $(FS_{EL} - FS_{MEF})/FS_{MEF}$, com o equilíbrio limite (EL) e o método dos elementos finitos (MEF). A referência é o PLAXIS com ψ = φ′, por ser a hipótese verificada contra a solução teórica.

## 4 RESULTADOS E DISCUSSÃO

### 4.1 Comparação entre os métodos

A Tabela 2 resume os 4440 taludes. Bishop simplificado, Spencer e Morgenstern-Price têm diferença mediana menor que 1 % e ficam a até ±5 % dos elementos finitos em mais de 93 % dos casos. O NA desloca a mediana em menos de 1 ponto percentual nesses três métodos.

**Tabela 2.** Diferença do FS de equilíbrio limite em relação aos elementos finitos (ψ = φ′): mediana [percentis 5 e 95], em %.

| Método | Secos (1110) | Com NA (3330) | Até ±5 % (todos) |
|---|---|---|---|
| Bishop simplificado | +0,5 [−4,9; +2,4] | +1,1 [−4,5; +4,1] | 95,5 % |
| Morgenstern-Price | 0,0 [−5,4; +2,2] | +0,7 [−5,0; +3,9] | 93,6 % |
| Spencer | −0,1 [−5,4; +2,2] | +0,7 [−5,0; +3,8] | 93,5 % |
| Janbu corrigido | −2,2 [−5,7; +1,1] | −2,4 [−5,5; +0,8] | 88,8 % |
| Lowe-Karafiath | +1,4 [−4,2; +6,5] | +2,9 [−3,7; +9,2] | 77,3 % |
| Corps of Engineers nº 1 | +2,5 [−2,7; +8,1] | +4,0 [−2,2; +12,7] | 65,4 % |
| Fellenius | −4,6 [−6,7; −1,9] | −5,0 [−7,4; +0,3] | 54,7 % |
| Corps of Engineers nº 2 | +3,7 [−0,7; +12,1] | +5,8 [−0,4; +17,9] | 48,1 % |
| Janbu simplificado | −7,5 [−11,4; −3,9] | −8,5 [−11,3; −4,0] | 9,1 % |

Fellenius e Janbu simplificado erram, em geral, a favor da segurança. Os dois métodos do Corps of Engineers fazem o contrário: o nº 2 fica mais de 5 % acima dos elementos finitos em 40 % dos taludes secos e em 56 % dos taludes com NA.

A diferença também é pequena do ponto de vista da decisão de projeto. Para um FS mínimo de 1,5, Bishop e elementos finitos classificam de forma diferente só 31 dos 4440 taludes; em 14 deles, só o Bishop aprova.

### 4.2 Onde a diferença cresce

A Figura 2 mostra a diferença do Bishop na grade β × λ. Três regiões se destacam:

- **taludes íngremes e coesivos** (β acima de 60° e λ acima de 0,4): o Bishop fica 2 % a 6 % abaixo. Nessa região, a trinca governa, e a profundidade de Rankine imposta é provavelmente maior que a zona tracionada dos elementos finitos;
- **NA na crista, com β de 25° a 50° e λ acima de 0,3**: o Bishop fica 2 % a 6 % acima;
- **λ = 0,02 com β acima de 65°**: diferenças de até +12,5 %. A ruptura é rasa e o FS é menor que 1, condição em que os elementos finitos são mais sensíveis à malha.

![Figura 2](figuras/artigo1/fig2_mapa_bishop_plaxis.png)

**Figura 2.** Diferença do FS de Bishop simplificado (menor entre sem trinca e com trinca) em relação aos elementos finitos com ψ = φ′.

### 4.3 Trinca de tração

Sem trinca, a concordância se perde nos taludes íngremes (Figura 3). Para β ≥ 60°, o Spencer sem trinca fica 10,9 % acima dos elementos finitos na mediana e 28,5 % no percentil 95; o Bishop, 4,1 % e 12,6 %. Há duas causas. O equilíbrio limite sem trinca aceita tração na base das fatias junto à crista, que o corte de tração dos elementos finitos não permite. Além disso, o Spencer não converge em parte das superfícies críticas com tração, que são descartadas pela busca. A trinca corrige as duas: ela governa o FS de Bishop em 27 % dos taludes com β abaixo de 30° e em 99 % dos taludes com β ≥ 60°.

![Figura 3](figuras/artigo1/fig3_efeito_trinca.png)

**Figura 3.** Efeito da trinca de tração no método de Spencer, taludes secos e com NA. Linhas: medianas; faixas: percentis 5 a 95.

### 4.4 Dilatância

O efeito da lei de fluxo depende da coesão relativa (Figura 4). Usar ψ = φ′ em vez de ψ = 0 aumenta o FS em 13,1 % (mediana) para λ = 0,02, em 5,4 % para λ = 0,1 e em menos de 1 % para λ ≥ 0,4. A dispersão com λ baixo é grande e parte dela é numérica: 81 pontos da grade com ψ = 0 fogem mais de 4 % da tendência dos vizinhos em β, contra 4 com ψ = φ′, o que é coerente com as instabilidades descritas por Oberhollenzer, Tschuchnigg e Schweiger (2018).

![Figura 4](figuras/artigo1/fig4_dilatancia.png)

**Figura 4.** Aumento do FS dos elementos finitos com ψ = φ′ em relação a ψ = 0. Linha: mediana; faixa: percentis 5 a 95.

Cheng, Lansivaara e Wei (2007) concluíram que a redução de resistência é, em geral, pouco sensível à dilatância. Os resultados confirmam isso para λ ≥ 0,4, mas mostram que a conclusão não se estende às coesões relativas baixas.

A consequência prática é que, em solos de coesão relativa baixa, o equilíbrio limite concorda com o fluxo associado e fica acima do FS calculado com ψ = 0. Em relação a ψ = 0, a diferença do Bishop chega a +21,4 % no percentil 95 dos taludes com β ≥ 60°.

### 4.5 Limitações

Os resultados valem para taludes homogêneos, em deformação plana, drenados, com superfície circular no equilíbrio limite, base rígida a 1,5H e poropressão hidrostática, sem fluxo. O peso específico da água foi de 9,81 kN/m³ no Slide e 10 kN/m³ no PLAXIS; pelo Bishop de busca exaustiva, isso aumenta o FS do equilíbrio limite em até 0,3 % na mediana e 0,9 % no percentil 95, com o NA na crista. A sensibilidade à malha é maior para λ baixo.

## 5 CONCLUSÕES

1. Bishop simplificado, Spencer e Morgenstern-Price ficaram a até ±5 % dos elementos finitos em 93 % a 96 % dos 4440 taludes, secos ou com NA.
2. Essa concordância depende de considerar a trinca de tração. Sem ela, o Spencer superestima o FS em 10,9 % (mediana) para β ≥ 60°. Recomenda-se calcular com e sem trinca e adotar o menor valor.
3. Fellenius e Janbu simplificado são, em geral, conservadores. Os métodos do Corps of Engineers tendem a superestimar o FS.
4. A dilatância só importa com coesão relativa baixa: 13 % para λ = 0,02 e menos de 1 % para λ ≥ 0,4.
5. As maiores diferenças estão em taludes íngremes e coesivos, com NA na crista e, sobretudo, em taludes íngremes de coesão relativa muito baixa.

## AGRADECIMENTOS

[AGRADECIMENTOS — opcional]

## REFERÊNCIAS BIBLIOGRÁFICAS

BISHOP, A. W. The use of the slip circle in the stability analysis of slopes. **Géotechnique**, v. 5, n. 1, p. 7-17, 1955.

BISHOP, A. W.; MORGENSTERN, N. Stability coefficients for earth slopes. **Géotechnique**, v. 10, n. 4, p. 129-150, 1960.

CHEN, W. F. **Limit analysis and soil plasticity**. Amsterdam: Elsevier, 1975.

CHENG, Y. M.; LANSIVAARA, T.; WEI, W. B. Two-dimensional slope stability analysis by limit equilibrium and strength reduction methods. **Computers and Geotechnics**, v. 34, n. 3, p. 137-150, 2007.

DAWSON, E. M.; ROTH, W. H.; DRESCHER, A. Slope stability analysis by strength reduction. **Géotechnique**, v. 49, n. 6, p. 835-840, 1999.

FREDLUND, D. G.; KRAHN, J. Comparison of slope stability methods of analysis. **Canadian Geotechnical Journal**, v. 14, n. 3, p. 429-439, 1977.

GRIFFITHS, D. V.; LANE, P. A. Slope stability analysis by finite elements. **Géotechnique**, v. 49, n. 3, p. 387-403, 1999.

JANBU, N. Application of composite slip surfaces for stability analysis. In: EUROPEAN CONFERENCE ON STABILITY OF EARTH SLOPES, 1954, Stockholm. **Proceedings** [...]. Stockholm, 1954. v. 3, p. 43-49. [conferir]

MORGENSTERN, N. R.; PRICE, V. E. The analysis of the stability of general slip surfaces. **Géotechnique**, v. 15, n. 1, p. 79-93, 1965.

OBERHOLLENZER, S.; TSCHUCHNIGG, F.; SCHWEIGER, H. F. Finite element analyses of slope stability problems using non-associated plasticity. **Journal of Rock Mechanics and Geotechnical Engineering**, v. 10, n. 6, p. 1091-1101, 2018.

SPENCER, E. A method of analysis of the stability of embankments assuming parallel inter-slice forces. **Géotechnique**, v. 17, n. 1, p. 11-26, 1967.

TSCHUCHNIGG, F.; SCHWEIGER, H. F.; SLOAN, S. W.; LYAMIN, A. V.; RAISSAKIS, I. Comparison of finite-element limit analysis and strength reduction techniques. **Géotechnique**, v. 65, p. 249-257, 2015.

## O que falta neste rascunho

- [ ] Autores e filiação.
- [ ] Conferir a referência de Janbu (1954) no original e ler na íntegra Cheng et al. (2007), Tschuchnigg et al. (2015) e Oberhollenzer et al. (2018): por enquanto, só o resumo e os dados bibliográficos foram conferidos.
- [ ] Passar para o modelo oficial do congresso. Limites da última edição: 4 a 8 páginas, título até 20 palavras, resumo até 400, 5 palavras-chave, similaridade até 20 %.
- [ ] Decidir se o banco sai com DOI (Zenodo) para ser citado.
- [x] Exemplo de Griffiths e Lane (1999) calculado (D40). Falta conferir os valores publicados no original.
