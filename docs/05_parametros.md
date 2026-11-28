# 05 — Parâmetros do banco sintético

Este capítulo registra o que varia, o que fica fixo e por quê. A teoria por trás de cada escolha está
nos capítulos 01 a 04; as decisões, em ordem cronológica, no [DECISOES.md](../DECISOES.md). Toda escolha que afeta os
resultados dos artigos está aqui, com a justificativa e, quando existe, o teste que a confirma.

## 1. Geometria do talude

```
    y
    ^          crista (x_c, D+H) ______________ (W, D+H)
    |                           /
    |  (0, D) ________________/ pé (x_p, D)
    |  |                                        |
    +--+----------------------------------------+--> x
       (0,0)        base rígida             (W,0)
```

| Grandeza | Valor | Justificativa |
|---|---|---|
| Sentido da ruptura | da direita para a esquerda (pé à esquerda) | convenção única nos dois programas |
| Profundidade da base rígida abaixo do pé, D | 1,5 H | permite rupturas de base sem que a base corte o mecanismo; a conferir no estudo de fronteiras |
| Distância do contorno esquerdo ao pé, Lp | 2 H | idem, para rupturas que saem além do pé |
| Distância da crista ao contorno direito, Lc | 2,5 H | idem, para superfícies que entram longe da crista |
| Camadas | interfaces horizontais, cotas relativas ao pé | perfil típico; inclinações de camada ficam para depois |

A mesma geometria (`geo/geometria.py`) gera o modelo do Slide e o do PLAXIS, para que a única
diferença entre os dois seja o método de cálculo.

## 2. Parâmetros que variam

| Parâmetro | Símbolo | Faixa no banco | Observação |
|---|---|---|---|
| Altura do talude | H | 2 a 40 m | camada A: 2, 3, 4, 5, 10, 20 e 40 m; Sobol: log-uniforme de 2 a 40 m |
| Inclinação da face | β | 15° a 75° | camada B: de 1° em 1°; camada A: de 5° em 5° |
| Peso específico natural | γ | 15 a 21 kN/m³ | γsat = γ + 2 kN/m³ |
| Coesão efetiva | c′ | 0 a 50 kPa | no cálculo, mínimo de 0,1 kPa (seção 4) |
| Ângulo de atrito efetivo | φ′ | 10° a 45° | seção 5 |
| Nível d'água | NA | seco; no nível do pé; 0,5 H e 1,0 H na crista | seção 6 |
| Perfil de camadas | — | 1 a 3 solos | só na camada C |

### Variantes de cálculo de cada caso

| Programa | Variantes | O que entra em cada uma |
|---|---|---|
| Slide 6.0 | busca circular (Auto Refine) e não circular (Auto Refine, com otimização) | circular: 9 métodos (Fellenius, Bishop simplificado, Janbu simplificado e corrigido, Spencer, Corps of Engineers 1 e 2, Lowe-Karafiath, GLE/Morgenstern-Price); não circular: os mesmos sem Fellenius e Bishop (seção 12a) |
| PLAXIS 2D 2024.2 | ψ = 0 e ψ = φ′ | Mohr-Coulomb drenado, Gravity loading → Safety (redução φ-c) |

## 3. Parâmetros fixos (e o que mudam)

| Parâmetro | Valor | Onde entra |
|---|---|---|
| Módulo de Young | E = 30 MPa | só no PLAXIS |
| Coeficiente de Poisson | ν = 0,3 | só no PLAXIS |
| Malha | fator 0,035 (fina), elementos de 15 nós | só no PLAXIS |
| Passos máximos da fase Safety | 200 | só no PLAXIS |
| Fatias | 25 | só no Slide |

### Por que E = 30 MPa e ν = 0,3

**Não foram calibrados com ensaio.** São valores típicos de solo médio, compactado ou residual,
escolhidos porque, num modelo Mohr-Coulomb elástico perfeitamente plástico, o FS por redução de
resistência depende praticamente só de c′, φ′, γ, da geometria e da água. A ruptura é governada
pela resistência; a rigidez define o caminho até ela.

O que cada um muda:

- **E** muda os deslocamentos, que são inversamente proporcionais a ele (E dez vezes maior,
  deslocamentos dez vezes menores). No FS, o efeito é desprezível (Griffiths & Lane, 1999).
- **ν** muda a tensão horizontal inicial: no Gravity loading, K₀ = ν / (1 − ν), que dá 0,43 com
  ν = 0,3. Com ψ = 0 (fluxo não associado), o estado inicial pode alterar o FS em poucos por cento,
  porque a resposta depende do caminho de tensões. Com ψ = φ′, o efeito é desprezível. Valores
  acima de 0,45 prejudicam a convergência.

