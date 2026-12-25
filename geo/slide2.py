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
           "naocircular": [m for m in METODOS_TODOS if m not in SO_CIRCULAR],
         # um método por vez (D33): com vários métodos juntos, a busca segue o Janbu e o Spencer só é
         # calculado em poucas dezenas de superfícies
         "nc_spencer": ["spencer"], "nc_gle": ["gle"], "nc_sa_spencer": ["spencer"]}
BUSCA = {"circular": {"tipo": "circular", "metodo": "autorefine"},
         "naocircular": {"tipo": "nao_circular", "metodo": "autorefine"},   # Path Search vem sem otimização
         "nc_spencer": {"tipo": "nao_circular", "metodo": "autorefine"},
         "nc_gle": {"tipo": "nao_circular", "metodo": "autorefine"},
         "nc_sa_spencer": {"tipo": "nao_circular", "metodo": "annealing"}}
# Buscas circulares com o NA completo (D37). O módulo 03 corta os trechos do NA que correm sobre o terreno
# (à frente do pé; na crista com hw = H) e o Slide descarta as superfícies que passam onde não há NA definido.
# ``na_completo``: devolve esses trechos; ``folga_na``: em vez disso, rebaixa o NA (m);
# ``sli``: campos trocados na seção do .sli.
_AR = {"tipo": "circular", "metodo": "autorefine"}
BUSCA.update({
    "b2_na": dict(_AR, na_completo=True),
    "b2_folga": dict(_AR, folga_na=0.01),
    "b2_na_d20": dict(_AR, na_completo=True, sli=("maxcoverage search", {"divisionsalong": 20})),
})
METODOS.update({v: METODOS_TODOS for v in BUSCA if v.startswith("b2_")})
# Piloto multicamadas (D41): NA completo e, na não circular, um método por busca
_NC = {"tipo": "nao_circular", "metodo": "autorefine", "folga_na": 0.01}
BUSCA.update({"cm_circ": dict(_AR, folga_na=0.01), "cm_nc_spencer": _NC, "cm_nc_gle": _NC,
              "cm_nc_sa": dict(_NC, metodo="annealing")})
