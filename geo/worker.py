"""Worker: roda a fila de um software até acabar ou até aparecer o arquivo PARAR_<software>.txt.

    python -m geo.worker config.json plaxis2d
    python -m geo.worker config.json slide2

- Retomável: execuções que ficaram 'rodando' (queda, reinício) voltam para 'pendente' na partida.
- Cada execução tem até 2 tentativas; o erro fica gravado e o lote segue.
- status_<software>.json é atualizado a cada caso: feitos, erros, ritmo, previsão de término.
- Para parar com segurança: crie PARAR_<software>.txt na pasta do config (termina o caso atual).
"""
from __future__ import annotations

import json
import os
import platform
import sys
import time
import traceback
from datetime import datetime, timedelta

from . import casos as K

VERSAO = "0.1"
ABREV = {"ordinary/fellenius": "Fel", "bishop simplified": "Bis", "janbu simplified": "JanS",
         "janbu corrected": "JanC", "spencer": "Spe", "corp of eng#1": "CE1", "corp of eng#2": "CE2",
         "lowe-karafiath": "LK", "gle/morgenstern-price": "MP"}
MAX_TENTATIVAS = 2


def agora():
    return datetime.now().isoformat(timespec="seconds")


def pegar(con, software):
    con.execute("BEGIN IMMEDIATE")
    row = con.execute("SELECT e.id, e.caso_id, e.variante, c.params FROM execucoes e JOIN casos c ON c.id = e.caso_id "
                      "WHERE e.software = ? AND e.status = 'pendente' AND e.tentativas < ? "
                      "ORDER BY e.prioridade, e.id LIMIT 1", (software, MAX_TENTATIVAS)).fetchone()
    if row:
        con.execute("UPDATE execucoes SET status='rodando', tentativas=tentativas+1, inicio=?, maquina=? WHERE id=?",
                    (agora(), platform.node(), row[0]))
    con.execute("COMMIT")
    return row


def gravar(con, eid, status, resultado=None, erro=None, duracao=None):
    con.execute("UPDATE execucoes SET status=?, resultado=?, erro=?, fim=?, duracao=?, versao=? WHERE id=?",
                (status, json.dumps(resultado) if resultado is not None else None, erro, agora(), duracao,
                 VERSAO, eid))
    con.commit()


def status(con, software, caminho, extra):
    q = dict(con.execute("SELECT status, COUNT(*) FROM execucoes WHERE software=? GROUP BY status", (software,)))
    media = con.execute("SELECT AVG(duracao) FROM (SELECT duracao FROM execucoes WHERE software=? AND status='ok' "
                        "ORDER BY fim DESC LIMIT 50)", (software,)).fetchone()[0]
    pend = q.get("pendente", 0)
    eta = (datetime.now() + timedelta(seconds=pend * media)).isoformat(timespec="minutes") if media else None
    dados = {"software": software, "atualizado": agora(), "contagem": q, "media_s_ultimos_50": media,
             "previsao_termino": eta, **extra}
    # No Windows, os.replace falha (WinError 5) se outro programa estiver lendo o status nesse instante.
    # O status é só informativo: tenta por 2 s e segue; nunca derruba o lote (D35).
    tmp = caminho + ".tmp"
    for _ in range(10):
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(dados, f, indent=1, ensure_ascii=False)
            os.replace(tmp, caminho)
            return
        except OSError:
            time.sleep(0.2)


def sem_servidor(tb):
    """True quando a falha é o servidor do PLAXIS recusando a conexão (fechado ou reabrindo)."""
    return "10061" in tb or "NewConnectionError" in tb or "ConnectionRefusedError" in tb


def lambda_cphi(p):
    """λ = c' / (γ H tan φ') de um talude homogêneo; None para multicamadas."""
    import math
    if len(p["materiais"]) != 1:
        return None
    m = next(iter(p["materiais"].values()))
    t = math.tan(math.radians(m["phi"]))
    return p.get("lambda", m["c"] / (m["gamma"] * p["H"] * t) if t > 0 else None)


def msf_para(cfg_plaxis, p):
    """Incremento inicial de Msf maior para taludes muito resistentes (FS de 8 a 11)."""
    if "max_passos" in p:   # camada BP: incremento padrão, com mais passos
        return None
    regra = cfg_plaxis.get("msf_alto", {"lambda_min": 1.0, "incremento": 0.5})
    lam = lambda_cphi(p)
    if regra and lam is not None and lam >= regra["lambda_min"]:
        return regra["incremento"]
    return None


