# Registro de decisões

Cada entrada diz **o que** foi decidido, **por que** e **onde** está no código ou na documentação.
As entradas estão em ordem cronológica.

---

### D01 — Uma única geometria para os dois programas
**Data:** 2026-11-27
**Decisão:** o contorno, as regiões de solo e o NA saem de uma só função, usada pelo Slide e pelo PLAXIS.
**Motivo:** a diferença entre os programas tem que vir só do método de cálculo.
**Onde:** `geo/geometria.py`; [docs/05, seção 1](docs/05_parametros.md).

### D02 — Base rígida a 1,5 H, laterais a 2 H e 2,5 H
**Data:** 2026-11-27
**Decisão:** profundidade da base e distâncias às bordas proporcionais a H.
**Motivo:** geometria semelhante em todos os casos, condição da redução adimensional (docs/01, seção 1.5).
**Pendente:** estudo de fronteiras (docs/07, seção 7.6).
**Onde:** `geo/geometria.py`.

### D03 — Tensões iniciais por carregamento por gravidade
**Data:** 2026-11-27
**Decisão:** fase inicial *Gravity loading*, não K₀.
**Motivo:** o procedimento K₀ supõe terreno horizontal.
**Onde:** `plaxis2d-automacao`, `construir`; [docs/03, seção 3.3](docs/03_elementos_finitos.md).

### D04 — Análise drenada com poropressão hidrostática na vertical nos dois programas
**Data:** 2026-11-27
**Decisão:** NA com Hu = 1 no Slide e NA global (cálculo freático) no PLAXIS.
**Motivo:** mesma hipótese de água nos dois; fluxo real fica como extensão.
**Onde:** [docs/01, seção 1.3](docs/01_fundamentos_estabilidade.md).

### D05 — E = 30 MPa e ν = 0,3 fixos
**Data:** 2026-11-27; confirmada em 2026-11-28
**Decisão:** valores típicos, iguais em todos os casos.
**Motivo:** o FS por redução de resistência praticamente não depende da rigidez. A camada S mostrou
desvio máximo de 1,15 %.
**Onde:** `geo/casos.py`; [docs/05, seção 3](docs/05_parametros.md); [docs/07, seção 7.3](docs/07_validacao.md).

### D06 — Coesão mínima de 0,1 kPa
**Data:** 2026-11-27
**Decisão:** onde o caso pede c′ = 0, os programas recebem 0,1 kPa.
**Motivo:** no Slide 6.0, com c′ = 0 a busca persegue superfícies de profundidade zero e o
`aslidew.exe` não terminava (300 s sem resposta no piloto); no PLAXIS, estabilidade numérica.
**Onde:** `geo/slide2.py`, `plaxis2d-automacao`; [docs/05, seção 4](docs/05_parametros.md).

### D07 — Duas variantes de dilatância no PLAXIS
**Data:** 2026-11-27
**Decisão:** cada caso roda com ψ = 0 e com ψ = φ′.
**Motivo:** ψ = φ′ é a hipótese da análise limite (base do equilíbrio limite); ψ = 0 é a prática.
Separa o efeito do método do efeito da lei de fluxo.
**Onde:** [docs/03, seção 3.2](docs/03_elementos_finitos.md).

### D08 — Grade adimensional β × λ × NA (camada B) e prova por Sobol (B-sobol)
**Data:** 2026-11-27
**Decisão:** a camada principal varia β, λ = c′/(γH tan φ′) e o NA, com H, γ e φ′ fixos.
**Motivo:** FS / tan φ′ depende só desses grupos (análise dimensional); cobre o espaço sem repetir casos.
**Onde:** `geo/casos.py`; [docs/01, seção 1.5](docs/01_fundamentos_estabilidade.md); [docs/04](docs/04_planejamento_dos_casos.md).

### D09 — Camada A reduzida
**Data:** 2026-11-28
**Decisão:** β de 5° em 5° e busca não circular numa amostra fixa de 10 %.
**Motivo:** a versão completa levaria cerca de 35 dias; a reduzida, cerca de 4. A grade fina de β já
está na camada B.
**Onde:** `gerar_A`, `filtro_A`; [docs/05, seção 10](docs/05_parametros.md).

### D10 — Motor de equilíbrio limite: Slide 6.0
**Data:** 2026-11-27
**Decisão:** usar o `aslidew.exe` do Slide 6.0 (pasta do Slide na Área de Trabalho).
**Motivo:** é a versão disponível; o formato `.slim` da slide2-automacao foi validado nela. O
`aslidew.exe` em `Program Files (x86)` não calculava.
**Onde:** `config.json`.

