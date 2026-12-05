# 00 — Guia rápido

Este guia descreve como o banco é gerado no PC com as licenças (Windows), sem digitar comandos:
tudo é feito com dois cliques em arquivos `.bat` ou por ordens deixadas na pasta `comandos\`.

## Pré-requisitos

| Item | Onde fica | Para quê |
|---|---|---|
| PLAXIS 2D 2024.2 | `C:\Program Files\Bentley\Plaxis2D` | elementos finitos |
| Python do PLAXIS (com `plxscripting`) | `C:\ProgramData\Seequent\PLAXIS Python Distribution V3\python\python.exe` | roda o worker do PLAXIS |
| Slide 6.0 (motor `aslidew.exe`) | `C:\Users\User\Desktop\Slide` | equilíbrio limite |
| Python 3.12 com numpy, scipy, shapely, openpyxl | `C:\Users\User\AppData\Local\Programs\Python\Python312` | gera os casos, roda o worker do Slide e o painel |
| `vendor\slide2-automacao` e `vendor\plaxis2d-automacao` | dentro desta pasta | bibliotecas que montam os modelos |
| `senha_plaxis.txt` | dentro desta pasta (fora do Git) | senha do servidor de scripts do PLAXIS |

Os caminhos ficam em `config.json` (modelo em `config.exemplo.json`).

## Atalhos

| Atalho | O que faz |
|---|---|
| `ABRIR_PLAXIS_SERVIDOR.bat` | abre o PLAXIS 2D com o servidor de scripts na porta 10000; clique em **Continue** no aviso de licença (ou desmarque "Show on startup" para ele não aparecer mais) |
| `CONTROLE.bat` | abre o painel, que executa ordens deixadas em `comandos\*.txt` (lista fixa, ver abaixo) e reinicia o PLAXIS sozinho a cada 1 h (D23); a janela não aceita digitação |
| `CONTINUAR.bat` | retoma os dois lotes de onde pararam |
| `PAUSAR.bat` | cada programa termina o cálculo atual (1 a 2 min) e para; nada se perde |
| `PROGRESSO.bat` | tabela feitos / total por camada e programa, com previsão de término |

## Ordens do painel (`comandos\*.txt`, uma linha por arquivo)

| Ordem | Efeito |
|---|---|
| `ciclo on` / `ciclo off` / `ciclo agora` | liga, desliga ou dispara já o reinício automático do PLAXIS (registro em `ciclo_plaxis.txt`) |
| `gerar <camada> [n]` | cria os casos de uma camada (piloto, A, B, B-sobol, C, S) e a fila |
| `worker <programa> [max]` | inicia o lote de `plaxis2d` ou `slide2` (com `max`, para depois de max cálculos) |
| `parar <programa>` / `liberar <programa>` | pede a parada / apaga o pedido |
| `matar <programa>` | encerra na hora um worker travado |
| `resetar <programa>` | devolve os erros à fila |
| `refazer <camada> <programa> [variante, fs0 ou semcampo]` | refaz execuções já feitas |
| `reiniciar_plaxis` | fecha e reabre o PLAXIS 2D com o servidor |
| `atualizar` | aplica `atualizacao.zip` (código novo) |
| `sair` | fecha o painel |

## Onde fica cada saída

| Arquivo | Conteúdo |
|---|---|
| `banco.sqlite` | todos os casos e resultados (dicionário no [capítulo 06](06_banco_de_dados.md)) |
| `resultados\plaxis2d\<xx>\<caso>_<variante>\campo.npz` | campo de deformação cisalhante do PLAXIS |
| `resultados\slide2\<xx>\<caso>_<variante>\modelo_<variante>.slim` | modelo e resultado do Slide |
| `log_plaxis2d.txt`, `log_slide2.txt` | uma linha por cálculo, com o FS (no Slide, um por método) |
| `status_plaxis2d.json`, `status_slide2.json` | estado atual, contagem e previsão |

## Se algo der errado

| Sintoma | O que fazer |
|---|---|
| PC desligou no meio | `CONTINUAR.bat`: o cálculo que estava em andamento volta para a fila sozinho |
| PLAXIS fechado | `ABRIR_PLAXIS_SERVIDOR.bat` e depois `CONTINUAR.bat` |
| Um caso parado há muito tempo | ordem `matar plaxis2d` e `reiniciar_plaxis`; o caso volta para a fila |
| Dois workers do mesmo programa | não acontece: a trava `.trava_<programa>` impede o segundo |