def quer_campo(regra, p):
    """Extrair o campo de deformação do Output custa ~95 s a mais por caso.
    regra: true (todos), false (nenhum) ou "beta5" (só inclinações múltiplas de 5 graus)."""
    if regra is True or regra is False:
        return regra
    if regra == "beta5":
        return abs(p["beta"] / 5 - round(p["beta"] / 5)) < 1e-9
    return False


def abrir_motor(cfg, software, base):
    if software == "plaxis2d":
        from .plaxis2d import Plaxis2D
        c = cfg["plaxis"]
        senha = c.get("senha") or open(os.path.join(base, c["senha_arquivo"]), encoding="utf-8").read().strip()
        return Plaxis2D(c.get("porta", 10000), senha, host=c.get("host", "localhost"), malha=c.get("malha", 0.035),
                        max_passos=c.get("max_passos", 200), porta_output=c.get("porta_output"),
                        com_campo=False, salvar_projeto=c.get("salvar_projeto", False))
    from .slide2 import Slide2
    c = cfg["slide2"]
    raiz = os.path.join(base, c.get("raiz", os.path.join("vendor", "slide2-automacao")))  # relativo à pasta
    return Slide2(raiz, c["aslide"], timeout=c.get("timeout", 300))


def trava_unica(caminho):
    """Impede dois workers do mesmo programa ao mesmo tempo (o PLAXIS tem um servidor só).
    Devolve o arquivo aberto (manter vivo) ou None se outro worker já tem a trava."""
    f = open(caminho, "a+")
    try:
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return None
    return f


