# 03 — Elementos finitos: redução de resistência no PLAXIS 2D

Este capítulo explica o que o PLAXIS calcula: o maciço é modelado em deformação plana como material
elastoplástico de Mohr-Coulomb, as tensões iniciais vêm do peso próprio, e a resistência é reduzida
até a ruptura. O FS é o fator de redução na ruptura. A superfície de ruptura não é imposta: ela
aparece como a faixa de deformação cisalhante concentrada.

## 3.1 Modelo do material: Mohr-Coulomb elastoplástico perfeito

| Parte | Parâmetros | Papel |
|---|---|---|
| elástica (Hooke) | E, ν | relação tensão–deformação antes da plastificação |
| critério de ruptura | c′, φ′ | superfície de plastificação de Mohr-Coulomb (capítulo 01) |
| lei de fluxo | ψ | direção das deformações plásticas (seção 3.2) |

"Perfeito" quer dizer sem endurecimento nem amolecimento: ao atingir a superfície, a resistência
não muda com a deformação. Todos os solos são **drenados**.

## 3.2 Dilatância e lei de fluxo: ψ = 0 e ψ = φ′

As deformações plásticas seguem o gradiente de um potencial plástico g, com a mesma forma da
superfície de Mohr-Coulomb mas com ψ no lugar de φ′:

$$
\dot\varepsilon^p = \dot\Lambda\,\frac{\partial g}{\partial \sigma'},
\qquad
\frac{\dot\varepsilon_v^p}{\dot\gamma^p} = -\sin\psi \quad\text{(expansão positiva no cisalhamento)}
$$

| Variante | Lei de fluxo | O que acontece | Por que rodar |
|---|---|---|---|
| ψ = φ′ | associada (g = f) | dilatação forte durante o cisalhamento | é a hipótese dos teoremas de análise limite, base teórica do equilíbrio limite |
| ψ = 0 | não associada | cisalhamento a volume constante, como no estado crítico | mais realista para a maioria dos solos; padrão na prática |

Durante a redução de resistência, o PLAXIS não reduz ψ, mas impede que ψ fique maior que o φ′
reduzido. Com fluxo associado, a dilatância acompanha o φ′ mobilizado.

## 3.3 Tensões iniciais: carregamento por gravidade

O terreno é inclinado, então o procedimento K₀ (que supõe superfície horizontal) não serve. A fase
inicial usa **carregamento por gravidade** (*Gravity loading*): o peso é aplicado ao modelo
elástico-plástico e as tensões resultam do equilíbrio. Em regime elástico, a tensão horizontal sai de ν:

$$
K_0 = \frac{\nu}{1-\nu} \quad(= 0{,}43 \text{ para } \nu = 0{,}3)
$$

## 3.4 Redução de resistência (φ-c reduction)

Na fase *Safety*, c′ e tan φ′ são divididos por um multiplicador ΣMsf que cresce em passos até o
modelo não encontrar mais equilíbrio:

$$
c'_r = \frac{c'}{\Sigma M_{sf}}, \qquad \tan\varphi'_r = \frac{\tan\varphi'}{\Sigma M_{sf}}
$$

Na ruptura, ΣMsf para de crescer e os deslocamentos crescem sem limite. Esse valor estabilizado é o
FS, com a mesma definição do equilíbrio limite (capítulo 01, seção 1.1):

$$
FS = \Sigma M_{sf}\big|_{\text{ruptura}}
$$

**Critério de ruptura usado:** ΣMsf da última etapa da fase Safety, com até 200 passos. O banco
guarda também o número de passos e se o cálculo terminou bem.

## 3.5 Taludes com FS < 1: resistência majorada na fase inicial

Se o talude é instável, a fase de carregamento por gravidade não encontra equilíbrio e a fase Safety
devolve ΣMsf = 0. Para esses casos, o material é refeito com a resistência multiplicada por um fator
F (2, 4 ou 8, nessa ordem, até a fase inicial ficar estável):

$$
c'_F = F\,c', \qquad \tan\varphi'_F = F\tan\varphi'
$$

A fase Safety reduz c′_F e tan φ′_F na mesma proporção. Se ela rompe com ΣMsf_F, a resistência na
ruptura é c′F/ΣMsf_F, que precisa ser igual a c′/FS. Logo:

$$
\boxed{FS = \frac{\Sigma M_{sf,F}}{F}}
$$

O fator usado fica gravado em `fator_inicial`. Duas ressalvas, registradas para o artigo: o estado
inicial de tensões é calculado com o material mais resistente (fica mais elástico), e, com ψ = 0, o
resultado pode depender um pouco desse caminho de tensões (capítulo 07, seção 7.4).

## 3.6 Incremento inicial de Msf

O PLAXIS começa a fase Safety com incrementos de Msf de 0,1 e ajusta o passo conforme a resposta.
Nos taludes muito resistentes (λ ≥ 1, FS de 5 a 11), chegar a ΣMsf ≈ 10 com esse início levava
centenas de passos (até 49 min por caso). Nesses casos, o incremento inicial é 0,5 (decisão D19).
O incremento muda o tempo de cálculo, não o FS de equilíbrio, mas uma amostra será refeita com o
padrão para confirmar.

## 3.7 Malha e fronteiras

| Item | Valor | Observação |
|---|---|---|
| Tipo de análise | deformação plana | talude longo, sem efeito 3D |
| Elemento | triângulo de 15 nós | recomendado para cálculos de ruptura |
| Malha | fator de refinamento 0,035 (fina) | estudo de convergência pendente (capítulo 08) |
| Base | rígida a 1,5 H abaixo do pé | igual no Slide |
| Laterais | apoio de rolete (padrão do PLAXIS) | 2 H à esquerda do pé e 2,5 H à direita da crista |

## 3.8 O campo de deformação como superfície de ruptura

Na última etapa da fase Safety, os incrementos de deformação se concentram numa faixa estreita: esse
é o mecanismo de ruptura do FEM. O banco extrai, em todos os pontos de tensão (*stress points*), as
coordenadas e o incremento de deformação cisalhante desviadora Δγ_s (arquivo `campo.npz`). A
superfície do FEM é obtida ajustando uma curva à faixa de maior Δγ_s; a comparação com a superfície
crítica do Slide (por distância entre curvas) entra nos artigos 1 e 3.

O Output do PLAXIS só abre projeto salvo, por isso o projeto de cada caso é salvo antes do cálculo e
apagado depois da extração (decisões D17 e D20).

## 3.9 Coesão mínima

c′ = 0 causa instabilidade numérica e redução de resistência que não estabiliza. Os casos com
c′ = 0 não vão para o PLAXIS (decisão D13); quando c′ é muito pequeno, usa-se no mínimo 0,1 kPa
(decisão D06).

## 3.10 Leituras

- Griffiths e Lane (1999): redução de resistência em taludes; insensibilidade a E e ν; papel de ψ.
- Dawson, Roth e Drescher (1999): equivalência entre redução de resistência e análise limite.
- Brinkgreve e Bakker (1991): o procedimento φ-c do PLAXIS.
- Manual de referência do PLAXIS 2D 2024: fases Gravity loading e Safety.

Referências completas no [capítulo 09](09_referencias.md).
