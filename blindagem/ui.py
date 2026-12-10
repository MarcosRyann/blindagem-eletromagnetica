"""Pequenos utilitários de interface (matplotlib) e paleta."""
from __future__ import annotations

import textwrap

from matplotlib.widgets import Button, RadioButtons, Slider

BG = "#f3f5f7"
INK = "#17212b"
INK2 = "#263341"
MUTED = "#586775"
FAINT = "#7a8792"
TEAL = "#167c80"
TEAL_BG = "#d4e8e6"
GRAY_BG = "#e5e9ed"
LARANJA = "#d97935"
AZUL = "#3e7ec2"


def quebrar(texto: str, largura: int) -> str:
    """Quebra de linha manual (wrap do matplotlib não respeita a largura da caixa)."""
    return "\n".join(textwrap.fill(p, largura) for p in texto.split("\n"))


def radio(fig, rect, titulo, rotulos, ativo=0, fonte=9.0):
    ax = fig.add_axes(rect, facecolor=BG)
    ax.set_frame_on(False)
    try:   # matplotlib >= 3.7: tamanho do botão definido na criação
        r = RadioButtons(ax, rotulos, active=ativo, activecolor=TEAL, radio_props={"s": 70})
    except TypeError:
        r = RadioButtons(ax, rotulos, active=ativo, activecolor=TEAL)
    for lab in r.labels:
        lab.set_fontsize(fonte)
        lab.set_color(INK2)
    ax.set_title(titulo, loc="left", fontsize=9.5, fontweight="bold", color=INK, pad=4)
    return ax, r


def slider(fig, rect, rotulo, vmin, vmax, vinit, passo):
    ax = fig.add_axes(rect, facecolor="#dfe5ea")
    s = Slider(ax, rotulo, vmin, vmax, valinit=vinit, valstep=passo, color=TEAL)
    s.label.set_color(INK2)
    s.label.set_fontsize(9)
    s.valtext.set_color(INK)
    s.valtext.set_fontsize(9)
    return ax, s


def botao(fig, rect, texto, cor=TEAL_BG, hover="#c2dedb", fonte=9.0):
    ax = fig.add_axes(rect)
    b = Button(ax, texto, color=cor, hovercolor=hover)
    b.label.set_color(INK2)
    b.label.set_fontsize(fonte)
    return ax, b


class Aba:
    """Base: guarda artistas (eixos/textos) e widgets para mostrar/ocultar."""

    titulo = ""
    subtitulo = ""

    def __init__(self, app):
        self.app = app
        self.fig = app.fig
        self.artistas: list = []
        self.widgets: list = []

    def novo_eixo(self, rect, **kw):
        ax = self.fig.add_axes(rect, **kw)
        self.artistas.append(ax)
        return ax

    def novo_texto(self, x, y, s="", **kw):
        t = self.fig.text(x, y, s, **kw)
        self.artistas.append(t)
        return t

    def registrar(self, ax, widget):
        self.artistas.append(ax)
        self.widgets.append(widget)
        return widget

    def mostrar(self, sim: bool) -> None:
        for a in self.artistas:
            a.set_visible(sim)
        for w in self.widgets:
            # RadioButtons.set_active(i) escolhe um item; a propriedade .active liga/desliga o widget
            w.active = sim
