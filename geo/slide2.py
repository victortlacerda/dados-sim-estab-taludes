"""Gera e calcula um caso no Slide2 reaproveitando o slide2-automacao (módulos 03 e 04).

A geometria vem de geo.geometria (a mesma do PLAXIS). Cada execução grava um .slim, roda o
aslidew.exe sem interface e lê o FS e a superfície crítica de todos os métodos.
"""
from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

from . import geometria as G

METODOS_TODOS = ["fellenius", "bishop", "janbu", "janbu_corrigido", "spencer", "corps1", "corps2", "lowe", "gle"]
# Fellenius e Bishop simplificado pressupõem superfície circular (momentos em torno do centro):
# na busca não circular eles nem são calculados (docs/parametros.md, seção 12a)
SO_CIRCULAR = {"fellenius": "ordinary/fellenius", "bishop": "bishop simplified"}
METODOS = {"circular": METODOS_TODOS,
           "naocircular": [m for m in METODOS_TODOS if m not in SO_CIRCULAR]}
BUSCA = {"circular": {"tipo": "circular", "metodo": "autorefine"},
         "naocircular": {"tipo": "nao_circular", "metodo": "autorefine"}}   # Path Search vem sem otimização


def _carregar(caminho, nome):
    spec = importlib.util.spec_from_file_location(nome, caminho)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nome] = mod
    spec.loader.exec_module(mod)
    return mod


class Slide2:
    def __init__(self, raiz_slide2_automacao, aslide, timeout=300):
        raiz = Path(raiz_slide2_automacao)
        self.P = _carregar(raiz / "modulos" / "03_planilha_para_slim" / "planilha_para_slim.py", "s2_planilha")
        self.C = _carregar(raiz / "modulos" / "04_calculo_em_lote" / "calcular_lote.py", "s2_lote")
        self.base_slim = self.P.MODELO_BASE
        self.base_sli = self.C.membros(self.base_slim)[".sli"]
        self.aslide, self.timeout = aslide, timeout

    def secao(self, p):
        regs = {}
        for k, r in enumerate(G.regioes(p), 1):
            regs[k] = {"material": r["material"], "aneis": {0: list(r["pts"])}}
        na = [(i, x, y, "planilha") for i, (x, y) in enumerate(G.nivel_agua(p))]
        return {"n": 1, "nome": "caso", "cota_real": None, "regioes": regs, "na": na, "cargas": [], "grelha": None}

    def materiais(self, p):
        # c mínimo de 0,1 kPa, igual ao PLAXIS: com c = 0 a busca persegue superfícies de
        # profundidade zero e o aslidew do Slide 6.0 não termina
        return {nome: {"slot": i, "c": max(m["c"], 0.1), "phi": m["phi"], "gamma": m["gamma"], "cor": None}
                for i, (nome, m) in enumerate(p["materiais"].items(), 1)}

    def gerar(self, p, variante, destino):
        mats = self.materiais(p)
        geo = self.P.montar_secao(self.secao(p), mats, "right to left")
        busca = BUSCA[variante]
        geo["grelha"] = None
        if busca["tipo"] == "circular" and busca["metodo"] == "grid":
            geo["grelha"] = self.P.grelha_do_script(geo["terreno_pts"], "right to left")
        sli = self.P.gerar_sli(self.base_sli, geo, mats, METODOS[variante], busca)
        self.P.gravar_slim(self.base_slim, Path(destino), sli)
        return geo["avisos"]

    def rodar(self, p, variante, pasta_saida, **_):
        os.makedirs(pasta_saida, exist_ok=True)
        slim = Path(pasta_saida) / f"modelo_{variante}.slim"
        avisos = self.gerar(p, variante, slim)
        t = self.C.calcular(Path(self.aslide), slim, self.timeout)
        m = self.C.membros(slim)
        modelo = self.C.ler_modelo(m[".sli"])
        res = self.C.ler_resultado(m[".s01"])
        metodos = {}
        proibidos = set(SO_CIRCULAR.values()) if variante == "naocircular" else set()
        for nome, d in res["minimos"].items():
            if nome in proibidos:
                continue
            metodos[nome] = {"FS": d["fs"], **{k: d[k] for k in ("xc", "yc", "r", "x1", "y1", "x2", "y2") if k in d},
                             "superficie": res["fatias"].get(nome, []),
                             "avisos": self.C.conferir(modelo, d)}
        if not metodos:
            raise RuntimeError("o Slide2 não devolveu nenhum FS")
        return {"metodos": metodos, "t_calc": round(t, 2), "avisos_geometria": avisos}
