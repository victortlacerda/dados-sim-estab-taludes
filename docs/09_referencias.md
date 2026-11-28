# 09 — Referências

A coluna "Usado para" diz o que foi tirado de cada referência. As marcadas com **[conferir]** foram
citadas de memória e precisam ter volume e páginas confirmados antes de entrar num artigo.

| Referência | Usado para |
|---|---|
| **Bishop, A. W. (1955).** The use of the slip circle in the stability analysis of slopes. *Géotechnique*, 5(1), 7–17. | definição do FS como divisor da resistência; método de Bishop simplificado (capítulos 01 e 02) |
| **Fellenius, W. (1936).** Calculation of the stability of earth dams. *Transactions of the 2nd Congress on Large Dams*, Washington, 4, 445–462. **[conferir]** | método ordinário das fatias (capítulo 02) |
| **Janbu, N. (1954).** Application of composite slip surfaces for stability analysis. *Proceedings of the European Conference on Stability of Earth Slopes*, Estocolmo, 3, 43–49. **[conferir]** | método de Janbu; parâmetro λ_cφ, do qual o λ do banco é o inverso (capítulos 01 e 02) |
| **Janbu, N. (1973).** Slope stability computations. In: Hirschfeld e Poulos (eds.), *Embankment-Dam Engineering*, Wiley, 47–86. **[conferir]** | fator de correção f₀ do Janbu corrigido (capítulo 02) |
| **Morgenstern, N. R. e Price, V. E. (1965).** The analysis of the stability of general slip surfaces. *Géotechnique*, 15(1), 79–93. | método de Morgenstern-Price (capítulo 02) |
| **Spencer, E. (1967).** A method of analysis of the stability of embankments assuming parallel inter-slice forces. *Géotechnique*, 17(1), 11–26. | método de Spencer (capítulo 02) |
| **Lowe, J. e Karafiath, L. (1960).** Stability of earth dams upon drawdown. *Proceedings of the 1st Pan-American Conference on Soil Mechanics and Foundation Engineering*, México, 2, 537–552. **[conferir]** | método de Lowe-Karafiath (capítulo 02) |
| **US Army Corps of Engineers (2003).** *Slope Stability*, EM 1110-2-1902. **[conferir a edição]** | métodos Corps of Engineers nº 1 e nº 2 (capítulo 02) |
| **Fredlund, D. G. e Krahn, J. (1977).** Comparison of slope stability methods of analysis. *Canadian Geotechnical Journal*, 14(3), 429–439. | formulação GLE; comparação entre métodos (capítulo 02) |
| **Taylor, D. W. (1937).** Stability of earth slopes. *Journal of the Boston Society of Civil Engineers*, 24(3), 197–246. **[conferir páginas]** | número de estabilidade; ábacos (capítulos 01 e 05) |
| **Bishop, A. W. e Morgenstern, N. (1960).** Stability coefficients for earth slopes. *Géotechnique*, 10(4), 129–150. | ábacos com poropressão (capítulo 05; Artigo 2) |
| **Bell, J. M. (1966).** Dimensionless parameters for homogeneous earth slopes. *Journal of the Soil Mechanics and Foundations Division*, ASCE, 92(SM5), 51–65. **[conferir]** | grupos adimensionais (capítulo 01, seção 1.5) |
| **Michalowski, R. L. (2002).** Stability charts for uniform slopes. *Journal of Geotechnical and Geoenvironmental Engineering*, ASCE, 128(4), 351–355. | ábacos por análise limite; comparação do Artigo 2 |
| **Griffiths, D. V. e Lane, P. A. (1999).** Slope stability analysis by finite elements. *Géotechnique*, 49(3), 387–403. | redução de resistência; insensibilidade a E e ν; papel de ψ; benchmark pendente (capítulos 03 e 07) |
| **Dawson, E. M., Roth, W. H. e Drescher, A. (1999).** Slope stability analysis by strength reduction. *Géotechnique*, 49(6), 835–840. | equivalência entre redução de resistência e análise limite (capítulo 03) |
| **Brinkgreve, R. B. J. e Bakker, H. L. (1991).** Non-linear finite element analysis of safety factors. *Proceedings of the 7th International Conference on Computer Methods and Advances in Geomechanics*, Cairns, 1117–1122. **[conferir]** | procedimento φ-c do PLAXIS (capítulo 03) |
| **Bentley Systems (2024).** *PLAXIS 2D 2024 — Reference Manual* e *Scientific Manual*. | fases Gravity loading e Safety; lei de fluxo; elementos de 15 nós (capítulo 03) |
| **Rocscience.** *Slide — Theory Manual* (métodos de equilíbrio limite e busca). **[conferir a versão do 6.0]** | métodos e buscas do Slide (capítulo 02) |
| **Duncan, J. M., Wright, S. G. e Brandon, T. L. (2014).** *Soil Strength and Slope Stability*, 2ª ed., Wiley. | texto de referência para os capítulos 01 e 02 |
| **Sobol, I. M. (1967).** On the distribution of points in a cube and the approximate evaluation of integrals. *USSR Computational Mathematics and Mathematical Physics*, 7(4), 86–112. | sequência de Sobol (capítulo 04) |
| **McKay, M. D., Beckman, R. J. e Conover, W. J. (1979).** A comparison of three methods for selecting values of input variables in the analysis of output from a computer code. *Technometrics*, 21(2), 239–245. | Latin Hypercube (capítulo 04) |
| **Buckingham, E. (1914).** On physically similar systems; illustrations of the use of dimensional equations. *Physical Review*, 4(4), 345–376. | teorema dos Π (capítulo 01, seção 1.5) |

## Valores adotados sem fonte bibliográfica (decisões deste trabalho)

| Valor | Onde | Motivo |
|---|---|---|
| E = 30 MPa, ν = 0,3 | capítulo 05, seção 3 | valores típicos; confirmados pela camada S (capítulo 07, seção 7.3) |
| base a 1,5 H, laterais a 2 H e 2,5 H | capítulo 05, seção 1 | a conferir no estudo de fronteiras |
| c′ mínimo de 0,1 kPa | decisão D06 | estabilidade numérica |
| fator F = 2, 4, 8 nos taludes com FS < 1 | decisão D14 | menor fator que estabiliza a fase inicial |
| incremento de Msf de 0,5 com λ ≥ 1 | decisão D19 | reduzir o tempo de cálculo |
| faixas da camada C | capítulo 05, seção 7 | cobrir perfis típicos, incluindo o tropical |