### D11 — Busca não circular Auto Refine com otimização
**Data:** 2026-11-28
**Decisão:** trocar Path Search por Auto Refine não circular.
**Motivo:** o Path Search do modelo-base vinha sem otimização e chegou a dar FS maior que a busca
circular (3,95 contra 3,20).
**Onde:** `geo/slide2.py`; [docs/02, seção 2.4](docs/02_equilibrio_limite.md).

### D12 — H a partir de 2 m e φ′ a partir de 10°
**Data:** 2026-11-27
**Decisão:** incluir H = 2, 3 e 4 m e φ′ = 10°.
**Motivo:** taludes baixos são comuns em obras urbanas; φ′ de 10° a 15° aparece em argilas muito
plásticas e em resistência residual.
**Onde:** `gerar_A`, `gerar_B_sobol`; [docs/05, seção 5](docs/05_parametros.md).

### D13 — Taludes sem coesão não vão para o PLAXIS
**Data:** 2026-11-28
**Decisão:** casos com c′ = 0 rodam só no Slide; no PLAXIS ficam como `pulado`.
**Motivo:** a redução de resistência não estabiliza (738 s num caso de 15°, mais de 10 min num de
45°) e a resposta exata é o talude infinito, tan φ′ / tan β.
**Onde:** `sem_coesao` em `geo/casos.py` e `geo/worker.py`; [docs/05, seção 13](docs/05_parametros.md).

### D14 — Taludes com FS < 1: resistência majorada na fase inicial
**Data:** 2026-11-28
**Decisão:** refazer com c′ e tan φ′ multiplicados por F = 2, 4 ou 8 e dividir o ΣMsf por F.
**Motivo:** a fase inicial não encontra equilíbrio e devolvia ΣMsf = 0 (22 casos do piloto).
**Onde:** `plaxis2d-automacao`, `rodar`; [docs/03, seção 3.5](docs/03_elementos_finitos.md).

### D15 — Busca circular Auto Refine
**Data:** 2026-11-27
**Decisão:** Auto Refine em vez de grade de centros.
**Motivo:** não depende do tamanho da grade (sem mínimo na borda) e funciona sem supervisão.
**Onde:** `geo/slide2.py`.

### D16 — Fellenius e Bishop só na busca circular
**Data:** 2026-11-28
**Decisão:** a busca não circular nem pede esses dois métodos; resultados antigos foram limpos.
**Motivo:** os dois impõem equilíbrio de momentos em torno do centro do círculo; em superfície não
circular o número não tem significado (Fellenius deu 0,93 contra 3,75 do Morgenstern-Price).
**Onde:** `geo/slide2.py`, `geo/worker.py`; [docs/02, seção 2.3](docs/02_equilibrio_limite.md).

### D17 — Campo de deformação extraído em todos os casos do PLAXIS
**Data:** 2026-11-28
**Decisão:** salvar o projeto, calcular, abrir no Output, gravar Δγ_s de todos os pontos de tensão e
apagar o projeto.
**Motivo:** comparar a superfície do FEM com a do Slide. Custo medido: cerca de 8 s por caso.
**Onde:** `plaxis2d-automacao`, `campo`; [docs/03, seção 3.8](docs/03_elementos_finitos.md).

### D18 — Fila retomável, painel de comandos e trava
**Data:** 2026-11-27 e 2026-11-28
**Decisão:** fila em SQLite, worker por programa, painel com lista fixa de ordens, trava contra
worker duplicado, atalhos de pausa e retomada.
**Motivo:** rodar por dias sem supervisão, pausar sem perder nada e evitar dois clientes no mesmo PLAXIS.
**Onde:** `geo/worker.py`, `controle.py`, `windows/`; [docs/00](docs/00_guia_rapido.md).

### D19 — Taludes muito resistentes (λ ≥ 1) à parte no PLAXIS
**Data:** 2026-11-28
**Decisão:** fim da fila e incremento inicial de Msf de 0,5.
**Motivo:** com λ = 2 (FS de 8 a 11), cada caso levava de 490 s a 2.922 s.
**Pendente:** confirmar, numa amostra, que o FS não muda com o incremento.
**Onde:** `msf_para` em `geo/worker.py`; [docs/05, seção 14](docs/05_parametros.md).

### D20 — Correção da extração do campo
**Data:** 2026-11-28
**Decisão:** reaproveitar a última porta válida do Output, não fechar o Output entre casos, apagar o
projeto anterior só depois do `view()` e limitar a extração a 180 s.
**Motivo:** 104 casos seguidos ficaram sem campo (a porta devolvida não era reconhecida) e um caso
ficou 49 min preso numa janela de erro do Output. Os 104 foram refeitos.
**Onde:** `plaxis2d-automacao`, `campo`.

