# Rascunho do artigo 2

> Versão 1, de 24/12/2026. Texto entre **[colchetes]** é o que falta. Números gerados por
> `figuras/artigo2/figuras_artigo2.py` a partir de `tabela_casos.csv`. Fica aqui até ter repositório próprio.

**Título:** Ábacos e equação do fator de segurança de taludes homogêneos com nível d'água e trinca de tração, sem iteração

**Title:** Non-iterative charts and equation for the factor of safety of homogeneous slopes with water table and tension crack

**Autores:** [AUTORES — nome completo, filiação, cidade, e-mail; coautores, se houver]

## RESUMO

Ábacos de estabilidade continuam úteis em estudos preliminares e na conferência de análises computacionais, mas os mais usados não consideram a trinca de tração ou exigem iteração. Este artigo apresenta quatro ábacos do fator de segurança (FS) de taludes homogêneos, para talude seco e com nível d'água (NA) no pé, a meia altura e na crista. Eles relacionam FS/tan φ′ à inclinação β e ao parâmetro λ = c′/(γH tan φ′), o que permite ler o FS diretamente. Foram construídos com 3416 taludes calculados por Bishop simplificado no Slide 6.0, com e sem trinca de tração, para β de 15° a 75° e λ de 0,02 a 2. A verificação usou outros 1024 taludes, com altura de 2 a 20 m, coesão de 5 a 30 kPa e ângulo de atrito de 25° a 35°: o erro absoluto mediano foi de 0,2 % a 0,9 % em relação ao próprio Slide e de 1,3 % a 1,8 % em relação a elementos finitos com redução de resistência (PLAXIS 2D, ψ = φ′). Uma equação com nove coeficientes por posição do NA reproduz os ábacos com erro mediano de até 1,2 %. O NA na crista reduz o FS em até 34 % nos taludes suaves e quase não afeta os íngremes de coesão relativa baixa.

**PALAVRAS-CHAVE:** Estabilidade de taludes; ábacos; fator de segurança; nível d'água; trinca de tração.

## ABSTRACT

Stability charts remain useful for preliminary studies and for checking computer analyses, but the most common ones ignore the tension crack or require iteration. This paper presents four charts for the factor of safety (FS) of homogeneous slopes, dry and with the water table at the toe, at mid-height and at the crest. They relate FS/tan φ′ to the inclination β and to the parameter λ = c′/(γH tan φ′), so that FS is read directly. The charts are based on 3416 slopes calculated with the simplified Bishop method in Slide 6.0, with and without a tension crack, for β from 15° to 75° and λ from 0.02 to 2. They were checked against another 1024 slopes with heights of 2 to 20 m, cohesion of 5 to 30 kPa and friction angle of 25° to 35°: the median absolute error was 0.2% to 0.9% against Slide itself and 1.3% to 1.8% against finite element strength reduction (PLAXIS 2D, ψ = φ′). An equation with nine coefficients for each water table position reproduces the charts with a median error of up to 1.2%. A water table at the crest reduces FS by up to 34% in gentle slopes and hardly affects steep slopes with low relative cohesion.

**KEYWORDS:** Slope stability; stability charts; factor of safety; water table; tension crack.

## 1 INTRODUÇÃO

Ábacos de estabilidade existem desde Taylor (1937) e foram estendidos a taludes com poropressão por Bishop e Morgenstern (1960). Mesmo com programas de cálculo disponíveis, seguem em uso para estimativas rápidas, estudos preliminares e conferência de resultados (MICHALOWSKI, 2002).

Nos ábacos em que o número de estabilidade depende do ângulo de atrito mobilizado, o fator de segurança (FS) aparece nos dois lados da relação e é preciso iterar. Isso se resolve quando os eixos são escolhidos de forma que o FS só apareça em um deles, como fizeram Michalowski (2002) e Steward et al. (2011). Este trabalho usa essa mesma ideia e acrescenta:

- a trinca de tração na crista, que controla o FS dos taludes íngremes (Artigo 1) [CITAR o Artigo 1 quando for publicado];
- o nível d'água (NA) definido por sua altura na crista, e não pelo coeficiente de poropressão;
- a verificação independente por elementos finitos com redução de resistência, em taludes que não entraram na construção dos ábacos;
- uma equação para uso em planilha.

## 2 FUNDAMENTAÇÃO TEÓRICA

