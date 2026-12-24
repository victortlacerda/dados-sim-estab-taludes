"""Figuras e números do Artigo 1.  Uso (na raiz): python figuras/artigo1/figuras_artigo1.py tabela_casos.csv"""
import csv
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
from matplotlib.colors import BoundaryNorm, LinearSegmentedColormap

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, LARANJA, VERDE, CINZA, TINTA = "#1566D1", "#f47230", "#00b894", "#666666", "#191919"
plt.rcParams.update({"font.family": [f for f in ("Arial", "Liberation Sans", "DejaVu Sans") if f in {x.name for x in font_manager.fontManager.ttflist}], "font.size": 9, "axes.edgecolor": "#999999",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .7, "text.color": TINTA,
                     "axes.labelcolor": TINTA, "xtick.color": CINZA, "ytick.color": CINZA, "figure.dpi": 200})
NAS = [("", "Seco"), ("0.0", "NA no pé (hw/H = 0)"), ("0.5", "NA a meia altura (hw/H = 0,5)"), ("1.0", "NA na crista (hw/H = 1)")]
vir = lambda x, n=1: f"{x:+.{n}f}".replace(".", ",").replace("-", "−")


def ler(arq):
    R = [r for r in csv.DictReader(open(arq, encoding="utf-8")) if r["camada"] in ("B", "B-sobol") and r["faixa"] == "foco"]
    for r in R:
        for k, v in r.items():
            if k in ("H", "beta", "gamma", "c", "phi", "lambda") or k[:5] in ("circ_", "px_ps") or k.startswith("trinca_"):
                r[k] = float(v) if v else math.nan
    return R


def lem(r, m):
    return np.nanmin([r["circ_" + m], r["trinca_" + m]])


def salvar(fig, nome):
    fig.savefig(os.path.join(AQUI, nome), bbox_inches="tight", facecolor="white")
    plt.close(fig)


def fig1():
    fig, ax = plt.subplots(figsize=(6.3, 2.9))
    xc = 2 + 1 / math.tan(math.radians(35)); W = xc + 2.5
    ax.fill([0, W, W, xc, 2, 0], [0, 0, 2.5, 2.5, 1.5, 1.5], fc="#f3f1ec", ec=TINTA, lw=1.1)
    for hw, ls in ((0, ":"), (.5, "--"), (1, "-")):
        xs = [0, 2, xc + 1, W]; ys = [1.5, 1.5, 1.5 + hw, 1.5 + hw]
        ax.plot(xs, ys, color=AZUL, ls=ls, lw=1.4)
        ax.text(W + .06, 1.5 + hw, f"hw/H = {hw:g}".replace(".", ","), color=TINTA, va="center", fontsize=8.5)
    ax.plot([xc + .55] * 2, [2.5, 2.1], color=LARANJA, lw=2)
    ax.annotate("trinca seca, z", (xc + .55, 2.35), (xc + .95, 2.78), fontsize=8.5, arrowprops=dict(arrowstyle="-", color=CINZA, lw=.6))
    def cota(a, b, t, dx=0, dy=0):
        ax.annotate("", a, b, arrowprops=dict(arrowstyle="<->", color=CINZA, lw=.7)); ax.text((a[0] + b[0]) / 2 + dx, (a[1] + b[1]) / 2 + dy, t, ha="center", va="center", fontsize=8.5)
    cota((0, -.16), (2, -.16), "2H", dy=-.14); cota((xc, -.16), (W, -.16), "2,5H", dy=-.14)
    cota((1.3, 1.5), (1.3, 2.5), "H", dx=-.12); cota((1.3, 0), (1.3, 1.5), "1,5H", dx=-.26)
    ax.plot([1.2, xc], [2.5, 2.5], color=CINZA, lw=.5, ls=(0, (2, 3)))
    ax.plot([2, 2.75], [1.5, 1.5], color=CINZA, lw=.5); ax.annotate("β", (2.33, 1.62), (2.15, 1.98), fontsize=10, arrowprops=dict(arrowstyle="-", color=CINZA, lw=.6)); ax.text(3.3, .7, "solo homogêneo: γ, γsat, c′, φ′", ha="center")
    ax.set_xlim(-.1, W + .9); ax.set_ylim(-.45, 2.95); ax.set_aspect("equal"); ax.axis("off")
    salvar(fig, "fig1_geometria.png")