**Confirmação com os próprios dados: camada S** (seção 7). Oito taludes de referência rodaram com
E = 10, 30 e 100 MPa e ν = 0,25, 0,30 e 0,35, nas duas variantes de ψ (144 cálculos, 28/11/2026).

**Resultado:** o FS variou no máximo **1,15 %** em relação a E = 30 MPa e ν = 0,3. Com ψ = φ′ o
desvio máximo foi 0,48 %; com ψ = 0, 1,15 % (taludes de 60° com FS < 1). A escolha de E e ν não afeta
as conclusões do banco.

## 4. Coesão mínima de 0,1 kPa

Com c′ = 0, a busca do Slide persegue superfícies de profundidade tendendo a zero e o `aslidew.exe`
não termina (observado no piloto: 300 s sem resposta). No PLAXIS, c′ = 0 também prejudica a
estabilidade numérica. Por isso os dois programas usam c′ = 0,1 kPa quando o caso pede 0.

Para um talude seco com c′ ≈ 0, o FS deve ficar perto do talude infinito, tan φ′ / tan β. Isso
serve de verificação: no piloto, com β = 15° e φ′ = 35°, o talude infinito dá 2,61, o Slide (M-P) 2,66
e o PLAXIS 2,66.

## 5. Por que φ′ a partir de 10°

Atrito efetivo de 10° a 15° aparece em argilas moles e muito plásticas, na resistência residual de
argilas (encostas reativadas, superfícies pré-cisalhadas) e em alguns saprolitos de xisto e filito.
Abaixo de 10°, a resistência drenada é quase só residual, um problema mais ligado a escorregamentos
antigos do que a projeto de talude, e fica fora do banco.

## 6. Nível d'água

O NA fica no nível do pé à esquerda, sobe linearmente pela face até a altura hw numa distância H
atrás da crista e segue horizontal até o contorno direito. Onde passaria acima do terreno, é
recortado pela superfície.

| Situação | hw (altura do NA na crista, acima do pé) |
|---|---|
| Seco | sem NA |
| NA no pé | 0 |
| Meia altura | 0,5 H |
| Altura total | 1,0 H |

Poropressão hidrostática abaixo do NA nos dois programas: no Slide, NA com Hu; no PLAXIS, NA global
na fase inicial (cálculo freático). Sucção desligada.

## 7. Camadas do banco

| Camada | O que é | Tamanho | Programas |
|---|---|---|---|
| piloto | 50 casos variados para medir tempo e conferir a montagem | 50 | os dois |
| A | fatorial completo dimensional: H (7) × β (13, de 5° em 5°) × γ (3) × c′ (8) × φ′ (8) × NA (4); busca circular em todos e não circular numa amostra fixa de 10 % | 69.888 | Slide |
| B | grade adimensional: β (61) × λ (15) × NA (4), com H = 10 m, γ = 18 kN/m³, φ′ = 30° e c′ = λ γ H tan φ′ | 3.660 | os dois |
| B-sobol | amostra Sobol no espaço dimensional, para provar a redução adimensional | 2.048 (padrão) | os dois |
| C | multicamadas por Latin Hypercube: forte sobre fraco, fraco sobre forte, camada fraca delgada e perfil tropical | 5.000 a 20.000 | os dois |
| S | sensibilidade a E e ν: 8 taludes × E (10, 30, 100 MPa) × ν (0,25; 0,30; 0,35) | 72 | PLAXIS |

Valores da camada A: c′ = 0, 2, 5, 10, 15, 20, 30 e 50 kPa; φ′ = 10° a 45°, de 5° em 5°;
γ = 16, 18 e 20 kN/m³. λ na camada B: 0; 0,02; 0,05; 0,1; 0,15; 0,2; 0,3; 0,4; 0,5; 0,65; 0,8; 1,0;
1,3; 1,6 e 2,0.

### Por que a camada B é adimensional

Num talude homogêneo, FS / tan φ′ depende só de β, de λ = c′ / (γ H tan φ′) e da posição relativa
do NA. Variar H, γ, c′ e φ′ separadamente repete casos equivalentes. A grade β × λ cobre o espaço
inteiro sem repetição e permite comparar diretamente com os ábacos de Taylor (1937), Bishop &
Morgenstern (1960) e Michalowski (2002).

A camada **B-sobol** testa essa hipótese: se todos os casos com o mesmo β e o mesmo λ derem o mesmo
FS / tan φ′, a redução vale para qualquer talude homogêneo.

### Camada C: o que varia

