"""Ábacos, equação e números do Artigo 2.  Uso (na raiz): python figuras/artigo2/figuras_artigo2.py tabela_casos.csv"""
import json
import math
import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import RegularGridInterpolator as RGI

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "artigo1"))
import figuras_artigo1 as F  # noqa: E402

T30 = math.tan(math.radians(30))
lem = lambda r: F.lem(r, "bishop")
virg = lambda x, n: f"{x:.{n}f}".replace(".", ",").replace("-", "−")
CURVAS = [15, 20, 25, 30, 35, 40, 45, 50, 60, 75]


def base_eq(beta, lam):
    """9 funções da Equação (4): {1, λ, √λ} × {1, cot β, β em rad}."""
    b, l = np.radians(np.asarray(beta, float)), np.asarray(lam, float)
    return np.array([p * q for p in (np.ones_like(l), l, np.sqrt(l)) for q in (np.ones_like(b), 1 / np.tan(b), b)]).T


def ajustar(R):
    C = {}
    for na, _ in F.NAS:
        b = [r for r in R if r["camada"] == "B" and r["hw_rel"] == na]
        y = np.array([lem(r) / T30 for r in b]); M = base_eq([r["beta"] for r in b], [r["lambda"] for r in b]) / y[:, None]
        w = np.ones(len(y))
        for _ in range(30):      # mínimos quadrados do erro relativo, com peso maior nos piores pontos
            c, *_ = np.linalg.lstsq(M * w[:, None], w, rcond=None)
            w = (abs(M @ c - 1) + 1e-4) ** .7; w /= w.max()
        C[na] = np.round(c, 3)
    return C


def abaco(R):
    I = {}
    for na, _ in F.NAS:
        b = [r for r in R if r["camada"] == "B" and r["hw_rel"] == na]
        bs, ls = sorted({r["beta"] for r in b}), sorted({r["lambda"] for r in b}); G = np.full((len(bs), len(ls)), np.nan)
        for r in b: G[bs.index(r["beta"]), ls.index(r["lambda"])] = math.log(lem(r) / T30)
        f = RGI((bs, np.log(ls)), G); I[na] = lambda be, l, f=f: math.exp(float(f([[be, math.log(min(max(l, .02), 2))]])[0]))
    return I


def fig1(I):
    ls = np.geomspace(.02, 2, 60)
    fig, axs = plt.subplots(2, 2, figsize=(7.2, 8.6), sharex=True, sharey=True, layout="constrained")
    tx, ty = [.02, .05, .1, .2, .5, 1, 2], [.3, .5, 1, 2, 3, 5, 10, 20]
    for ax, (na, t) in zip(axs.flat, F.NAS):
        for k, b in enumerate(CURVAS):
            y = [I[na](b, l) for l in ls]; ax.plot(ls, y, color=F.AZUL if k % 2 == 0 else "#0b3a7a", lw=1.4)
            ax.text(.028, I[na](b, .028), f"{b}°", fontsize=7, va="center", ha="center", color=F.TINTA, bbox=dict(fc="white", ec="none", pad=.6))
        ax.set_xscale("log"); ax.set_yscale("log"); ax.minorticks_off(); ax.set_title(t, fontsize=9, loc="left")
        ax.set_xticks(tx, [f"{x:g}".replace(".", ",") for x in tx]); ax.set_yticks(ty, [f"{x:g}".replace(".", ",") for x in ty])
        g = [m * 10. ** e for e in (-2, -1, 0, 1) for m in range(1, 10)]
        for x in g:
            if .02 <= x <= 2: ax.axvline(x, color="#e6e6e6", lw=.5, zorder=0)
            if .3 <= x <= 22: ax.axhline(x, color="#e6e6e6", lw=.5, zorder=0)
        ax.set_xlim(.02, 2); ax.set_ylim(.6, 22)
    for ax in axs[1]: ax.set_xlabel("λ = c′/(γH tan φ′)")
    for ax in axs[:, 0]: ax.set_ylabel("FS / tan φ′")
    F.salvar(fig, os.path.join(AQUI, "fig1_abacos.png"))


def fig2(R, I):
    S = [r for r in R if r["camada"] != "B"]; fig, axs = plt.subplots(1, 2, figsize=(6.8, 3.4), layout="constrained")
    for ax, val, t in ((axs[0], lem, "Slide, Bishop"), (axs[1], lambda r: r["px_psiphi"], "PLAXIS, ψ = φ′")):
        x = [I[r["hw_rel"]](r["beta"], r["lambda"]) * math.tan(math.radians(r["phi"])) for r in S]; y = [val(r) for r in S]
        ax.scatter(x, y, s=9, color=F.AZUL, alpha=.45, lw=0); m = [.4, 12]
        ax.plot(m, m, color=F.TINTA, lw=.8)
        for k in (.95, 1.05): ax.plot(m, [k * v for v in m], color=F.CINZA, lw=.7, ls="--")
        ax.set_xscale("log"); ax.set_yscale("log"); ax.minorticks_off(); tk = [.5, 1, 2, 5, 10]
        ax.set_xticks(tk, [f"{v:g}".replace(".", ",") for v in tk]); ax.set_yticks(tk, [f"{v:g}".replace(".", ",") for v in tk])
        ax.set_xlabel("FS do ábaco"); ax.set_ylabel("FS calculado"); ax.set_title(t, fontsize=9, loc="left"); ax.set_aspect("equal")
    F.salvar(fig, os.path.join(AQUI, "fig2_verificacao.png"))


