"""Aba 3 - Cabo blindado: construção, campo nas aberturas e impedância de transferência."""
from __future__ import annotations

import numpy as np

from . import cabos as C
from . import desenho_cabo as D
from . import eletrostatica as ES
from . import fisica as P
from .ui import FAINT, INK, INK2, LARANJA, MUTED, TEAL, Aba, quebrar, radio, slider

MATERIAIS_CABO = ["Cobre", "Alumínio", "Inox 304"]
COR_LINHAS = {"F/UTP": "#c9a227", "SF/UTP": "#3e7ec2", "S/FTP": "#3f9f68", "Coaxial": "#9b6b45"}


def _db(frac: float) -> str:
    if frac <= 1e-4:
        return "≈ 0 (< −80 dB)"
    return f"{frac * 100:.2g}%  ({20 * np.log10(frac):.0f} dB)"


class AbaCabo(Aba):
    titulo = "3 · CABO BLINDADO"
    subtitulo = ("Caso prático: um cabo de dados num ambiente com campo externo. A blindagem real é "
                 "decidida pelas aberturas (furos da malha, emendas) e pela impedância de transferência Zt.")

    def __init__(self, app):
        super().__init__(app)
        fig = self.fig
        self.freqs = np.logspace(4, 9, 300)

        self.ax_sec = self.novo_eixo([0.04, 0.355, 0.285, 0.50])
        self.ax_cut = self.novo_eixo([0.345, 0.575, 0.325, 0.285])
        self.ax_zt = self.novo_eixo([0.725, 0.50, 0.25, 0.345], facecolor="white")
        self.t_cap = self.novo_texto(0.345, 0.395, "", fontsize=8.6, color=MUTED, va="top")
        self.t_leit = self.novo_texto(0.345, 0.545, "", fontsize=9.6, color=INK, va="top")
        self.t_nota = self.novo_texto(0.725, 0.435, "", fontsize=8.5, color=INK2, va="top")

        ax, self.r_cab = radio(fig, [0.04, 0.04, 0.19, 0.235], "CONSTRUÇÃO", list(C.CABOS), 1, 9.0)
        self.artistas.append(ax)
        ax, self.r_mat = radio(fig, [0.25, 0.125, 0.115, 0.15], "METAL", MATERIAIS_CABO, 0, 9.0)
        self.artistas.append(ax)
        ax, self.r_vis = radio(fig, [0.25, 0.04, 0.115, 0.075], "VISTA", ["campo", "simples"], 0, 8.6)
        self.artistas.append(ax)
        self.widgets += [self.r_cab, self.r_mat, self.r_vis]
        for r in (self.r_cab, self.r_mat, self.r_vis):
            r.on_clicked(self.atualizar)

        ax, self.s_f = slider(fig, [0.46, 0.215, 0.185, 0.026], "Frequência", 4.0, 9.0, 7.0, 0.05)
        self.registrar(ax, self.s_f)
        ax, self.s_t = slider(fig, [0.46, 0.150, 0.185, 0.026], "Espessura", 5, 150, 25, 1)
        self.registrar(ax, self.s_t)
        ax, self.s_K = slider(fig, [0.46, 0.085, 0.185, 0.026], "Cobertura", 50, 98, 85, 1)
        self.registrar(ax, self.s_K)
        for s in (self.s_f, self.s_t, self.s_K):
            s.on_changed(self.atualizar)

        self.t_dica = self.novo_texto(
            0.725, 0.295,
            "", fontsize=8.2, color=FAINT, va="top")
        self.atualizar()

    # ------------------------------------------------------------------------
    def atualizar(self, *_a):
        nome = self.r_cab.value_selected
        cfg = C.CABOS[nome]
        mat = P.MATERIAIS[self.r_mat.value_selected]
        f = 10.0 ** float(self.s_f.val)
        t = float(self.s_t.val) * 1e-6
        K = float(self.s_K.val) / 100.0
        com_malha = cfg["global"] in ("malha", "folha+malha")
        com_metal = cfg["global"] is not None or cfg["pares_folha"]

        self.s_f.valtext.set_text(P.formatar_freq(f))
        self.s_t.valtext.set_text(f"{t * 1e6:.0f} µm")
        self.s_K.valtext.set_text(f"{K * 100:.0f}%" if com_malha else "-")
        self.s_K.set_active(com_malha and self.app.ativa is self)
        self.s_K.label.set_color(INK2 if com_malha else "#a3adb7")
        self.s_t.set_active(com_metal and self.app.ativa is self)
        self.s_t.label.set_color(INK2 if com_metal else "#a3adb7")

        campo = ES.resolver(nome, cfg, K)
        mostrar_campo = self.r_vis.value_selected == "campo"
        D.desenhar_corte(self.ax_sec, cfg, mat.cor, K, campo if mostrar_campo else None)
        D.desenhar_descascado(self.ax_cut, cfg, mat.cor, mat.nome)
        self.ax_sec.set_title(
            "Corte transversal e linhas de campo elétrico" if mostrar_campo else "Corte transversal",
            loc="left", fontsize=10.5, fontweight="bold", color=INK, pad=6)
        self.t_cap.set_text(quebrar(
            "Claro = campo forte, escuro = campo fraco (escala √). Folha contínua: o campo "
            "termina na superfície. Malha: dedos de campo entram pelos furos. "
            "Mostra só o efeito geométrico das aberturas (quase-estático)." if mostrar_campo else
            "Camadas: capa externa, malha (fios), folha, e quatro pares trançados.", 66))

        # ---- Zt ----------------------------------------------------------
        ax = self.ax_zt
        ax.clear()
        ax.set_xscale("log")
        ax.set_yscale("log")
        zt_sel = C.impedancia_transferencia(self.freqs, cfg, mat, t, K)
        for outro in COR_LINHAS:
            if outro == nome:
                continue
            z = C.impedancia_transferencia(self.freqs, C.CABOS[outro], mat, t, K)
            ax.plot(self.freqs, np.abs(z["Zt"]) * 1e3, color=COR_LINHAS[outro], lw=1.3, alpha=0.55)
            ax.text(self.freqs[-1] * 1.04, np.abs(z["Zt"][-1]) * 1e3, outro, fontsize=7.2,
                    color=COR_LINHAS[outro], va="center", alpha=0.9)
        leitura = ""
        if zt_sel is not None:
            ztf = C.impedancia_transferencia(f, cfg, mat, t, K)
            zt_abs = float(np.abs(ztf["Zt"])) * 1e3
            zd_abs = float(np.abs(ztf["Zd"])) * 1e3
            wl = float(ztf["wLt"]) * 1e3
            cor = COR_LINHAS.get(nome, TEAL)
            ax.plot(self.freqs, np.abs(zt_sel["Zd"]) * 1e3, color=cor, lw=1.2, ls=":")
            ax.plot(self.freqs, zt_sel["wLt"] * 1e3, color=cor, lw=1.2, ls="--")
            ax.plot(self.freqs, np.abs(zt_sel["Zt"]) * 1e3, color=cor, lw=3.0)
            ax.plot([f], [zt_abs], "o", ms=9, color=cor, mec="white", mew=1.4, zorder=6)
            ax.text(self.freqs[-1] * 1.04, np.abs(zt_sel["Zt"][-1]) * 1e3, nome, fontsize=8.2,
                    color=cor, weight="bold", va="center")
            ruido_mv = zt_abs  # mΩ/m × 1 A × 1 m = mV
            leitura = (f"Zt({P.formatar_freq(f)}) = {zt_abs:.3g} mΩ/m\n"
                       f"   difusão Zd = {zd_abs:.3g}   |   aberturas ωLt = {wl:.3g} mΩ/m\n"
                       f"Ruído induzido (1 A na blindagem, 1 m de cabo): {ruido_mv:.3g} mV\n")
        else:
            if nome == "U/FTP":
                leitura = ("Sem blindagem global: Zt não se aplica.\n"
                           "As folhas por par isolam um par do outro, mas o campo externo\n"
                           "ainda induz ruído na capa comum e nos pares.\n")
            else:
                leitura = ("Sem nenhuma camada metálica: o campo chega inteiro aos condutores.\n"
                           "Só o trançamento + receptor diferencial ajudam (não modelados).\n")
        ax.axvline(f, color="#263341", lw=1.0, ls=":")
        ax.set_xlim(1e4, 1e9 * 3.0)
        ax.set_ylim(1.0, 1e5)
        ax.set_xlabel("frequência (Hz)", fontsize=8.5)
        ax.set_ylabel("Zt (mΩ/m) - menor é melhor", fontsize=8.5)
        ax.grid(True, which="both", alpha=0.2)
        ax.tick_params(labelsize=8)
        ax.set_title("Impedância de transferência", loc="left", fontsize=10.5,
                     fontweight="bold", pad=7)
        if zt_sel is not None:
            ax.text(0.02, 0.97, "linha cheia: Zt   ··· difusão (metal)   - - aberturas (ωLt)",
                    transform=ax.transAxes, fontsize=7.2, color=MUTED, va="top")

        # ---- leituras de campo ----------------------------------------------
        leitura += f"Campo logo atrás da blindagem global: {_db(campo['vazamento'])}\n" \
            if cfg["global"] else ""
        leitura += f"Campo na região dos condutores: {_db(campo['penetracao'])}"
        self.t_leit.set_text(leitura)
        self.t_nota.set_text(quebrar(
            cfg["resumo"] + "\n\nDifusão (Zd) cai com a frequência quando t > δ. Aberturas (ωLt) "
            "sobem 20 dB/década: em alta frequência o furo manda mais que o metal.", 48))
        self.t_dica.set_text("")
        self.fig.canvas.draw_idle()
