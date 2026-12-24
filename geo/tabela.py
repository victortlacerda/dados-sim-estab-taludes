"""Exporta o banco para uma tabela plana (CSV), um caso por linha, pronta para as análises (D32, D36).

Uso:  python -m geo.tabela banco.sqlite tabela_casos.csv

Colunas:
- parâmetros do caso: camada, faixa (foco / referencia / estendida), H, beta, gamma, c, phi, lambda,
  hw_rel, teste (camadas M, T e N);
- ``circ_<método>``: FS do Slide, busca circular, sem trinca. Nos taludes com NA das camadas B e B-sobol
  vale a rodada final (camada BE, γsat abaixo do NA, D33 e D34), com a busca escolhida no piloto quando ela
  já rodou (D37; coluna ``busca_slide``);
- ``trinca_<método>``: o mesmo com trinca de tração seca (Rankine, no máximo H/2); ``z_trinca`` em m;
- ``px_psi0`` e ``px_psiphi``: FS do PLAXIS (redução φ-c, com corte de tração). Os pontos refeitos com
  1000 passos (camada BP) substituem os originais; ``px_refeito`` diz quais.

As camadas BE e BP não têm linha própria: entram na linha do caso de origem (``base``). A busca não
circular fica só no banco (D34). FS ausente (não rodou, c' = 0 no PLAXIS, erro, FS = -1000) fica vazio.
"""
from __future__ import annotations

import csv
import json
import sqlite3
import sys

from .busca import vencedora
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
    venc = vencedora(con)

    def busca(k):
        """(nome da busca, resultado) de um caso BE: a busca escolhida no piloto ou, na falta, a original."""
        nome = venc if venc in k["slide"] else "circular"
        return nome, k["slide"].get(nome, {})
    final = {}      # id do caso de origem -> {teste: caso da rodada final}
    for k in casos.values():
        if k["camada"] in ("BE", "BP"):
            final.setdefault(k["p"]["base"], {})[k["p"]["teste"]] = k
    for cid, k in casos.items():
        if k["camada"] in ("BE", "BP"):
            continue
        p, novo = k["p"], final.get(cid, {})
        m = next(iter(p["materiais"].values())) if len(p["materiais"]) == 1 else {}
        na = p.get("na")
        lin = {
            "id": cid, "camada": k["camada"], "faixa": faixa(p), "teste": p.get("teste", ""),
            "H": p.get("H"), "beta": p.get("beta"), "gamma": m.get("gamma"), "c": m.get("c"),
            "phi": m.get("phi"), "lambda": p.get("lambda"),
            "hw_rel": "" if not na else na.get("hw_rel"),
            "n_camadas": len(p["materiais"]),
        }
        circ, nome_busca = k["slide"].get("circular", {}), "circular"
        if na and k["camada"] in ("B", "B-sobol"):   # o original usou γ abaixo do NA: não vale (D33)
            nome_busca, circ = busca(novo["gsat"]) if "gsat" in novo else ("", {})
        tri = novo["trinca"] if "trinca" in novo else None
        nome_tri, res_tri = busca(tri) if tri else ("", {})
        lin["busca_slide"], lin["busca_slide_trinca"] = nome_busca, nome_tri
        lin["z_trinca"] = tri["p"]["trinca"]["z"] if tri else None
        for nome, chave in METODOS.items():
            lin[f"circ_{nome}"] = _fs(circ, chave)
            lin[f"trinca_{nome}"] = _fs(res_tri, chave)
        refeito = novo["foracurva"]["plaxis"] if "foracurva" in novo else {}
        for var in ("psi0", "psiphi"):
            lin[f"px_{var}"] = refeito.get(var, k["plaxis"].get(var))
        lin["px_refeito"] = " ".join(sorted(refeito))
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
