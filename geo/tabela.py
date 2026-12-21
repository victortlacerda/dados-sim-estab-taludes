"""Exporta o banco para uma tabela plana (CSV), um caso por linha, pronta para as análises (D32).

Uso:  python -m geo.tabela banco.sqlite tabela_casos.csv

Colunas:
- parâmetros do caso: camada, faixa (foco / referencia / estendida), H, beta, gamma, c, phi, lambda,
  hw_rel, teste (camadas M e T);
- Slide, por método: FS da busca circular (``circ_<método>``), da não circular (``nc_<método>``) e o
  FS mínimo entre as duas (``min_<método>``). O mínimo é o FS do talude para aquele método: a busca
  não circular nem sempre otimiza a superfície de cada método (D32), então às vezes acha FS maior que
  a circular; a coluna ``nc_maior_<método>`` marca esses casos (diferença > 2 %);
- PLAXIS: ``px_psi0`` e ``px_psiphi`` (FS da redução φ-c).

FS ausente (programa não rodou, c' = 0 no PLAXIS, erro, ou FS = -1000 do Slide) fica vazio.
"""
from __future__ import annotations

import csv
import json
import sqlite3
import sys

from .casos import faixa

METODOS = {
    "fellenius": "ordinary/fellenius",
    "bishop": "bishop simplified",
    "janbu": "janbu simplified",
    "janbu_corrigido": "janbu corrected",
    "spencer": "spencer",
    "corps1": "corps of engineers #1",
    "corps2": "corps of engineers #2",
    "lowe": "lowe-karafiath",
    "gle": "gle/morgenstern-price",
}
TOL_NC = 1.02   # nc > 1,02 × circular conta como busca não circular que não achou o mínimo


def _fs(resultado, chave):
    m = resultado.get("metodos", {}).get(chave)
    fs = m.get("FS") if m else None
    return fs if fs is not None and fs > 0 else None


def linhas(con):
    casos = {}
    for cid, camada, params in con.execute("SELECT id, camada, params FROM casos"):
        casos[cid] = {"camada": camada, "p": json.loads(params), "slide": {}, "plaxis": {}}
    for cid, sw, var, res in con.execute(
            "SELECT caso_id, software, variante, resultado FROM execucoes WHERE status = 'ok'"):
        if cid not in casos or not res:
            continue
        r = json.loads(res)
        if sw == "slide2":
            casos[cid]["slide"][var] = r
        else:
            casos[cid]["plaxis"][var] = r.get("FS")
    for cid, k in casos.items():
        p = k["p"]
        m = next(iter(p["materiais"].values())) if len(p["materiais"]) == 1 else {}
        na = p.get("na")
        lin = {
            "id": cid, "camada": k["camada"], "faixa": faixa(p), "teste": p.get("teste", ""),
            "H": p.get("H"), "beta": p.get("beta"), "gamma": m.get("gamma"), "c": m.get("c"),
            "phi": m.get("phi"), "lambda": p.get("lambda"),
            "hw_rel": "" if not na else na.get("hw_rel"),
            "n_camadas": len(p["materiais"]),
        }
        circ, nc = k["slide"].get("circular", {}), k["slide"].get("naocircular", {})
        for nome, chave in METODOS.items():
            a, b = _fs(circ, chave), _fs(nc, chave)
            lin[f"circ_{nome}"] = a
            lin[f"nc_{nome}"] = b
            validos = [x for x in (a, b) if x is not None]
            lin[f"min_{nome}"] = min(validos) if validos else None
            lin[f"nc_maior_{nome}"] = int(a is not None and b is not None and b > TOL_NC * a)
        lin["px_psi0"] = k["plaxis"].get("psi0")
        lin["px_psiphi"] = k["plaxis"].get("psiphi")
        yield lin


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    banco = argv[0] if len(argv) > 0 else "banco.sqlite"
    saida = argv[1] if len(argv) > 1 else "tabela_casos.csv"
    con = sqlite3.connect(f"file:{banco}?mode=ro", uri=True)
    dados = list(linhas(con))
    with open(saida, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(dados[0]))
        w.writeheader()
        w.writerows(dados)
    print(f"{len(dados)} casos gravados em {saida}")


if __name__ == "__main__":
    main()
