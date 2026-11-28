# 06 — Banco de dados: estrutura e dicionário

Todo o banco fica em um arquivo SQLite, `banco.sqlite`, com duas tabelas. Os campos de deformação do
PLAXIS ficam em arquivos `campo.npz`, um por cálculo.

## 6.1 Tabela `casos` (um talude por linha)

| Coluna | Tipo | Conteúdo |
|---|---|---|
| `id` | texto | 16 primeiros caracteres do SHA-1 dos parâmetros (capítulo 04, seção 4.8) |
| `camada` | texto | `piloto`, `A`, `B`, `B-sobol`, `C` ou `S` |
| `params` | JSON | parâmetros do talude (seção 6.3) |
| `criado` | texto | data e hora de criação |

## 6.2 Tabela `execucoes` (um cálculo por linha)

Cada caso gera uma execução por programa e variante.

| Coluna | Tipo | Conteúdo |
|---|---|---|
| `id` | inteiro | número da execução |
| `caso_id` | texto | caso calculado |
| `software` | texto | `slide2` (Slide 6.0) ou `plaxis2d` |
| `variante` | texto | Slide: `circular` ou `naocircular`; PLAXIS: `psi0` (ψ = 0) ou `psiphi` (ψ = φ′) |
| `prioridade` | inteiro | ordem na fila (menor primeiro): piloto 10, S 150, B 200, B-sobol 250, λ ≥ 1 no PLAXIS 260, A 300, C 400 |
| `status` | texto | `pendente`, `rodando`, `ok`, `erro` ou `pulado` (c′ = 0 no PLAXIS) |
| `tentativas` | inteiro | quantas vezes foi tentada (máximo 2) |
| `inicio`, `fim` | texto | data e hora |
| `duracao` | real | segundos, incluindo montagem e extração |
| `resultado` | JSON | seção 6.4 (Slide) ou 6.5 (PLAXIS) |
| `erro` | texto | rastreamento do erro, se houver; motivo, se `pulado` |
| `maquina`, `versao` | texto | computador e versão do worker |

## 6.3 `params` (JSON de cada caso)

| Campo | Unidade | Conteúdo |
|---|---|---|
| `H` | m | altura do talude |
| `beta` | graus | inclinação da face |
| `camadas` | lista | `[{"material": nome, "topo": cota relativa ao pé (m) ou null}]`, de cima para baixo |
| `materiais` | dict | por nome: `gamma` e `gamma_sat` (kN/m³), `c` (kPa), `phi` (graus), `E` (kPa), `nu` |
| `na` | dict ou null | `{"hw": m, "hw_rel": hw/H}`: altura do NA na crista acima do pé; null = seco |
| `lambda` | — | λ = c′ / (γ H tan φ′), nas camadas B e B-sobol |
| `tipo` | texto | perfil da camada C: `forte_sobre_fraco`, `fraco_sobre_forte`, `camada_fraca`, `tropical` |
| `sensibilidade` | dict | camada S: valores de E e ν do teste |

A geometria completa (coordenadas do contorno, das regiões e do NA) é recalculada a partir de
`params` por `geo/geometria.py`. D, Lp e Lc ficam nos valores padrão (1,5 H, 2 H e 2,5 H).

## 6.4 `resultado` do Slide

| Campo | Conteúdo |
|---|---|
| `metodos` | dict por método (nomes do Slide: `ordinary/fellenius`, `bishop simplified`, `janbu simplified`, `janbu corrected`, `spencer`, `corp of eng#1`, `corp of eng#2`, `lowe-karafiath`, `gle/morgenstern-price`) |
| `metodos.<m>.FS` | fator de segurança mínimo do método |
| `metodos.<m>.xc`, `yc`, `r` | centro e raio do círculo crítico (busca circular) |
| `metodos.<m>.x1`, `y1`, `x2`, `y2` | pontos de entrada e saída da superfície |
| `metodos.<m>.superficie` | lista de pontos (x, y) da superfície crítica |
| `metodos.<m>.avisos` | avisos da conferência (por exemplo, mínimo na borda da região de busca) |
| `t_calc` | segundos do `aslidew.exe` |
| `avisos_geometria` | avisos da montagem do modelo |

Na busca não circular, `ordinary/fellenius` e `bishop simplified` não existem (decisão D16).

## 6.5 `resultado` do PLAXIS

| Campo | Conteúdo |
|---|---|
| `FS` | fator de segurança = `SumMsf` / `fator_inicial` |
| `SumMsf` | ΣMsf da última etapa da fase Safety |
| `fator_inicial` | F usado na resistência da fase inicial: 1 normalmente; 2, 4 ou 8 nos taludes com FS < 1 (capítulo 03, seção 3.5) |
| `calculo_ok` | resultado do cálculo informado pelo PLAXIS |
| `passos` | número de passos da fase Safety |
| `t_calc` | segundos do cálculo |
| `campo` | nome do arquivo `campo.npz`, se o campo foi extraído |
| `n_pontos` | número de pontos de tensão no campo |
| `porta_output` | porta do servidor do Output usada na extração |
| `aviso_campo` | motivo, se o campo não pôde ser extraído (o FS continua válido) |
| `msf_inc`, `msf_inc_aplicado` | incremento inicial de Msf usado nos casos de λ ≥ 1 e se o PLAXIS aceitou (decisão D19) |
| `log_api` | grafias da API que precisaram de alternativa (diagnóstico) |

## 6.6 `campo.npz` (campo de deformação do PLAXIS)

Arquivo NumPy compactado em `resultados\plaxis2d\<2 primeiros caracteres do id>\<id>_<variante>\`:

| Vetor | Conteúdo |
|---|---|
| `x`, `y` | coordenadas dos pontos de tensão (m), no mesmo sistema da geometria (capítulo 05, seção 1) |
| `dgamma` | incremento de deformação cisalhante desviadora Δγ_s na última etapa da fase Safety |

## 6.7 Exemplos de consulta

```sql
-- FS de Morgenstern-Price (circular) e do PLAXIS (ψ = 0) lado a lado, camada B
SELECT c.id,
       json_extract(c.params, '$.beta')   AS beta,
       json_extract(c.params, '$.lambda') AS lambda,
       json_extract(s.resultado, '$.metodos."gle/morgenstern-price".FS') AS fs_mp,
       json_extract(p.resultado, '$.FS') AS fs_fem
FROM casos c
JOIN execucoes s ON s.caso_id = c.id AND s.software = 'slide2'   AND s.variante = 'circular' AND s.status = 'ok'
JOIN execucoes p ON p.caso_id = c.id AND p.software = 'plaxis2d' AND p.variante = 'psi0'     AND p.status = 'ok'
WHERE c.camada = 'B';
```

```python
import numpy as np
d = np.load("resultados/plaxis2d/6e/6e8e8998f80b5061_psi0/campo.npz")
x, y, dg = d["x"], d["y"], d["dgamma"]
```