### D21 — Vigia da janela de erro do Output e novo salvamento depois do cálculo
**Data:** 2026-12-01
**Decisão:** salvar o projeto também depois do cálculo, antes do `view()`, e rodar junto do worker um
vigia que clica em OK na janela "Failed to load project in Output" do PLAXIS.
**Motivo:** essa janela modal parava o Input até alguém clicar: em três dias, o lote ficou parado
seis vezes, de 5 a 12 horas cada (603 casos feitos, previsão da camada B empurrada para 07/12).
**Onde:** `plaxis2d-automacao`, `vigia.py` e `rodar`; `geo/worker.py`.

### D22 — Tempo máximo do Slide de 120 s para 300 s
**Data:** 2026-12-01
**Decisão:** aumentar o limite de cada cálculo do Slide e refazer os que estouraram.
**Motivo:** 112 execuções da camada B (busca não circular otimizada) passaram de 120 s.
**Onde:** `config.json`.

### D23 — Reinício automático do PLAXIS a cada 1 h
**Data:** 2026-12-05
**Decisão:** o painel (`controle.py`) faz um ciclo a cada `ciclo_plaxis.horas` (1 h): pede a parada do
worker, espera o caso atual (até 20 min, depois encerra), fecha e reabre o PLAXIS com o servidor e
religa o worker. Comandos `ciclo on`, `ciclo off` e `ciclo agora`; registro em `ciclo_plaxis.txt`.
**Motivo:** com horas de uso o PLAXIS fica lento ou trava (Output que não abre, servidor que cai) e o
lote parava até alguém reiniciar à mão.
**Regras:** se existe um `PARAR_plaxis2d.txt` do usuário (PAUSAR.bat), o ciclo não mexe em nada;
se o usuário pausar durante o ciclo, o worker não é religado. Só funciona com o painel aberto.

### D24 — Caso travado detectado pelo status e painel que se reabre sozinho
**Data:** 2026-12-05
**Decisão:** se o `status_plaxis2d.json` não muda há mais de `travado_min` (45 min), o painel faz o
ciclo na hora, encerrando o worker sem esperar. A espera normal do ciclo passou para 45 min, para não
cortar casos longos legítimos (λ ≥ 1). Um ciclo interrompido pelo fechamento do painel é terminado
quando ele abre de novo. O painel se reabre sozinho quando `controle.py` muda.
**Motivo:** em 05/12 um caso travou às 11:44 e só seria destravado no ciclo seguinte, depois de
1 h de espera mais 20 min.

---

## Decisões de organização (06/12/2026)

### O01 — Estrutura padrão da série artigos-dados (README = introdução + rascunho do artigo; ROADMAP.md; DECISOES.md; docs/; figuras/; referencias/)
- **Por quê:** deixar todos os repositórios com a mesma cara e o rascunho do artigo pronto para preencher
- **Onde:** raiz do repositório

### O02 — O README técnico anterior foi preservado em docs/README_tecnico.md (links corrigidos)
- **Por quê:** o README da raiz passou a ser o texto do artigo; o manual de uso continua disponível
- **Onde:** docs/README_tecnico.md

### O03 — figuras/ guarda cópias numeradas na ordem do artigo; os scripts não foram alterados
- **Por quê:** organizar as imagens sem arriscar quebrar caminhos dos scripts já validados
- **Onde:** figuras/README.md (índice com legenda, origem e script) e organizar_figuras.py

### O04 — Os arquivos operacionais da fila no PC (comandos/, Claude outputs/, logs, status, senha, banco.sqlite) não vão para o GitHub
- **Por quê:** dados locais, grandes ou sensíveis (senha do PLAXIS)
- **Onde:** `.gitignore`

### O05 — Atalhos .bat ficam em `windows/` no repositório e na raiz da pasta no PC
- **Por quê:** organização do repositório sem mudar o uso no PC
- **Onde:** `windows/`


### D25 — Servidor fora do ar não conta como erro do caso
**Data:** 2026-12-10
**Decisão:** quando a conexão com o PLAXIS é recusada (WinError 10061), a execução volta para a fila
sem gastar tentativa e o worker espera 60 s antes de reconectar.
**Motivo:** na camada B, as 176 execuções com erro foram todas conexão recusada (PLAXIS fechando ou
reabrindo nos ciclos), não falha do modelo. Foram devolvidas à fila com `resetar plaxis2d`.

