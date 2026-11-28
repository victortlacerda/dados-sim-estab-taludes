"""Progresso do lote: feitos / total por camada e programa, com ritmo e previsão.

    python progresso.py            # atualiza a cada 30 s (Ctrl+C para sair)
    python progresso.py --uma-vez  # mostra uma vez e sai

Só lê o banco (não interfere nos workers).
"""
import json
import os
import sqlite3
import sys
import time
from datetime import datetime, timedelta

AQUI = os.path.dirname(os.path.abspath(__file__))
NOMES = {"plaxis2d": "PLAXIS 2D", "slide2": "Slide"}


def ler_status(sw):
    try:
        return json.load(open(os.path.join(AQUI, f"status_{sw}.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def tabela():
    con = sqlite3.connect(f"file:{os.path.join(AQUI, 'banco.sqlite')}?mode=ro", uri=True, timeout=30)
    linhas = con.execute("""SELECT c.camada, e.software, e.status, COUNT(*) FROM execucoes e
                            JOIN casos c ON c.id = e.caso_id GROUP BY 1, 2, 3""").fetchall()
    ritmo = dict(con.execute("""SELECT software, AVG(duracao) FROM (SELECT software, duracao FROM execucoes
                                WHERE status = 'ok' AND fim > ? ) GROUP BY software""",
                             ((datetime.now() - timedelta(hours=2)).isoformat(timespec="seconds"),)).fetchall())
    con.close()
    dados = {}
    for cam, sw, st, n in linhas:
        dados.setdefault((cam, sw), {})[st] = n
    print(f"Progresso do banco sintético  {datetime.now():%d/%m %H:%M}\n")
    print(f"{'Camada':8} {'Programa':10} {'feitos / total':>17} {'%':>6} {'pulados':>8} {'erros':>6}  previsão")
    pend_sw = {}
    for (cam, sw), d in sorted(dados.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        ok, pul, err = d.get("ok", 0), d.get("pulado", 0), d.get("erro", 0)
        pend = d.get("pendente", 0) + d.get("rodando", 0)
        total = ok + pul + err + pend
        feito = ok + pul + err
        pend_sw[sw] = pend_sw.get(sw, 0) + pend
        eta = ""
        if pend and ritmo.get(sw):
            fim = datetime.now() + timedelta(seconds=pend_sw[sw] * ritmo[sw])
            eta = f"{fim:%d/%m %H:%M}"
        elif not pend:
            eta = "concluída"
        print(f"{cam:8} {NOMES.get(sw, sw):10} {feito:>8} / {total:<7} {100 * feito / total:5.1f}% {pul:>8} {err:>6}  {eta}")
    print()
    for sw in ("plaxis2d", "slide2"):
        s = ler_status(sw)
        if s:
            r = f"{ritmo[sw]:.0f} s/cálculo" if ritmo.get(sw) else "sem ritmo nas últimas 2 h"
            caso = f", caso {s.get('caso')} {s.get('variante')}" if s.get("estado") == "rodando" else ""
            print(f"{NOMES[sw]:10} {s.get('estado', '?')} (atualizado {s.get('atualizado', '?')[11:16]}){caso}; {r}")
    parados = [NOMES[sw] for sw in NOMES if os.path.exists(os.path.join(AQUI, f"PARAR_{sw}.txt"))]
    if parados:
        print("\nPausa pedida para: " + ", ".join(parados))


if __name__ == "__main__":
    while True:
        os.system("cls" if os.name == "nt" else "clear")
        try:
            tabela()
        except sqlite3.Error as e:
            print(f"banco ocupado ({e}); tento de novo em 30 s")
        if "--uma-vez" in sys.argv:
            break
        time.sleep(30)
