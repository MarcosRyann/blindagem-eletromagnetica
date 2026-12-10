"""Campo elétrico externo uniforme em volta da seção transversal do cabo.

O corte do cabo é muito menor que o comprimento de onda (λ de 0,3 m a 3 km),
então, na seção transversal, o campo se comporta como um campo estático:
resolve-se a equação de Laplace  ∇²V = 0  com as placas em ±V0 (campo externo
vertical E0) e os condutores (blindagens) como regiões equipotenciais.

O que o mapa mostra é o efeito GEOMÉTRICO das aberturas: folha contínua não
deixa o campo entrar; a malha deixa "dedos" de campo entrarem pelos furos.
(Resistência finita e efeito pelicular aparecem na curva de Zt, não aqui.)
"""
from __future__ import annotations

import numpy as np

N = 181
C = N // 2
R_CAPA = 58          # raio externo da capa (células)
R_BLIND = 50         # raio da blindagem global
R_FOLHA_PAR = 15     # raio da folha individual de cada par
OFFSET_PAR = 22      # posição (±) dos 4 pares
R_MEDIDA = 10        # raio da região de medida (condutores do par)
ESPESSURA = 2

_cache: dict = {}


def _disco(cx, cy, r):
    yy, xx = np.mgrid[0:N, 0:N]
    return (xx - cx) ** 2 + (yy - cy) ** 2 <= r ** 2


def _anel(cx, cy, r, esp=ESPESSURA):
    yy, xx = np.mgrid[0:N, 0:N]
    d2 = (xx - cx) ** 2 + (yy - cy) ** 2
    return (d2 <= (r + esp / 2) ** 2) & (d2 >= (r - esp / 2) ** 2)


def furos_malha(cobertura: float):
    """Ângulos centrais e largura angular (rad) dos furos da malha.

    A fração de área aberta (1 − cobertura) é mantida; a largura mínima do
    furo é 2 células para ser resolvida pela grade.
    """
    aberto = max(1.0 - cobertura, 0.01)
    perimetro = 2.0 * np.pi * R_BLIND
    n = int(np.clip(round(perimetro * aberto / 2.0), 6, 28))
    n -= n % 2                                   # simetria em y → blindagem a 0 V
    largura = 2.0 * np.pi * aberto / n
    ang = (np.arange(n) + 0.5) * 2.0 * np.pi / n
    return ang, largura


def _anel_com_furos(cobertura: float):
    anel = _anel(C, C, R_BLIND)
    yy, xx = np.mgrid[0:N, 0:N]
    theta = np.arctan2(yy - C, xx - C)
    ang, larg = furos_malha(cobertura)
    for a in ang:
        dif = np.abs((theta - a + np.pi) % (2 * np.pi) - np.pi)
        anel &= ~(dif < larg / 2.0)
    return anel


def centros_pares():
    return [(C - OFFSET_PAR, C + OFFSET_PAR), (C + OFFSET_PAR, C + OFFSET_PAR),
            (C - OFFSET_PAR, C - OFFSET_PAR), (C + OFFSET_PAR, C - OFFSET_PAR)]


def construir_metal(cfg: dict, cobertura: float) -> np.ndarray:
    metal = np.zeros((N, N), dtype=bool)
    glob = cfg["global"]
    if glob in ("folha", "folha+malha"):
        metal |= _anel(C, C, R_BLIND - 3 if glob == "folha+malha" else R_BLIND)
    if glob in ("malha", "folha+malha"):
        metal |= _anel_com_furos(cobertura)
    if cfg["pares_folha"]:
        for (px, py) in centros_pares():
            metal |= _anel(px, py, R_FOLHA_PAR)
    return metal


def _sor(V, fixo, max_iter=1800, tol=2e-6, omega=1.94):
    ii, jj = np.indices(V.shape)
    livre = ~fixo
    vermelho = (((ii + jj) % 2) == 0) & livre
    preto = (((ii + jj) % 2) == 1) & livre
    mv, mp = vermelho[1:-1, 1:-1], preto[1:-1, 1:-1]
    for it in range(max_iter):
        antes = V[1:-1, 1:-1].copy() if it % 20 == 0 else None
        for m in (mv, mp):
            media = 0.25 * (V[:-2, 1:-1] + V[2:, 1:-1] + V[1:-1, :-2] + V[1:-1, 2:])
            interior = V[1:-1, 1:-1]
            interior[m] += omega * (media[m] - interior[m])
            V[:, 0] = V[:, 1]
            V[:, -1] = V[:, -2]
        if antes is not None and np.max(np.abs(V[1:-1, 1:-1] - antes)) < tol:
            break
    return V


def resolver(cfg_nome: str, cfg: dict, cobertura: float):
    """Retorna dict com mag (|E|/E0), Ex, Ey (normalizados), metal e a fração
    de campo que chega à região dos condutores (média de |E|/E0)."""
    chave = (cfg_nome, round(float(cobertura), 2))
    if chave in _cache:
        return _cache[chave]

    metal = construir_metal(cfg, cobertura)
    y = np.linspace(-1.0, 1.0, N)
    V = np.repeat(y[:, None], N, axis=1).copy()      # chute inicial: campo uniforme
    fixo = metal.copy()
    fixo[0, :] = True
    fixo[-1, :] = True
    V[metal] = 0.0
    V[0, :], V[-1, :] = -1.0, 1.0
    _sor(V, fixo)

    gy, gx = np.gradient(V)
    e0 = 2.0 / (N - 1)
    ex, ey = -gx / e0, -gy / e0
    mag = np.hypot(ex, ey)
    mag[metal] = 0.0

    if cfg["coax"]:
        regiao = _disco(C, C, R_MEDIDA)
    else:
        regiao = np.zeros((N, N), dtype=bool)
        for (px, py) in centros_pares():
            regiao |= _disco(px, py, R_MEDIDA)
    penetracao = float(np.mean(mag[regiao]))

    # campo logo atrás da blindagem global (mostra o vazamento pelos furos)
    yy, xx = np.mgrid[0:N, 0:N]
    d = np.hypot(xx - C, yy - C)
    atras = (d >= R_BLIND - 9) & (d <= R_BLIND - 5) & ~metal
    vazamento = float(np.mean(mag[atras])) if cfg["global"] else 1.0

    res = {"mag": mag, "ex": ex, "ey": ey, "metal": metal,
           "penetracao": penetracao, "vazamento": vazamento, "regiao": regiao}
    _cache[chave] = res
    return res
