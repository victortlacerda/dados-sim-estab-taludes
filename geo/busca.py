"""Correção da busca circular do Slide nos taludes com NA (D36 e D37).

Uso:  python -m geo.busca piloto|final|relatorio banco.sqlite

piloto     põe na fila 27 casos da camada BE, cada um com as buscas ``b2_*`` de geo/slide2.py;
final      escolhe a busca pelo piloto e põe na fila todos os casos BE com NA, com essa busca
           (β < 45° primeiro, onde o erro é maior);
relatorio  grava ``piloto_busca.txt`` com a diferença de cada busca para o Bishop exaustivo.

Critério (fixado antes de rodar): todos os casos calculados, diferença do Bishop do Slide para o Bishop
exaustivo de no máximo 3 % em todos e de no máximo 2 % em pelo menos 90 % deles (nos taludes secos, onde o
modelo do Slide está certo, os percentis 5 e 95 dessa diferença vão de −3,4 % a +2,7 %). Entre as buscas
que passam, fica a mais rápida. Se nenhuma passar, ``final`` termina com erro e nada entra na fila.
"""
from __future__ import annotations

import csv
import json
import os
import sqlite3
import sys

VARIANTES = ["b2_na", "b2_folga", "b2_na_d20"]
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAUSTIVO = os.path.join(BASE, "validacao", "bishop_exaustivo", "bishop_exaustivo.csv")
# (β, λ, hw/H; None = seco): onde a busca falhou, mais controles (β de 35° a 60° e um seco)
PILOTO = [(15, .1, .5), (17, 1.0, 1.0), (19, .65, 0.0), (19, 2.0, .5), (20, .65, .5), (21, 2.0, 1.0), (23, .65, 0.0),
          (26, .2, 1.0), (26, 2.0, .5), (29, .4, .5), (35, 1.0, .5), (45, 2.0, 1.0), (60, .65, .5), (19, .65, None)]


def _casos(con):
    """Casos BE: [(id, params)]."""
    return [(i, json.loads(p)) for i, p in con.execute("SELECT id, params FROM casos WHERE camada='BE' ORDER BY id")]


def casos_piloto(con):
    alvo = set(PILOTO)
    out = []
    for i, p in _casos(con):
        if p["H"] != 10.0 or "faixa" in p:   # só a grade B
            continue
        if (p["beta"], p["lambda"], p["na"]["hw_rel"] if p["na"] else None) in alvo:
            out.append((i, p))
    return out


def _exaustivo():
    with open(EXAUSTIVO, newline="", encoding="utf-8") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def avaliar(con):
    """{variante: {"dif": [% por caso], "faltam": n, "tempo": s médio}} no piloto; inclui a busca original."""
    ref, casos = _exaustivo(), casos_piloto(con)
    out = {}
    for var in ["circular"] + VARIANTES:
        dif, tempo, faltam = [], [], 0
        for i, p in casos:
            row = con.execute("SELECT resultado, duracao FROM execucoes WHERE caso_id=? AND software='slide2' AND "
                              "variante=? AND status='ok'", (i, var)).fetchone()
            fs = json.loads(row[0])["metodos"].get("bishop simplified", {}).get("FS", -1) if row else -1
            if fs <= 0:
                faltam += 1
                continue
            col = "FS_trinca" if p["teste"] == "trinca" else "FS_sem_trinca"
            dif.append((100 * (fs / float(ref[p["base"]][col]) - 1), p))
            tempo.append(row[1] or 0)
        out[var] = {"dif": dif, "faltam": faltam, "tempo": sum(tempo) / len(tempo) if tempo else None}
    return out


def _passa(a):
    d = [abs(x) for x, _ in a["dif"]]
    return a["faltam"] == 0 and bool(d) and max(d) <= 3.0 and sum(x <= 2.0 for x in d) >= 0.9 * len(d)


def vencedora(con):
    """Nome da busca escolhida ou None (piloto incompleto, nenhuma passou ou falta o arquivo de referência)."""
    if not os.path.exists(EXAUSTIVO):
        return None
    ids = [i for i, _ in casos_piloto(con)]
    marcas = ",".join("?" * len(ids))
    pend = con.execute(f"SELECT COUNT(*) FROM execucoes WHERE variante LIKE 'b2_%' AND caso_id IN ({marcas}) "
                       "AND status IN ('pendente','rodando')", ids).fetchone()[0]
    if pend:
        return None
    ok = [(a["tempo"], v) for v, a in avaliar(con).items() if v != "circular" and _passa(a)]
    return min(ok)[1] if ok else None


def relatorio(con):
    linhas = []
    for v, a in avaliar(con).items():
        d = sorted(a["dif"], key=lambda t: -abs(t[0]))
        linhas.append(f"{v:9s} calculados {len(d):2d}, faltam {a['faltam']:2d}, " + (
            f"maior diferença {d[0][0]:+.1f} %, até 2 %: {sum(abs(x) <= 2 for x, _ in d)}, tempo médio {a['tempo']:.1f} s, "
            f"{'PASSA' if _passa(a) else 'não passa'}" if d else "sem resultado"))
        for x, p in d[:4]:
            linhas.append(f"            {x:+6.1f} %  β {p['beta']:g}°, λ {p['lambda']:g}, "
                          f"NA {p['na']['hw_rel'] if p['na'] else 'seco'}, {p['teste']}")
    linhas.append(f"busca escolhida: {vencedora(con)}")
    txt = "\n".join(linhas)
    with open(os.path.join(BASE, "piloto_busca.txt"), "w", encoding="utf-8") as f:
        f.write(txt + "\n")
    return txt


def por_na_fila(con, ids, variantes, prioridade):
    n = 0
    for i in ids:
        for v in variantes:
            n += con.execute("INSERT OR IGNORE INTO execucoes (caso_id, software, variante, prioridade) "
                             "VALUES (?, 'slide2', ?, ?)", (i, v, prioridade)).rowcount
    con.commit()
    return n


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    acao, banco = argv[0], argv[1]
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    con = sqlite3.connect(banco, timeout=60)
    if acao == "piloto":
        ids = [i for i, _ in casos_piloto(con)]
        print(f"{len(ids)} casos, {por_na_fila(con, ids, VARIANTES, 20)} execuções na fila")
    elif acao == "relatorio":
        print(relatorio(con))
    elif acao == "final":
        print(relatorio(con))
        v = vencedora(con)
        if v is None:
            print("nenhuma busca passou no critério: nada entrou na fila")
            return 1
        ids = [i for _, i in sorted((p["beta"] >= 45, i) for i, p in _casos(con) if p["na"])]
        print(f"{len(ids)} casos, {por_na_fila(con, ids, [v], 90)} execuções na fila com {v}")
    else:
        print("ação desconhecida")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
