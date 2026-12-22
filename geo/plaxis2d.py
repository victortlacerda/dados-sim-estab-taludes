"""Adaptador: converte um caso do banco no modelo do pacote plaxis2d (repositório plaxis2d-automacao).

O pacote é procurado instalado (pip) ou em vendor/plaxis2d-automacao, ao lado desta pasta.
"""
from __future__ import annotations

import os
import sys

from . import geometria as G

_VENDOR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "vendor", "plaxis2d-automacao")
if os.path.isdir(_VENDOR) and _VENDOR not in sys.path:
    sys.path.insert(0, _VENDOR)

from plaxis2d import Plaxis2D as _Motor  # noqa: E402


def modelo(p):
    d = G.dimensoes(p)
    return {"largura": d["W"], "altura": d["ytopo"], "regioes": G.regioes(p),
            "nivel_agua": G.nivel_agua(p), "materiais": p["materiais"]}


class Plaxis2D(_Motor):
    def rodar(self, p, variante, pasta_saida=None, **kw):
        malha, passos = self.malha, self.max_passos
        if "malha" in p:   # camada M: malha do caso no lugar da do config
            self.malha = float(p["malha"])
        if "max_passos" in p:   # camada BP: mais passos na fase Safety
            self.max_passos = int(p["max_passos"])
        try:
            r = super().rodar(modelo(p), variante, pasta_saida, **kw)
        finally:
            self.malha, self.max_passos = malha, passos
        if "malha" in p:
            r["malha"] = float(p["malha"])
        return r
