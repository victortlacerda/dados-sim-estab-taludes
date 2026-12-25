"""Painel de controle do lote: fica aberto e executa SÓ os comandos desta lista,
lidos de arquivos .txt que aparecem na pasta `comandos/`.

Comandos aceitos (um por arquivo, uma linha):
    gerar <camada> [n]        piloto, A, B, B-sobol, C, S, M (malha), T (tração), N (piloto com NA),
                              BE (Slide final: NA e trinca), BP (PLAXIS fora da curva)
    resetar <software>        erros voltam para a fila
    refazer <camada> <software> [variante|fs0]   refaz execuções já feitas (ex.: refazer piloto slide2 naocircular)
    worker <software> [max]   inicia o lote (plaxis2d ou slide2) em segundo plano
    parar <software>          pede para o worker terminar o caso atual e sair
    matar <software>          encerra na hora o worker desse software (caso travado)
    reiniciar_plaxis          fecha o PLAXIS 2D (Input e Output) e abre de novo com o servidor
                              na porta do config e a senha de senha_plaxis.txt
    liberar <software>        apaga o pedido de parada
    ciclo on|off|agora        reinício automático do PLAXIS (padrão: ligado, a cada
                              config.json -> ciclo_plaxis.horas, 1 h). "agora" faz um ciclo já.
    estado                    grava o estado dos workers
    busca piloto|final|relatorio   correção da busca do Slide com NA (geo/busca.py, D37)
    exportar                  grava tabela_casos.csv (um caso por linha, FS de cada programa)
    atualizar                 extrai atualizacao.zip (código novo do geo/) sobre a pasta
    sair                      fecha este painel

Qualquer outra coisa é recusada. A resposta vai para comandos/resposta_<arquivo>.txt.
Para desligar: feche esta janela ou mande o comando `sair`.
Quando controle.py é atualizado, o painel se reabre sozinho com o código novo.

Roteiro: se existir roteiro.txt, o painel executa uma linha por vez (os mesmos comandos acima, mais
`esperar busca` e `esperar <camada>`, que esperam acabarem as execuções da correção da busca ou da camada;
`esperar plaxis_livre`, que espera 10 min seguidos sem o PLAXIS e o Slide usarem o processador; e `guardar_plaxis`,
que salva em backup_plaxis o projeto aberto, se o servidor responder) e apaga a linha feita. Fechar e abrir
o painel não perde o lugar. Se um passo falha, o arquivo vira roteiro_parado.txt. Registro em roteiro_log.txt.

Ciclo automático do PLAXIS (só com o painel aberto): a cada N horas o painel pede a parada do
worker, espera o caso atual terminar (espera_min, 45 min; depois encerra), fecha e reabre o PLAXIS com
o servidor e religa o worker. Se você pausou (PARAR_plaxis2d.txt seu, ou PAUSAR.bat), o ciclo não
mexe em nada. Se o status do PLAXIS ficar parado mais de travado_min (45 min), o ciclo é feito na
hora, sem esperar (caso travado). Registro em ciclo_plaxis.txt.
"""
import json
import os
import sqlite3
import subprocess
import sys
import threading
import time
import zipfile
from datetime import datetime

AQUI = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(AQUI, "config.json"), encoding="utf-8"))
PY = {"plaxis2d": CFG["python"]["plaxis"], "slide2": CFG["python"]["geral"]}
GERAL = CFG["python"]["geral"]
PASTA = os.path.join(AQUI, "comandos")
os.makedirs(PASTA, exist_ok=True)
workers = {}
CICLO = {"ligado": CFG.get("ciclo_plaxis", {}).get("ligado", True),
         "horas": float(CFG.get("ciclo_plaxis", {}).get("horas", 1.0)),
         "espera_min": float(CFG.get("ciclo_plaxis", {}).get("espera_min", 20)),
         "travado_min": float(CFG.get("ciclo_plaxis", {}).get("travado_min", 20)),
         "agora": threading.Event(), "trava": threading.Lock()}
MARCA_CICLO = "ciclo automatico"


def rodar(args, saida):
    with open(saida, "w", encoding="utf-8") as f:
        r = subprocess.run(args, cwd=AQUI, stdout=f, stderr=subprocess.STDOUT, timeout=3600)
    return r.returncode