def fig2(R):
    B = [r for r in R if r["camada"] == "B"]
    bs, ls = sorted({r["beta"] for r in B}), sorted({r["lambda"] for r in B})
    lim = [-12, -8, -6, -4, -2, 2, 4, 6, 8, 12.6]
    cm = LinearSegmentedColormap.from_list("d", ["#a83a00", "#f47230", "#fbd0b8", "#efefef", "#b9d3f3", "#1566D1", "#0b3a7a"])
    fig, axs = plt.subplots(2, 2, figsize=(6.6, 5.3), sharex=True, sharey=True, layout="constrained")
    for ax, (na, t) in zip(axs.flat, NAS):
        G = np.full((len(ls), len(bs)), np.nan)
        for r in B:
            if r["hw_rel"] == na:
                G[ls.index(r["lambda"]), bs.index(r["beta"])] = 100 * (lem(r, "bishop") / r["px_psiphi"] - 1)
        im = ax.pcolormesh(np.arange(len(bs) + 1) + bs[0] - .5, np.arange(len(ls) + 1), G, cmap=cm, norm=BoundaryNorm(lim, 256))
        ax.set_title(t, fontsize=9, loc="left"); ax.set_yticks(np.arange(0, len(ls), 2) + .5, [f"{l:g}".replace(".", ",") for l in ls[::2]])
        ax.set_xticks(range(15, 76, 15))
    for ax in axs[1]: ax.set_xlabel("Inclinação β (°)")
    for ax in axs[:, 0]: ax.set_ylabel("λ = c′/(γH tan φ′)")
    cb = fig.colorbar(im, ax=axs, shrink=.8, ticks=lim[1:-1]); cb.set_label("Bishop em relação ao PLAXIS (%)"); cb.outline.set_visible(False)
    salvar(fig, "fig2_mapa_bishop_plaxis.png")


def faixas(ax, xs, grupos, cor, rot, marcador="o"):
    m = [np.nanmedian(g) for g in grupos]
    ax.fill_between(xs, [np.nanpercentile(g, 5) for g in grupos], [np.nanpercentile(g, 95) for g in grupos], color=cor, alpha=.16, lw=0)
    ax.plot(xs, m, color=cor, lw=2, marker=marcador, ms=5, mec="white", mew=.8, label=rot)


def fig3(R):
    fig, ax = plt.subplots(figsize=(5.6, 3.1)); xs = np.arange(17.5, 75, 5)
    d = lambda f, x: [100 * (f(r) / r["px_psiphi"] - 1) for r in R if x - 2.5 <= r["beta"] < x + 2.5 + (x > 70)]
    faixas(ax, xs, [d(lambda r: r["circ_spencer"], x) for x in xs], LARANJA, "Spencer sem trinca", "s")
    faixas(ax, xs, [d(lambda r: lem(r, "spencer"), x) for x in xs], AZUL, "Spencer, menor FS com e sem trinca")
    ax.axhline(0, color=CINZA, lw=.8); ax.grid(axis="y", color="#e6e6e6", lw=.6); ax.set_axisbelow(True)
    ax.set_xlabel("Inclinação β (°)"); ax.set_ylabel("Diferença para o PLAXIS (%)"); ax.legend(frameon=False, loc="upper left")
    salvar(fig, "fig3_efeito_trinca.png")