### D26 — Foco nos solos usuais: c' 5–30 kPa, φ' 25–35°, H 2–20 m
**Data:** 2026-12-10
**Decisão:** as análises principais usam só a faixa foco, que em termos adimensionais vai de
λ = 0,017 a 2,0. Casos fora dela ficam no banco com a etiqueta `estendida`, só para completar curvas
e testar a redução adimensional. A B-sobol tem 80 % dos casos na faixa foco e 20 % fora (λ ≤ 2);
a camada C teve H e φ' limitados à faixa.
**Motivo:** pedido do usuário. Primeiro a faixa foi pensada com H de 5 a 20 m, o que deixaria os
casos de λ ≥ 1 da camada B fora; com H a partir de 2 m (alturas que o usuário pediu para incluir),
esses casos passam a representar taludes baixos com solos comuns (λ = 2 ≈ H = 2 m, c' = 30 kPa,
φ' = 25°) e entram na faixa foco.

### D27 — Teste de malha e de tamanho do modelo (camada M)
**Data:** 2026-12-14
**Decisão:** rodar no PLAXIS (ψ = 0) 24 taludes da camada B (β de 30° a 75°, λ de 0,05 a 2, seco) com
malha 0,025 e 0,015 (a B usa 0,035) e, para β ≥ 60°, com o modelo maior (D = 3H, Lp = 3H, Lc = 4H).
São 64 execuções, à frente de tudo na fila (prioridade 50).
**Motivo:** na camada B o FS do PLAXIS ficou abaixo do Spencer circular em −3 % (β ≤ 30°) a −16 %
(β ≥ 61°). Antes de tratar essa diferença como física, é preciso saber quanto dela vem da malha ou
da base e das laterais do modelo.

### D28 — Teste da tração na crista (camada T)
**Data:** 2026-12-14
**Decisão:** 15 taludes secos da camada B (β 45° a 75°, λ 0,2; 0,65; 2), rodados de dois jeitos:
PLAXIS (ψ = 0) com o corte de tração do Mohr-Coulomb desligado, e Slide com trinca de tração seca na
crista, de profundidade z = 2c'/γ · tan(45° + φ'/2) (Rankine), limitada a H/2. 30 execuções no Slide
e 15 no PLAXIS, à frente na fila.
**Motivo:** a camada M mostrou que a diferença PLAXIS × Spencer nos taludes íngremes (−15 % a −22 %
para λ ≥ 0,65) não é de malha nem de tamanho do modelo. A hipótese é a tração: o equilíbrio limite
aceita tensão normal negativa na base das fatias perto da crista; o PLAXIS, por padrão, não aceita
tração. Se a hipótese for certa, o PLAXIS sem corte sobe e o Slide com trinca desce.
**Como conferir a montagem:** o FS do Slide com trinca precisa ser diferente do FS do mesmo talude na
camada B; se for igual, o Slide ignorou a linha de trinca. No PLAXIS, o eco do material (diag) precisa
mostrar o corte de tração desligado.
**Resultado (14/12):** hipótese confirmada. Para β ≥ 60° e λ ≥ 0,65, a diferença PLAXIS × Spencer
circular passou de −15 % a −22 % para −7 % a −12 % com o PLAXIS sem corte de tração, e para +2 % a
+6 % com o Slide com trinca. A trinca derruba o FS do Slide em até 26 %; desligar o corte sobe o do
PLAXIS de 3 % a 19 %. Detalhes em `docs/07_validacao.md`.

### D29 — Lei de fluxo nos casos sem corte de tração
**Data:** 2026-12-15
**Decisão:** rodar os 15 casos da camada T no PLAXIS sem corte de tração também com ψ = φ' (fluxo
associado). Basta repetir `gerar T`: as execuções que já existem são ignoradas.
**Motivo:** sem corte de tração, o PLAXIS (ψ = 0) ainda fica de −7 % a −12 % abaixo do Spencer
circular sem trinca nos taludes íngremes e coesivos. O equilíbrio limite pressupõe implicitamente fluxo
associado; o teste mostra quanto da diferença restante vem de ψ = 0.
**Resultado (20/12):** com ψ = φ' e sem corte de tração, para λ = 0,2 a diferença em relação ao
Spencer circular some (de −2 % a −3 % passa para 0 % a +5 %). Para λ ≥ 0,65 a lei de fluxo quase não
muda nada (≤ 1 %): o resíduo de −5 % a −12 % continua e não vem de ψ.

### D30 — NA sobre o terreno: o Slide usa o trecho que passa por dentro do solo
**Data:** 2026-12-20
**Decisão:** corrigido o módulo 03 do slide2-automacao (`montar_secao`): quando o NA corta o contorno
em vários trechos, ele fica com o trecho mais longo **que passa por dentro do solo**, e não mais com o
mais longo de todos. Os 396 resultados com FS = −1000 são refeitos com
`refazer <camada> slide2 semsuperficie`.
**Motivo:** com NA na crista (hw = H), a polilinha do NA corre sobre o terreno no pé e na crista e
cruza o contorno 3 vezes. O trecho inclinado, por dentro do talude, mede H·√((1 + 1/tan β)² + 1) e o
trecho sobre o pé mede 2H; para β ≥ 54° o do pé fica mais longo, e o Slide recebia um NA só sobre o pé
e não achava superfície válida (FS = −1000). Conferido em todos os 3731 casos com NA: a correção muda
o NA de exatamente os 396 casos com FS = −1000 e de nenhum outro.

