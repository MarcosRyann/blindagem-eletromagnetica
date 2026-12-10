"""Gera PNGs das 3 abas em capturas/ (úteis para slides)."""
import os
import matplotlib
matplotlib.use("Agg")
from blindagem.app import Aplicativo

os.makedirs("capturas", exist_ok=True)
app = Aplicativo()
onda, mat, cabo = app.abas
app.ir_para(0)
onda.r_cenario.set_active(4)
for _ in range(140):
    onda.quadro()
app.fig.savefig("capturas/aba1_onda_barreira.png", dpi=110)
app.ir_para(1)
mat.aplicar_preset("Celular no papel-alumínio")
app.fig.savefig("capturas/aba2_material.png", dpi=110)
app.ir_para(2)
cabo.r_cab.set_active(4)
app.fig.savefig("capturas/aba3_cabo.png", dpi=110)
print("Capturas salvas em capturas/")
