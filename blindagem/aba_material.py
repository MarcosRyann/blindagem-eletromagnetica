"""Aba 2 - Eficiência de blindagem de uma chapa (R + A + B)."""
from __future__ import annotations

import numpy as np

from . import fisica as P
from .ui import (BG, FAINT, INK, INK2, LARANJA, MUTED, TEAL, Aba, botao, quebrar,
                 radio, slider)

MARCAS = [(60, "rede\n60 Hz"), (1e6, "AM\n1 MHz"), (100e6, "FM\n100 MHz"),
          (900e6, "celular\n900 MHz"), (2.4e9, "Wi-Fi\n2,4 GHz")]
COR_R, COR_A, COR_SE = "#3e7ec2", LARANJA, "#17212b"

PRESETS = {
    "Celular no papel-alumínio": dict(mat="Alumínio", fonte="Onda plana", f=900e6, t=16e-6, r=1.0),
    "Cabo F/UTP (alumínio 25 µm)": dict(mat="Alumínio", fonte="Onda plana", f=10e6, t=25e-6, r=1.0),
    "Transformador 60 Hz (campo H)": dict(mat="Aço carbono", fonte="Campo H próximo", f=60.0, t=1e-3, r=0.3),
}


class AbaMaterial(Aba):
    titulo = "2 · MATERIAL (R + A + B)"
    subtitulo = ("Quanto uma chapa contínua blinda? Reflexão + absorção + reflexões múltiplas. "
                 "É o limite máximo - frestas e emendas reduzem muito esse valor.")

    def __init__(self, app):
        super().__init__(app)
        fig = self.fig
        self.freqs = np.logspace(1, 10, 500)

        self.ax_se = self.novo_eixo([0.07, 0.345, 0.56, 0.50], facecolor="white")
        self.ax_wf = self.novo_eixo([0.715, 0.545, 0.255, 0.30], facecolor="white")
        self.t_leitura = self.novo_texto(0.715, 0.49, "", fontsize=10.5, color=INK, va="top",
                                         family="DejaVu Sans")
        self.t_nota = self.novo_texto(0.715, 0.415, "", fontsize=8.6, color=INK2, va="top")

        names = list(P.MATERIAIS)
        ax, self.r_mat = radio(fig, [0.04, 0.045, 0.14, 0.235], "MATERIAL", names, 0)
        self.artistas.append(ax)
        ax, self.r_fonte = radio(fig, [0.20, 0.10, 0.14, 0.165], "FONTE DO CAMPO",
                                 list(P.FONTES), 0, 8.8)
        self.artistas.append(ax)
        self.widgets += [self.r_mat, self.r_fonte]
        for r in (self.r_mat, self.r_fonte):
            r.on_clicked(self.atualizar)

        ax, self.s_f = slider(fig, [0.425, 0.215, 0.20, 0.026], "Frequência", 1.0, 9.8, 6.0, 0.05)
        self.registrar(ax, self.s_f)
        ax, self.s_t = slider(fig, [0.425, 0.150, 0.20, 0.026], "Espessura", 0.0, 3.7, 1.4, 0.05)
        self.registrar(ax, self.s_t)
        ax, self.s_r = slider(fig, [0.425, 0.085, 0.20, 0.026], "Distância", -1.0, 1.0, 0.0, 0.05)
        self.registrar(ax, self.s_r)
        for s in (self.s_f, self.s_t, self.s_r):
            s.on_changed(self.atualizar)

        self.t_pre = self.novo_texto(0.715, 0.205, "EXEMPLOS PRONTOS", fontsize=9.5,
                                     weight="bold", color=INK)
        self.b_pre = {}
        for i, nome in enumerate(PRESETS):
            ax, b = botao(fig, [0.715, 0.150 - i * 0.052, 0.255, 0.043], nome,
                          "#dcebe9" if i == 0 else "#e1e7ed", "#c4dfdc", 8.8)
            self.registrar(ax, b)
            b.on_clicked(lambda _e, n=nome: self.aplicar_preset(n))
            self.b_pre[nome] = b

        self.atualizar()

    # ------------------------------------------------------------------------
    def estado(self):
        mat = P.MATERIAIS[self.r_mat.value_selected]
        tipo = P.FONTES[self.r_fonte.value_selected]
        f = 10.0 ** float(self.s_f.val)
        t = 10.0 ** float(self.s_t.val) * 1e-6
        r = 10.0 ** float(self.s_r.val)
        return mat, tipo, f, t, r

    def aplicar_preset(self, nome):
        p = PRESETS[nome]
        self.r_mat.set_active(list(P.MATERIAIS).index(p["mat"]))
        self.r_fonte.set_active(list(P.FONTES).index(p["fonte"]))
        self.s_f.set_val(round(np.log10(p["f"]) / 0.05) * 0.05)
        self.s_t.set_val(round(np.log10(p["t"] * 1e6) / 0.05) * 0.05)
        self.s_r.set_val(round(np.log10(p["r"]) / 0.05) * 0.05)
        self.atualizar()

    def atualizar(self, *_a):
        mat, tipo, f, t, r = self.estado()
        perto = tipo != "plana"
        self.s_r.set_active(perto and self.app.ativa is self)
        self.s_r.label.set_color(INK2 if perto else "#a3adb7")
        self.s_f.valtext.set_text(P.formatar_freq(f))
        self.s_t.valtext.set_text(P.formatar_espessura(t))
        self.s_r.valtext.set_text(f"{r:.2g} m" if perto else "-")

        curva = P.eficiencia_blindagem(self.freqs, mat, t, tipo, r)
        pt = P.eficiencia_blindagem(f, mat, t, tipo, r)
        R, A, B, SE = (float(pt[k]) for k in ("R", "A", "B", "SE"))

        # ---- curvas -------------------------------------------------------
        ax = self.ax_se
        ax.clear()
        ax.set_xscale("log")
        ax.fill_between(self.freqs, 0, np.maximum(curva["SE"], 0), color="#167c80", alpha=0.10)
        ax.plot(self.freqs, curva["R"], color=COR_R, lw=1.6, ls="--", label="R - reflexão")
        ax.plot(self.freqs, curva["A"], color=COR_A, lw=1.6, ls="--", label="A - absorção")
        ax.plot(self.freqs, curva["SE"], color=COR_SE, lw=2.8, label="SE total = R + A + B")
        ax.axvline(f, color="#263341", lw=1.0, ls=":")
        ax.plot([f], [SE], "o", ms=9, color=COR_SE, mec="white", mew=1.4, zorder=6)
        ymax = max(40.0, float(np.nanmax(curva["SE"])) * 1.12, float(np.nanmax(curva["R"])) * 1.05)
        ymax = min(ymax, 200.0)
        ax.set_xlim(10, 1e10)
        ax.set_ylim(0, ymax)
        ax.set_xlabel("frequência (Hz)", fontsize=9)
        ax.set_ylabel("atenuação (dB)", fontsize=9)
        ax.grid(True, which="both", alpha=0.2)
        ax.tick_params(labelsize=8.5)
        ax.legend(loc="upper right", fontsize=8.4, frameon=False)
        ax.set_title(f"{mat.nome} • {P.formatar_espessura(t)} • "
                     f"{self.r_fonte.value_selected}"
                     + (f" a {r:.2g} m" if tipo != "plana" else ""),
                     loc="left", fontsize=11, fontweight="bold", color=INK, pad=22)
        for fx, rot in MARCAS:
            ax.axvline(fx, color="#9aa6b2", lw=0.6, alpha=0.6)
            ax.text(fx, 1.012, rot, transform=ax.get_xaxis_transform(), ha="center", va="bottom",
                    fontsize=6.9, color=MUTED)
        # faixas de referência
        for nivel, rot in ((20, "20 dB"), (60, "60 dB"), (100, "100 dB")):
            if nivel < ymax:
                ax.axhline(nivel, color="#c3ccd4", lw=0.7)
                ax.text(10.6, nivel + ymax * 0.008, rot, fontsize=7.2, color=FAINT)

        # ---- cascata ------------------------------------------------------
        w = self.ax_wf
        w.clear()
        niveis = [(0, R, COR_R, "R"), (R, R + A, COR_A, "A"), (R + A, R + A + B, "#8d99a5", "B"),
                  (0, SE, "#167c80", "SE")]
        for i, (a0, a1, cor, rot) in enumerate(niveis):
            w.bar(i, a1 - a0, bottom=a0, color=cor, width=0.62)
            val = a1 - a0
            w.text(i, max(a0, a1) + max(R + A, SE, 1) * 0.02, f"{val:+.1f}" if rot == "B" else f"{val:.1f}",
                   ha="center", va="bottom", fontsize=8.6, weight="bold", color=INK)
        w.set_xticks(range(4), ["R", "A", "B", "SE"], fontsize=9)
        w.set_ylim(0, max(R + A, SE, 10) * 1.2)
        w.set_ylabel("dB acumulados", fontsize=8.5)
        w.tick_params(labelsize=8)
        w.grid(axis="y", alpha=0.2)
        w.set_title("De onde vem a atenuação (neste ponto)", loc="left", fontsize=10, fontweight="bold",
                    pad=7)

        # ---- leitura ----------------------------------------------------
        pct = P.fracao_transmitida_pct(SE)
        self.t_leitura.set_text(
            f"f = {P.formatar_freq(f)}    δ = {float(pt['delta']) * 1e6:.3g} µm    t/δ = {t / float(pt['delta']):.2g}\n"
            f"SE = {SE:.1f} dB   →   passa {P.formatar_pct(pct)} da amplitude")
        notas = []
        if mat.nota:
            notas.append(mat.nota)
        if tipo == "H" and f < 1e5:
            notas.append("Campo magnético de baixa frequência é o mais difícil de blindar: "
                         "só materiais de μr alto (aço, mu-metal) ou chapas grossas ajudam.")
        elif A < 10 and SE > 60:
            notas.append("Película fina: quem blinda aqui é a reflexão (R). A absorção só "
                          "importa quando t ≳ δ.")
        else:
            notas.append("Aumentar a espessura só ajuda quando t ≳ δ (absorção). Abaixo disso, a "
                         "reflexão domina.")
        notas.append("Limite ideal: chapa sem furos nem emendas. Na prática o vazamento por "
                     "aberturas (abas 1 e 3) costuma limitar a blindagem a 20–60 dB.")
        self.t_nota.set_text(quebrar("\n".join(notas), 50))
        self.fig.canvas.draw_idle()
