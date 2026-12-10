"""FDTD 2D (modo TMz) para o cenário "onda × barreira".

Unidades normalizadas (ε = μ = 1, Δx = 1 célula). A frequência da fonte é dada
em ciclos por PASSO de tempo, por isso o comprimento de onda é

        λ = (c·Δt/Δx) / f   células       (≈ 19,6 células para f = 0,018)

Paredes: condutor ideal (PEC), metal com perdas (δ fixo em células, o que
mostra o efeito pelicular) ou isolante (ε_r = 4).
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass

import numpy as np

NX, NY = 220, 132
DX = DY = EPS = MU = 1.0
C0 = 1.0 / np.sqrt(EPS * MU)
DT = 0.5 * min(DX, DY) / (C0 * np.sqrt(2.0))
PASSOS_POR_QUADRO = 8
HISTORICO = 420
DELTA_METAL = 2.0          # profundidade de penetração do "metal com perdas" (células)
EPS_ISOLANTE = 4.0
X_FONTE_PLANA = 26

CENARIOS = ["Sem blindagem", "Parede metálica", "Parede com abertura",
            "Gaiola fechada", "Gaiola com abertura"]
PAREDES = ["Metal ideal (PEC)", "Metal com perdas", "Isolante (plástico)"]
FONTES = ["Onda plana (distante)", "Fonte pontual (próxima)"]


def lambda_celulas(f: float) -> float:
    return (C0 * DT / DX) / f


@dataclass
class Geometria:
    parede: np.ndarray
    receptor: tuple[int, int]
    fonte: tuple[int, int]
    gaiola: tuple[int, int, int, int] | None = None


def construir_geometria(cenario: str, vao: int, esp: int) -> Geometria:
    parede = np.zeros((NY, NX), dtype=bool)
    cy = NY // 2
    fonte = (18, cy)
    gaiola = None
    if cenario == "Sem blindagem":
        receptor = (int(NX * 0.80), cy)
    elif cenario in ("Parede metálica", "Parede com abertura"):
        wx = int(NX * 0.56)
        if cenario == "Parede metálica":
            parede[10:NY - 10, wx:wx + esp] = True
        else:
            meio = max(3, vao // 2)
            parede[10:cy - meio, wx:wx + esp] = True
            parede[cy + meio:NY - 10, wx:wx + esp] = True
        receptor = (int(NX * 0.80), cy)
    else:
        x0, x1 = int(NX * 0.60), int(NX * 0.88)
        y0, y1 = int(NY * 0.25), int(NY * 0.75)
        parede[y0:y0 + esp, x0:x1 + 1] = True
        parede[y1 - esp:y1, x0:x1 + 1] = True
        parede[y0:y1, x1 - esp:x1] = True
        if cenario == "Gaiola fechada":
            parede[y0:y1, x0:x0 + esp] = True
        else:
            meio = max(3, vao // 2)
            parede[y0:cy - meio, x0:x0 + esp] = True
            parede[cy + meio:y1, x0:x0 + esp] = True
        receptor = ((x0 + x1) // 2, cy)
        gaiola = (x0, x1, y0, y1)
    return Geometria(parede, receptor, fonte, gaiola)


class SimulacaoFDTD:
    def __init__(self, cenario: str, freq: float, vao: int, parede: str,
                 esp: int, fonte: str, receptor: tuple[int, int] | None = None):
        self.cenario, self.freq, self.vao = cenario, float(freq), int(vao)
        self.tipo_parede, self.esp, self.tipo_fonte = parede, int(esp), fonte
        self.geo = construir_geometria(cenario, self.vao, self.esp)
        if receptor is not None:
            self.geo.receptor = receptor
        self.parede = self.geo.parede
        self.ez = np.zeros((NY, NX))
        self.hx = np.zeros((NY - 1, NX))
        self.hy = np.zeros((NY, NX - 1))
        self.passo = 0
        self.hist = deque(maxlen=HISTORICO)
        self.t_hist = deque(maxlen=HISTORICO)
        self._amortecimento()
        self._materiais()
        sy = np.arange(NY)
        self.perfil = np.exp(-((sy - NY // 2) / 28.0) ** 2)

    # -- materiais ---------------------------------------------------------
    def _materiais(self) -> None:
        eps = np.full((NY, NX), EPS)
        self.ca = np.ones((NY, NX))
        self.pec = np.zeros((NY, NX), dtype=bool)
        if self.tipo_parede == PAREDES[0]:
            self.pec = self.parede.copy()
        elif self.tipo_parede == PAREDES[1]:
            omega = 2.0 * np.pi * self.freq / DT
            sigma = 2.0 / (omega * MU * DELTA_METAL ** 2)
            self.sigma = sigma
            self.ca[self.parede] = np.exp(-sigma * DT / EPS)
        else:
            eps[self.parede] = EPS_ISOLANTE
        # coeficiente de Ez: metal com perdas → (1 − ca)/σ ; demais células → Δt/ε
        if self.tipo_parede == PAREDES[1]:
            self.cb = np.full((NY, NX), DT / EPS)
            self.cb[self.parede] = (1.0 - self.ca[self.parede]) / self.sigma
        else:
            self.cb = DT / eps

    def _amortecimento(self) -> None:
        prof = 18
        x, y = np.arange(NX), np.arange(NY)
        dx_b = np.minimum(x, NX - 1 - x)
        dy_b = np.minimum(y, NY - 1 - y)
        sx = np.clip((prof - dx_b) / prof, 0.0, 1.0)
        sy = np.clip((prof - dy_b) / prof, 0.0, 1.0)
        self.damp_e = np.exp(-0.055 * (sy[:, None] ** 2 + sx[None, :] ** 2))
        self.damp_hx = self.damp_e[:-1, :]
        self.damp_hy = self.damp_e[:, :-1]

    # -- passo -------------------------------------------------------------
    def passo_fdtd(self) -> None:
        self.hx -= (DT / (MU * DY)) * (self.ez[1:, :] - self.ez[:-1, :])
        self.hy += (DT / (MU * DX)) * (self.ez[:, 1:] - self.ez[:, :-1])
        rot = ((self.hy[1:-1, 1:] - self.hy[1:-1, :-1]) / DX
               - (self.hx[1:, 1:-1] - self.hx[:-1, 1:-1]) / DY)
        self.ez[1:-1, 1:-1] = (self.ca[1:-1, 1:-1] * self.ez[1:-1, 1:-1]
                               + self.cb[1:-1, 1:-1] * rot)

        rampa = min(1.0, self.passo / 40.0)
        s = np.sin(2.0 * np.pi * self.freq * self.passo)
        if self.tipo_fonte == FONTES[0]:      # folha de corrente → onda plana (feixe)
            self.ez[:, X_FONTE_PLANA] += 0.32 * rampa * s * self.perfil
        else:                                 # fonte pontual
            sx, sy = self.geo.fonte
            self.ez[sy, sx] = 0.72 * rampa * s

        self.ez[self.pec] = 0.0
        self.ez *= self.damp_e
        self.hx *= self.damp_hx
        self.hy *= self.damp_hy

        self.passo += 1
        rx, ry = self.geo.receptor
        self.hist.append(float(self.ez[ry, rx]))
        self.t_hist.append(self.passo)

    def avancar(self, n: int = PASSOS_POR_QUADRO) -> None:
        for _ in range(n):
            self.passo_fdtd()

    # -- medidas -----------------------------------------------------------
    def passos_ate_regime(self) -> int:
        return int(380 + 5.0 / self.freq)

    def em_regime(self) -> bool:
        return self.passo >= self.passos_ate_regime()

    def rms_receptor(self) -> float:
        """RMS sobre um número inteiro (≈3) de períodos - evita oscilação na leitura."""
        n = min(len(self.hist), int(round(3.0 / self.freq)))
        if n < 20:
            return 0.0
        v = np.asarray(self.hist, dtype=float)[-n:]
        return float(np.sqrt(np.mean(v ** 2)))
