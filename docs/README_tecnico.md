> Manual técnico original do repositório (antes era o README da raiz). O README da raiz agora traz a introdução e o rascunho do artigo.

# dados-sim-estab-taludes

Banco sintético de estabilidade de taludes: **equilíbrio limite (Slide) × elementos finitos (PLAXIS 2D)**,
gerado sem interface, numa fila que roda sozinha no PC com as licenças. É a base de uma série de artigos
técnicos comparando os métodos.

## Documentação (ler em ordem)

| Capítulo | Assunto |
|---|---|
| [00 — Guia rápido](00_guia_rapido.md) | pré-requisitos, atalhos, ordens do painel, onde fica cada saída |
| [01 — Fundamentos de estabilidade](01_fundamentos_estabilidade.md) | FS, Mohr-Coulomb em tensões efetivas, poropressão, talude infinito, análise dimensional e o parâmetro λ |
| [02 — Equilíbrio limite](02_equilibrio_limite.md) | método das fatias, os 9 métodos e suas hipóteses, buscas circular e não circular, por que Fellenius e Bishop só valem para círculo |
| [03 — Elementos finitos](03_elementos_finitos.md) | Mohr-Coulomb elastoplástico, dilatância (ψ = 0 e ψ = φ′), carregamento por gravidade, redução de resistência, FS < 1, campo de deformação |
| [04 — Planejamento dos casos](04_planejamento_dos_casos.md) | fatorial, redução adimensional, Sobol, Latin Hypercube, reprodutibilidade |
| [05 — Parâmetros](05_parametros.md) | faixas de cada variável, valores fixos, camadas do banco, tempo de máquina |
| [06 — Banco de dados](06_banco_de_dados.md) | tabelas, **dicionário de todos os campos**, arquivos do campo, exemplos de consulta |
| [07 — Validação](07_validacao.md) | talude infinito, sensibilidade a E e ν, primeira comparação LEM × FEM, verificações pendentes |
| [08 — Limitações e próximos passos](08_limitacoes.md) | o que o modelo não representa e roteiro |
| [09 — Referências](09_referencias.md) | bibliografia, com o que foi tirado de cada uma |
| [DECISOES.md](../DECISOES.md) | registro de todas as decisões e correções, com o motivo |

## Como funciona

```
casos.py ──► banco.sqlite (casos + fila) ──► worker.py ──► Slide 6.0 (aslidew.exe, ~4 s/modelo)
                     ▲                            └─────► PLAXIS 2D 2024.2 (servidor de scripts, ~45 s/modelo)
controle.py (painel) ┘  lê ordens em comandos/*.txt e responde em comandos/resposta_*.txt
```

| Arquivo | Função |
|---|---|
| `geo/geometria.py` | Talude paramétrico (H, β, camadas, NA), o mesmo para os dois programas |
| `geo/casos.py` | Gera os casos (piloto, A, B, B-sobol, C) e cria a fila; `resetar` devolve erros à fila |
| `geo/slide2.py` | Gera o `.slim` com a [slide2-automacao](https://github.com/victortlacerda/slide2-automacao) e calcula todos os métodos, busca circular e não circular |
| `geo/plaxis2d.py` | Adaptador para o [plaxis2d-automacao](https://github.com/victortlacerda/plaxis2d-automacao): ψ = 0 e ψ = φ |
| `geo/worker.py` | Roda a fila de um programa; retomável; grava `status_*.json` e `log_*.txt` |
| `controle.py` | Painel: aceita só uma lista fixa de comandos (gerar, worker, parar, matar, resetar, atualizar, reiniciar_plaxis) |
| `windows/` | `CONTROLE.bat` e atalhos de teste |

## Camadas do banco

| Camada | Casos | Programas |
|---|---|---|
| piloto | 50 | os dois |
| A | 69.888, fatorial dimensional (H 2–40 m, β 15–75° de 5° em 5°, γ, c′, φ′ 10–45°, NA); não circular em 10 % | Slide |
| B | 3.660, β × λ × NA (λ = c′ / γ H tan φ′) | os dois; PLAXIS com ψ = 0 e ψ = φ |
| B-sobol | n, amostra Sobol no espaço dimensional | os dois |
| C | n, multicamadas por Latin Hypercube | os dois |
| S | 72, sensibilidade a E (10, 30, 100 MPa) e ν (0,25–0,35) | PLAXIS |

Taludes sem coesão (c′ = 0) rodam só no Slide: no PLAXIS a redução de resistência não estabiliza e a
resposta exata é o talude infinito (ver [docs/05_parametros.md](05_parametros.md), seção 13).

Coesão mínima de 0,1 kPa nos dois programas (com c = 0 a busca do Slide persegue superfícies de
profundidade zero e não termina).

## Instalação no PC

```
dados-sim-estab-taludes\
  geo\  controle.py  config.json  senha_plaxis.txt (fora do Git)
  vendor\slide2-automacao\     (git clone da slide2-automacao)
  vendor\plaxis2d-automacao\   (git clone da plaxis2d-automacao)
```

1. Copie `config.exemplo.json` para `config.json` e ajuste os caminhos do Python e do `aslidew.exe`.
2. PLAXIS 2D aberto com o servidor de scripts (porta do config).
3. `windows\CONTROLE.bat` (copie para a raiz) abre o painel. Ordens: um `.txt` em `comandos\` com uma linha, por exemplo
   `gerar piloto`, `worker plaxis2d`, `worker slide2`, `parar plaxis2d`.

## Acompanhar, pausar e continuar

Os atalhos ficam na raiz da pasta no PC (cópias em `windows/`):

| Atalho | O que faz |
|---|---|
| `PROGRESSO.bat` | tabela feitos / total por camada e programa, com %, pulados, erros e previsão; atualiza a cada 30 s |
| `PAUSAR.bat` | pede a parada: cada programa termina o cálculo atual (1 a 2 min) e sai; a fila fica salva |
| `ABRIR_PLAXIS_SERVIDOR.bat` | abre o PLAXIS 2D já com o servidor de scripts (porta 10000, senha de `senha_plaxis.txt`) |
| `CONTINUAR.bat` | apaga o pedido de parada e retoma os dois lotes de onde pararam |

Se o PC desligar sem pausa, só o cálculo que estava em andamento é refeito: na partida, o worker
devolve à fila o que ficou "rodando". Cada programa tem uma trava (`.trava_<programa>`) que impede
dois workers simultâneos.

## Testes (sem PLAXIS e sem Slide)

```bash
git clone https://github.com/victortlacerda/slide2-automacao vendor/slide2-automacao
git clone https://github.com/victortlacerda/plaxis2d-automacao vendor/plaxis2d-automacao
SLIDE2_AUTOMACAO=vendor/slide2-automacao python testes/teste_integracao.py
```

## Primeiros resultados (piloto)

Talude de 10 m a 15°, c ≈ 0, φ′ = 35°:

| Caso | Morgenstern-Price (circular) | Bishop | PLAXIS 2D (ψ = 0 / ψ = φ) |
|---|---|---|---|
| Seco | 2,66 | 2,66 | — / 2,66 |
| NA na meia altura | 2,32 | 2,31 | 2,27 / 2,32 |

Talude infinito, seco: tan φ′ / tan β = 2,61.