### D31 — Timeout do Slide que encerra a árvore de processos
**Data:** 2026-12-21
**Decisão:** o módulo 04 do slide2-automacao passou a chamar o aslidew com `Popen` sem pipes e, no
timeout (300 s), encerra o processo e os que ele abriu (`taskkill /T /F`).
**Motivo:** em 21/12 o lote do Slide ficou parado 8 h num cálculo não circular. O timeout antigo
(`subprocess.run` com `capture_output`) não funciona no Windows quando o motor de cálculo aberto pelo
aslidew herda os pipes e trava: o Python fica esperando os pipes fecharem.

### D32 — FS do Slide por método = mínimo entre busca circular e não circular
**Data:** 2026-12-21
**Decisão:** nas análises, o FS do Slide de cada método é o menor entre a busca circular e a não
circular (`min_<método>` em `tabela_casos.csv`, gerada por `geo/tabela.py`, `EXPORTAR_TABELA.bat` ou
o comando `exportar` do painel). A coluna `nc_maior_<método>` marca os casos em que a não circular deu
FS mais de 2 % acima da circular.
**Motivo:** a busca não circular (Auto Refine com otimização) parece otimizar a superfície pelo Janbu
simplificado: o Spencer e o GLE/Morgenstern-Price não circulares saíram mais de 2 % acima do circular
em 4 % (seco) a 20 % (NA na crista) dos casos, o Janbu simplificado em 0 % a 6 %. O FS de um método é
o mínimo sobre todas as superfícies, então o menor dos dois é a melhor estimativa disponível sem rodar
de novo (opção escolhida pelo usuário em vez de refazer a busca não circular por método).
**Caso fora do banco:** 483acd45efce18cc (B, H 10 m, β 71°, λ 0,5, NA na crista): a busca não circular
trava o Slide sempre; só a circular entra.

**Revisão da D28, D29 e D32 (21/12):** conclusões sobre β > 60° e sobre NA na crista foram limitadas;
ver "Redução adimensional refeita e revisão das conclusões" em `docs/07_validacao.md`.

### D33 — Taludes com NA: γ saturado no Slide, um método por busca e tração (camada N)
**Data:** 2026-12-21
**Problema 1 (erro de montagem):** abaixo do NA o PLAXIS usa γsat = γ + 2 kN/m³ e o Slide usava γ em
todo o talude. Todos os casos com NA das camadas B e B-sobol comparam taludes com pesos diferentes. Uma
conta própria (Bishop simplificado, busca em grade) estima o efeito no FS entre −5,5 % e +4,6 %,
conforme λ, β e hw/H. **As comparações PLAXIS × Slide com NA registradas antes desta decisão não valem.**
Os taludes secos não são afetados.
**Problema 2:** com vários métodos juntos, a busca não circular segue o Janbu. No caso 1ba62d3640501618
(NA na crista) o Janbu simplificado foi testado em 32 491 superfícies e o Spencer em 40, das quais 3
convergiram; a melhor superfície do Janbu deu erro −111 (não convergiu) no Spencer.
**Decisão:** rodar um piloto (camada N, 45 taludes: β 45° a 75°, λ 0,2; 0,65; 2; seco, hw/H 0,5 e 1)
antes de refazer o banco:
- Slide com o solo dividido na linha do NA (γ acima, γsat abaixo; opção `slide_gsat`);
- busca não circular com um método por vez: Spencer e GLE por Auto Refine, Spencer por Simulated Annealing;
- Slide com trinca de tração na crista, seca, e também cheia de água com NA na crista;
- PLAXIS sem corte de tração nos taludes com NA.
São 300 execuções no Slide e 30 no PLAXIS. Os modelos das camadas antigas não mudam.

### D34 — Rodada final: Slide só com busca circular, γsat e trinca; pontos do PLAXIS fora da curva
**Data:** 2026-12-22
**Resultado do piloto (camada N, D33).** Foi criada uma referência independente para os 15 taludes secos:
análise limite com espiral logarítmica (solução de Chen, 1975, sem corte de tração, fluxo associado),
conferida com quatro números de estabilidade tabelados (φ = 0, talude vertical, 3,83; φ = 20°, β = 45°,
60° e 75°: 16,16; 10,39; 7,48). Diferença mediana do FS em relação a ela:

| Modelo sem trinca e sem corte de tração | Mediana | Faixa |
|---|---|---|
| PLAXIS, ψ = φ' | +0,6 % | −0,3 % a +2,3 % |
| PLAXIS, ψ = 0 | −0,4 % | −4,0 % a +0,6 % |
| Bishop simplificado circular | −1,3 % | −7,9 % a +0,1 % |
| Spencer circular | +6,5 % | −2,5 % a +14,0 % |
| Spencer não circular, Simulated Annealing | −5,2 % | −14,5 % a +1,7 % |

