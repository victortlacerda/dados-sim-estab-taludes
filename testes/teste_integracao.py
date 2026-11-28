"""Teste ponta a ponta com PLAXIS falso e aslidew falso:  python testes/teste_integracao.py"""
import json, os, shutil, sqlite3, sys, tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI / "fakes"), str(AQUI.parent)]
from geo import casos as K, geometria as G, worker as W  # noqa: E402

S2 = Path(os.environ.get("SLIDE2_AUTOMACAO", "/home/claude/slide2-automacao"))
R01 = S2 / "docs" / "amostras_slide2" / "resultados" / "r01_grid_bishop_janbu.zip"


def test_geometria():
    p = K.caso_homogeneo(10, 45, 18, 10, 30, 0.5)
    regs = G.regioes(p)
    assert len(regs) == 1 and len(regs[0]["pts"]) == 6
    na = G.nivel_agua(p)
    assert na[0] == (0.0, 15.0) and abs(na[-1][1] - 20.0) < 1e-9
    for p in K.gerar_C(200, semente=5):
        rs = G.regioes(p)
        area = sum(__import__("shapely.geometry", fromlist=["Polygon"]).Polygon(r["pts"]).area for r in rs)
        ref = __import__("shapely.geometry", fromlist=["Polygon"]).Polygon(G.contorno(p)).area
        assert abs(area - ref) < 1e-6 * ref, p


def test_contagens():
    nA = sum(1 for _ in K.gerar_A())
    nB = sum(1 for _ in K.gerar_B())
    print(f"camada A: {nA} casos | camada B: {nB} casos")
    assert nA == 7 * 13 * 3 * 8 * 8 * 4 and nB == 61 * 15 * 4


def test_worker_ponta_a_ponta():
    d = Path(tempfile.mkdtemp())
    falso = d / "aslidew_falso.py"
    falso.write_text(f'''import sys, zipfile
from pathlib import Path
slim = Path(sys.argv[1])
s01 = zipfile.ZipFile(r"{R01}").read("r01.s01")
with zipfile.ZipFile(slim, "a") as z:
    z.writestr(slim.stem + ".s01", s01)
sys.exit(2)
''')
    (d / "senha_plaxis.txt").write_text("segredo")
    cfg = {"banco": "banco.sqlite", "saida": "resultados",
           "plaxis": {"porta": 10000, "senha_arquivo": "senha_plaxis.txt"},
           "slide2": {"raiz": str(S2), "aslide": str(falso)}}
    (d / "config.json").write_text(json.dumps(cfg))
    con = K.conectar(str(d / "banco.sqlite"))
    K.inserir(con, "piloto", K.gerar_piloto(), ["plaxis2d", "slide2"], prioridade=10)
    con.close()
    for sw in ("plaxis2d", "slide2"):
        W.main([str(d / "config.json"), sw])
    con = sqlite3.connect(d / "banco.sqlite")
    q = con.execute("SELECT software, status, COUNT(*) FROM execucoes GROUP BY 1, 2").fetchall()
    print(q)
    erros = con.execute("SELECT software, erro FROM execucoes WHERE status != 'ok' LIMIT 3").fetchall()
    for e in erros:
        print(e[0], e[1][-800:])
    assert all(st == "ok" for _, st, _ in q), q
    r = json.loads(con.execute("SELECT resultado FROM execucoes WHERE software='slide2' LIMIT 1").fetchone()[0])
    assert r["metodos"], r
    for (txt,) in con.execute("SELECT resultado FROM execucoes WHERE software='slide2' AND variante='naocircular'"):
        mets = json.loads(txt)["metodos"]
        assert "ordinary/fellenius" not in mets and "bishop simplified" not in mets, list(mets)
    st = json.load(open(d / "status_plaxis2d.json"))
    print(st["estado"], st["contagem"])
    shutil.rmtree(d)


if __name__ == "__main__":
    test_geometria(); test_contagens(); test_worker_ponta_a_ponta(); print("OK")
