"""Banco de casos e fila de execuções (SQLite).

Cada caso é um talude completo (geometria + materiais + NA). Cada caso gera uma execução por
software e variante (ex.: PLAXIS com psi = 0 e psi = phi; Slide2 com busca circular e não circular).
O worker pega execuções pendentes, roda e grava o resultado. Tudo é retomável.

Uso:
    python -m geo.casos criar banco.sqlite
    python -m geo.casos gerar banco.sqlite A          # LEM, fatorial completo (dimensional)
    python -m geo.casos gerar banco.sqlite B          # adimensional beta x lambda x NA (LEM + FEM)
    python -m geo.casos gerar banco.sqlite B-sobol --n 1280   # 1024 foco + 256 estendida
    python -m geo.casos gerar banco.sqlite C --n 5000 # multicamadas, Latin Hypercube
    python -m geo.casos gerar banco.sqlite S          # sensibilidade a E e nu (PLAXIS)
    python -m geo.casos gerar banco.sqlite piloto     # 50 casos variados para medir tempo
    python -m geo.casos resumo banco.sqlite
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import sqlite3
import sys
from datetime import datetime

E_PADRAO = 30000.0   # kPa: não muda o FS por redução de resistência, só os deslocamentos
NU_PADRAO = 0.3

ESQUEMA = """
CREATE TABLE IF NOT EXISTS casos (
    id TEXT PRIMARY KEY,
    camada TEXT NOT NULL,
    params TEXT NOT NULL,
    criado TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS execucoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    caso_id TEXT NOT NULL REFERENCES casos(id),
    software TEXT NOT NULL,
    variante TEXT NOT NULL,
    prioridade INTEGER NOT NULL DEFAULT 100,
    status TEXT NOT NULL DEFAULT 'pendente',
    tentativas INTEGER NOT NULL DEFAULT 0,
    inicio TEXT, fim TEXT, duracao REAL,
    resultado TEXT, erro TEXT, maquina TEXT, versao TEXT,
    UNIQUE (caso_id, software, variante)
);
CREATE INDEX IF NOT EXISTS ix_fila ON execucoes (software, status, prioridade, id);
"""

VARIANTES = {
    "slide2": ["circular", "naocircular"],
    "plaxis2d": ["psi0", "psiphi"],
}


def conectar(caminho):
    con = sqlite3.connect(caminho, timeout=60)
    con.execute("PRAGMA journal_mode=WAL")
    con.executescript(ESQUEMA)
    return con


def material(nome, gamma, c, phi, gamma_sat=None, E=E_PADRAO, nu=NU_PADRAO):
    return {"nome": nome, "gamma": round(gamma, 4), "gamma_sat": round(gamma_sat or gamma + 2.0, 4),
            "c": round(c, 4), "phi": round(phi, 4), "E": E, "nu": nu}


def caso_homogeneo(H, beta, gamma, c, phi, hw_rel):
    """hw_rel: None = seco; número = altura do NA na crista / H (0 = NA no nível do pé)."""
    p = {"H": H, "beta": beta, "camadas": [{"material": "solo", "topo": None}],
         "materiais": {"solo": material("solo", gamma, c, phi)},
         "na": None if hw_rel is None else {"hw": round(hw_rel * H, 4), "hw_rel": hw_rel}}
    return p


def id_caso(params):
    txt = json.dumps(params, sort_keys=True, separators=(",", ":"))
    return hashlib.sha1(txt.encode()).hexdigest()[:16]


def sem_coesao(p):
    """Talude sem coesão (c' = 0 em todos os solos): não vai para o PLAXIS (ver docs/parametros.md, seção 13)."""
    return all(m["c"] <= 0 for m in p["materiais"].values())


def inserir(con, camada, lista, softwares, prioridade=100, filtro=None, variantes=None):
    """filtro(caso_id, software, variante) -> bool decide se a execução entra na fila."""
    agora = datetime.now().isoformat(timespec="seconds")
    n_novos = 0
    for p in lista:
        cid = id_caso(p)
        cur = con.execute("INSERT OR IGNORE INTO casos (id, camada, params, criado) VALUES (?,?,?,?)",
                          (cid, camada, json.dumps(p, sort_keys=True), agora))
        n_novos += cur.rowcount
        for sw in softwares:
            if sw == "plaxis2d" and sem_coesao(p):
                continue
            for var in (variantes or VARIANTES[sw]):
                if filtro and not filtro(cid, sw, var):
                    continue
                con.execute("INSERT OR IGNORE INTO execucoes (caso_id, software, variante, prioridade) VALUES (?,?,?,?)",
                            (cid, sw, var, prioridade))
    con.commit()
    return n_novos


# ----------------------------------------------------------------------------- geradores
NA_REL = [None, 0.0, 0.5, 1.0]


def gerar_A():
    """Fatorial completo dimensional, para o Slide: beta de 5 em 5 graus (a grade fina de 1 em 1 grau
    fica na camada B, adimensional). Busca circular em todos; não circular numa amostra de 10 %."""
    Hs = [2.0, 3.0, 4.0, 5.0, 10.0, 20.0, 40.0]
    betas = [float(b) for b in range(15, 76, 5)]
    gammas = [16.0, 18.0, 20.0]
    cs = [0.0, 2.0, 5.0, 10.0, 15.0, 20.0, 30.0, 50.0]
    phis = [10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0]
    for H, b, g, c, f, na in itertools.product(Hs, betas, gammas, cs, phis, NA_REL):
        if c == 0 and f == 0:
            continue
        yield caso_homogeneo(H, b, g, c, f, na)


def filtro_A(cid, sw, var):
    """Não circular só em 10 % dos casos da camada A (sorteio fixo pelo id do caso)."""
    return var != "naocircular" or int(cid, 16) % 10 == 0


LAMBDAS = [0.0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.65, 0.8, 1.0, 1.3, 1.6, 2.0]


def gerar_B():
    """Grade adimensional completa: beta (61) x lambda (15) x NA (4). H = 10, gamma = 18, phi = 30."""
    H, g, f = 10.0, 18.0, 30.0
    for b, lam, na in itertools.product(range(15, 76), LAMBDAS, NA_REL):
        c = lam * g * H * math.tan(math.radians(f))
        p = caso_homogeneo(H, float(b), g, c, f, na)
        p["lambda"] = lam
        yield p


# Faixa foco do projeto (D26): solos usuais em taludes de corte e aterro.
FOCO = {"c": (5.0, 30.0), "phi": (25.0, 35.0), "H": (2.0, 20.0), "gamma": (16.0, 21.0)}
LAMBDA_FOCO = (0.017, 2.01)   # faixa de λ que a caixa FOCO cobre (H = 20 m dá o mínimo, H = 2 m o máximo)


def faixa(p):
    """'foco' se o caso está na faixa usual (D26); 'referencia' para c' = 0; 'estendida' fora dela.
    Na camada B (H, γ e φ' fixos) o critério é o λ, que é o que define o FS adimensional."""
    if len(p["materiais"]) != 1:
        return p.get("faixa", "foco")
    m = next(iter(p["materiais"].values()))
    if m["c"] == 0:
        return "referencia"
    if "faixa" in p:
        return p["faixa"]
    lam = p.get("lambda")
    if lam is not None and p.get("H") == 10.0 and m["phi"] == 30.0:
        return "foco" if LAMBDA_FOCO[0] <= lam <= LAMBDA_FOCO[1] + 1e-9 else "estendida"
    dentro = all(FOCO[k][0] <= v <= FOCO[k][1] for k, v in
                 (("c", m["c"]), ("phi", m["phi"]), ("H", p["H"]), ("gamma", m["gamma"])))
    return "foco" if dentro else "estendida"


def gerar_B_sobol(n, semente=1, frac_estendida=0.2):
    """Amostra Sobol no espaço dimensional (D26).
    80 % na faixa foco: c' 5-30 kPa, φ' 25-35°, H 2-20 m (log-uniforme), γ 16-21 kN/m³, β 15-75°.
    20 % na faixa estendida, para testar a redução adimensional fora dela: H 2-40 m, φ' 15-45°,
    c' 0-50 kPa, com λ <= 2 (sorteios com λ > 2 são descartados)."""
    from scipy.stats import qmc
    n_ext = int(round(n * frac_estendida))
    foco = qmc.Sobol(d=6, scramble=True, seed=semente).random(n - n_ext)
    for u in foco:
        H = 2.0 * 10.0 ** u[0]             # log-uniforme de 2 a 20 m
        b = 15.0 + 60.0 * u[1]
        g = 16.0 + 5.0 * u[2]
        f = 25.0 + 10.0 * u[3]
        c = 5.0 + 25.0 * u[4]
        na = NA_REL[min(int(u[5] * 4), 3)]
        p = caso_homogeneo(round(H, 3), round(b, 3), round(g, 3), round(c, 3), round(f, 3), na)
        p["lambda"] = round(c / (g * H * math.tan(math.radians(f))), 5)
        p["faixa"] = "foco"
        yield p
    ext = qmc.Sobol(d=6, scramble=True, seed=semente + 100).random(4 * n_ext)
    feitos = 0
    for u in ext:
        if feitos >= n_ext:
            break
        H = 2.0 * 20.0 ** u[0]              # log-uniforme de 2 a 40 m
        b = 15.0 + 60.0 * u[1]
        g = 15.0 + 6.0 * u[2]
        f = 15.0 + 30.0 * u[3]
        c = 50.0 * u[4] ** 2               # mais casos com c baixo
        lam = c / (g * H * math.tan(math.radians(f)))
        if lam > 2.0:
            continue
        na = NA_REL[min(int(u[5] * 4), 3)]
        p = caso_homogeneo(round(H, 3), round(b, 3), round(g, 3), round(c, 3), round(f, 3), na)
        p["lambda"] = round(lam, 5)
        p["faixa"] = "estendida"
        feitos += 1
        yield p


def gerar_C(n, semente=2):
    """Multicamadas por Latin Hypercube: 2 ou 3 camadas, camada fraca delgada opcional."""
    from scipy.stats import qmc
    s = qmc.LatinHypercube(d=10, seed=semente).random(n)
    for u in s:
        H = round(2.0 * 10.0 ** u[0], 3)             # faixa foco (D26): 2 a 20 m, log-uniforme
        b = round(20.0 + 50.0 * u[1], 3)
        na = NA_REL[min(int(u[2] * 4), 3)]
        tipo = ["forte_sobre_fraco", "fraco_sobre_forte", "camada_fraca", "tropical"][min(int(u[3] * 4), 3)]
        g = round(16.0 + 4.0 * u[4], 3)
        f1 = round(25.0 + 10.0 * u[5], 3)            # camada forte na faixa foco: 25 a 35°
        c1 = round(5.0 + 25.0 * u[6], 3)
        razao = round(0.3 + 0.6 * u[7], 3)          # resistência da camada fraca / camada forte
        z = round((0.15 + 0.8 * u[8]) * H, 3)        # profundidade da interface ou da camada fraca abaixo da crista
        t = round(max(0.05 * H, 0.3) + 0.15 * H * u[9], 3)
        forte = material("forte", g, c1, f1)
        fraco = material("fraco", g, round(c1 * razao, 3), round(math.degrees(math.atan(math.tan(math.radians(f1)) * razao)), 3))
        topo_rel = lambda zz: round(H - zz, 3)       # cota relativa ao pé
        if tipo == "forte_sobre_fraco":
            cam = [{"material": "forte", "topo": None}, {"material": "fraco", "topo": topo_rel(z)}]
            mats = {"forte": forte, "fraco": fraco}
        elif tipo == "fraco_sobre_forte":
            cam = [{"material": "fraco", "topo": None}, {"material": "forte", "topo": topo_rel(z)}]
            mats = {"forte": forte, "fraco": fraco}
        elif tipo == "camada_fraca":
            z2 = min(z + t, H + 0.5 * H)
            cam = [{"material": "forte", "topo": None}, {"material": "fraco", "topo": topo_rel(z)},
                   {"material": "forte_base", "topo": topo_rel(z2)}]
            mats = {"forte": forte, "fraco": fraco, "forte_base": dict(forte, nome="forte_base")}
        else:  # tropical: residual maduro / saprolito / alteração de rocha
            res = material("residual", g, round(5 + 15 * u[6], 3), round(26 + 6 * u[5], 3))
            sap = material("saprolito", g + 1.0, round(10 + 20 * u[7], 3), round(30 + 8 * u[5], 3))
            roc = material("alteracao", g + 2.0, round(40 + 60 * u[9], 3), round(36 + 6 * u[8], 3))
            z2 = min(z + max(0.3 * H, 2.0), 1.4 * H)
            cam = [{"material": "residual", "topo": None}, {"material": "saprolito", "topo": topo_rel(min(z, 0.6 * H))},
                   {"material": "alteracao", "topo": topo_rel(z2)}]
            mats = {"residual": res, "saprolito": sap, "alteracao": roc}
        # a interface precisa ficar abaixo da crista e acima da base rígida (D = 1,5 H)
        cam = [c for i, c in enumerate(cam) if i == 0 or -1.5 * H + 0.2 < c["topo"] < H - 0.2]
        usados = {c["material"] for c in cam}
        yield {"H": H, "beta": b, "camadas": cam, "materiais": {k: v for k, v in mats.items() if k in usados},
               "na": None if na is None else {"hw": round(na * H, 4), "hw_rel": na}, "tipo": tipo}


def gerar_M():
    """Teste de malha e de tamanho do modelo (só PLAXIS, ψ = 0), sobre 24 taludes da camada B (D27).
    β 30, 45, 60, 65, 70, 75° × λ 0,05; 0,2; 0,65; 2 (seco), cada um com malha 0,025 e 0,015
    (a camada B usa 0,035) e, para β ≥ 60°, com o modelo maior: D = 3H, Lp = 3H, Lc = 4H."""
    H, g, f = 10.0, 18.0, 30.0
    for b in (30.0, 45.0, 60.0, 65.0, 70.0, 75.0):
        for lam in (0.05, 0.2, 0.65, 2.0):
            c = lam * g * H * math.tan(math.radians(f))
            base = caso_homogeneo(H, b, g, c, f, None)
            base["lambda"] = lam
            for malha in (0.025, 0.015):
                yield dict(base, malha=malha, teste="malha")
            if b >= 60.0:
                yield dict(base, D=3.0 * H, Lp=3.0 * H, Lc=4.0 * H, teste="dominio")


def gerar_T():
    """Teste da tração na crista (D28), sobre 15 taludes secos da camada B:
    β 45, 60, 65, 70, 75° × λ 0,2; 0,65; 2 (H = 10 m, φ' = 30°).
    - PLAXIS (ψ = 0 e ψ = φ', D29) com o corte de tração do Mohr-Coulomb desligado;
    - Slide com trinca de tração seca na crista, profundidade de Rankine z = 2c'/γ · tan(45° + φ'/2),
      limitada a H/2."""
    H, g, f = 10.0, 18.0, 30.0
    for b in (45.0, 60.0, 65.0, 70.0, 75.0):
        for lam in (0.2, 0.65, 2.0):
            c = lam * g * H * math.tan(math.radians(f))
            base = caso_homogeneo(H, b, g, c, f, None)
            base["lambda"] = lam
            px = json.loads(json.dumps(base))
            for m in px["materiais"].values():
                m["corte_tracao"] = False
            px["teste"] = "sem_corte_tracao"
            yield px, "plaxis2d"
            z = min(2.0 * c / g * math.tan(math.radians(45.0 + f / 2.0)), 0.5 * H)
            sl = dict(base, trinca={"z": round(z, 3), "tipo": "dry"}, teste="trinca")
            yield sl, "slide2"


def gerar_G():
    """Exemplos 1 e 2 de Griffiths e Lane (1999): talude 2:1 (H:V), φ' = 20°, c'/(γH) = 0,05, seco, com E = 10⁵ kPa
    e ν = 0,3. Exemplo 1: sem fundação (a base rígida passa no pé). Exemplo 2: fundação de 0,5H. O FS não depende
    de H nem de γ para c'/(γH) fixo: usa H = 10 m, γ = 20 kN/m³ e c' = 10 kPa. Devolve [(params, softwares)]."""
    H, g, c, f = 10.0, 20.0, 10.0, 20.0
    for nome, D, Lp in (("griffiths_lane_1", 0.0, 0.0), ("griffiths_lane_2", 0.5 * H, 2.0 * H)):
        p = caso_homogeneo(H, round(math.degrees(math.atan(0.5)), 6), g, c, f, None)
        p["materiais"]["solo"].update(E=1.0e5, nu=0.3)
        p.update(D=D, Lp=Lp, Lc=2.5 * H, exemplo=nome)
        yield dict(p, teste="exemplo"), ["plaxis2d", "slide2"]
        z = round(min(2.0 * c / g * math.tan(math.radians(45.0 + f / 2.0)), 0.5 * H), 3)
        yield dict(p, trinca={"z": z, "tipo": "dry"}, teste="trinca"), ["slide2"]


def gerar_CP():
    """Piloto multicamadas (D41): 40 taludes + 4 homogêneos de controle. H = 10 m, solo forte com c' = 15 kPa,
    φ' = 30°; solo fraco com c' e tan φ' multiplicados por r. Devolve [(params, software, variantes)]: PLAXIS com
    ψ = 0 e ψ = φ'; Slide circular e não circular (um método por busca), sem trinca e com trinca seca de
    Rankine do solo do topo (no máximo H/2 e até a primeira interface)."""
    H = 10.0
    forte = material("forte", 18.0, 15.0, 30.0)

    def fraco(r):
        return material("fraco", 18.0, 15.0 * r, math.degrees(math.atan(r * math.tan(math.radians(30.0)))))
    base = dict(forte, nome="forte_base")
    perfis = []   # (tipo, z da interface abaixo da crista / H)
    for z in (0.5, 0.95, 1.2):
        perfis.append(("camada_fraca", z))
    for z in (0.5, 0.95):
        perfis.append(("forte_sobre_fraco", z))
        perfis.append(("fraco_sobre_forte", z))
    casos = []

    def montar(tipo, z, r, b, na):
        fr, topo = fraco(r), round(H * (1.0 - z), 3)
        if tipo == "camada_fraca":
            cam = [("forte", None), ("fraco", topo), ("forte_base", round(topo - 0.1 * H, 3))]
            mats = {"forte": forte, "fraco": fr, "forte_base": base}
        elif tipo == "forte_sobre_fraco":
            cam, mats = [("forte", None), ("fraco", topo)], {"forte": forte, "fraco": fr}
        else:
            cam, mats = [("fraco", None), ("forte", topo)], {"fraco": fr, "forte": forte}
        return {"H": H, "beta": b, "camadas": [{"material": m, "topo": t} for m, t in cam], "materiais": mats,
                "na": None if na is None else {"hw": na * H, "hw_rel": na}, "tipo": tipo, "z_rel": z, "razao": r}
    for tipo, z in perfis:
        for r in (0.3, 0.6):
            for b in (30.0, 50.0):
                casos.append(montar(tipo, z, r, b, None))
        casos.append(montar(tipo, z, 0.3, 30.0, 0.5))
    for b, na in ((30.0, None), (30.0, 0.5), (45.0, None), (45.0, 0.5), (60.0, None)):   # perfil tropical
        mats = {"residual": material("residual", 17.0, 10.0, 28.0), "saprolito": material("saprolito", 18.0, 20.0, 33.0),
                "alteracao": material("alteracao", 20.0, 60.0, 38.0)}
        casos.append({"H": H, "beta": b, "camadas": [{"material": "residual", "topo": None}, {"material": "saprolito", "topo": 6.0},
                                                     {"material": "alteracao", "topo": 1.5}],
                      "materiais": mats, "na": None if na is None else {"hw": na * H, "hw_rel": na}, "tipo": "tropical"})
    for b, c in ((20.0, 67.55), (45.0, 20.785)):   # controle: homogêneos em que a não circular falhava com NA
        for na in (0.5, 1.0):
            casos.append(dict(caso_homogeneo(H, b, 18.0, c, 30.0, na), tipo="controle"))
    for p in casos:
        p = dict(p, slide_gsat=True, teste="piloto")
        yield p, "plaxis2d", ["psi0", "psiphi"]
        yield p, "slide2", ["cm_circ", "cm_nc_spencer", "cm_nc_gle"]
        m = p["materiais"][p["camadas"][0]["material"]]
        z = min(2.0 * m["c"] / m["gamma"] * math.tan(math.radians(45.0 + m["phi"] / 2.0)), 0.5 * H)
        if len(p["camadas"]) > 1:
            z = min(z, H - p["camadas"][1]["topo"])
        yield (dict(p, trinca={"z": round(z, 3), "tipo": "dry"}, teste="piloto_trinca"), "slide2",
               ["cm_circ", "cm_nc_spencer", "cm_nc_gle", "cm_nc_sa"])


def gerar_CB(n=1024, semente=3):
    """Banco multicamadas do Artigo 3 (D44), por sequência de Sobol: qualquer começo da fila já cobre o espaço todo.
    Tipos: camada fraca delgada (40 %), forte sobre fraco (25 %), fraco sobre forte (20 %), perfil tropical (15 %).
    Devolve [(params, software, variantes)]. Slide: sem trinca, com trinca seca de Rankine do solo do topo (no máximo
    H/2 e até a primeira interface) e com metade dessa profundidade."""
    from scipy.stats import qmc
    for u in qmc.Sobol(d=11, scramble=True, seed=semente).random(n):
        H = round(2.0 * 10.0 ** u[0], 3)             # 2 a 20 m, log-uniforme
        b = round(20.0 + 50.0 * u[1], 3)
        na = NA_REL[min(int(u[2] * 4), 3)]
        tipo = ("camada_fraca" if u[3] < 0.40 else "forte_sobre_fraco" if u[3] < 0.65 else
                "fraco_sobre_forte" if u[3] < 0.85 else "tropical")
        g, f1, c1 = round(16.0 + 4.0 * u[4], 3), round(25.0 + 10.0 * u[5], 3), round(5.0 + 25.0 * u[6], 3)
        r = round(0.3 + 0.6 * u[7], 3)               # resistência da camada fraca / camada forte
        z = round((0.2 + (1.1 if tipo == "camada_fraca" else 0.9) * u[8]) * H, 3)   # topo da camada abaixo da crista
        esp = round((0.05 + 0.15 * u[9]) * H, 3)     # espessura da camada fraca delgada
        forte = material("forte", g, c1, f1)
        fraco = material("fraco", g, round(c1 * r, 3), round(math.degrees(math.atan(math.tan(math.radians(f1)) * r)), 3))
        extra = {"z_rel": round(z / H, 4), "razao": r}
        if tipo == "camada_fraca":
            cam = [("forte", None), ("fraco", round(H - z, 3)), ("forte_base", round(H - z - esp, 3))]
            mats = {"forte": forte, "fraco": fraco, "forte_base": dict(forte, nome="forte_base")}
            extra["esp_rel"] = round(esp / H, 4)
        elif tipo == "forte_sobre_fraco":
            cam, mats = [("forte", None), ("fraco", round(H - z, 3))], {"forte": forte, "fraco": fraco}
        elif tipo == "fraco_sobre_forte":
            cam, mats = [("fraco", None), ("forte", round(H - z, 3))], {"fraco": fraco, "forte": forte}
        else:                                        # residual / saprolito / alteração de rocha
            z1 = round((0.2 + 0.4 * u[8]) * H, 3)
            z2 = round(z1 + (0.3 + 0.4 * u[9]) * H, 3)
            mats = {"residual": material("residual", g, round(5 + 15 * u[6], 3), round(26 + 6 * u[5], 3)),
                    "saprolito": material("saprolito", g + 1.0, round(10 + 20 * u[7], 3), round(30 + 8 * u[5], 3)),
                    "alteracao": material("alteracao", g + 2.0, round(40 + 60 * u[10], 3), round(36 + 6 * u[10], 3))}
            cam = [("residual", None), ("saprolito", round(H - z1, 3)), ("alteracao", round(H - z2, 3))]
            extra = {"z_rel": round(z1 / H, 4), "z2_rel": round(z2 / H, 4)}
        p = {"H": H, "beta": b, "camadas": [{"material": m, "topo": t} for m, t in cam], "materiais": mats,
             "na": None if na is None else {"hw": round(na * H, 4), "hw_rel": na}, "tipo": tipo, "slide_gsat": True,
             "teste": "banco", **extra}
        yield p, "plaxis2d", ["psi0", "psiphi"]
        yield p, "slide2", ["cm_circ", "cm_nc_spencer", "cm_nc_gle"]
        m = mats[cam[0][0]]
        zt = min(2.0 * m["c"] / m["gamma"] * math.tan(math.radians(45.0 + m["phi"] / 2.0)), 0.5 * H, H - cam[1][1])
        yield (dict(p, trinca={"z": round(zt, 3), "tipo": "dry"}, teste="banco_trinca"), "slide2",
               ["cm_circ", "cm_nc_spencer", "cm_nc_gle"])
        yield (dict(p, trinca={"z": round(0.5 * zt, 3), "tipo": "dry"}, teste="banco_meia_trinca"), "slide2",
               ["cm_circ", "cm_nc_spencer"])


def gerar_N():
    """Piloto para os taludes com NA (D33), 45 taludes: β 45, 60, 65, 70, 75° × λ 0,2; 0,65; 2 ×
    seco, hw/H 0,5 e 1. Devolve (caso, software, variantes):
    - Slide com gamma_sat abaixo do NA (igual ao PLAXIS), busca não circular com um método por vez;
    - Slide com trinca de tração na crista: seca em todos e cheia de água com NA na crista (as duas
      limitam o caso real, porque o NA perto da crista está abaixo do topo);
    - PLAXIS sem corte de tração nos taludes com NA (os secos estão na camada T)."""
    H, g, f = 10.0, 18.0, 30.0
    for hw in (None, 0.5, 1.0):
        for b in (45.0, 60.0, 65.0, 70.0, 75.0):
            for lam in (0.2, 0.65, 2.0):
                c = lam * g * H * math.tan(math.radians(f))
                base = caso_homogeneo(H, b, g, c, f, hw)
                base["lambda"] = lam
                sl = dict(base, slide_gsat=True)
                yield dict(sl, teste="busca_nc"), "slide2", ["circular", "nc_spencer", "nc_gle", "nc_sa_spencer"]
                z = round(min(2.0 * c / g * math.tan(math.radians(45.0 + f / 2.0)), 0.5 * H), 3)
                for tipo in (("dry", "filled") if hw == 1.0 else ("dry",)):
                    yield (dict(sl, trinca={"z": z, "tipo": tipo}, teste="trinca"), "slide2",
                           ["circular", "nc_spencer"])
                if hw is not None:
                    px = json.loads(json.dumps(base))
                    for m in px["materiais"].values():
                        m["corte_tracao"] = False
                    yield dict(px, teste="sem_corte_tracao"), "plaxis2d", ["psi0"]


def gerar_BE(con):
    """Equilíbrio limite final das camadas B e B-sobol (D34), só busca circular, c' > 0:
    - taludes com NA: refeitos com gamma_sat abaixo do NA (o Slide usava gamma em todo o talude);
    - todos: com trinca de tração seca na crista (Rankine, limitada a H/2)."""
    for (txt,) in con.execute("SELECT params FROM casos WHERE camada IN ('B', 'B-sobol') ORDER BY camada, id").fetchall():
        p = json.loads(txt)
        if sem_coesao(p):
            continue
        m = next(iter(p["materiais"].values()))
        base = dict(p, base=id_caso(p))
        if p["na"]:
            base["slide_gsat"] = True
            yield dict(base, teste="gsat")
        z = round(min(2.0 * m["c"] / m["gamma"] * math.tan(math.radians(45.0 + m["phi"] / 2.0)), 0.5 * p["H"]), 3)
        if z >= 0.1:
            yield dict(base, trinca={"z": z, "tipo": "dry"}, teste="trinca")


def fora_da_curva(con, tol=0.04):
    """Execuções do PLAXIS na camada B que fogem mais de ``tol`` da tendência em β (D34): para cada β, a
    mediana dos vizinhos a até 3°, corrigida pela reta ajustada neles. Devolve [(params, variante, desvio)]."""
    import numpy as np
    series = {}
    for txt, var, fs in con.execute(
            "SELECT c.params, e.variante, CAST(json_extract(e.resultado, '$.FS') AS REAL) FROM execucoes e "
            "JOIN casos c ON c.id = e.caso_id WHERE c.camada = 'B' AND e.software = 'plaxis2d' AND e.status = 'ok'"):
        p = json.loads(txt)
        series.setdefault((p["na"]["hw_rel"] if p["na"] else -1, p["lambda"], var), {})[p["beta"]] = (fs, p)
    fora = []
    for (_, _, var), s in series.items():
        for b, (fs, p) in s.items():
            viz = [x for x in s if 0 < abs(x - b) <= 3]
            if len(viz) < 4:
                continue
            a = np.polyfit(viz, [s[x][0] for x in viz], 1)[0]
            ref = float(np.median([s[x][0] - a * (x - b) for x in viz]))
            if abs(fs / ref - 1) > tol:
                fora.append((p, var, fs / ref - 1))
    return fora


def gerar_BP(con):
    """Refaz no PLAXIS os pontos fora da curva da camada B com mais passos e sem o incremento maior de Msf."""
    for p, var, _ in fora_da_curva(con):
        yield dict(p, base=id_caso(p), max_passos=1000, teste="foracurva"), var


def gerar_S():
    """Sensibilidade a E e nu (só PLAXIS): 8 taludes-base x E (10, 30, 100 MPa) x nu (0,25; 0,30; 0,35).
    Mostra que o FS por redução de resistência quase não depende da rigidez."""
    bases = [(10.0, b, c, f, na) for b in (30.0, 60.0) for c, f in ((5.0, 25.0), (20.0, 35.0)) for na in (None, 0.5)]
    for H, b, c, f, na in bases:
        for E in (10000.0, 30000.0, 100000.0):
            for nu in (0.25, 0.30, 0.35):
                p = caso_homogeneo(H, b, 18.0, c, f, na)
                p["materiais"]["solo"].update(E=E, nu=nu)
                p["sensibilidade"] = {"E": E, "nu": nu}
                yield p


def gerar_piloto():
    """50 casos espalhados: extremos de beta, c, phi, NA e algumas multicamadas."""
    lista = []
    for b in (15.0, 30.0, 45.0, 60.0, 75.0):
        for c, f in ((0.0, 35.0), (5.0, 25.0), (10.0, 30.0), (30.0, 20.0)):
            for na in (None, 0.5):
                lista.append(caso_homogeneo(10.0, b, 18.0, c, f, na))
    lista += list(gerar_C(10, semente=99))
    return lista


def resumo(con):
    print("casos por camada:")
    for cam, n in con.execute("SELECT camada, COUNT(*) FROM casos GROUP BY camada"):
        print(f"  {cam:10s} {n:8d}")
    print("execuções:")
    for sw, st, n, t in con.execute("SELECT software, status, COUNT(*), AVG(duracao) FROM execucoes GROUP BY software, status"):
        print(f"  {sw:9s} {st:9s} {n:8d}" + (f"   média {t:6.1f} s" if t else ""))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("acao", choices=["criar", "gerar", "resumo", "resetar", "refazer"])
    ap.add_argument("banco")
    ap.add_argument("camada", nargs="?")
    ap.add_argument("extra", nargs="*")
    ap.add_argument("--n", type=int, default=1280)
    a = ap.parse_args(argv)
    con = conectar(a.banco)
    if a.acao == "resetar":   # erros de um software voltam para a fila (camada = nome do software)
        n = con.execute("UPDATE execucoes SET status='pendente', tentativas=0, erro=NULL "
                        "WHERE software=? AND status='erro'", (a.camada,)).rowcount
        con.commit()
        print(f"{n} execuções de {a.camada} voltaram para a fila")
    if a.acao == "refazer":   # refazer <camada> <software> [variante | fs0 | semcampo | semsuperficie]
        sw = a.extra[0]
        filtro = a.extra[1] if len(a.extra) > 1 else None
        sql = ("UPDATE execucoes SET status='pendente', tentativas=0, erro=NULL WHERE software=? AND "
               "caso_id IN (SELECT id FROM casos WHERE camada=?)")
        args = [sw, a.camada]
        if filtro == "semcampo":   # PLAXIS já calculado, mas sem o campo de deformação do Output
            sql += " AND status='ok' AND json_extract(resultado, '$.campo') IS NULL"
        elif filtro == "semsuperficie":   # Slide devolveu FS = -1000 (nenhuma superfície válida)
            sql += " AND status='ok' AND resultado LIKE '%-1000.0%'"
        elif filtro == "fs0":
            sql += " AND (status!='ok' OR CAST(json_extract(resultado, '$.FS') AS REAL) <= 1e-6)"
        elif filtro:
            sql += " AND variante=?"
            args.append(filtro)
        n = con.execute(sql, args).rowcount
        con.commit()
        print(f"{n} execuções de {sw} ({a.camada}, {filtro or 'todas'}) voltaram para a fila")
    if a.acao == "gerar":
        if a.camada == "A":
            n = inserir(con, "A", gerar_A(), ["slide2"], prioridade=300, filtro=filtro_A)
        elif a.camada == "B":
            n = inserir(con, "B", gerar_B(), ["plaxis2d", "slide2"], prioridade=200)
        elif a.camada == "BE":
            n = inserir(con, "BE", gerar_BE(con), ["slide2"], prioridade=100, variantes=["circular"])
        elif a.camada == "BP":
            n = 0
            for p, var in list(gerar_BP(con)):
                n += inserir(con, "BP", [p], ["plaxis2d"], prioridade=100, variantes=[var])
        elif a.camada == "N":   # piloto dos taludes com NA: cada caso com o seu programa e variantes
            n = 0
            for p, sw, vs in gerar_N():
                n += inserir(con, "N", [p], [sw], prioridade=50, variantes=vs)
        elif a.camada == "G":   # exemplos publicados (D40)
            n = 0
            for p, sws in gerar_G():
                for sw in sws:
                    n += inserir(con, "G", [p], [sw], prioridade=20,
                                 variantes=["circular"] if sw == "slide2" else ["psi0", "psiphi"])
        elif a.camada == "CB":   # banco multicamadas do Artigo 3 (D44)
            n = 0
            for p, sw, vs in gerar_CB():
                n += inserir(con, "CB", [p], [sw], prioridade=300, variantes=vs)
        elif a.camada == "CP":   # piloto multicamadas (D41); Simulated Annealing por último (minutos por caso)
            n = 0
            for p, sw, vs in gerar_CP():
                for v in vs:
                    n += inserir(con, "CP", [p], [sw], prioridade=60 if v == "cm_nc_sa" else 40, variantes=[v])
        elif a.camada == "T":   # tração na crista: cada caso só no seu programa
            lista = list(gerar_T())
            px = [p for p, sw in lista if sw == "plaxis2d"]
            sl = [p for p, sw in lista if sw == "slide2"]
            # ψ = 0 e ψ = φ' (D29: quanto da diferença restante vem da lei de fluxo)
            n = inserir(con, "T", px, ["plaxis2d"], prioridade=50)
            n += inserir(con, "T", sl, ["slide2"], prioridade=50)
        elif a.camada == "M":   # teste de malha e de domínio: só PLAXIS, ψ = 0, antes de tudo na fila
            n = inserir(con, "M", gerar_M(), ["plaxis2d"], prioridade=50,
                        filtro=lambda cid, sw, var: var == "psi0")
        elif a.camada == "B-sobol":
            n = inserir(con, "B-sobol", gerar_B_sobol(a.n), ["plaxis2d", "slide2"], prioridade=250)
        elif a.camada == "C":
            n = inserir(con, "C", gerar_C(a.n), ["plaxis2d", "slide2"], prioridade=400)
        elif a.camada == "S":
            n = inserir(con, "S", gerar_S(), ["plaxis2d"], prioridade=150)
        elif a.camada == "piloto":
            n = inserir(con, "piloto", gerar_piloto(), ["plaxis2d", "slide2"], prioridade=10)
        else:
            sys.exit("camada: A, B, B-sobol, C, S ou piloto")
        print(f"{n} casos novos em {a.camada}")
    resumo(con)


if __name__ == "__main__":
    main()