- O Spencer circular fica alto nos taludes íngremes e coesivos porque nas superfícies críticas ele não
  converge (tração) e elas são descartadas. O resíduo de −5 % a −12 % da D29 vinha daí.
- O Simulated Annealing não serve: acha FS até 14,5 % abaixo da solução de referência.
- Com corte de tração, o FS do PLAXIS cai 3 % a 16 % (seco). O PLAXIS com corte concorda com o Slide
  circular com trinca seca: medianas de +2 % (seco e hw/H = 0,5) e −0,3 % (hw/H = 1).
- Na camada B, 144 de 6832 execuções do PLAXIS fogem mais de 4 % da tendência em β (até −94 %): a fase
  Safety parou antes do patamar.
**Decisão:**
- camada BE (Slide, busca circular, 8188 execuções): casos com NA de B e B-sobol refeitos com γsat, e
  todos os casos com c' > 0 com trinca de tração seca;
- camada BP (PLAXIS, 144 execuções): pontos fora da curva refeitos com 1000 passos e incremento padrão;
- a busca não circular sai da análise principal. Substitui a D32 para o artigo.

### D35 — O arquivo de status não derruba mais o lote; o painel religa lote que caiu
**Data:** 2026-12-22
**Decisão:** se o `status_<software>.json` estiver aberto por outro programa, o worker tenta por 2 s e segue.
O painel verifica a cada minuto se um lote aberto por ele saiu com erro e o religa (até 5 vezes por hora),
menos quando existe `PARAR_<software>.txt` ou quando ele foi encerrado com `matar`.
**Motivo:** em 22/12 o lote do Slide caiu três vezes com `PermissionError: [WinError 5]` ao trocar o
arquivo de status; na última, às 15h33, ficou parado mais de 3 h e meia.

### D36 — Rodada final conferida: a busca circular do Slide falha em taludes suaves com NA
**Data:** 2026-12-23
**Contexto:** BE (8188) e BP (144) terminaram em 23/12 às 4h, sem erros. `geo/tabela.py` passou a juntar os dois
ao caso de origem.
**Resultado:** o FS do Slide com NA dava um salto de até 8 % em β = 19°, ausente no PLAXIS. Um Bishop próprio
com busca exaustiva (`validacao/bishop_exaustivo`) confere com o Slide nos taludes secos (mediana +0,4 %), mas com
NA e β < 30° o Slide fica acima: mediana de +2 % a +4 % e até +18 %. Mais de 2 % acima: 828 dos taludes com NA sem
trinca e 796 dos com trinca. Quase sempre a superfície crítica sai à frente do pé e o Auto Refine só devolveu
superfícies que saem no pé ou na face. A causa dentro do Slide não foi identificada.
**Decisão:**
- com NA, o FS do Slide não é usado no artigo enquanto a busca desses casos não for corrigida;
- o FS de equilíbrio limite é o menor entre sem trinca e com trinca. Com a trinca de Rankine imposta, o FS sobe
  em taludes suaves, porque a superfície é obrigada a passar por uma trinca mais funda que a crítica;
- a comparação principal com o equilíbrio limite usa o PLAXIS com ψ = φ' (fluxo associado).

### D37 — Causa do FS alto do Slide com NA: o NA do modelo estava incompleto; correção em roteiro automático
**Data:** 2026-12-23
**Causa.** O erro é do gerador de modelos deste projeto, não do Slide. O módulo 03 do slide2-automacao corta os
trechos do NA que correm sobre o terreno: à frente do pé (sempre) e atrás da crista (hw = H). Sem NA definido
ali, o Slide não aproveita as superfícies que passam por esses trechos. Nos 2520 modelos com NA conferidos (H = 10 m,
β < 45°) nenhuma superfície sai a mais de 1 m à frente do pé (menor x = 19,05 m, pé em 20 m).
**Correção.** O NA volta a ir de borda a borda, sobre o terreno (busca `b2_na`). Piloto de 27 casos com três opções:
`b2_na`, `b2_na_d20` (o mesmo com 20 divisões) e `b2_folga` (NA 1 cm abaixo do terreno). Critério, fixado antes de rodar:
diferença para o Bishop exaustivo de no máximo 3 % em todos e de no máximo 2 % em 90 % deles; entre as que passam, a mais
rápida.
**Execução.** O painel ganhou o roteiro (`roteiro.txt`, modelo em `windows/roteiro_busca.txt`): piloto, escolha, nova
rodada dos 7021 casos BE com NA e exportação da tabela, sem intervenção. Se nenhuma opção passar, ele para.
**Outra conversa (camada R).** Os 2425 taludes de β = 40° têm o mesmo defeito, com efeito pequeno: mediana de +0,3 %,
37 dos 2375 calculados acima de 1 % e máximo de +2,1 % em relação ao Bishop exaustivo.

