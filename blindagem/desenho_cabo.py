"""Desenhos do cabo: vista descascada (longitudinal) e corte transversal com campo."""
from __future__ import annotations

import numpy as np
from matplotlib.colors import PowerNorm
from matplotlib.patches import Circle, Polygon, Rectangle, Wedge

from . import eletrostatica as es

COR_CAPA = "#aab6c2"
COR_PARES = ["#e8862d", "#3f9f68", "#3e7ec2", "#9b6b45"]
COR_COBRE = "#c77b45"
COR_FOLHA = "#cfd6dc"
FUNDO_ESCURO = "#141b23"


def _lighten(hex_color: str, k: float = 0.45) -> str:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    r, g, b = (int(c + (255 - c) * k) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


# ---------------------------------------------------------------------------
# Corte transversal + campo elétrico
# ---------------------------------------------------------------------------
def desenhar_corte(ax, cfg: dict, cor_metal: str, cobertura: float, campo: dict | None):
    ax.clear()
    N = es.N
    ax.set_xlim(0, N - 1)
    ax.set_ylim(0, N - 1)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_color("#2a3643")

    mostrar = campo is not None
    ax.set_facecolor(FUNDO_ESCURO if mostrar else "#f4f6f8")
    alpha_corpo = 0.40 if mostrar else 1.0

    if mostrar:
        ax.imshow(campo["mag"], origin="lower", cmap="inferno",
                  norm=PowerNorm(0.5, vmin=0.0, vmax=2.2),
                  extent=(-0.5, N - 0.5, -0.5, N - 0.5), interpolation="bilinear",
                  zorder=0)
        ys, xs = np.mgrid[0:N, 0:N]
        sub = 3
        ex = np.ma.masked_where(campo["mag"] < 0.02, campo["ex"])
        ey = np.ma.masked_where(campo["mag"] < 0.02, campo["ey"])
        ax.streamplot(xs[::sub, ::sub][0], ys[::sub, ::sub][:, 0],
                      ex[::sub, ::sub], ey[::sub, ::sub], color="#f4f7fa",
                      linewidth=0.7, density=1.7, arrowstyle="-", zorder=2)

    c = es.C
    # capa externa
    ax.add_patch(Wedge((c, c), es.R_CAPA, 0, 360, width=4, facecolor=COR_CAPA,
                       edgecolor="#6f7d8a", lw=0.8, alpha=0.95, zorder=3))
    if not mostrar:
        ax.add_patch(Circle((c, c), es.R_CAPA - 4, facecolor="#e6ebef",
                            edgecolor="none", zorder=1))

    glob = cfg["global"]
    esp = es.ESPESSURA
    if cfg["coax"]:
        ax.add_patch(Circle((c, c), es.R_BLIND - 2, facecolor="#dcebf3",
                            alpha=alpha_corpo, edgecolor="none", zorder=2))
        ax.add_patch(Circle((c, c), 8, facecolor=COR_COBRE, edgecolor="#754321",
                            lw=1.0, zorder=6))

    if glob in ("folha", "folha+malha"):
        r = es.R_BLIND - 3 if glob == "folha+malha" else es.R_BLIND
        ax.add_patch(Wedge((c, c), r + esp / 2, 0, 360, width=esp,
                           facecolor=_lighten(cor_metal, 0.55), edgecolor="#5c6874",
                           lw=0.7, zorder=4))
        # emenda (sobreposição) em ~90°
        ax.add_patch(Wedge((c, c), r + esp / 2 + 1.4, 84, 96, width=esp + 1.4,
                           facecolor=_lighten(cor_metal, 0.3), edgecolor="#5c6874",
                           lw=0.5, zorder=5))
    if glob in ("malha", "folha+malha"):
        ang, larg = es.furos_malha(cobertura)
        ang_ord = np.sort(ang)
        for i, a0 in enumerate(ang_ord):
            a1 = ang_ord[(i + 1) % len(ang_ord)] + (2 * np.pi if i == len(ang_ord) - 1 else 0)
            ini, fim = np.degrees(a0 + larg / 2), np.degrees(a1 - larg / 2)
            ax.add_patch(Wedge((c, c), es.R_BLIND + esp / 2, ini, fim, width=esp,
                               facecolor=cor_metal, edgecolor="#4b3524", lw=0.6, zorder=5))

    # pares
    if not cfg["coax"]:
        for k, (px, py) in enumerate(es.centros_pares()):
            if cfg["pares_folha"]:
                ax.add_patch(Wedge((px, py), es.R_FOLHA_PAR + esp / 2, 0, 360, width=esp,
                                   facecolor=_lighten(cor_metal, 0.55), edgecolor="#5c6874",
                                   lw=0.7, zorder=5))
            ang = np.radians(35 + 90 * k)
            for sgn, listrado in ((-1, False), (1, True)):
                ox, oy = px + sgn * 6.4 * np.cos(ang), py + sgn * 6.4 * np.sin(ang)
                ax.add_patch(Circle((ox, oy), 6.0, facecolor=COR_PARES[k] if not listrado else "#f3f3f0",
                                    edgecolor=COR_PARES[k], lw=1.2, alpha=0.88, zorder=6))
                if listrado:
                    ax.add_patch(Wedge((ox, oy), 6.0, 20, 160, width=2.2,
                                       facecolor=COR_PARES[k], edgecolor="none", zorder=7))
                ax.add_patch(Circle((ox, oy), 2.7, facecolor=COR_COBRE, edgecolor="#754321",
                                    lw=0.6, zorder=8))

    if mostrar:
        # placas que geram o campo externo
        ax.text(c, N - 6, "campo externo E₀  (↓)", ha="center", va="center", fontsize=8.2,
                color="#f4f7fa", weight="bold", zorder=9)
    return ax


# ---------------------------------------------------------------------------
# Vista descascada
# ---------------------------------------------------------------------------
def _par_trancado(ax, x0, x1, yc, amp, passo, cor, fase, z0):
    xs = np.linspace(x0, x1, 260)
    ys = amp * np.sin(2 * np.pi * xs / passo + fase)
    for sgn, cor_f, borda in ((1, cor, "#2b2b2b"), (-1, "#f2f2ee", cor)):
        meio = int((x1 - x0) / (passo / 2)) + 1
        bordas = np.linspace(x0, x1, meio + 1)
        for i in range(meio):
            m = (xs >= bordas[i]) & (xs <= bordas[i + 1] + 1e-9)
            frente = (i % 2 == 0) == (sgn > 0)
            ax.plot(xs[m], yc + sgn * ys[m], color=borda, lw=5.4,
                    solid_capstyle="round", zorder=z0 + (1 if frente else 0))
            ax.plot(xs[m], yc + sgn * ys[m], color=cor_f, lw=3.6,
                    solid_capstyle="round", zorder=z0 + (1.1 if frente else 0.1))


def desenhar_descascado(ax, cfg: dict, cor_metal: str, nome_metal: str):
    ax.clear()
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_facecolor("#ffffff")
    for sp in ax.spines.values():
        sp.set_color("#d9e0e6")

    yc, h = 0.46, 0.20             # eixo e meia-altura do cabo
    glob = cfg["global"]
    x_capa, x_malha, x_folha, x_pares = 0.04, 0.40, 0.50, 0.58
    rotulos = []

    def faixa(x0, x1, hh, cor, borda, z, hachura=None):
        ax.add_patch(Polygon([[x0, yc - hh], [x1, yc - hh], [x1 + 0.012, yc], [x1, yc + hh],
                              [x0, yc + hh]], closed=True, facecolor=cor, edgecolor=borda,
                             lw=1.0, hatch=hachura, zorder=z))

    # camadas de fora para dentro, cada uma mais curta (cabo "descascado")
    if cfg["coax"]:
        faixa(x_capa, x_malha + 0.02, h, COR_CAPA, "#6f7d8a", 1)
        rotulos.append((x_capa + 0.12, yc + h, "capa externa"))
        faixa(x_malha, 0.60, h * 0.82, cor_metal, "#3d2a1c", 2, hachura="xxxx")
        rotulos.append((x_malha + 0.07, yc + h * 0.82, "malha"))
        faixa(0.57, 0.78, h * 0.62, "#dcebf3", "#8299a8", 3)
        rotulos.append((0.66, yc + h * 0.62, "dielétrico"))
        ax.add_patch(Rectangle((0.74, yc - 0.035), 0.20, 0.07, facecolor=COR_COBRE,
                               edgecolor="#754321", lw=1.0, zorder=4))
        rotulos.append((0.84, yc + 0.035, "condutor central"))
    else:
        faixa(x_capa, x_malha + 0.02, h, COR_CAPA, "#6f7d8a", 1)
        rotulos.append((x_capa + 0.12, yc + h, "capa externa"))
        x_atual = x_malha
        if glob in ("malha", "folha+malha"):
            faixa(x_atual, x_folha + 0.02, h * 0.86, cor_metal, "#3d2a1c", 2, hachura="xxxx")
            rotulos.append((x_atual + 0.04, yc + h * 0.86, "malha"))
            x_atual = x_folha
        if glob in ("folha", "folha+malha"):
            faixa(x_atual, x_pares + 0.02, h * 0.74, _lighten(cor_metal, 0.55), "#5c6874", 3)
            rotulos.append((x_atual + 0.03, yc + h * 0.74, "folha"))
        # pares trançados
        x_ini = x_pares if glob else x_malha + 0.02
        passos = [0.075, 0.062, 0.088, 0.070]
        ys = [yc + 0.095, yc + 0.032, yc - 0.032, yc - 0.095]
        for k in range(4):
            if cfg["pares_folha"]:
                ax.add_patch(Rectangle((x_ini - 0.01, ys[k] - 0.042), 0.20, 0.084,
                                       facecolor=_lighten(cor_metal, 0.6), edgecolor="#5c6874",
                                       lw=0.8, alpha=0.9, zorder=5 + k))
            _par_trancado(ax, x_ini + (0.01 if cfg["pares_folha"] else 0.0), 0.93, ys[k],
                          0.020, passos[k], COR_PARES[k], k, 6 + 3 * k)
        rotulos.append((0.80, yc + h + 0.005, "pares trançados"))
        if cfg["pares_folha"]:
            rotulos.append((x_ini + 0.08, yc - h - 0.005, "folha por par"))

    for (x, y, txt) in rotulos:
        baixo = y < yc
        ax.annotate(txt, xy=(x, y - (0.0 if baixo else 0.0)),
                    xytext=(x, y + (-0.10 if baixo else 0.10)), fontsize=8.2, color="#263341",
                    ha="center", va="top" if baixo else "bottom",
                    arrowprops=dict(arrowstyle="-", color="#64717d", lw=0.8), zorder=20)

    ax.text(0.03, 0.965, f"{cfg['titulo']} - vista descascada", fontsize=11.5, weight="bold",
            color="#17212b", va="top")
    ax.text(0.03, 0.04, f"Metal: {nome_metal}  •  esquemático, sem escala",
            fontsize=8, color="#6a7783")
    return ax
