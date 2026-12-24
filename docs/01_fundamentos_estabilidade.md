# 01 — Fundamentos de estabilidade de taludes

Este capítulo define o fator de segurança, a resistência de Mohr-Coulomb em tensões efetivas, a
poropressão e o talude infinito, que é a solução exata usada como referência no banco. Termina com
a análise dimensional que justifica a grade adimensional da camada B.

## 1.1 Fator de segurança

O fator de segurança de uma superfície de ruptura é a razão entre a resistência ao cisalhamento
disponível e a tensão de cisalhamento mobilizada para manter o equilíbrio:

$$
FS = \frac{\tau_f}{\tau_m}
$$

Na forma usada tanto pelo equilíbrio limite quanto pela redução de resistência (Bishop, 1955), o FS
é o número pelo qual se divide a resistência para levar o talude ao equilíbrio limite:

$$
\tau_m = \frac{c'}{FS} + \sigma'_n\,\frac{\tan\varphi'}{FS}
$$

c′ e tan φ′ são divididos pelo **mesmo** número. É essa definição que torna comparáveis o FS do
Slide (equilíbrio limite) e o ΣMsf do PLAXIS (redução de resistência, [capítulo 03](03_elementos_finitos.md)).

## 1.2 Resistência de Mohr-Coulomb em tensões efetivas

$$
\tau_f = c' + \sigma'_n \tan\varphi', \qquad \sigma'_n = \sigma_n - u
$$

- c′ é a coesão efetiva, φ′ o ângulo de atrito efetivo, σₙ a tensão normal total no plano e u a
  poropressão (princípio das tensões efetivas de Terzaghi).
- Todas as análises do banco são **drenadas**: os parâmetros são efetivos e a poropressão é a do
  nível d'água, sem excesso gerado pelo carregamento.

## 1.3 Poropressão a partir do nível d'água

Nos dois programas, a poropressão num ponto abaixo do NA é hidrostática na vertical:

$$
u = \gamma_w\, h_v
$$

onde h_v é a distância vertical do ponto até a linha do NA e γ_w = 10 kN/m³ no PLAXIS e 9,81 kN/m³ no Slide (efeito no FS de até 0,3 % na mediana, D39). No Slide, isso
corresponde ao NA com fator Hu = 1; no PLAXIS, ao cálculo freático (*phreatic*) a partir do NA
global. Acima do NA, u = 0 (sucção desprezada).

Com NA inclinado e fluxo real, a poropressão seria menor do que a hidrostática na vertical (para
fluxo paralelo a uma superfície de inclinação α, u = γ_w h_v cos²α). O banco usa a mesma hipótese
simplificada nos dois programas, de propósito: assim, a diferença entre eles vem só do método de
cálculo. A comparação com fluxo real fica como extensão ([capítulo 08](08_limitacoes.md)).

O peso específico é γ acima do NA e γ_sat = γ + 2 kN/m³ abaixo.

## 1.4 Talude infinito: a solução exata de referência

Para um talude de inclinação β, muito extenso, com a superfície de ruptura paralela à face na
profundidade z, o equilíbrio de uma fatia dá:

$$
FS = \frac{c' + \left(\gamma z\cos^2\beta - u\right)\tan\varphi'}{\gamma z \sin\beta\cos\beta}
$$

Com c′ = 0 e talude seco (u = 0), z cancela:

$$
\boxed{FS = \frac{\tan\varphi'}{\tan\beta}}
$$

Essa é a solução exata para talude sem coesão: a ruptura tende a uma superfície rasa, paralela à
face, e o FS não depende da altura. Ela é usada de três formas no banco:

1. **verificação** dos dois programas no piloto (tabela no [capítulo 07](07_validacao.md));
2. **referência analítica** dos casos com c′ = 0, que não vão para o PLAXIS (decisão D13);
3. limite inferior da grade adimensional (λ = 0).

## 1.5 Análise dimensional: por que FS / tan φ′ depende só de β e λ

Num talude homogêneo, com geometria semelhante (as distâncias às bordas e a profundidade da base
proporcionais a H) e NA também proporcional a H, as grandezas que entram no problema são
β, H, γ, c′, φ′, γ_w e h_w. Em equilíbrio limite, a ruptura ocorre quando a resistência
**mobilizada** (c′/FS, tan φ′/FS) atinge o mínimo necessário para aquela geometria. Pelo teorema
dos Π de Buckingham, a condição de ruptura só pode depender de grupos adimensionais:

$$
\Phi\!\left(\beta,\; \frac{c'/FS}{\gamma H},\; \frac{\tan\varphi'}{FS},\; \frac{h_w}{H},\; \frac{\gamma_w}{\gamma}\right) = 0
$$

Chamando t = tan φ′ / FS e escrevendo c′/(FS γ H) = λ t, com

$$
\boxed{\lambda = \frac{c'}{\gamma\,H\,\tan\varphi'}}
$$

a condição vira Φ(β, λt, t, h_w/H, γ_w/γ) = 0, que fixa t. Logo:

$$
\frac{FS}{\tan\varphi'} = \frac{1}{t} = G\!\left(\beta,\ \lambda,\ \frac{h_w}{H},\ \frac{\gamma_w}{\gamma}\right)
$$

Consequências usadas no banco:

- **Talude seco:** FS / tan φ′ depende só de β e λ. Por isso a camada B varia β e λ e fixa
  H = 10 m, γ = 18 kN/m³ e φ′ = 30°: qualquer outro talude homogêneo seco com o mesmo β e o mesmo λ
  tem o mesmo FS / tan φ′.
- **Com NA:** aparece também γ_w/γ (e γ_sat/γ). Como a camada B usa γ = 18 kN/m³ fixo, a redução vale
  exatamente dentro da camada B; para outro γ, há um pequeno desvio. A camada **B-sobol**, que varia
  γ, mede esse desvio.
- **λ e outros autores:** λ é o **inverso** do parâmetro λ_cφ = γ H tan φ′ / c′ de Janbu (1954),
  usado nos ábacos de Janbu e de Bell. O número de estabilidade de Taylor (1937), N = c′/(FS γ H),
  é o caso φ′ = 0.
- **Leitura física de λ:** λ pequeno (atrito domina) leva a rupturas rasas; λ grande (coesão domina)
  leva a rupturas profundas, que passam abaixo do pé.

## 1.6 Leituras

- Bishop (1955): definição do FS como divisor da resistência.
- Taylor (1937), Janbu (1954), Bell (1966), Michalowski (2002): ábacos e grupos adimensionais.
- Duncan, Wright e Brandon (2014), *Soil Strength and Slope Stability*: texto de referência para
  todo este capítulo e o seguinte.

Referências completas no [capítulo 09](09_referencias.md).