def reiniciar_plaxis(resp):
    exe = CFG["plaxis"].get("exe", r"C:\Program Files\Bentley\Plaxis2D\Plaxis2DXInput.exe")
    senha = open(os.path.join(AQUI, CFG["plaxis"]["senha_arquivo"]), encoding="utf-8").read().strip()
    porta = str(CFG["plaxis"].get("porta", 10000))
    with open(resp, "w", encoding="utf-8") as f:
        for im in ("Plaxis2DXInput.exe", "Plaxis2DOutput.exe"):
            subprocess.run(["taskkill", "/F", "/IM", im], stdout=f, stderr=subprocess.STDOUT)
    time.sleep(5)
    subprocess.Popen([exe, f"--AppServerPort={porta}", f"--AppServerPassword={senha}"], cwd=os.path.dirname(exe))
    time.sleep(40)
    return f"PLAXIS 2D reaberto com servidor na porta {porta}"


def worker_vivo(sw):
    """True se algum worker desse software segura a trava (vale também para os abertos pelo CONTINUAR.bat)."""
    f = open(os.path.join(AQUI, f".trava_{sw}"), "a+")
    try:
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(f.fileno(), fcntl.LOCK_UN)
        return False
    except OSError:
        return True
    finally:
        f.close()


def registrar(msg):
    linha = f"{datetime.now().isoformat(timespec='seconds')} {msg}"
    print(linha)
    with open(os.path.join(AQUI, "ciclo_plaxis.txt"), "a", encoding="utf-8") as f:
        f.write(linha + "\n")


def parada_do_ciclo(parar):
    try:
        return open(parar, encoding="utf-8").read().strip() == MARCA_CICLO
    except OSError:
        return False


def um_ciclo(espera_min=None, sobra=False):
    """Pausa o worker do PLAXIS, reinicia o PLAXIS e religa o worker. Respeita a pausa do usuário.
    espera_min=0: caso travado, encerra o worker na hora. sobra=True: termina um ciclo que ficou pela metade."""
    parar = os.path.join(AQUI, "PARAR_plaxis2d.txt")
    if os.path.exists(parar) and not (sobra and parada_do_ciclo(parar)):
        registrar("ciclo pulado: o PLAXIS está pausado por você (PARAR_plaxis2d.txt)")
        return
    if not sobra and not worker_vivo("plaxis2d"):
        registrar("ciclo pulado: o worker do PLAXIS não está rodando")
        return
    with open(parar, "w", encoding="utf-8") as f:
        f.write(MARCA_CICLO)
    espera = CICLO["espera_min"] if espera_min is None else espera_min
    registrar("ciclo: parada pedida, esperando o caso atual terminar" if espera else
              "ciclo: caso travado, encerrando o worker")
    limite = time.time() + espera * 60
    while worker_vivo("plaxis2d") and time.time() < limite:
        time.sleep(10)
    if worker_vivo("plaxis2d"):
        registrar(f"ciclo: worker encerrado depois de {espera:g} min de espera")
        executar("matar plaxis2d", os.path.join(PASTA, "resposta_ciclo_matar.txt.saida"))
        time.sleep(5)
    registrar("ciclo: " + reiniciar_plaxis(os.path.join(PASTA, "resposta_ciclo_reiniciar.txt.saida")))
    if parada_do_ciclo(parar):   # só tira a parada se for a do ciclo (se você pausou no meio, a sua fica)
        os.remove(parar)
    if os.path.exists(parar):
        registrar("ciclo: você pausou durante o ciclo; worker não religado")
        return
    registrar("ciclo: " + executar("worker plaxis2d", ""))


def travado():
    """True se o worker está vivo mas o status não muda há mais de travado_min (um caso preso)."""
    st = os.path.join(AQUI, "status_plaxis2d.json")
    try:
        idade = time.time() - os.path.getmtime(st)
    except OSError:
        return False
    return idade > CICLO["travado_min"] * 60 and worker_vivo("plaxis2d")


def laco_ciclo():
    proximo = time.time() + CICLO["horas"] * 3600
    parar = os.path.join(AQUI, "PARAR_plaxis2d.txt")
    if parada_do_ciclo(parar):   # o painel foi fechado no meio de um ciclo: termina o ciclo
        with CICLO["trava"]:
            um_ciclo(espera_min=CICLO["espera_min"], sobra=True)
    while True:
        pedido = CICLO["agora"].wait(30)
        preso = CICLO["ligado"] and not os.path.exists(parar) and travado()
        if pedido or preso or (CICLO["ligado"] and time.time() >= proximo):
            CICLO["agora"].clear()
            if preso:
                registrar(f"o status do PLAXIS não muda há mais de {CICLO['travado_min']:g} min")
            with CICLO["trava"]:
                try:
                    um_ciclo(espera_min=0 if preso else None)
                except Exception as e:  # noqa: BLE001 - o ciclo nunca derruba o painel
                    registrar(f"ciclo falhou: {type(e).__name__}: {e}")
            proximo = time.time() + CICLO["horas"] * 3600