### D38 — Slide com NA corrigido: piloto aprovado e rodada refeita
**Data:** 2026-12-24
**Piloto (27 casos).** As três opções passaram, com a mesma diferença máxima para o Bishop exaustivo (+1,7 %, contra +17,9 %
da rodada anterior). Tempos médios: `b2_folga` 4,3 s, `b2_na` 4,5 s, `b2_na_d20` 11,8 s. Escolhida: `b2_folga` (NA 1 cm abaixo).
Isso confirma a causa da D37: só completar o NA, sem mudar a busca, já resolve.
**Rodada.** 6995 execuções, sem erros, das 21h36 à 1h15. Com NA e β < 30° nenhum caso fica mais de 2 % acima do Bishop
exaustivo (antes, 510 sem trinca e 623 com trinca); nenhum ponto do Bishop da camada B foge mais de 4 % da tendência em β.
**Decisão:** o FS do Slide com NA volta a valer. A tabela usa a rodada nova (coluna `busca_slide`). No artigo, o FS de
equilíbrio limite é o do Slide (menor entre sem trinca e com trinca seca); o Bishop exaustivo fica como verificação.

### D39 — Artigo 1: rascunho no README deste repositório e referência da comparação
**Data:** 2026-12-24
**Decisão do usuário:** o rascunho do Artigo 1 fica neste repositório.
**Escolhas do rascunho:** referência = PLAXIS com ψ = φ' (a que confere com a solução teórica); FS de equilíbrio limite =
menor entre sem trinca e com trinca seca; 4440 taludes da faixa foco.
**Conferências feitas ao escrever:** (1) γw é 9,81 kN/m³ no Slide e 10 no PLAXIS; em 400 taludes com NA, isso muda o Bishop em
0 a +0,25 % (mediana) e até +0,9 % (p95, NA na crista): fica declarado como limitação. (2) A tabela saía sem os dois métodos do
Corps of Engineers, por nome errado da chave; corrigido em `geo/tabela.py`.

### D40 — Exemplos publicados de Griffiths e Lane (1999) nos dois programas (camada G)
**Data:** 2026-12-24
**Decisão:** calcular os exemplos 1 e 2 (talude 2:1, φ' = 20°, c'/(γH) = 0,05, seco; sem fundação e com fundação de 0,5H) no
Slide (Bishop e demais métodos, sem e com trinca) e no PLAXIS (ψ = 0 e ψ = φ'). Roteiro: `windows/roteiro_griffiths_lane.txt`.
**Referência publicada:** FS = 1,4 por elementos finitos, com ψ = 0, e 1,380 pelos ábacos de Bishop e Morgenstern (1960), no
exemplo 1. Valores conferidos em fontes que citam o artigo; [conferir no original] antes de publicar, inclusive o exemplo 2.
**Previsão antes de rodar:** Bishop próprio com busca exaustiva, exemplo 2: 1,368 sem trinca e 1,362 com trinca.
**Limite:** são exemplos secos e homogêneos; o caso com NA continua sem exemplo publicado.

### D41 — Piloto multicamadas (camada CP) para o Artigo 3, em roteiro que respeita outras filas
**Data:** 2026-12-24
**Objetivo:** acertar a busca não circular do Slide antes de calcular o banco multicamadas (camada C).
**O que os dados antigos já mostravam (camada N):** com um método por busca (Spencer) e trinca seca, a não circular ficou de
−2,2 % a +1,2 % da circular nos 15 taludes secos. Com NA chegava a +15,9 %, provavelmente pelo NA incompleto (D37).
**Casos:** 40 taludes (H = 10 m; camada fraca de 0,1H, forte sobre fraco, fraco sobre forte e perfil tropical; razão de
resistência 0,3 e 0,6; β 30° a 60°; secos e com NA) e 4 homogêneos com NA, de controle. PLAXIS com ψ = 0 e ψ = φ' (88) e
Slide (308): circular; não circular Spencer e GLE, sem e com trinca; Simulated Annealing só com trinca, por último.
**Critérios, fixados antes de rodar:** (1) nos controles, não circular (Spencer, com trinca) a até ±3 % da circular; (2) nos 40
taludes, o FS não circular não pode passar do circular em mais de 1 % (a busca livre tem de achar igual ou menor); (3) a
diferença para o PLAXIS com ψ = φ' decide se o banco multicamadas usa Spencer ou GLE.
**Roteiro:** `windows/roteiro_piloto_camadas.txt`, junto com os exemplos de Griffiths e Lane (D40). Começa só depois de 10 min seguidos
sem o PLAXIS (2D, 3D ou SoilTest) e o Slide usarem o processador, para não atropelar outra fila; salva uma cópia do projeto
aberto, se o servidor responder, e reabre o PLAXIS. O painel pede ao Windows para não suspender durante o roteiro.
**Falta:** exemplo publicado com camada fraca, a escolher.

### D42 — Artigo 2: ábacos com Bishop (menor FS entre sem trinca e com trinca) e equação de ajuste
**Data:** 2026-12-24
**Escolhas:** curvas do Slide (Bishop), por não terem pontos fora da tendência em β; PLAXIS com ψ = φ' só como verificação.
Equação FS/tan φ' = A + Bλ + C√λ, com A, B e C lineares em {1, cot β, β}: entre as 9 formas testadas (expoente 0,5, 0,6 ou 0,7; três
combinações de termos em β), é a mais simples com erro mediano perto de 1 %. O formato dos eixos não é novo (Michalowski, 2002).
**Local:** `artigos/artigo2_abacos.md`, até existir repositório próprio.