O FS é o número que divide $c'$ e $\tan\varphi'$ para levar o talude ao equilíbrio limite (BISHOP, 1955). Num talude homogêneo com dimensões proporcionais à altura $H$, a análise dimensional leva a:

$$
\frac{FS}{\tan\varphi'} = G\left(\beta,\ \lambda,\ \frac{h_w}{H},\ \frac{\gamma_w}{\gamma}\right), \qquad \lambda = \frac{c'}{\gamma\,H\,\tan\varphi'}
\tag{1}
$$

em que $\beta$ é a inclinação, $c'$ a coesão efetiva, $\varphi'$ o ângulo de atrito efetivo, $\gamma$ o peso específico do solo, $\gamma_w$ o da água e $h_w$ a altura do NA acima do pé. O parâmetro $\lambda$ não contém o FS: calculado com os dados do problema, permite ler $FS/\tan\varphi'$ diretamente. No limite sem coesão e seco, $FS/\tan\varphi' = 1/\tan\beta$, a solução do talude infinito.

## 3 METODOLOGIA

### 3.1 Taludes calculados

Os ábacos usam uma grade de 61 inclinações (15° a 75°), 14 valores de λ (0,02 a 2) e quatro condições de água: seco e NA com $h_w/H$ = 0; 0,5 e 1. Adotou-se $H$ = 10 m, $\gamma$ = 18 kN/m³ e $\varphi'$ = 30°, e a coesão varia com λ. São 3416 taludes. A base rígida fica a 1,5H abaixo do pé. O NA coincide com o nível do pé à frente do talude, sobe em linha reta até $h_w$ a uma distância $H$ atrás da crista e segue horizontal. A poropressão é hidrostática na vertical e $\gamma_{sat} = \gamma + 2$ kN/m³.

O FS foi calculado no Slide 6.0 por Bishop simplificado, com superfícies circulares. Cada talude foi calculado sem trinca e com trinca de tração seca de profundidade:

$$
z = \frac{2c'}{\gamma}\tan\left(45^\circ + \frac{\varphi'}{2}\right) \le \frac{H}{2}
\tag{2}
$$

Adotou-se o menor dos dois valores.

### 3.2 Verificação

A verificação usa 1024 taludes que não entraram na construção dos ábacos, gerados por sequência de Sobol: $H$ de 2 a 20 m, $\gamma$ de 16 a 21 kN/m³, $c'$ de 5 a 30 kPa, $\varphi'$ de 25° a 35° e β de 15° a 75°, com 256 em cada condição de água. O FS lido nos ábacos foi comparado com o do Slide e com o do PLAXIS 2D, por redução de resistência, com Mohr-Coulomb, corte de tração nula e fluxo associado (ψ = φ′).

### 3.3 Equação

Para uso em planilha, ajustou-se a cada ábaco a expressão:

