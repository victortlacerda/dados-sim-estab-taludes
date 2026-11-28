"""Geometria paramétrica do talude, comum ao Slide2 e ao PLAXIS 2D.

Convenção: pé à esquerda, crista à direita, ruptura da direita para a esquerda.
Origem no canto inferior esquerdo; a base rígida fica em y = 0.

    y
    ^          crista (x_c, D+H) ____________ (W, D+H)
    |                           /
    |  (0, D) ________________/ pé (x_p, D)
    |  |                                      |
    +--+--------------------------------------+--> x
       (0,0)                                (W,0)

Parâmetros (dict `p`):
    H      altura do talude (m)
    beta   inclinação da face (graus)
    D      espessura abaixo do pé até a base rígida (m); padrão 1,5 H
    Lp     distância do contorno esquerdo ao pé; padrão 2 H
    Lc     distância da crista ao contorno direito; padrão 2,5 H
    camadas  lista de dicts {"material": nome, "topo": cota relativa ao pé, em m}
             de cima para baixo; a primeira vai até a superfície. Sem a chave: uma camada "solo".
    na     None (seco) ou dict {"hw": altura do NA na crista acima do pé, em m}
           O NA fica no nível do pé à esquerda, sobe linearmente pela face até hw
           numa distância H atrás da crista e segue horizontal.
"""
from __future__ import annotations

import math

EPS = 1e-6  # sem shapely: este módulo roda também no Python do PLAXIS


def dimensoes(p):
    H = float(p["H"])
    beta = float(p["beta"])
    if not (0 < beta < 90):
        raise ValueError(f"beta fora de (0, 90): {beta}")
    D = float(p.get("D", 1.5 * H))
    Lp = float(p.get("Lp", 2.0 * H))
    Lc = float(p.get("Lc", 2.5 * H))
    xp = Lp
    xc = xp + H / math.tan(math.radians(beta))
    W = xc + Lc
    return {"H": H, "beta": beta, "D": D, "xp": xp, "xc": xc, "W": W, "ytopo": D + H}


def contorno(p):
    d = dimensoes(p)
    return [(0.0, 0.0), (d["W"], 0.0), (d["W"], d["ytopo"]), (d["xc"], d["ytopo"]), (d["xp"], d["D"]), (0.0, d["D"])]


def terreno(p):
    d = dimensoes(p)
    return [(0.0, d["D"]), (d["xp"], d["D"]), (d["xc"], d["ytopo"]), (d["W"], d["ytopo"])]


def _area2(pts):
    return sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))


def _cortar(pts, y, manter_acima):
    """Sutherland-Hodgman contra a reta horizontal y (faixa convexa, polígono qualquer)."""
    dentro = (lambda q: q[1] >= y - EPS) if manter_acima else (lambda q: q[1] <= y + EPS)
    out = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        da, db = dentro(a), dentro(b)
        if da:
            out.append(a)
        if da != db and abs(b[1] - a[1]) > EPS:
            t = (y - a[1]) / (b[1] - a[1])
            out.append((a[0] + t * (b[0] - a[0]), y))
    return out


def regioes(p):
    """Lista de {"material", "pts"} (anel anti-horário, sem repetir o 1.º ponto)."""
    d = dimensoes(p)
    dominio = contorno(p)
    camadas = p.get("camadas") or [{"material": "solo", "topo": None}]
    cortes = []
    for i, c in enumerate(camadas):
        if i == 0:
            continue
        y = d["D"] + float(c["topo"])
        if not (EPS < y < d["ytopo"] - EPS):
            raise ValueError(f"interface da camada {i + 1} fora do talude: y = {y:.3f}")
        cortes.append(y)
    if cortes != sorted(cortes, reverse=True):
        raise ValueError("as camadas devem vir de cima para baixo (topos decrescentes)")
    limites = [d["ytopo"] + 1.0] + cortes + [-1.0]
    saida = []
    for c, ysup, yinf in zip(camadas, limites, limites[1:]):
        pts = _cortar(_cortar(dominio, ysup, False), yinf, True)
        pts = _limpar([(round(x, 9), round(y, 9)) for x, y in pts])
        if len(pts) > 1 and abs(pts[0][0] - pts[-1][0]) < EPS and abs(pts[0][1] - pts[-1][1]) < EPS:
            pts.pop()
        pts = _sem_colineares(pts)
        if len(pts) < 3 or abs(_area2(pts)) < EPS:
            continue
        if _area2(pts) < 0:
            pts.reverse()
        saida.append({"material": c["material"], "pts": pts})
    return saida


def _sem_colineares(pts):
    out = list(pts)
    mudou = True
    while mudou and len(out) > 3:
        mudou = False
        for i in range(len(out)):
            a, b, c = out[i - 1], out[i], out[(i + 1) % len(out)]
            if abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) < 1e-9:
                out.pop(i)
                mudou = True
                break
    return out


def nivel_agua(p):
    """Polilinha do NA de x = 0 a x = W, ou [] se seco."""
    na = p.get("na")
    if not na:
        return []
    d = dimensoes(p)
    hw = float(na["hw"])
    if hw < -EPS or hw > d["H"] + EPS:
        raise ValueError(f"hw fora de [0, H]: {hw}")
    x_fim = min(d["xc"] + d["H"], d["W"] - EPS)
    pts = [(0.0, d["D"]), (d["xp"], d["D"]), (x_fim, d["D"] + hw), (d["W"], d["D"] + hw)]
    # o NA não pode sair acima do terreno: recorta pela superfície
    sup = terreno(p)
    return _limpar([(x, min(y, _y_em(sup, x))) for x, y in pts])


def _y_em(coords, x):
    for (x0, y0), (x1, y1) in zip(coords, coords[1:]):
        if x0 - EPS <= x <= x1 + EPS and x1 - x0 > EPS:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return coords[-1][1]


def _limpar(pts):
    out = []
    for q in pts:
        if not out or abs(q[0] - out[-1][0]) > EPS or abs(q[1] - out[-1][1]) > EPS:
            out.append(q)
    return out


def chave_geometria(p):
    """Texto estável que identifica a geometria (para hash e reaproveitamento)."""
    d = dimensoes(p)
    cam = p.get("camadas") or []
    return "|".join([f"{d['H']:.4f}", f"{d['beta']:.4f}", f"{d['D']:.4f}", f"{d['xp']:.4f}", f"{d['W']:.4f}",
                     ";".join(f"{c['material']}@{c.get('topo')}" for c in cam), str(p.get("na"))])