def laco_reerguer():
    """Religa um lote que caiu com erro (processo saiu com código diferente de 0) sem ninguém ter pedido.
    Só vale para lotes abertos por este painel, sem PARAR_<software>.txt, e no máximo 5 vezes por hora."""
    vezes = {}
    while True:
        time.sleep(60)
        for sw in list(workers):
            w = workers.get(sw)
            if w is None or w.poll() in (None, 0) or os.path.exists(os.path.join(AQUI, f"PARAR_{sw}.txt")):
                continue
            if CICLO["trava"].locked():      # o ciclo está mexendo no PLAXIS
                continue
            time.sleep(5)                    # tempo para um "matar" em andamento tirar o lote da lista
            if workers.get(sw) is not w:
                continue
            recentes = [t for t in vezes.get(sw, []) if time.time() - t < 3600]
            if len(recentes) >= 5:
                continue
            vezes[sw] = recentes + [time.time()]
            registrar(f"o lote {sw} caiu (código {w.returncode}, ver worker_{sw}.txt); religando")
            registrar(executar(f"worker {sw}", ""))


def pendentes(alvo):
    """{software: execuções por fazer} da correção da busca ("busca") ou de uma camada."""
    filtro, args = ("variante LIKE 'b2_%'", ()) if alvo == "busca" else (
        "caso_id IN (SELECT id FROM casos WHERE camada = ?)", (alvo,))
    con = sqlite3.connect(os.path.join(AQUI, "banco.sqlite"), timeout=60)
    try:
        return dict(con.execute(f"SELECT software, COUNT(*) FROM execucoes WHERE {filtro} "
                                "AND status IN ('pendente','rodando') GROUP BY software", args).fetchall())
    finally:
        con.close()


def cpu_programas():
    """Segundos de processador já usados pelos processos do PLAXIS (2D, 3D, SoilTest) e do Slide; None se não deu
    para medir (aí conta como ocupado)."""
    ps = ("$p = Get-Process | Where-Object { $_.ProcessName -match '^(plaxis|aslide|slide)' }; "
          "$t = 0.0; foreach ($x in $p) { $t += $x.TotalProcessorTime.TotalSeconds }; "
          "[string]::Format([Globalization.CultureInfo]::InvariantCulture, '{0:F1}', $t)")
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=60,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return float(r.stdout.strip())
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def esperar_livre(anotar, continuar, minutos=10, limite=6.0, passo=60):
    """Só volta depois de ``minutos`` seguidos com menos de ``limite`` s de processador por minuto. Outra fila que use
    o PLAXIS (de outro projeto) termina antes. False se ``continuar()`` deixar de valer (roteiro retirado)."""
    calmos, antes, ultimo_aviso = 0, cpu_programas(), 0.0
    while calmos < minutos:
        time.sleep(passo)
        if not continuar():
            return False
        agora = cpu_programas()
        uso = None if agora is None or antes is None else agora - antes
        # uso negativo: um processo fechou (a outra fila reiniciou o programa): conta como ocupado
        calmos = calmos + 1 if uso is not None and 0 <= uso < limite else 0
        antes = agora
        if calmos == 0 and time.time() - ultimo_aviso > 1800:
            anotar(f"PLAXIS ou Slide em uso ({'sem medida' if uso is None else f'{uso:.0f} s de processador no último minuto'}); esperando")
            ultimo_aviso = time.time()
    return True


def guardar_plaxis():
    """Salva uma cópia do projeto aberto no PLAXIS 2D antes de reiniciá-lo. Sem servidor, só avisa."""
    pasta = os.path.join(AQUI, "backup_plaxis")
    os.makedirs(pasta, exist_ok=True)
    destino = os.path.join(pasta, f"aberto_{datetime.now():%Y%m%d_%H%M%S}.p2dx")
    codigo = ("import sys; from plxscripting.easy import new_server; "
              "s, g = new_server('localhost', int(sys.argv[1]), password=open(sys.argv[2], encoding='utf-8').read().strip()); "
              "g.save(sys.argv[3])")
    try:
        r = subprocess.run([PY["plaxis2d"], "-c", codigo, str(CFG["plaxis"].get("porta", 10000)),
                            os.path.join(AQUI, CFG["plaxis"]["senha_arquivo"]), destino], capture_output=True, text=True,
                           timeout=180, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if os.path.exists(destino):
            return f"cópia do projeto aberto em {destino}"
        return "nada salvo (sem servidor ou sem projeto): " + (r.stderr.strip().splitlines() or ["sem mensagem"])[-1][:200]
    except (OSError, subprocess.SubprocessError) as e:
        return f"nada salvo: {type(e).__name__}"


def manter_acordado(sim):
    """Pede ao Windows para não suspender enquanto o roteiro roda (vale só enquanto o painel está aberto)."""
    try:
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 if sim else 0x80000000)
    except (AttributeError, OSError):
        pass