$$
\frac{FS}{\tan\varphi'} = A + B\,\lambda + C\sqrt{\lambda}
\tag{3}
$$

$$
A = a_0 + a_1\cot\beta + a_2\,\beta,\qquad B = b_0 + b_1\cot\beta + b_2\,\beta,\qquad C = c_0 + c_1\cot\beta + c_2\,\beta
\tag{4}
$$

com β em radianos. O ajuste foi por mínimos quadrados do erro relativo, com peso maior nos pontos de maior erro.

## 4 RESULTADOS E DISCUSSÃO

### 4.1 Ábacos

A Figura 1 traz os quatro ábacos. O uso tem três passos: calcular λ, ler $FS/\tan\varphi'$ na curva de β e multiplicar por $\tan\varphi'$. O caminho inverso também é direto: com o FS desejado, calcula-se $FS/\tan\varphi'$ e lê-se a inclinação máxima.

![Figura 1](../figuras/artigo2/fig1_abacos.png)

**Figura 1.** Ábacos de FS/tan φ′ em função de λ e da inclinação β, para talude seco e três posições do nível d'água.

### 4.2 Verificação

A Tabela 1 e a Figura 2 mostram os erros nos taludes de verificação.

**Tabela 1.** Erro absoluto do FS dos ábacos e da equação nos 1024 taludes de verificação: mediana (percentil 95), em %.

| Condição | Ábaco × Slide | Ábaco × PLAXIS | Equação × Slide | Equação × PLAXIS |
|---|---|---|---|---|
| Seco | 0,2 (1,2) | 1,3 (4,1) | 0,7 (2,4) | 1,4 (2,5) |
| NA no pé | 0,3 (1,4) | 1,8 (3,9) | 0,8 (2,6) | 1,4 (3,1) |
| NA a meia altura | 0,4 (2,2) | 1,8 (4,1) | 1,0 (3,2) | 1,7 (4,8) |
| NA na crista | 0,9 (3,9) | 1,7 (6,1) | 1,4 (4,6) | 2,6 (7,0) |

![Figura 2](../figuras/artigo2/fig2_verificacao.png)

**Figura 2.** FS lido nos ábacos e FS calculado nos taludes de verificação. Linhas tracejadas: ±5 %.

O erro em relação ao Slide mede a própria redução adimensional e a interpolação. Ele cresce com o NA porque a grade tem γ fixo, e a relação $\gamma_w/\gamma$ passa a influir. Com o NA na crista, o FS aumenta cerca de 0,9 % para cada kN/m³ de γ acima de 18. Aplicar essa correção,

$$
FS_{corr} = FS\,\left[1 + 0{,}009\,(\gamma - 18)\right] \qquad (h_w/H = 1,\ \gamma\ \text{em kN/m}^3)
\tag{5}
$$

reduz o percentil 95 do erro de 3,9 % para 2,5 %. Nas outras condições a correção é menor que 0,3 % por kN/m³ e pode ser desprezada.

Em relação ao PLAXIS com ψ = φ′, os ábacos superestimam o FS em mais de 5 % em no máximo 0,4 % dos taludes secos, com NA no pé ou a meia altura, e em 9,8 % dos taludes com NA na crista. Com ψ = 0 a comparação é menos favorável: o ábaco passa de +5 % em 22 % a 33 % dos taludes, sobretudo nos de λ baixo. Nesses solos, recomenda-se margem adicional ou análise específica.

Como verificação externa, o exemplo de Griffiths e Lane (1999), com inclinação 2:1 (horizontal:vertical), φ′ = 20° e c′/(γH) = 0,05, dá FS = 1,37 pelo ábaco e 1,38 pela equação. Os ábacos de Bishop e Morgenstern (1960) dão 1,380 [conferir no original]. O exemplo está fora da faixa de φ′ usada na verificação e tem base rígida mais próxima.

### 4.3 Equação

A Tabela 2 traz os coeficientes das Equações (3) e (4). Na grade, o erro absoluto mediano é de 0,7 % (seco) a 1,2 % (NA a meia altura), com máximo de 9,0 %.

**Tabela 2.** Coeficientes da equação (β em radianos).

| Condição | a₀ | a₁ | a₂ | b₀ | b₁ | b₂ | c₀ | c₁ | c₂ |
|---|---|---|---|---|---|---|---|---|---|
| Seco | −0,702 | 1,171 | 0,569 | 6,679 | −0,091 | −3,114 | 3,938 | 0,004 | −1,538 |
| h_w/H = 0 | −0,622 | 1,126 | 0,500 | 6,462 | −0,018 | −3,171 | 5,722 | −0,749 | −2,643 |
| h_w/H = 0,5 | −0,144 | 0,997 | 0,120 | 4,702 | 0,411 | −1,897 | 5,991 | −1,088 | −2,661 |
| h_w/H = 1 | 1,006 | 0,413 | −0,592 | 5,799 | −0,024 | −2,582 | 2,421 | −0,062 | −0,341 |

Os coeficientes são de ajuste, sem significado físico, e não devem ser usados fora de 15° ≤ β ≤ 75° e 0,02 ≤ λ ≤ 2.

### 4.4 Efeito do nível d'água

A Figura 3 mostra quanto o NA reduz o FS em relação ao talude seco. A redução é maior nos taludes suaves: com o NA na crista e β = 15°, vai de 25 % (λ = 1) a 34 % (λ = 0,05). Ela diminui com a inclinação e, para λ = 0,05, some acima de cerca de 55°, porque a ruptura rasa passa acima do NA. O NA no pé só reduz o FS quando a superfície crítica desce abaixo do pé, o que ocorre nos taludes suaves ou com λ alto.

![Figura 3](../figuras/artigo2/fig3_efeito_na.png)

**Figura 3.** Variação do FS com o nível d'água em relação ao talude seco, pelos ábacos.

O resultado para taludes íngremes não significa que a água seja irrelevante neles: a trinca foi considerada seca, e o fluxo e a perda de sucção não foram representados.

### 4.5 Exemplo de uso

Talude com $H$ = 8 m, β = 35°, $c'$ = 12 kPa, $\varphi'$ = 30° e γ = 19 kN/m³:

$$
\lambda = \frac{12}{19 \times 8 \times \tan 30^\circ} = 0{,}137
$$

**Tabela 3.** Exemplo: FS pelo ábaco, pela equação e por cálculo direto de Bishop com busca exaustiva.

| Condição | FS/tan φ′ (ábaco) | FS (ábaco) | FS (equação) | FS (cálculo direto) |
|---|---|---|---|---|
| Seco | 3,06 | 1,77 | 1,77 | 1,76 |
| NA a meia altura | 2,97 | 1,71 | 1,71 | 1,71 |
| NA na crista | 2,53 | 1,46 | 1,50 | 1,47 |

Para FS = 1,5, isto é, $FS/\tan\varphi'$ = 2,60, a inclinação máxima lida é de 43° para o talude seco, 42° com o NA a meia altura e 33° com o NA na crista.

### 4.6 Limitações

Os ábacos valem para taludes homogêneos, drenados, em deformação plana, sem sobrecarga nem sismo, com base rígida a 1,5H abaixo do pé e trinca seca. Foram verificados para φ′ de 25° a 35°. Para posições intermediárias do NA, sugere-se interpolar ou adotar o ábaco do NA mais alto. O peso específico da água foi de 9,81 kN/m³ no Slide e 10 kN/m³ no PLAXIS.

## 5 CONCLUSÕES

1. Os ábacos dão o FS sem iteração, para talude seco e três posições do NA, e já incluem a trinca de tração.
2. Em 1024 taludes independentes, o erro mediano foi de até 0,9 % em relação ao Slide e de até 1,8 % em relação ao PLAXIS com fluxo associado.
3. A equação de nove coeficientes por condição de água substitui a leitura gráfica com erro mediano de até 1,4 % em relação ao Slide e 2,6 % em relação ao PLAXIS.
4. O NA na crista reduz o FS em até 34 % nos taludes suaves. Com NA na crista, vale corrigir o FS pelo peso específico do solo.
5. Em solos de coesão relativa baixa, o FS calculado com ψ = 0 pode ser bem menor que o dos ábacos; nesses casos eles não substituem uma análise específica.

## AGRADECIMENTOS

[AGRADECIMENTOS — opcional]

## REFERÊNCIAS BIBLIOGRÁFICAS

BISHOP, A. W. The use of the slip circle in the stability analysis of slopes. **Géotechnique**, v. 5, n. 1, p. 7-17, 1955.

BISHOP, A. W.; MORGENSTERN, N. Stability coefficients for earth slopes. **Géotechnique**, v. 10, n. 4, p. 129-150, 1960.

GRIFFITHS, D. V.; LANE, P. A. Slope stability analysis by finite elements. **Géotechnique**, v. 49, n. 3, p. 387-403, 1999.

MICHALOWSKI, R. L. Stability charts for uniform slopes. **Journal of Geotechnical and Geoenvironmental Engineering**, v. 128, n. 4, p. 351-355, 2002.

STEWARD, T.; SIVAKUGAN, N.; SHUKLA, S. K.; DAS, B. M. Taylor's slope stability charts revisited. **International Journal of Geomechanics**, v. 11, n. 4, p. 348-352, 2011.

TAYLOR, D. W. Stability of earth slopes. **Journal of the Boston Society of Civil Engineers**, v. 24, n. 3, p. 197-246, 1937. [conferir páginas]

## O que falta neste rascunho

- [ ] Autores e filiação.
- [ ] Ler na íntegra Michalowski (2002), Steward et al. (2011) e Bishop e Morgenstern (1960): só resumo e dados bibliográficos foram conferidos. Confirmar a novidade em relação a eles.
- [ ] Comparar os ábacos com valores publicados por Michalowski (2002) em alguns pontos.
- [ ] Repositório próprio; modelo e limites do congresso ou revista escolhidos.
- [ ] Planilha com a equação, como material suplementar (opcional).