| Variável | Faixa |
|---|---|
| H | 5 a 30 m |
| β | 20° a 70° |
| NA | as 4 situações da seção 6 |
| Tipo de perfil | forte sobre fraco, fraco sobre forte, camada fraca delgada, tropical |
| γ | 16 a 20 kN/m³ (tropical: +1 no saprolito, +2 na alteração de rocha) |
| φ′ e c′ da camada forte | 25° a 40°; 5 a 30 kPa |
| Razão de resistência fraca / forte | 0,3 a 0,9 (aplicada a c′ e a tan φ′) |
| Profundidade da interface abaixo da crista | 0,15 H a 0,95 H |
| Espessura da camada fraca | 0,05 H (mínimo 0,3 m) a 0,2 H |

## 8. Latin Hypercube e Sobol

São formas de escolher poucos pontos que cubram bem um espaço com muitas variáveis, onde o
fatorial completo seria inviável (a camada C, com cerca de 10 variáveis, daria bilhões de casos).

- **Latin Hypercube (camada C):** a faixa de cada variável é dividida em n fatias iguais e cada
  fatia recebe exatamente um ponto; as fatias das variáveis são combinadas ao acaso. Com n = 5.000,
  cada variável fica coberta de ponta a ponta em 5.000 níveis.
- **Sobol (camada B-sobol):** sequência determinística de baixa discrepância. Preenche o espaço de
  forma cada vez mais uniforme, sem os aglomerados e vazios de um sorteio comum. Boa para verificar
  uma hipótese no espaço inteiro.

## 9. Dilatância: ψ = 0 e ψ = φ′

ψ é o ângulo de dilatância: quanto o solo muda de volume enquanto cisalha. No PLAXIS, define a
direção das deformações plásticas (lei de fluxo). Não muda a resistência.

| Variante | Lei de fluxo | Significado | Por que rodar |
|---|---|---|---|
| ψ = φ′ | associada | deformação plástica normal à superfície de Mohr-Coulomb; o solo dilata muito | hipótese dos teoremas de análise limite, base teórica do equilíbrio limite: comparação mais direta com o Slide |
| ψ = 0 | não associada | o solo cisalha sem mudar de volume, como no estado crítico | mais realista para a maioria dos solos; padrão na prática do PLAXIS |

Na literatura (Griffiths & Lane, 1999), ψ muda pouco o FS de taludes livres, mas pode mudar o
mecanismo e a convergência. No piloto (β = 15°, φ′ = 35°, NA a meia altura): 2,27 com ψ = 0 e
2,32 com ψ = φ′, contra 2,32 do Morgenstern-Price. Rodar as duas variantes separa, no artigo,
o efeito do método do efeito da lei de fluxo.

## 10. Tempo de máquina (medido no piloto)

| Programa | Tempo por cálculo | Observação |
|---|---|---|
| Slide 6.0 | cerca de 4 s | cada cálculo já inclui os 9 métodos |
| PLAXIS 2D | cerca de 45 s | 200 passos na fase Safety |

| Camada | Cálculos | Tempo estimado |
|---|---|---|
| A (Slide: circular em todos, não circular em 10 %) | 76.852 | cerca de 4 dias |
| B (PLAXIS, duas variantes) | 7.320 | cerca de 4 dias |
| B-sobol (PLAXIS) | 4.096 | cerca de 2 dias |
| S (PLAXIS) | 72 | cerca de 1 hora |

A primeira versão da camada A (β de 1° em 1° e as duas buscas em todos os casos) daria cerca de
656 mil cálculos e 35 dias de máquina. Foi reduzida porque a grade fina de β já está na camada B,
que é adimensional e cobre o mesmo espaço. A busca não circular entra em 10 % dos casos, sorteados
de forma fixa pelo id do caso, o que basta para medir o efeito da forma da superfície.

## 11. Campo de deformação do PLAXIS (superfície de ruptura do FEM)

Para comparar a superfície crítica do Slide com o mecanismo do PLAXIS, o worker extrai do Output a
deformação cisalhante incremental da última etapa da fase Safety, em todos os stress points
(`campo.npz`: x, y, Δγs). O Output só abre projeto salvo, então o projeto é salvo antes do cálculo e
apagado no caso seguinte.

Custo medido: cerca de 95 s a mais por caso (146 s contra cerca de 50 s). Por isso a extração segue
a regra `"campo"` do `config.json`:

| Valor | Efeito |
|---|---|
| `false` | só o FS |
| `"beta5"` | campo só nas inclinações múltiplas de 5° (13 de 61 na camada B; cerca de 1 dia a mais) |
| `true` | campo em todos os casos (cerca de 3 vezes o tempo) |

Padrão adotado: `true` (todos os casos). Com o Output já aberto, o custo real ficou em cerca de 8 s
por caso (mediana de 58 s contra 50 s em 878 cálculos da camada B), bem abaixo dos 95 s do primeiro
teste, que incluía abrir o Output do zero. A regra `"beta5"` valeu só no começo da camada B; os casos
feitos sem campo foram refeitos com `refazer B plaxis2d semcampo`.