def main(argv=None):
    argv = argv or sys.argv[1:]
    cfg_path, software = argv[0], argv[1]
    max_casos = int(argv[2]) if len(argv) > 2 else None
    base = os.path.dirname(os.path.abspath(cfg_path))
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    banco = os.path.join(base, cfg.get("banco", "banco.sqlite"))
    saida = os.path.join(base, cfg.get("saida", "resultados"))
    parar = os.path.join(base, f"PARAR_{software}.txt")
    st_path = os.path.join(base, f"status_{software}.json")
    log_path = os.path.join(base, f"log_{software}.txt")
    trava = trava_unica(os.path.join(base, f".trava_{software}"))
    if trava is None:
        print(f"já existe um worker de {software} rodando; este não foi iniciado")
        return
    con = K.conectar(banco)
    con.isolation_level = None
    n = con.execute("UPDATE execucoes SET status='pendente' WHERE software=? AND status='rodando'", (software,)).rowcount
    log = open(log_path, "a", encoding="utf-8", buffering=1)
    log.write(f"\n=== {agora()} worker {software} v{VERSAO} pid {os.getpid()}; {n} execuções retomadas\n")
    if software == "plaxis2d":   # taludes muito resistentes (λ alto) vão para o fim da fila
        lam_min = cfg.get("plaxis", {}).get("msf_alto", {"lambda_min": 1.0}).get("lambda_min", 1.0)
        k = con.execute("""UPDATE execucoes SET prioridade = 260 WHERE software = 'plaxis2d' AND status = 'pendente'
                             AND prioridade < 260 AND caso_id IN (SELECT id FROM casos
                             WHERE CAST(json_extract(params, '$.lambda') AS REAL) >= ?)""", (lam_min,)).rowcount
        if k:
            log.write(f"{agora()} {k} execuções com λ >= {lam_min} passaram para o fim da fila\n")
    if software == "slide2":   # resultados antigos: tira Fellenius e Bishop da busca não circular
        k = con.execute("""UPDATE execucoes SET resultado = json_remove(resultado,
                             '$.metodos."ordinary/fellenius"', '$.metodos."bishop simplified"')
                           WHERE software = 'slide2' AND variante = 'naocircular' AND status = 'ok'
                             AND (json_extract(resultado, '$.metodos."ordinary/fellenius".FS') IS NOT NULL
                               OR json_extract(resultado, '$.metodos."bishop simplified".FS') IS NOT NULL)""").rowcount
        if k:
            log.write(f"{agora()} {k} resultados não circulares sem Fellenius e Bishop\n")

    vigia = None
    if software == "plaxis2d":   # fecha a janela "Failed to load project in Output" (ver plaxis2d.vigia)
        try:
            from . import plaxis2d as _p  # noqa: F401 - põe vendor/plaxis2d-automacao no caminho
            from plaxis2d import Vigia
            vigia = Vigia(5.0, lambda m: log.write(f"{agora()} {m}\n")).iniciar()
        except Exception as e:  # noqa: BLE001
            log.write(f"{agora()} vigia não iniciou: {e}\n")
    motor, falhas_seguidas, feitos, erros, t_ini = None, 0, 0, 0, time.time()
    while not os.path.exists(parar) and (max_casos is None or feitos + erros < max_casos):
        if motor is None:
            try:
                motor = abrir_motor(cfg, software, base)
            except Exception as e:  # noqa: BLE001
                log.write(f"{agora()} não consegui abrir o {software}: {e}\n")
                status(con, software, st_path, {"estado": "sem conexão", "erro": str(e)[:300]})
                time.sleep(60)
                continue
        row = pegar(con, software)
        if not row:
            status(con, software, st_path, {"estado": "fila vazia", "feitos_nesta_sessao": feitos})
            log.write(f"{agora()} fila vazia\n")
            break
        eid, cid, var, params = row
        p = json.loads(params)
        kw = {}
        if software == "plaxis2d" and K.sem_coesao(p):
            gravar(con, eid, "pulado", erro="c' = 0: referência analítica (talude infinito), sem PLAXIS")
            log.write(f"{agora()} pulado {cid} {var} (c' = 0)\n")
            continue
        if software == "plaxis2d":
            kw["com_campo"] = quer_campo(cfg.get("plaxis", {}).get("campo", False), p)
            kw["msf_inc"] = msf_para(cfg.get("plaxis", {}), p)
        pasta = os.path.join(saida, software, cid[:2], f"{cid}_{var}")
        os.makedirs(pasta, exist_ok=True)
        status(con, software, st_path, {"estado": "rodando", "caso": cid, "variante": var, "feitos_nesta_sessao": feitos,
                                        "erros_nesta_sessao": erros})
        t0 = time.time()
        try:
            r = motor.rodar(p, var, pasta, **kw)
            gravar(con, eid, "ok", r, duracao=round(time.time() - t0, 2))
            feitos += 1
            falhas_seguidas = 0
            mets = r.get("metodos", {})
            if mets:   # Slide: um FS por método (o banco guarda também centro, raio e superfície)
                fs = " ".join(f"{ABREV.get(m, m)}={d['FS']:.3f}" for m, d in mets.items())
            else:
                fs = f"FS={r.get('FS'):.4f}"
            log.write(f"{agora()} ok   {cid} {var} {fs} ({time.time() - t0:.1f} s)\n")
        except Exception as e:  # noqa: BLE001
            tb = traceback.format_exc()
            if sem_servidor(tb):   # PLAXIS fechado ou reiniciando: não é erro do caso, não gasta tentativa
                con.execute("UPDATE execucoes SET status='pendente', tentativas=tentativas-1 WHERE id=?", (eid,))
                con.commit()
                log.write(f"{agora()} servidor fora do ar ({cid} {var} volta para a fila); esperando 60 s\n")
                status(con, software, st_path, {"estado": "sem conexão", "erro": str(e)[:300]})
                motor = None
                time.sleep(60)
                continue
            st = "pendente" if con.execute("SELECT tentativas FROM execucoes WHERE id=?", (eid,)).fetchone()[0] < MAX_TENTATIVAS else "erro"
            diag = {"log_api": getattr(motor, "log", None), "diag": getattr(motor, "diag", None)}
            gravar(con, eid, st, resultado=diag, erro=tb[-2000:], duracao=round(time.time() - t0, 2))
            erros += 1
            falhas_seguidas += 1
            log.write(f"{agora()} ERRO {cid} {var}: {e}\n")
            if falhas_seguidas >= 3:   # provavelmente a conexão caiu: reabre o motor
                log.write(f"{agora()} 3 falhas seguidas: reconectando em 30 s\n")
                motor = None
                time.sleep(30)
    status(con, software, st_path, {"estado": "parado", "feitos_nesta_sessao": feitos, "erros_nesta_sessao": erros,
                                    "horas": round((time.time() - t_ini) / 3600, 2)})
    log.write(f"{agora()} fim: {feitos} ok, {erros} erros\n")


if __name__ == "__main__":
    main()