def fig4(R):
    fig, ax = plt.subplots(figsize=(5.6, 3.0)); B = [r for r in R if r["camada"] == "B"]; ls = sorted({r["lambda"] for r in B})
    d = lambda v: [100 * (r["px_psiphi"] / r["px_psi0"] - 1) for r in B if r["lambda"] == v]
    faixas(ax, ls, [d(v) for v in ls], AZUL, "")
    ax.set_xscale("log"); t = [.02, .05, .1, .2, .5, 1, 2]; ax.set_xticks(t, [f"{x:g}".replace(".", ",") for x in t]); ax.minorticks_off()
    ax.axhline(0, color=CINZA, lw=.8); ax.grid(axis="y", color="#e6e6e6", lw=.6); ax.set_axisbelow(True)
    ax.set_xlabel("λ = c′/(γH tan φ′)"); ax.set_ylabel("Aumento do FS com ψ = φ′ (%)")
    salvar(fig, "fig4_dilatancia.png")


def numeros(R):
    q = lambda v: f"{vir(np.nanmedian(v))} [{vir(np.nanpercentile(v, 5))}; {vir(np.nanpercentile(v, 95))}]"
    print(len(R), "taludes; seco", sum(r["hw_rel"] == "" for r in R), "| FS PLAXIS ψ=φ′ de %.2f a %.2f" % (min(r["px_psiphi"] for r in R), max(r["px_psiphi"] for r in R)))
    print("B", sum(r["camada"] == "B" for r in R), "sobol", sum(r["camada"] != "B" for r in R))
    D = {}
    for m in ("fellenius", "bishop", "janbu", "janbu_corrigido", "corps1", "corps2", "lowe", "spencer", "gle"):
        for tipo in ("seco", "NA"):
            v = np.array([100 * (lem(r, m) / r["px_psiphi"] - 1) for r in R if (r["hw_rel"] == "") == (tipo == "seco")])
            D[m, tipo] = v
            print(f"{m:16s}{tipo:5s} n={len(v)} {q(v)} até 5%: {100*np.mean(abs(v)<=5):.1f} contra a seg. >+5%: {100*np.mean(v>5):.1f} nan {np.isnan(v).sum()}")
        v = np.r_[D[m, "seco"], D[m, "NA"]]; print(f"   todos {q(v)} |d|<=5 {100*np.mean(abs(v)<=5):.1f}")
    for lo, hi in ((15, 30), (30, 45), (45, 60), (60, 76)):
        s = [r for r in R if lo <= r["beta"] < hi]
        print(lo, hi, len(s), "spencer sem", q([100 * (r["circ_spencer"] / r["px_psiphi"] - 1) for r in s]), "bishop sem", q([100 * (r["circ_bishop"] / r["px_psiphi"] - 1) for r in s]),
              "trinca governa %.0f%%" % (100 * np.mean([r["trinca_bishop"] < r["circ_bishop"] for r in s])), "contra psi0", q([100 * (lem(r, "bishop") / r["px_psi0"] - 1) for r in s]))
    v = sorted(((100 * (lem(r, "bishop") / r["px_psiphi"] - 1)), r["beta"], r["lambda"], r["hw_rel"]) for r in R)
    print("bishop < -6:", sum(x[0] < -6 for x in v), "> +6:", [(round(x[0], 1),) + x[1:] for x in v if x[0] > 6])
    for a, b in ((1.5, 1.5), (1.0, 1.0)):
        s = [(lem(r, "bishop"), r["px_psiphi"]) for r in R]
        print(f"classificação FS={a}: discordam {sum((x >= a) != (y >= a) for x, y in s)} de {len(s)}; EL aprova e MEF reprova {sum(x >= a > y for x, y in s)}")
    for v in sorted({r["lambda"] for r in R if r["camada"] == "B"}):
        print("dilat", v, q([100 * (r["px_psiphi"] / r["px_psi0"] - 1) for r in R if r["camada"] == "B" and r["lambda"] == v]))


if __name__ == "__main__":
    R = ler(sys.argv[1])
    fig1(); fig2(R); fig3(R); fig4(R); numeros(R)
