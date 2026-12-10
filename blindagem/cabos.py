"""Construções de cabos e impedância de transferência Zt (modelo didático).

A grandeza usada na indústria para comparar blindagens de cabos é a
impedância de transferência Zt (Ω/m): tensão induzida por metro no condutor
interno por ampère de corrente que circula na blindagem (IEC 62153-4).

    Zt(f) = Zd(f) + jω·Lt

Zd  - difusão da corrente através da parede do metal (Schelkunoff, tubo fino):
      Zd = Rdc · x / sinh(x),  x = (1+j)·t/δ,  Rdc = 1/(σ·K·2πa·t)
      cai com a frequência quando t > δ (efeito pelicular).
Lt  - indutância de transferência: vazamento pelas ABERTURAS (furos da malha,
      emenda/sobreposição da folha). Sobe com a frequência (+20 dB/década).

Os valores de Lt abaixo são ordens de grandeza típicas, escolhidas para fins
didáticos (não substituem a medição do cabo real). Referências: Schelkunoff
(1934); Vance, *Coupling to Shielded Cables* (1978); IEC 62153-4-x.
"""
from __future__ import annotations

import numpy as np

from .fisica import Material, profundidade_penetracao

# Lt típico (H/m) - ordens de grandeza ilustrativas
LT_FOLHA = 0.5e-9          # sobreposição/emenda da folha
LT_MALHA_BASE = 6.0e-9     # × (1 − cobertura)
LT_FOLHA_MALHA = 0.10e-9   # folha sob a malha fecha as aberturas
FATOR_FOLHA_PARES = 0.2    # folha por par reduz o vazamento que chega aos pares

CABOS: dict[str, dict] = {
    "U/UTP": {
        "titulo": "U/UTP", "rotulo": "U/UTP - sem blindagem",
        "global": None, "pares_folha": False, "coax": False, "raio_m": 3.5e-3,
        "resumo": "Nenhuma camada metálica. O trançamento e o receptor diferencial "
                  "são a única defesa (não modelados aqui).",
    },
    "F/UTP": {
        "titulo": "F/UTP", "rotulo": "F/UTP - folha global",
        "global": "folha", "pares_folha": False, "coax": False, "raio_m": 3.5e-3,
        "resumo": "Folha contínua em volta de todos os pares: sem furos, mas com "
                  "emenda e resistência relativamente alta.",
    },
    "U/FTP": {
        "titulo": "U/FTP", "rotulo": "U/FTP - folha em cada par",
        "global": None, "pares_folha": True, "coax": False, "raio_m": 3.5e-3,
        "resumo": "Cada par tem a sua folha: isola um par do outro, mas não existe "
                  "blindagem comum contra o campo externo.",
    },
    "SF/UTP": {
        "titulo": "SF/UTP", "rotulo": "SF/UTP - malha + folha globais",
        "global": "folha+malha", "pares_folha": False, "coax": False, "raio_m": 3.5e-3,
        "resumo": "Malha (baixa resistência) sobre folha (sem furos): cada camada "
                  "cobre a fraqueza da outra.",
    },
    "S/FTP": {
        "titulo": "S/FTP", "rotulo": "S/FTP - malha global + folha/par",
        "global": "malha", "pares_folha": True, "coax": False, "raio_m": 3.5e-3,
        "resumo": "Malha global e folha em cada par: o que passa pelos furos da malha "
                  "ainda encontra a folha do par.",
    },
    "Coaxial": {
        "titulo": "Coaxial", "rotulo": "Coaxial - malha sobre dielétrico",
        "global": "malha", "pares_folha": False, "coax": True, "raio_m": 2.4e-3,
        "resumo": "A malha envolve o dielétrico e o condutor central; o campo "
                  "externo só chega ao centro pelos furos e pela difusão.",
    },
}


def _zd_tubo(f, mat: Material, t: float, a: float, K: float):
    delta = profundidade_penetracao(f, mat.sigma, mat.mu_r)
    rdc = 1.0 / (mat.sigma * K * 2.0 * np.pi * a * t)
    x = (1.0 + 1.0j) * t / delta
    return rdc * x / np.sinh(x), rdc


def impedancia_transferencia(f, cfg: dict, mat: Material, t: float, K: float):
    """Zt do cabo (Ω/m). Retorna None se não há blindagem global."""
    glob = cfg["global"]
    if glob is None:
        return None
    f = np.asarray(f, dtype=float)
    a = cfg["raio_m"]
    omega = 2.0 * np.pi * f

    if glob == "folha":
        zd, rdc = _zd_tubo(f, mat, t, a, 1.0)
        lt = LT_FOLHA
    elif glob == "malha":
        zd, rdc = _zd_tubo(f, mat, t, a, K)
        lt = LT_MALHA_BASE * (1.0 - K)
        if cfg["pares_folha"]:
            lt *= FATOR_FOLHA_PARES
    else:  # folha + malha: caminhos de corrente em paralelo
        zd_f, rdc_f = _zd_tubo(f, mat, t, a, 1.0)
        zd_m, rdc_m = _zd_tubo(f, mat, t, a, K)
        zd = 1.0 / (1.0 / zd_f + 1.0 / zd_m)
        rdc = 1.0 / (1.0 / rdc_f + 1.0 / rdc_m)
        lt = LT_FOLHA_MALHA

    jwlt = 1.0j * omega * lt
    return {"Zt": zd + jwlt, "Zd": zd, "wLt": np.abs(jwlt) + 0.0 * f, "Rdc": rdc, "Lt": lt}