def laco_roteiro():
    arq = os.path.join(AQUI, "roteiro.txt")

    def anotar(msg):
        linha = f"{datetime.now().isoformat(timespec='seconds')} {msg}"
        print(linha)
        with open(os.path.join(AQUI, "roteiro_log.txt"), "a", encoding="utf-8") as f:
            f.write(linha + "\n")
    avisado = None
    while True:
        time.sleep(5)
        try:
            if not os.path.exists(arq):
                manter_acordado(False)
                continue
            manter_acordado(True)
            passos = [x.strip() for x in open(arq, encoding="utf-8-sig") if x.strip() and not x.startswith("#")]
            if not passos:
                os.remove(arq)
                anotar("roteiro terminado")
                continue
            passo, falhou = passos[0], False
            if passo == "esperar plaxis_livre":
                anotar("esperando o PLAXIS e o Slide ficarem 10 min sem uso")
                if not esperar_livre(anotar, lambda: os.path.exists(arq)):
                    continue
                msg = "livre"
            elif passo == "guardar_plaxis":
                msg = guardar_plaxis()
            elif passo.startswith("esperar "):
                pend = pendentes(passo.split()[1])
                if pend:
                    if avisado != passos:
                        anotar("esperando " + ", ".join(f"{n} execuções do {sw}" for sw, n in pend.items()))
                        avisado = passos
                    for sw in pend:
                        w = workers.get(sw)
                        if (not os.path.exists(os.path.join(AQUI, f"PARAR_{sw}.txt")) and not worker_vivo(sw)
                                and (w is None or w.poll() == 0) and not CICLO["trava"].locked()):
                            anotar(executar(f"worker {sw}", ""))
                    time.sleep(25)
                    continue
                msg = "execuções terminadas"
            else:
                msg = executar(passo, os.path.join(PASTA, "resposta_roteiro.saida"))
                falhou = msg.startswith("recusado") or ("código" in msg and "código 0" not in msg)
            anotar(f"{passo} -> {msg}")
            if falhou:
                os.replace(arq, os.path.join(AQUI, "roteiro_parado.txt"))
                anotar("roteiro parado neste passo (roteiro_parado.txt)")
                continue
            with open(arq + ".tmp", "w", encoding="utf-8") as f:
                f.write("\n".join(passos[1:]) + "\n")
            os.replace(arq + ".tmp", arq)
        except Exception as e:  # noqa: BLE001 - o roteiro nunca derruba o painel
            anotar(f"roteiro: {type(e).__name__}: {e}")
            time.sleep(60)