## 12. Correções feitas a partir do piloto

| Problema no piloto | Correção |
|---|---|
| Taludes com FS < 1 (β ≥ 45° com coesão baixa) voltavam do PLAXIS com ΣMsf = 0: a fase inicial não acha equilíbrio | resistência majorada por F (2, 4, 8) só para a fase inicial; FS = ΣMsf / F (ver plaxis2d-automacao) |
| A busca não circular (Path Search) vinha sem otimização e às vezes achava FS maior que a circular (ex.: 3,95 contra 3,20) | troca para Auto Refine não circular, que otimiza a superfície |

## 12a. Métodos que não valem para superfície não circular

Fellenius e Bishop simplificado foram deduzidos para superfície circular (equilíbrio de momentos em
torno do centro do círculo). O Slide calcula os dois também na busca não circular, mas o resultado
não tem significado: num caso de β = 22°, λ = 0,4, Fellenius deu 0,93 na não circular contra 3,59 na
circular, enquanto Morgenstern-Price deu 3,75 e 3,81. Na análise, a busca não circular usa só os
métodos de equilíbrio completo ou de forças (Spencer, Morgenstern-Price/GLE, Janbu, Corps of Engineers,
Lowe-Karafiath); Fellenius e Bishop entram só na busca circular.

## 13. Taludes sem coesão (c′ = 0) não vão para o PLAXIS

**Decisão (28/11/2026):** casos com c′ = 0 em todos os solos rodam só no Slide. No PLAXIS, eles são
gravados como `pulado` e não entram na comparação por elementos finitos.

**Por quê:** com c′ = 0 a ruptura tende a uma superfície rasa, paralela à face, e na redução de
resistência do PLAXIS (sobretudo com ψ = 0) o ΣMsf sobe devagar sem estabilizar até o limite de passos.
No piloto, o talude de 15°, seco, φ′ = 35° levou 738 s com ψ = 0, contra 45 s com ψ = φ′, e o de 45°
(FS ≈ 0,73) passou de 10 minutos. Na camada B, os 244 casos com λ = 0 (6,7 %) custariam uns 4 dias de
máquina, sem acrescentar informação: para talude seco sem coesão a resposta exata é o talude infinito,

FS = tan φ′ / tan β,

que o Slide já reproduz no banco (ex.: β = 30°, φ′ = 35°: infinito 1,21; Morgenstern-Price 1,25).

**No artigo:** o caso c′ = 0 entra como referência analítica (talude infinito) e como resultado de
equilíbrio limite; a comparação com elementos finitos começa em λ = 0,02 (coesão pequena, mas real).
Os resultados de PLAXIS com c′ = 0 que já existiam no piloto ficam no banco, marcados pela camada.

## 14. Taludes muito resistentes (λ ≥ 1) no PLAXIS

**Decisão (28/11/2026):** na camada B, os casos com λ ≥ 1 (λ = 1,0; 1,3; 1,6 e 2,0) rodam no PLAXIS
**à parte**: no fim da fila e com incremento inicial de Msf de 0,5 em vez do padrão 0,1.

**Por quê:** com λ = 2 o FS fica entre 8 e 11, e a fase Safety, partindo de incrementos de 0,1, leva
centenas de passos para chegar lá (observado: 490 s e 2.922 s por caso, contra cerca de 70 s nos
demais). São 976 casos na camada B (61 β × 4 λ × 4 NA), 1.952 execuções com as duas variantes de ψ. O PLAXIS ajusta o tamanho do passo
ao longo da fase, então o incremento inicial muda o tempo, não o FS final; a camada S mostrou que o FS é
estável a mudanças numéricas desse porte, e uma amostra destes casos será refeita com o padrão para
confirmar.

**No artigo:** λ ≥ 1 fecha o ábaco na ponta de alta coesão; taludes com FS de 8 a 11 têm pouco
interesse de projeto, mas mostram a tendência e o efeito da base rígida (ruptura profunda).

## Referências

- Griffiths, D. V.; Lane, P. A. (1999). Slope stability analysis by finite elements. Géotechnique, 49(3).
- Dawson, E. M.; Roth, W. H.; Drescher, A. (1999). Slope stability analysis by strength reduction. Géotechnique, 49(6).
- Taylor, D. W. (1937). Stability of earth slopes. Journal of the Boston Society of Civil Engineers, 24(3).
- Bishop, A. W.; Morgenstern, N. (1960). Stability coefficients for earth slopes. Géotechnique, 10(4).
- Michalowski, R. L. (2002). Stability charts for uniform slopes. Journal of Geotechnical and Geoenvironmental Engineering, 128(4).