### D43 — Resultados dos exemplos publicados (G) e do piloto multicamadas (CP)
**Data:** 2026-12-25
**Execução.** 24/12, 21h34 a 25/12, 0h15: 404 cálculos, sem erros. O PLAXIS estava aberto sem servidor, então `guardar_plaxis`
não salvou cópia antes do reinício.
**Griffiths e Lane (1999).** Exemplo 1 / exemplo 2: PLAXIS ψ = 0, 1,350 / 1,342; ψ = φ', 1,368 / 1,363; Bishop (menor com e sem
trinca), 1,378 / 1,364. Publicado (exemplo 1): 1,4 e 1,380 [conferir no original].
**Piloto, pelos critérios da D41** (`validacao/piloto_camadas`):
1. Controles homogêneos com NA, não circular Spencer com trinca / circular: −0,7; −0,4; −3,2 e −0,9 %. Um dos quatro passa do limite
   de ±3 % por 0,2 ponto, para baixo. O FS adotado (menor com e sem trinca) fica a −0,8 % do PLAXIS nele. Aceito.
2. Nos 40 taludes com camadas, a não circular (Spencer ou GLE) nunca passa da circular em mais de 0,2 %. Atendido.
3. Em relação ao PLAXIS com ψ = φ', mediana [mínimo; máximo]: Spencer −1,0 % [−8,1; +4,7], GLE −1,8 % [−5,4; +3,6],
   Simulated Annealing −0,9 % [−3,8; +6,7]; as três com 39 de 40 taludes a até ±5 %.
**Decisão:** o banco multicamadas usa a não circular Auto Refine com Spencer (24 s por cálculo), sem e com trinca, NA 1 cm abaixo do
terreno. GLE e Simulated Annealing só para conferir pontos suspeitos.
**Circular (Spencer) em relação ao PLAXIS:** camada fraca delgada, mediana +9,5 %, máximo +33,6 %; forte sobre fraco +1,4 %, até
+6,0 %; fraco sobre forte −1,1 %, até +6,0 %; tropical +0,2 %, até +4,9 %.
**A investigar antes do banco:** forte sobre fraco, z = 0,95H, razão 0,3, β = 50°: não circular −8,1 % do PLAXIS.

### D44 — Banco multicamadas do Artigo 3 (camada CB)
**Data:** 2026-12-25 (autorizado pelo usuário)
**A exceção do piloto** (forte sobre fraco, z = 0,95H, razão 0,3, β = 50°, −8,1 %): sem trinca, a busca não circular de Spencer dá
0,717; com trinca, 0,764 (−2,1 % do PLAXIS, 0,781). A superfície sem trinca parece depender de tração na crista. No banco, cada
talude é calculado sem trinca, com a trinca de Rankine e com metade dela; o critério do FS adotado será escolhido com o banco inteiro,
antes de comparar com o PLAXIS por tipo de perfil.
**Casos:** 1024 taludes por sequência de Sobol (qualquer começo da fila já cobre todo o espaço): 410 com camada fraca delgada, 256 forte
sobre fraco, 204 fraco sobre forte e 154 tropicais. H 2 a 20 m; β 20° a 70°; NA seco, no pé, a meia altura e na crista; camada forte com
c' 5 a 30 kPa e φ' 25° a 35°; razão de resistência 0,3 a 0,9; topo da camada fraca delgada a 0,2H a 1,3H da crista (outras interfaces, 0,2H a
1,1H); espessura 0,05H a 0,20H.
**Execuções:** PLAXIS 2048 (ψ = 0 e ψ = φ'); Slide 8192 (circular com nove métodos; não circular Spencer e, para conferir, GLE).
**Estimativa:** 60 h de PLAXIS e 39 h de Slide, ao mesmo tempo, no ritmo do piloto. Roteiro: `windows/roteiro_banco_camadas.txt`.
**Conferido antes:** os 2048 modelos do Slide testados aqui montam, menos os de 1 talude (contorno que não fecha), que ficará sem Slide.
