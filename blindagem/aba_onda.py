"""Aba 1 - Onda × barreira (FDTD 2D)."""
from __future__ import annotations

import numpy as np
from matplotlib.colors import Normalize
from matplotlib.patches import Rectangle

from . import fdtd as F
from .ui import (BG, FAINT, INK, INK2, MUTED, TEAL, Aba, botao, quebrar, radio,
                 slider)

OBSERVE = {
    "Sem blindagem": "Referência: a onda chega ao receptor sem perdas. Todas as outras "
                     "medidas são comparadas com este nível (0 dB).",
    "Parede metálica": "A onda é refletida pela parede (ondas estacionárias na frente dela). "
                       "O que chega atrás vem da difração pelas bordas.",
    "Parede com abertura": "Uma fresta deixa a onda passar e se espalhar. Quanto maior o vão "
                           "em relação a λ, mais energia atravessa - veja a relação vão/λ.",
    "Gaiola fechada": "Condutor contínuo ao redor do receptor: o interior fica quase sem campo "
                      "(gaiola de Faraday).",
    "Gaiola com abertura": "Uma única fresta basta para o campo entrar e ficar preso lá dentro. "
                           "Blindagem real é limitada por aberturas, não pelo metal.",
}
OBSERVE_PAREDE = {
    F.PAREDES[0]: "",
    F.PAREDES[1]: "Metal com perdas: o campo penetra na parede e decai (efeito pelicular, δ = 2 "
                  "células). Compare com a absorção A = 8,686·t/δ.",
    F.PAREDES[2]: "Isolante: reflete pouco e deixa a onda passar. Plástico não blinda.",
}


