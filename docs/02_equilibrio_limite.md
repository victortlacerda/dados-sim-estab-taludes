# 02 — Equilíbrio limite: o método das fatias

Este capítulo explica o que o Slide calcula: a massa acima de uma superfície de ruptura é dividida
em fatias verticais, e o FS é o número que coloca essa massa em equilíbrio limite. Os nove métodos
do banco diferem nas hipóteses sobre as forças entre fatias.

## 2.1 Forças numa fatia

Para a fatia i, de largura b e base inclinada de α em relação à horizontal (comprimento
ℓ = b sec α):

| Força | Símbolo | Conhecida? |
|---|---|---|
| peso | W | sim |
| normal na base | N′ (efetiva) | não |
| poropressão na base | U = u ℓ | sim (capítulo 01, seção 1.3) |
| cisalhante mobilizada na base | S = (c′ℓ + N′ tan φ′) / FS | depende de N′ e de FS |
| forças entre fatias, horizontal e vertical | E, X | não |
| posição da linha de empuxo | — | não |

Com n fatias, há 3n equações de equilíbrio (duas de forças e uma de momentos por fatia) e 5n − 2
incógnitas (N′, a posição de N′, E, X e a posição de E em cada fatia e interface, mais o FS). O
problema é **estaticamente indeterminado**. Cada método resolve isso com uma hipótese sobre as
forças entre fatias.

## 2.2 Os métodos do banco

| Método (nome no Slide) | Hipótese sobre as forças entre fatias | Equilíbrio satisfeito | Superfície |
|---|---|---|---|
| **Fellenius** (*Ordinary*, 1936) | ignoradas | momentos (global) | só circular |
| **Bishop simplificado** (1955) | só horizontais (X = 0) | momentos e forças verticais | só circular |
| **Janbu simplificado** (1954) | só horizontais (X = 0) | forças | qualquer |
| **Janbu corrigido** | Janbu simplificado × fator f₀ | forças (correção empírica) | qualquer |
| **Spencer** (1967) | resultante com inclinação constante θ | forças e momentos | qualquer |
| **Corps of Engineers nº 1** | inclinação = reta crista–pé | forças | qualquer |
| **Corps of Engineers nº 2** | inclinação = superfície do terreno em cada fatia | forças | qualquer |
| **Lowe-Karafiath** (1960) | inclinação = média entre terreno e base da fatia | forças | qualquer |
| **GLE / Morgenstern-Price** (1965) | X = λ_MP f(x) E, com f(x) meia-senoide | forças e momentos | qualquer |

O λ_MP do Morgenstern-Price é um multiplicador interno do método, sem relação com o λ do
capítulo 01.

### Fellenius (método ordinário)

$$
FS = \frac{\sum \left[c'\ell + (W\cos\alpha - u\ell)\tan\varphi'\right]}{\sum W\sin\alpha}
$$

É explícito e conservador. Com poropressão alta, pode subestimar muito o FS, porque projeta o peso
na direção normal e despreza as forças entre fatias.

### Bishop simplificado

$$
FS = \frac{\sum \dfrac{c' b + (W - u b)\tan\varphi'}{m_\alpha}}{\sum W\sin\alpha},
\qquad m_\alpha = \cos\alpha + \frac{\sin\alpha\tan\varphi'}{FS}
$$

O FS aparece dos dois lados e é obtido por iteração. Satisfaz o equilíbrio de momentos em torno do
centro do círculo, o que só tem sentido para superfície circular.

### Janbu simplificado e corrigido

$$
FS_0 = \frac{\sum \dfrac{c' b + (W - u b)\tan\varphi'}{\cos\alpha\, m_\alpha}}{\sum W\tan\alpha},
\qquad FS = f_0\, FS_0
$$

f₀ ≥ 1 depende da relação profundidade/comprimento da superfície e do tipo de solo; compensa a
omissão das forças verticais entre fatias.

### Spencer e Morgenstern-Price (equilíbrio completo)

Satisfazem forças e momentos ao mesmo tempo. Resolvem dois valores (FS e θ no Spencer, FS e λ_MP no
Morgenstern-Price) até que o FS de momentos e o FS de forças coincidam. São os métodos de
referência da comparação com o PLAXIS.

## 2.3 Por que Fellenius e Bishop ficam só na busca circular

Os dois foram deduzidos impondo o equilíbrio de **momentos em torno do centro do círculo**. Numa
superfície não circular não existe esse centro, e o Slide usa um ponto arbitrário: o número
calculado não tem significado físico. No piloto, num talude de β = 22° e λ = 0,4, o Fellenius deu
0,93 na superfície não circular contra 3,59 na circular, enquanto o Morgenstern-Price deu 3,75 e
3,81. Por isso a busca não circular nem pede esses dois métodos (decisão D16).

## 2.4 Busca da superfície crítica

O FS de um talude é o **mínimo** sobre todas as superfícies possíveis. O Slide procura esse mínimo:

| Busca | Como funciona | Configuração no banco |
|---|---|---|
| **Circular, Auto Refine** | testa círculos com entradas e saídas espalhadas pela superfície do terreno e refina em torno dos melhores | todos os casos; 25 fatias |
| **Não circular, Auto Refine com otimização** | gera polilinhas, refina e otimiza os vértices da melhor superfície | camadas B, B-sobol e C completas; 10 % da camada A |

A busca circular basta para taludes homogêneos com ruptura de pé. A não circular é necessária
quando a superfície crítica segue uma camada fraca ou a base rígida (rupturas compostas). Por
definição, ela deve dar FS igual ou menor que a circular. No piloto, a primeira versão (Path Search)
vinha sem otimização e chegou a dar FS maior, o que levou à troca (decisão D11).

## 2.5 Como o Slide trata a água

O NA é uma linha piezométrica com Hu = 1 (capítulo 01, seção 1.3). Na base de cada fatia,
u = γ_w h_v, com h_v a distância vertical até o NA. Abaixo do NA, o peso da fatia usa γ_sat.

## 2.6 O que o equilíbrio limite não representa

- Não há deformação: o mecanismo é imposto (forma da superfície), não calculado.
- O FS é o mesmo em toda a superfície (ruptura progressiva não é representada).
- As hipóteses sobre as forças entre fatias mudam o FS em poucos por cento nos métodos de equilíbrio
  completo e bem mais nos simplificados.

O [capítulo 03](03_elementos_finitos.md) mostra como os elementos finitos chegam ao mesmo FS sem
impor a superfície.
