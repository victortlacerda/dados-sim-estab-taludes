"""Painel de controle do lote: fica aberto e executa SÓ os comandos desta lista,
lidos de arquivos .txt que aparecem na pasta `comandos/`.

Comandos aceitos (um por arquivo, uma linha):
    gerar <camada> [n]        piloto, A, B, B-sobol, C, S
    resetar <software>        erros voltam para a fila
    refazer <camada> <software> [variante|fs0]   refaz execuções já feitas (ex.: refazer piloto slide2 naocircular)
    worker <software> [max]   inicia o lote (plaxis2d ou slide2) em segundo plano
    parar <software>          pede para o worker terminar o caso atual e sair
    matar <software>          encerra na hora o worker desse software (caso travado)
    reiniciar_plaxis          fecha o PLAXIS 2D (Input e Output) e abre de novo com o servidor
                              na porta do config e a senha de senha_plaxis.txt
    liberar <software>        apaga o pedido de parada
    estado                    grava o estado dos workers
    atualizar                 extrai atualizacao.zip (código novo do geo/) sobre a pasta
    sair                      fecha este painel

Qualquer outra coisa é recusada. A resposta vai para comandos/resposta_<arquivo>.txt.
Para desligar: feche esta janela ou mande o comando `sair`.
"""
import json
import os
import subprocess
import sys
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


def rodar(args, saida):
    with open(saida, "w", encoding="utf-8") as f:
        r = subprocess.run(args, cwd=AQUI, stdout=f, stderr=subprocess.STDOUT, timeout=3600)
    return r.returncode


def executar(linha, resp):
    p = linha.split()
    if not p:
        return "vazio"
    cmd, arg = p[0].lower(), p[1:]
    if cmd == "gerar" and arg and arg[0] in ("piloto", "A", "B", "B-sobol", "C", "S"):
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
    if cmd == "reiniciar_plaxis":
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
    print(f"Painel ativo em {PASTA}\n")
    while True:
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