def executar(linha, resp):
    p = linha.split()
    if not p:
        return "vazio"
    cmd, arg = p[0].lower(), p[1:]
    if cmd == "gerar" and arg and arg[0] in ("piloto", "A", "B", "B-sobol", "C", "S", "M", "T", "N", "BE", "BP", "G", "CP", "CB"):
        extra = ["--n", str(int(arg[1]))] if len(arg) > 1 else []
        rc = rodar([GERAL, "-m", "geo.casos", "gerar", "banco.sqlite", arg[0]] + extra, resp)
        return f"gerar {arg[0]}: código {rc}"
    if cmd == "resetar" and arg and arg[0] in PY:
        rc = rodar([GERAL, "-m", "geo.casos", "resetar", "banco.sqlite", arg[0]], resp)
        return f"resetar {arg[0]}: código {rc}"
    if cmd == "refazer" and len(arg) >= 2 and arg[1] in PY:
        rc = rodar([GERAL, "-m", "geo.casos", "refazer", "banco.sqlite", arg[0], arg[1]] + arg[2:3], resp)
        return f"refazer {' '.join(arg[:3])}: código {rc}"
    if cmd == "worker" and arg and arg[0] in PY:
        sw = arg[0]
        if sw in workers and workers[sw].poll() is None:
            return f"{sw} já está rodando (pid {workers[sw].pid})"
        extra = [str(int(arg[1]))] if len(arg) > 1 else []
        log = open(os.path.join(AQUI, f"worker_{sw}.txt"), "a", encoding="utf-8")
        workers[sw] = subprocess.Popen([PY[sw], "-m", "geo.worker", "config.json", sw] + extra, cwd=AQUI,
                                       stdout=log, stderr=subprocess.STDOUT,
                                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return f"{sw} iniciado (pid {workers[sw].pid})"
    if cmd == "parar" and arg and arg[0] in PY:
        open(os.path.join(AQUI, f"PARAR_{arg[0]}.txt"), "w").write(datetime.now().isoformat())
        return f"parada pedida para {arg[0]}"
    if cmd == "matar" and arg and arg[0] in PY:
        sw = arg[0]
        ps = ("Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { $_.CommandLine -like "
              f"'*geo.worker*{sw}*' }} | ForEach-Object {{ Stop-Process -Id $_.ProcessId -Force; $_.ProcessId }}")
        rc = rodar(["powershell", "-NoProfile", "-Command", ps], resp)
        workers.pop(sw, None)
        return f"matar {sw}: código {rc} (pids em {os.path.basename(resp)})"
    if cmd == "busca" and arg and arg[0] in ("piloto", "final", "relatorio"):
        rc = rodar([GERAL, "-m", "geo.busca", arg[0], "banco.sqlite"], resp)
        return f"busca {arg[0]}: código {rc}"
    if cmd == "exportar":
        rc = rodar([GERAL, "-m", "geo.tabela", "banco.sqlite", "tabela_casos.csv"], resp)
        return f"exportar: código {rc} (tabela_casos.csv)"
    if cmd == "reiniciar_plaxis":
        return reiniciar_plaxis(resp)
    if cmd == "ciclo" and arg and arg[0] in ("on", "off", "agora"):
        if arg[0] == "agora":
            CICLO["agora"].set()
            return "ciclo pedido agora"
        CICLO["ligado"] = arg[0] == "on"
        return f"ciclo {'ligado' if CICLO['ligado'] else 'desligado'} (a cada {CICLO['horas']:g} h)"
    if cmd == "liberar" and arg and arg[0] in PY:
        f = os.path.join(AQUI, f"PARAR_{arg[0]}.txt")
        if os.path.exists(f):
            os.remove(f)
        return f"{arg[0]} liberado"
    if cmd == "estado":
        return json.dumps({sw: ("rodando" if w.poll() is None else f"saiu ({w.returncode})")
                           for sw, w in workers.items()})
    if cmd == "atualizar":
        z = os.path.join(AQUI, "atualizacao.zip")
        with zipfile.ZipFile(z) as arq:
            nomes = [n for n in arq.namelist() if n.startswith(("geo/", "controle.py")) and ".." not in n]
            arq.extractall(AQUI, members=nomes)
        os.remove(z)
        return "atualizado: " + ", ".join(nomes)
    if cmd == "sair":
        raise SystemExit
    return f"recusado: {linha!r}"


def main():
    print(__doc__)
    print(f"Painel ativo em {PASTA}")
    print(f"Ciclo automático do PLAXIS: {'ligado' if CICLO['ligado'] else 'desligado'}, "
          f"a cada {CICLO['horas']:g} h (registro em ciclo_plaxis.txt)\n")
    threading.Thread(target=laco_ciclo, daemon=True).start()
    threading.Thread(target=laco_reerguer, daemon=True).start()
    threading.Thread(target=laco_roteiro, daemon=True).start()
    versao = os.path.getmtime(os.path.abspath(__file__))
    while True:
        if os.path.getmtime(os.path.abspath(__file__)) != versao and not CICLO["trava"].locked():
            print("controle.py mudou: reabrindo o painel com o código novo")
            os.execv(sys.executable, [sys.executable] + sys.argv)
        for nome in sorted(os.listdir(PASTA)):
            if not nome.endswith(".txt") or nome.startswith("resposta_"):
                continue
            caminho = os.path.join(PASTA, nome)
            try:
                linha = open(caminho, encoding="utf-8").read().strip().splitlines()[0]
            except (OSError, IndexError):
                linha = ""
            os.remove(caminho)
            resp = os.path.join(PASTA, f"resposta_{nome}")
            try:
                msg = executar(linha, resp + ".saida")
            except SystemExit:
                print("Painel encerrado.")
                return
            except Exception as e:  # noqa: BLE001
                msg = f"erro: {type(e).__name__}: {e}"
            with open(resp, "w", encoding="utf-8") as f:
                f.write(f"{datetime.now().isoformat(timespec='seconds')} {linha}\n{msg}\n")
            print(f"{datetime.now():%H:%M:%S}  {linha}  ->  {msg}")
        time.sleep(3)


if __name__ == "__main__":
    sys.exit(main())