class AbaOnda(Aba):
    titulo = "1 · ONDA × BARREIRA"
    subtitulo = ("Uma onda eletromagnética encontra uma barreira metálica: reflexão, "
                 "absorção na parede e vazamento por aberturas.")

    def __init__(self, app):
        super().__init__(app)
        fig = self.fig
        self.pausado = False
        f0, vao0, esp0 = 0.018, 22, 4

        # ---- mapa de campo --------------------------------------------------
        self.ax_campo = self.novo_eixo([0.045, 0.335, 0.60, 0.545], facecolor="#18212b")
        self.sim = F.SimulacaoFDTD(F.CENARIOS[0], f0, vao0, F.PAREDES[0], esp0, F.FONTES[0])
        self.ref = F.SimulacaoFDTD(F.CENARIOS[0], f0, vao0, F.PAREDES[0], esp0, F.FONTES[0])
        cmap = __import__("matplotlib").pyplot.get_cmap("RdBu_r").copy()
        self.img = self.ax_campo.imshow(
            self.sim.ez, origin="lower", extent=(0, F.NX, 0, F.NY), cmap=cmap,
            norm=Normalize(-0.30, 0.30), interpolation="bilinear", aspect="auto", zorder=1)
        self.mat_img = self.ax_campo.imshow(
            np.zeros((F.NY, F.NX, 4)), origin="lower", extent=(0, F.NX, 0, F.NY),
            interpolation="nearest", aspect="auto", zorder=3)
        self.ax_campo.set_xlim(0, F.NX)
        self.ax_campo.set_ylim(0, F.NY)
        self.ax_campo.set_xlabel("posição horizontal (células)", fontsize=8.5)
        self.ax_campo.set_ylabel("posição vertical (células)", fontsize=8.5)
        self.ax_campo.set_title("Campo elétrico Ez - vermelho/azul = polaridades opostas",
                                loc="left", fontsize=11, fontweight="bold", color=INK, pad=8)
        self.cbar = fig.colorbar(self.img, ax=self.ax_campo, fraction=0.025, pad=0.012)
        self.cbar.set_label("Ez (normalizado)", labelpad=6, fontsize=8.5)
        self.artistas.append(self.cbar.ax)

        self.marc_fonte, = self.ax_campo.plot([], [], "*", ms=15, color="#ffd166",
                                              mec="#1b2430", zorder=8)
        self.linha_fonte, = self.ax_campo.plot([], [], color="#ffd166", lw=3.0, zorder=8)
        self.marc_rec, = self.ax_campo.plot([], [], "o", ms=9, color="#62e6c5",
                                            mec="#102a2a", zorder=8)
        bb = dict(boxstyle="round,pad=0.25", ec="none")
        self.txt_fonte = self.ax_campo.text(0, 0, "FONTE", fontsize=8, weight="bold",
                                            color="#17212b", bbox=dict(fc="#ffd166", **bb), zorder=9)
        self.txt_rec = self.ax_campo.text(0, 0, "RECEPTOR", fontsize=8, weight="bold",
                                          color="#102a2a", bbox=dict(fc="#62e6c5", **bb), zorder=9)
        self.txt_parede = self.ax_campo.text(0, 0, "", fontsize=8, weight="bold", color="white",
                                             ha="center", bbox=dict(fc="#394551", **bb), zorder=9)
        self.txt_lambda = self.ax_campo.text(
            0.012, 0.018, "", transform=self.ax_campo.transAxes, color="white", fontsize=8.5,
            bbox=dict(boxstyle="round,pad=0.35", fc="#17212b", ec="none", alpha=0.85), zorder=10)
        self.caixa_gaiola = None

        # ---- gráficos do receptor ------------------------------------------
        self.ax_onda = self.novo_eixo([0.725, 0.665, 0.25, 0.215], facecolor="white")
        self.l_ref, = self.ax_onda.plot([], [], color="#9aa6b2", lw=1.7, ls="--", label="sem barreira")
        self.l_atual, = self.ax_onda.plot([], [], color=TEAL, lw=2.0, label="cenário atual")
        self.ax_onda.axhline(0, color="#8b98a4", lw=0.8)
        self.ax_onda.set_title("Campo no receptor ao longo do tempo", loc="left",
                               fontsize=10.5, fontweight="bold", pad=7)
        self.ax_onda.set_xlabel("tempo (passos)", fontsize=8.5)
        self.ax_onda.set_xlim(0, F.HISTORICO)
        self.ax_onda.set_ylim(-1.6, 1.6)
        self.ax_onda.grid(True, alpha=0.22)
        self.ax_onda.tick_params(labelsize=8)
        self.ax_onda.legend(loc="upper right", fontsize=7.6, frameon=False, ncol=2)

        self.ax_barra = self.novo_eixo([0.725, 0.50, 0.25, 0.09], facecolor="white")
        self.ax_barra.barh([1], [100], height=0.38, color="#b8c2cc")
        self.barra_atual = self.ax_barra.barh([0], [0], height=0.38, color=TEAL)
        self.ax_barra.axvline(100, color="#53616e", lw=1.0, ls=":")
        self.ax_barra.set_xlim(0, 150)
        self.ax_barra.set_ylim(-0.6, 1.6)
        self.ax_barra.set_yticks([1, 0], ["livre", "atual"], fontsize=8)
        self.ax_barra.tick_params(labelsize=8)
        self.ax_barra.set_xlabel("intensidade relativa (100% = sem barreira)", fontsize=8)
        self.ax_barra.grid(axis="x", alpha=0.2)

        self.t_se = self.novo_texto(0.725, 0.405, "", fontsize=15, weight="bold", color=INK)
        self.t_se2 = self.novo_texto(0.725, 0.368, "", fontsize=9.2, color=MUTED)
        self.t_obs = self.novo_texto(0.725, 0.320, "", fontsize=9.0, color=INK2, va="top")
        self.t_rodape = self.novo_texto(
            0.725, 0.045,
            "FDTD 2D • frequência e espessuras normalizadas\n"
            "A espessura real (µm) é ≪ λ: valores em dB reais → aba 2.",
            fontsize=7.8, color=FAINT, va="bottom")

        # ---- controles -------------------------------------------------------
        ax, self.r_cenario = radio(fig, [0.045, 0.045, 0.19, 0.225], "CENÁRIO", F.CENARIOS, 0)
        self.artistas.append(ax)
        ax, self.r_fonte = radio(fig, [0.255, 0.165, 0.17, 0.105], "FONTE", F.FONTES, 0, 8.6)
        self.artistas.append(ax)
        ax, self.r_parede = radio(fig, [0.255, 0.045, 0.17, 0.105], "PAREDE", F.PAREDES, 0, 8.6)
        self.artistas.append(ax)
        for r in (self.r_cenario, self.r_fonte, self.r_parede):
            self.widgets.append(r)
            r.on_clicked(self.reiniciar)

        ax, self.s_freq = slider(fig, [0.545, 0.235, 0.13, 0.026], "Frequência", 0.010, 0.026, f0, 0.001)
        self.registrar(ax, self.s_freq)
        ax, self.s_vao = slider(fig, [0.545, 0.170, 0.13, 0.026], "Vão (células)", 8, 34, vao0, 2)
        self.registrar(ax, self.s_vao)
        ax, self.s_esp = slider(fig, [0.545, 0.105, 0.13, 0.026], "Espessura (cél.)", 2, 10, esp0, 1)
        self.registrar(ax, self.s_esp)
        for s in (self.s_freq, self.s_vao, self.s_esp):
            s.on_changed(self.reiniciar)

        ax, self.b_pausa = botao(fig, [0.46, 0.035, 0.095, 0.045], "Pausar")
        self.registrar(ax, self.b_pausa)
        ax, self.b_reset = botao(fig, [0.565, 0.035, 0.095, 0.045], "Reiniciar", "#e1e7ed", "#cbd5df")
        self.registrar(ax, self.b_reset)
        self.b_pausa.on_clicked(self.alternar_pausa)
        self.b_reset.on_clicked(self.reiniciar)

        self.reiniciar()

    # ------------------------------------------------------------------------
    def alternar_pausa(self, _e=None):
        self.pausado = not self.pausado
        self.b_pausa.label.set_text("Continuar" if self.pausado else "Pausar")
        self.fig.canvas.draw_idle()

    def reiniciar(self, *_a):
        cen = self.r_cenario.value_selected
        par = self.r_parede.value_selected
        fon = self.r_fonte.value_selected
        f, vao, esp = float(self.s_freq.val), int(self.s_vao.val), int(self.s_esp.val)
        self.sim = F.SimulacaoFDTD(cen, f, vao, par, esp, fon)
        self.ref = F.SimulacaoFDTD(F.CENARIOS[0], f, vao, par, esp, fon,
                                   receptor=self.sim.geo.receptor)
        self.img.set_data(self.sim.ez)
        self._desenhar_geometria()
        self.l_ref.set_data([], [])
        self.l_atual.set_data([], [])
        self.barra_atual[0].set_width(0.0)
        self.t_se.set_text("medindo…")
        self.t_se2.set_text("")
        self.fig.canvas.draw_idle()

    def _desenhar_geometria(self):
        s, g = self.sim, self.sim.geo
        ax_vao = s.cenario in ("Parede com abertura", "Gaiola com abertura")
        self.s_vao.set_active(ax_vao and self.app.ativa is self)
        self.s_esp.set_active(s.cenario != F.CENARIOS[0] and self.app.ativa is self)
        self.s_vao.label.set_color(INK2 if ax_vao else "#a3adb7")
        self.s_esp.label.set_color(INK2 if s.cenario != F.CENARIOS[0] else "#a3adb7")

        # material da parede (camada colorida sobre o mapa)
        rgba = np.zeros((F.NY, F.NX, 4))
        cor = {F.PAREDES[0]: (0.07, 0.09, 0.11, 1.0),
               F.PAREDES[1]: (0.55, 0.60, 0.66, 0.60),
               F.PAREDES[2]: (0.93, 0.85, 0.45, 0.45)}[s.tipo_parede]
        rgba[g.parede] = cor
        self.mat_img.set_data(rgba)

        sx, sy = g.fonte
        rx, ry = g.receptor
        if s.tipo_fonte == F.FONTES[0]:
            self.marc_fonte.set_data([], [])
            self.linha_fonte.set_data([F.X_FONTE_PLANA] * 2, [F.NY * 0.2, F.NY * 0.8])
            self.txt_fonte.set_text("ONDA PLANA →")
            self.txt_fonte.set_position((F.X_FONTE_PLANA + 3, F.NY * 0.82))
        else:
            self.linha_fonte.set_data([], [])
            self.marc_fonte.set_data([sx], [sy])
            self.txt_fonte.set_text("FONTE")
            self.txt_fonte.set_position((sx + 4, sy + 7))
        self.marc_rec.set_data([rx], [ry])
        self.txt_rec.set_position((rx + 4, ry + 7))

        if self.caixa_gaiola is not None:
            self.caixa_gaiola.remove()
            self.caixa_gaiola = None
        if g.gaiola:
            x0, x1, y0, y1 = g.gaiola
            self.caixa_gaiola = Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="#f8f9fa",
                                          lw=1.0, ls="--", alpha=0.7, zorder=6)
            self.ax_campo.add_patch(self.caixa_gaiola)

        nome = {F.PAREDES[0]: "metal ideal", F.PAREDES[1]: "metal com perdas",
                F.PAREDES[2]: "isolante"}[s.tipo_parede]
        if s.cenario == F.CENARIOS[0]:
            self.txt_parede.set_text("")
        else:
            px = g.parede.nonzero()[1].mean()
            self.txt_parede.set_text(f"PAREDE: {nome} ({s.esp} cél.)")
            self.txt_parede.set_position((px if not g.gaiola else (g.gaiola[0] + g.gaiola[1]) / 2,
                                          F.NY - 9))
        lam = F.lambda_celulas(s.freq)
        txt = f"λ ≈ {lam:.1f} células"
        if ax_vao:
            txt += f"   •   vão = {s.vao} cél. = {s.vao / lam:.2f} λ"
        self.txt_lambda.set_text(txt)
        obs = OBSERVE[s.cenario]
        if s.cenario != F.CENARIOS[0] and OBSERVE_PAREDE[s.tipo_parede]:
            obs += "\n\n" + OBSERVE_PAREDE[s.tipo_parede]
        self.t_obs.set_text(quebrar(obs, 52))

    # ------------------------------------------------------------------------
    def quadro(self):
        if self.pausado:
            return
        s, r = self.sim, self.ref
        s.avancar()
        r.avancar()
        self.img.set_data(s.ez)
        if not r.hist:
            return
        t = np.asarray(s.t_hist) - s.t_hist[0]
        ref_rms = r.rms_receptor()
        if ref_rms < 1e-9:
            return
        vr = np.asarray(r.hist) / ref_rms
        vs = np.asarray(s.hist) / ref_rms
        self.l_ref.set_data(t, vr)
        self.l_atual.set_data(t, vs)
        lim = min(8.0, 1.15 * max(float(np.max(np.abs(vr))), float(np.max(np.abs(vs))), 1.4))
        self.ax_onda.set_ylim(-lim, lim * 1.5)

        if not s.em_regime():
            prog = int(100 * s.passo / s.passos_ate_regime())
            self.t_se.set_text(f"estabilizando… {prog}%")
            self.t_se2.set_text("a leitura só vale com a onda já em regime")
            self.barra_atual[0].set_width(0.0)
            return
        atual = s.rms_receptor()
        pct = 100.0 * atual / ref_rms
        self.barra_atual[0].set_width(pct)
        xmax = max(150.0, float(np.ceil(max(pct, 100.0) / 50.0) * 50.0))
        self.ax_barra.set_xlim(0, xmax)
        if s.cenario == F.CENARIOS[0]:
            self.t_se.set_text("0 dB - referência")
            self.t_se2.set_text("campo sem barreira = 100%")
            return
        se = 20.0 * np.log10(ref_rms / max(atual, 1e-12))
        if se >= 0:
            self.t_se.set_text(f"Atenuação: {se:.1f} dB")
            self.t_se2.set_text(f"restam {pct:.1f}% da amplitude no receptor")
        else:
            self.t_se.set_text(f"Reforço: {-se:.1f} dB")
            self.t_se2.set_text(f"{pct:.0f}% - reflexões concentram o campo")
