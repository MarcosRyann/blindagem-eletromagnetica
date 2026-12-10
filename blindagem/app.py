"""Janela principal: abas, atalhos e animação."""
from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

from .aba_cabo import AbaCabo
from .aba_material import AbaMaterial
from .aba_onda import AbaOnda
from .ui import BG, GRAY_BG, INK, INK2, MUTED, TEAL_BG, botao

ATALHOS_LIVRES = ("keymap.back", "keymap.forward", "keymap.home", "keymap.pan", "keymap.zoom",
                  "keymap.save", "keymap.grid", "keymap.grid_minor", "keymap.yscale",
                  "keymap.xscale", "keymap.copy")


class Aplicativo:
    def __init__(self, tamanho=(16.0, 9.0), dpi=100):
        plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "toolbar": "None"})
        for k in ATALHOS_LIVRES:
            if k in plt.rcParams:
                plt.rcParams[k] = []
        self.fig = plt.figure(figsize=tamanho, dpi=dpi, facecolor=BG)
        try:
            self.fig.canvas.manager.set_window_title("Blindagem eletromagnética")
        except Exception:
            pass
        self.ativa = None
        self.fig.text(0.035, 0.965, "BLINDAGEM ELETROMAGNÉTICA", fontsize=20, fontweight="bold",
                      color=INK, va="center")
        self.sub = self.fig.text(0.035, 0.925, "", fontsize=9.6, color=MUTED, va="center")

        self.abas = []
        self.botoes = []
        # criação em ordem; self.ativa é definida antes para os sliders conhecerem a aba
        self.ativa = None
        self.abas.append(AbaOnda(self))
        self.abas.append(AbaMaterial(self))
        self.abas.append(AbaCabo(self))
        for i, aba in enumerate(self.abas):
            ax, b = botao(self.fig, [0.545 + i * 0.152, 0.945, 0.145, 0.04], aba.titulo,
                          GRAY_BG, "#d6dfe6", 8.8)
            b.on_clicked(lambda _e, k=i: self.ir_para(k))
            self.botoes.append((ax, b))
        self.fig.canvas.mpl_connect("key_press_event", self.tecla)
        self.ir_para(0)
        self.anim = FuncAnimation(self.fig, self._quadro, interval=30, blit=False,
                                  cache_frame_data=False)

    def ir_para(self, k: int) -> None:
        for i, aba in enumerate(self.abas):
            aba.mostrar(i == k)
        self.ativa = self.abas[k]
        for i, (ax, b) in enumerate(self.botoes):
            ax.set_facecolor(TEAL_BG if i == k else GRAY_BG)
            b.color = TEAL_BG if i == k else GRAY_BG
        self.sub.set_text(self.ativa.subtitulo)
        # reaplica estados dependentes da aba ativa
        if hasattr(self.ativa, "atualizar"):
            self.ativa.atualizar()
        else:
            self.ativa._desenhar_geometria()
        self.fig.canvas.draw_idle()

    def tecla(self, ev) -> None:
        if ev.key in ("1", "2", "3"):
            self.ir_para(int(ev.key) - 1)
        elif ev.key == " " and isinstance(self.ativa, AbaOnda):
            self.ativa.alternar_pausa()
        elif ev.key in ("r", "R") and isinstance(self.ativa, AbaOnda):
            self.ativa.reiniciar()
        elif ev.key in ("f", "F11"):
            try:
                self.fig.canvas.manager.full_screen_toggle()
            except Exception:
                pass

    def _quadro(self, _i):
        if isinstance(self.ativa, AbaOnda):
            self.ativa.quadro()
        return []


def main() -> None:
    app = Aplicativo()
    _ = app
    plt.show()
