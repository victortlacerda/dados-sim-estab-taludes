# dados-sim-estab-taludes — banco sintético de estabilidade de taludes: equilíbrio limite × elementos finitos

> Série **artigos-dados** · pasta local `C:\Users\User\artigos-dados\geo-dados-sim` · situação em 06/12/2026: **fila rodando no PC (Slide 6.0 e PLAXIS 2D); camada B em andamento; primeiros resultados LEM × FEM**

## Tema

Banco sintético de estabilidade de taludes com **equilíbrio limite (Slide 6.0)** e **elementos finitos (PLAXIS 2D,
redução de resistência)**, gerado sem interface numa fila que roda sozinha no PC com as licenças. É a base de uma
série de artigos comparando os métodos: o primeiro é **LEM × FEM variando a inclinação β e o parâmetro adimensional
λ = c′/(γH tan φ′)**; o segundo, ábacos FS–β–λ.

## Objetivos

- Comparar o FS de nove métodos de equilíbrio limite com o FS por redução de resistência, com a mesma geometria.
- Mapear onde a diferença LEM × FEM cresce (β, λ, NA, dilatância ψ).
- Publicar o banco (com DOI) e ábacos FS–β–λ.

## Procedimento

1. Geometria paramétrica única para os dois programas (`geo/geometria.py`).
2. Planejamento dos casos: piloto, A (fatorial), B (β × λ × NA), B-sobol, C (multicamadas), S (sensibilidade) (`geo/casos.py`).
3. Fila retomável com Slide 6.0 e PLAXIS 2D (ψ = 0 e ψ = φ′) (`geo/worker.py`, `controle.py`).
4. Validação: talude infinito, sensibilidade a E e ν, primeira comparação LEM × FEM (docs/07).

## Principais resultados até agora

- Talude infinito: os dois programas ficam a até 4 % da solução exata.
- E e ν mudam o FS do PLAXIS em no máximo 1,15 %.
- Camada B (206 casos, β = 15°–18°): Morgenstern-Price e Bishop ~ +1,7 % sobre o FEM (mediana); Fellenius −4,9 %.
- Taludes muito resistentes (λ = 2): LEM 11 % a 16 % acima do FEM (hipótese: base rígida a 1,5 H).

## Organização do repositório

| caminho | conteúdo |
|---|---|
| `README.md` | introdução e rascunho do Artigo 1 |
| `ROADMAP.md` | etapas e próximos passos |
| `DECISOES.md` | registro D01–D24 (+ organização) |
| `geo/, controle.py, progresso.py` | código da fila |
| `docs/` | capítulos 00–09 e manual técnico anterior |
| `windows/` | atalhos .bat |
| `figuras/` | figuras do artigo (ainda vazia: gerar quando a camada B terminar) |
| `referencias/` | referências ABNT |

## Relação com outros repositórios

- **Nome divergente:** no PC a pasta se chama `geo-dados-sim`; o repositório foi renomeado para `dados-sim-estab-taludes` (antes geo-dados-sim / geo-sintetico). Sugestão: renomear a pasta local quando a fila estiver parada.
- Automação: `victortlacerda/slide2-automacao` e `victortlacerda/plaxis2d-automacao` (em `vendor/` no PC, fora do Git).
- **dados-sim-forca-horizontal** segue o mesmo raciocínio LEM × FEM para estacas.

---

# Rascunho do artigo 1 (LEM × FEM) — formato COBRAMSEG 2026

> Regras em [`docs/COBRAMSEG2026.md`](docs/COBRAMSEG2026.md): **4 a 8 páginas**, template oficial, sem divulgação comercial, resumo + abstract, referências ABNT. Texto entre **[colchetes]** indica o que falta escrever; o restante já é texto de rascunho a partir dos resultados do repositório.

**Tema do congresso sugerido:** Estabilidade de taludes / modelagem numérica

**Título:** Equilíbrio limite × elementos finitos em taludes homogêneos: diferença do fator de segurança em função da inclinação e do parâmetro λ

**Title:** Limit equilibrium versus finite elements in homogeneous slopes: factor of safety difference as a function of inclination and λ

**Autores:** [AUTORES — nome completo, filiação (instituição/empresa), cidade, e-mail; coautores, se houver]

## RESUMO

[RESUMO — um parágrafo com contexto, objetivo, método, principais números e conclusão; mesmo conteúdo do abstract; conferir o limite de palavras no template (sugestão: até 200 palavras)]

[RESUMO — escrever quando a camada B terminar; estrutura: contexto → banco (n casos, nove métodos LEM, PLAXIS com ψ = 0 e ψ = φ′) → diferença mediana por método e onde cresce (β, λ, NA) → recomendação]

**PALAVRAS-CHAVE:** Estabilidade de taludes; equilíbrio limite; elementos finitos; redução de resistência; banco sintético.

## ABSTRACT

[ABSTRACT — tradução fiel do resumo para o inglês, depois que o resumo estiver fechado]

**KEYWORDS:** Slope stability; limit equilibrium; finite elements; strength reduction; synthetic database.

## 1 INTRODUÇÃO

[INTRODUÇÃO — o que colocar: LEM é a prática; FEM por redução de resistência cresce; comparações anteriores (Griffiths & Lane, 1999) com poucos casos; objetivo; 0,6 página]

## 2 FUNDAMENTAÇÃO TEÓRICA

[FUNDAMENTAÇÃO — o que colocar: FS, métodos das fatias, redução de resistência, λ; 1 página (resumir docs/01–03)]

## 3 METODOLOGIA

[METODOLOGIA — o que colocar: geometria única, faixas (Tabela 1), fila, validação; 1,4 página]

## 4 RESULTADOS E DISCUSSÃO

[RESULTADOS — o que colocar: tabela por método, mapa de diferença β × λ, efeito de ψ e do NA; 3,1 páginas]

| método | mediana | média | faixa |
|---|---|---|---|
| Morgenstern-Price, circular | 1,7 % | 3,1 % | −0,8 % a 16,2 % |
| Bishop simplificado | 1,8 % | 3,1 % | −1,0 % a 16,3 % |
| Fellenius | −4,9 % | −3,6 % | −9,8 % a 14,0 % |

**Tabela 2 (preliminar).** (FS_LEM − FS_FEM)/FS_FEM, FEM com ψ = 0, 206 casos da camada B (β = 15°–18°). [atualizar com a camada B completa]

## 5 CONCLUSÕES

[CONCLUSÕES — o que colocar: 3 a 4 conclusões; limitações (2D, MC, drenado, base rígida); 0,4 página]

## AGRADECIMENTOS

[AGRADECIMENTOS — opcional; instituições, licenças de software, quem cedeu dados]

## REFERÊNCIAS BIBLIOGRÁFICAS

[REFERÊNCIAS — ABNT NBR 6023, ordem alfabética; só o que for citado no texto. Lista de trabalho em [`referencias/REFERENCIAS.md`](referencias/REFERENCIAS.md)]

## Orçamento de páginas (meta: 8 páginas no template)

| parte | páginas | figuras/tabelas |
|---|---|---|
| Título, resumo, abstract | 0,6 | — |
| 1 Introdução | 0,6 | — |
| 2 Fundamentação | 1,0 | — |
| 3 Metodologia | 1,4 | Tabela 1 |
| 4 Resultados | 3,1 | 3–4 figuras, Tabela 2 |
| 5 Conclusões | 0,4 | — |
| Referências | 0,9 | — |

