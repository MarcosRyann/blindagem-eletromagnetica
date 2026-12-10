"""Física da blindagem de chapas metálicas (sem dependência de interface).

Modelo de Schelkunoff para uma lâmina condutora de espessura t:

    SE = R + A + B                  [dB]

    A = 8,686 · t / δ               absorção (profundidade de penetração δ)
    R = 20·log10( |Zw+Zm|² / (4·|Zw|·|Zm|) )    reflexão nas duas faces
    B = 20·log10| 1 − ρ²·e^(−2γt) | reflexões múltiplas (correção)

Zw = impedância de onda da fonte (onda plana, campo E próximo ou H próximo)
Zm = impedância intrínseca do metal, ρ = (Zm − Zw)/(Zm + Zw), γ = (1+j)/δ.
Para bons condutores (σ >> ωε). Referência: Ott, *Electromagnetic Compatibility
Engineering* (Wiley, 2009), cap. 6; Schelkunoff (1943).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

MU0 = 4.0e-7 * np.pi
EPS0 = 8.8541878128e-12
C0 = 299_792_458.0
ETA0 = float(np.sqrt(MU0 / EPS0))  # ≈ 376,73 Ω


@dataclass(frozen=True)
class Material:
    nome: str
    sigma: float      # condutividade (S/m)
    mu_r: float       # permeabilidade relativa (constante - aproximação)
    cor: str
    nota: str = ""


MATERIAIS: dict[str, Material] = {
    "Cobre": Material("Cobre", 5.8e7, 1.0, "#c77b45"),
    "Alumínio": Material("Alumínio", 3.5e7, 1.0, "#7f93a6"),
    "Aço carbono": Material(
        "Aço carbono", 1.0e7, 200.0, "#4f5d6b",
        "μr ≈ 200 (constante); varia muito com a liga e o campo.",
    ),
    "Inox 304": Material("Inox 304", 1.4e6, 1.0, "#8a97a3", "não magnético"),
    "Mu-metal": Material(
        "Mu-metal", 1.6e6, 20000.0, "#7a5aa6",
        "μr cai com a frequência; valor constante é só ordem de grandeza.",
    ),
}

FONTES = {
    "Onda plana": "plana",
    "Campo E próximo": "E",
    "Campo H próximo": "H",
}


def profundidade_penetracao(f, sigma: float, mu_r: float = 1.0):
    """δ = 1/√(π f μ σ), em metros."""
    f = np.asarray(f, dtype=float)
    return 1.0 / np.sqrt(np.pi * f * MU0 * mu_r * sigma)


def impedancia_onda(f, tipo: str, r: float):
    """Impedância de onda da fonte a distância r (m).

    plana : η0 (campo distante)
    E     : η0·max(1, λ/2πr)   fonte elétrica (alta impedância) em campo próximo
    H     : η0·min(1, 2πr/λ)   fonte magnética (baixa impedância) em campo próximo
    """
    f = np.asarray(f, dtype=float)
    lam = C0 / f
    if tipo == "E":
        return ETA0 * np.maximum(1.0, lam / (2.0 * np.pi * r))
    if tipo == "H":
        return ETA0 * np.minimum(1.0, 2.0 * np.pi * r / lam)
    return ETA0 * np.ones_like(f)


def eficiencia_blindagem(f, mat: Material, t: float, tipo: str = "plana", r: float = 1.0):
    """Retorna dict com R, A, B e SE (dB) para a lâmina de espessura t (m)."""
    f = np.asarray(f, dtype=float)
    delta = profundidade_penetracao(f, mat.sigma, mat.mu_r)
    zw = impedancia_onda(f, tipo, r)
    omega = 2.0 * np.pi * f
    zm = np.sqrt(1j * omega * MU0 * mat.mu_r / mat.sigma)
    gamma = (1.0 + 1j) / delta

    reflexao = 20.0 * np.log10(np.abs(zw + zm) ** 2 / (4.0 * zw * np.abs(zm)))
    absorcao = 8.686 * t / delta
    rho2 = ((zm - zw) / (zm + zw)) ** 2
    multipla = 20.0 * np.log10(np.abs(1.0 - rho2 * np.exp(-2.0 * gamma * t)))
    return {
        "R": reflexao, "A": absorcao, "B": multipla,
        "SE": reflexao + absorcao + multipla, "delta": delta, "zw": zw,
    }


def folha_fina_db(mat: Material, t: float) -> float:
    """Limite de película fina (t << δ, onda plana): SE = 20·log10(1 + η0·σ·t/2)."""
    return float(20.0 * np.log10(1.0 + ETA0 * mat.sigma * t / 2.0))


def fracao_transmitida_pct(se_db: float) -> float:
    return float(100.0 * 10.0 ** (-se_db / 20.0))


def formatar_freq(f: float) -> str:
    if f >= 1e9:
        return f"{f / 1e9:.3g} GHz"
    if f >= 1e6:
        return f"{f / 1e6:.3g} MHz"
    if f >= 1e3:
        return f"{f / 1e3:.3g} kHz"
    return f"{f:.3g} Hz"


def formatar_espessura(t: float) -> str:
    return f"{t * 1e3:.2f} mm" if t >= 1e-3 else f"{t * 1e6:.3g} µm"


def formatar_pct(p: float) -> str:
    if p >= 1:
        return f"{p:.1f}%"
    if p >= 1e-3:
        return f"{p:.3f}%"
    return "< 0,001%"