def fig3(I):
    fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.7), sharey=True, layout="constrained"); bs = np.arange(15, 76)
    for ax, l in zip(axs, (.05, .2, 1.0)):
        for (na, t), cor, mk in zip(F.NAS[1:], (F.VERDE, F.LARANJA, F.AZUL), "^so"):
            ax.plot(bs, [100 * (I[na](b, l) / I[""](b, l) - 1) for b in bs], color=cor, lw=1.8, marker=mk, markevery=10, ms=5, mec="white", mew=.7, label=t)
        ax.set_title(f"λ = {l:g}".replace(".", ","), fontsize=9, loc="left"); ax.set_xticks(range(15, 76, 15)); ax.set_xlabel("Inclinação β (°)")
        ax.axhline(0, color=F.CINZA, lw=.8); ax.grid(axis="y", color="#e6e6e6", lw=.6); ax.set_axisbelow(True)
    axs[0].set_ylabel("Variação do FS em relação\nao talude seco (%)")
    h, lb = axs[0].get_legend_handles_labels(); fig.legend(h, lb, frameon=False, loc="outside lower center", ncol=3, fontsize=8.5)
    F.salvar(fig, os.path.join(AQUI, "fig3_efeito_na.png"))


def numeros(R, I, C):
    eq = lambda na, b, l: float(base_eq([b], [l])[0] @ C[na])
    q = lambda e: "viés %+.1f; mediana |e| %.1f; p95 %.1f; máx %.1f" % (np.mean(e), np.median(np.abs(e)), np.percentile(np.abs(e), 95), np.max(np.abs(e)))
    B, S = [r for r in R if r["camada"] == "B"], [r for r in R if r["camada"] != "B"]
    json.dump({k or "seco": list(v) for k, v in C.items()}, open(os.path.join(AQUI, "coeficientes.json"), "w"), indent=1)
    for na, t in F.NAS:
        print("==", t, "coef", [virg(x, 3) for x in C[na]]); b, s = [r for r in B if r["hw_rel"] == na], [r for r in S if r["hw_rel"] == na]
        tg = lambda r: math.tan(math.radians(r["phi"]))
        print("  equação × grade:", q([100 * (eq(na, r["beta"], r["lambda"]) * T30 / lem(r) - 1) for r in b]))
        for nome, f in (("ábaco", I[na]), ("equação", lambda x, l: eq(na, x, l))):
            print(f"  {nome} × Slide (Sobol):", q([100 * (f(r["beta"], r["lambda"]) * tg(r) / lem(r) - 1) for r in s]))
            print(f"  {nome} × PLAXIS ψ=φ′ (Sobol):", q([100 * (f(r["beta"], r["lambda"]) * tg(r) / r["px_psiphi"] - 1) for r in s]))
        k = np.linalg.lstsq(np.array([[r["gamma"] - 18] for r in s]), np.array([lem(r) / (I[na](r["beta"], r["lambda"]) * tg(r)) - 1 for r in s]), rcond=None)[0][0]
        print(f"  correção de γ: {100*k:+.2f} % por kN/m³ ->", q([100 * (I[na](r["beta"], r["lambda"]) * tg(r) * (1 + k * (r["gamma"] - 18)) / lem(r) - 1) for r in s]))
        print("  contra a segurança (acima de +5 %%) vs PLAXIS ψ=φ′: %.1f %%; vs ψ=0: %.1f %%" % tuple(100 * np.mean([I[na](r["beta"], r["lambda"]) * tg(r) / r[p] - 1 > .05 for r in s]) for p in ("px_psiphi", "px_psi0")))
    for l in (.05, .2, 1.0):
        print("NA λ", l, {b: [round(100 * (I[n](b, l) / I[""](b, l) - 1)) for n in ("0.0", "0.5", "1.0")] for b in (15, 30, 45, 60, 75)})
    H, c, f, g, b = 8., 12., 30., 19., 35.; l = c / (g * H * math.tan(math.radians(f)))
    for na in ("", "0.5", "1.0"): print("exemplo", na, "λ %.3f G ábaco %.3f FS %.3f | eq G %.3f FS %.3f" % (l, I[na](b, l), I[na](b, l) * T30, eq(na, b, l), eq(na, b, l) * T30))
    print("Griffiths e Lane: λ %.4f FS ábaco %.3f equação %.3f" % (.05 / math.tan(math.radians(20)), I[""](26.565, .05 / math.tan(math.radians(20))) * math.tan(math.radians(20)), eq("", 26.565, .05 / math.tan(math.radians(20))) * math.tan(math.radians(20))))
    for na in ("", "0.5", "1.0"):
        for alvo in (1.5,):
            lo, hi = 15., 75.
            for _ in range(50):
                m = (lo + hi) / 2; lo, hi = (m, hi) if I[na](m, l) * T30 > alvo else (lo, m)
            print("β máximo para FS 1,5", na, round(lo, 1))


if __name__ == "__main__":
    R = F.ler(sys.argv[1]); I = abaco(R); C = ajustar(R)
    fig1(I); fig2(R, I); fig3(I); numeros(R, I, C)