METODOS.update({"cm_circ": METODOS_TODOS, "cm_nc_spencer": ["spencer"], "cm_nc_gle": ["gle"], "cm_nc_sa": ["spencer"]})
SAT = "__sat"   # sufixo do material abaixo do NA quando o caso pede gamma_sat no Slide (D33)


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

    @staticmethod
    def _na(p):
        folga = p.get("_folga_na", 0.0)
        return [(x, y - folga) for x, y in G.nivel_agua(p)]

    @classmethod
    def _dividir_no_na(cls, p, regioes):
        """Corta cada região na linha do NA: acima fica gamma, abaixo gamma_sat (como no PLAXIS). O Slide 6
        só tem um peso específico por material, então a parte de baixo vira outro material, com o mesmo
        c' e phi'."""
        from shapely.geometry import Polygon
        na = cls._na(p)
        if not na:
            return regioes

        def limpar(pts):   # o corte cria vértices repetidos na borda (diferença de arredondamento)
            pts = [(round(x, 6), round(y, 6)) for x, y in pts]
            return [q for i, q in enumerate(pts) if abs(q[0] - pts[i - 1][0]) + abs(q[1] - pts[i - 1][1]) > 1e-4]
        na = [(round(x, 6), round(y, 6)) for x, y in na]
        baixo = Polygon([(na[0][0] - 1, -1.0), (na[0][0] - 1, na[0][1])] + na
                        + [(na[-1][0] + 1, na[-1][1]), (na[-1][0] + 1, -1.0)])
        out = []
        for r in regioes:
            pol = Polygon([(round(x, 6), round(y, 6)) for x, y in r["pts"]])
            for sufixo, g in (("", pol.difference(baixo)), (SAT, pol.intersection(baixo))):
                for parte in getattr(g, "geoms", [g]):
                    if parte.geom_type != "Polygon" or parte.area < 1e-3:
                        continue
                    # buffer(0) tira "espinhos" de área zero (ida e volta sobre a mesma aresta)
                    limpo = Polygon(limpar(list(parte.exterior.coords)[:-1])).buffer(0)
                    for q in getattr(limpo, "geoms", [limpo]):
                        if q.area > 1e-3:
                            out.append({"material": r["material"] + sufixo,
                                        "pts": limpar(list(q.exterior.coords)[:-1])})
        return out

    def secao(self, p):
        regs = {}
        regioes = G.regioes(p)
        if p.get("slide_gsat"):
            regioes = self._dividir_no_na(p, regioes)
        for k, r in enumerate(regioes, 1):
            regs[k] = {"material": r["material"], "aneis": {0: list(r["pts"])}}
        na = [(i, x, y, "planilha") for i, (x, y) in enumerate(self._na(p))]
        if p.get("slide_gsat"):   # mesmo arredondamento das regiões cortadas
            na = [(i, round(x, 6), round(y, 6), org) for i, x, y, org in na]
        return {"n": 1, "nome": "caso", "cota_real": None, "regioes": regs, "na": na, "cargas": [], "grelha": None}

    def materiais(self, p):
        # c mínimo de 0,1 kPa, igual ao PLAXIS: com c = 0 a busca persegue superfícies de
        # profundidade zero e o aslidew do Slide 6.0 não termina
        out = {nome: {"slot": i, "c": max(m["c"], 0.1), "phi": m["phi"], "gamma": m["gamma"], "cor": None}
               for i, (nome, m) in enumerate(p["materiais"].items(), 1)}
        if p.get("slide_gsat") and p.get("na"):
            n = len(out)
            out.update({nome + SAT: dict(out[nome], slot=n + i, gamma=m["gamma_sat"])
                        for i, (nome, m) in enumerate(p["materiais"].items(), 1)})
        return out

    def gerar(self, p, variante, destino):
        if BUSCA[variante].get("folga_na"):
            p = dict(p, _folga_na=BUSCA[variante]["folga_na"])
        mats = self.materiais(p)
        geo = self.P.montar_secao(self.secao(p), mats, "right to left")
        busca = BUSCA[variante]
        if busca.get("na_completo") and geo["na"]:
            self._completar_na(geo)
        geo["grelha"] = None
        if busca["tipo"] == "circular" and busca["metodo"] == "grid":
            geo["grelha"] = self.P.grelha_do_script(geo["terreno_pts"], "right to left")
        sli = self.P.gerar_sli(self.base_sli, geo, mats, METODOS[variante], busca)
        if busca.get("sli"):
            sli = self._campos(sli, *busca["sli"])
        if p.get("trinca"):
            sli = self.trinca(sli, geo, p["trinca"])
        self.P.gravar_slim(self.base_slim, Path(destino), sli)
        return geo["avisos"]

    @staticmethod
    def _completar_na(geo):
        """Prolonga o NA sobre o terreno até as duas bordas do modelo (índices de vértices)."""
        x = {i: v[0] for i, v in enumerate(geo["vertices"], 1)}
        na, ter = list(geo["na"]), geo["terreno"]
        esq = [i for i in ter if x[i] < x[na[0]] - 1e-6]
        dir_ = [i for i in ter if x[i] > x[na[-1]] + 1e-6]
        geo["na"] = esq + na + dir_

    @staticmethod
    def _campos(sli, secao, campos):
        """Troca campos ``nome: valor`` dentro de uma seção do .sli; falha se a seção ou o campo não existir."""
        import re
        m = re.search(rf"(?ms)^{re.escape(secao)}:\n.*?(?=^\S|\Z)", sli)
        if not m:
            raise ValueError(f"não achei a seção {secao}")
        bloco = m.group(0)
        for k, v in campos.items():
            bloco, n = re.subn(rf"(?m)^(  {k}:).*$", rf"\g<1> {v}", bloco, count=1)
            if n != 1:
                raise ValueError(f"{secao}: não achei {k}")
        return sli[:m.start()] + bloco + sli[m.end():]

    def trinca(self, sli, geo, trinca):
        """Linha de trinca de tração (seca) a uma profundidade z abaixo da crista, da face do talude
        até a borda direita. No Slide2, a superfície que cruza essa linha termina nela e sobe na vertical
        pela trinca, sem resistência nesse trecho (camada T, decisão D28)."""
        import re
        ter = geo["terreno_pts"]
        ytop = max(y for _, y in ter)
        y = ytop - float(trinca["z"])
        x_face = None
        for (x0, y0), (x1, y1) in zip(ter, ter[1:]):
            if min(y0, y1) - 1e-9 <= y <= max(y0, y1) + 1e-9 and abs(y1 - y0) > 1e-9:
                x_face = x0 + (x1 - x0) * (y - y0) / (y1 - y0)
                break
        if x_face is None:
            raise ValueError(f"trinca: a cota {y:.3f} não corta a face do talude")
        x_fim = max(x for x, _ in ter)
        n = len(geo["vertices"])
        novos = [(x_face, y), (x_fim, y)]
        bloco = "\n".join(f"  {n + i} x: {self.P.fmt(px)}  y: {self.P.fmt(py)}" for i, (px, py) in enumerate(novos, 1))
        sli, k = re.subn(r"(?m)^(vertices:\n(?:  \d+ x: [^\n]*\n)+)", lambda m: m.group(1) + bloco + "\n", sli, count=1)
        if k != 1:
            raise ValueError("trinca: não achei a seção vertices")
        sli = self.P.trocar_secao(sli, "tension crack", f"tension crack:\n  vertices: [{n + 1},{n + 2}]", "pore pressures")
        sli, k = re.subn(r"(?m)^(tension crack properties:\n\s*type:).*$", lambda m: m.group(1) + " " + trinca.get("tipo", "dry"),
                         sli, count=1)
        if k != 1:
            raise ValueError("trinca: não achei 'tension crack properties'")
        return sli

    def rodar(self, p, variante, pasta_saida, **_):
        os.makedirs(pasta_saida, exist_ok=True)
        slim = Path(pasta_saida) / f"modelo_{variante}.slim"
        avisos = self.gerar(p, variante, slim)
        t = self.C.calcular(Path(self.aslide), slim, self.timeout)
        m = self.C.membros(slim)
        modelo = self.C.ler_modelo(m[".sli"])
        res = self.C.ler_resultado(m[".s01"])
        metodos = {}
        proibidos = set(SO_CIRCULAR.values()) if BUSCA[variante]["tipo"] != "circular" else set()
        for nome, d in res["minimos"].items():
            if nome in proibidos:
                continue
            metodos[nome] = {"FS": d["fs"], **{k: d[k] for k in ("xc", "yc", "r", "x1", "y1", "x2", "y2") if k in d},
                             "superficie": res["fatias"].get(nome, []),
                             "avisos": self.C.conferir(modelo, d)}
        if not metodos:
            raise RuntimeError("o Slide2 não devolveu nenhum FS")
        return {"metodos": metodos, "t_calc": round(t, 2), "avisos_geometria": avisos,
                "superficies": res["contadores"]}   # método -> (válidas, inválidas)
