"""Verificações rápidas das fórmulas e do FDTD (py verificar.py)."""
import numpy as np

from blindagem import fisica as P
from blindagem import fdtd as F
from blindagem import eletrostatica as ES
from blindagem import cabos as C

cu, al = P.MATERIAIS["Cobre"], P.MATERIAIS["Alumínio"]
ok = lambda c, msg: print(("OK   " if c else "FALHA"), msg) or c
res = []

r = P.eficiencia_blindagem(1e5, cu, 25e-6)
res.append(ok(abs(r["SE"] - P.folha_fina_db(cu, 25e-6)) < 0.5,
              f"película fina (Cu 25 µm, 100 kHz): SE={r['SE']:.1f} dB = limite analítico {P.folha_fina_db(cu, 25e-6):.1f} dB"))
res.append(ok(abs(P.eficiencia_blindagem(1e3, cu, 1e-3, 'H', 1.0)['R'] - 44.6) < 0.3,
              "R campo H próximo (Cu, 1 kHz, 1 m) = 44,6 dB (Ott)"))
res.append(ok(abs(P.eficiencia_blindagem(1e5, cu, 1e-3, 'E', 1.0)['R'] - 172) < 1.0,
              "R campo E próximo (Cu, 100 kHz, 1 m) ≈ 172 dB (Ott)"))
res.append(ok(P.eficiencia_blindagem(1e6, cu, 1e-12)["SE"] < 0.5, "t → 0 ⇒ SE → 0 dB"))

lam = F.lambda_celulas(0.018)
s = F.SimulacaoFDTD("Sem blindagem", 0.018, 22, F.PAREDES[0], 4, F.FONTES[1])
s.avancar(900)
linha = s.ez[F.NY // 2, 30:150]
cruz = np.where(np.diff(np.sign(linha)) != 0)[0]
lam_med = 2 * np.mean(np.diff(cruz))
res.append(ok(abs(lam_med - lam) / lam < 0.05, f"λ medido no FDTD = {lam_med:.1f} cél. (teórico {lam:.1f})"))

def atenuacao(par, esp):
    a = F.SimulacaoFDTD("Parede metálica", 0.018, 22, par, esp, F.FONTES[0])
    b = F.SimulacaoFDTD("Sem blindagem", 0.018, 22, par, esp, F.FONTES[0], receptor=a.geo.receptor)
    a.avancar(1100); b.avancar(1100)
    return 20 * np.log10(b.rms_receptor() / a.rms_receptor())

se_metal = atenuacao(F.PAREDES[1], 4)
res.append(ok(abs(se_metal - 8.686 * 4 / F.DELTA_METAL) < 4,
              f"metal com perdas (t=4, δ=2): SE={se_metal:.1f} dB ≈ A=8,686·t/δ={8.686 * 4 / F.DELTA_METAL:.1f} dB"))
res.append(ok(atenuacao(F.PAREDES[2], 4) < 3, "isolante praticamente não atenua"))

cfg = C.CABOS["Coaxial"]
p50, p95 = ES.resolver("Coaxial", cfg, 0.5)["penetracao"], ES.resolver("Coaxial", cfg, 0.95)["penetracao"]
res.append(ok(p50 > p95, f"mais furos ⇒ mais campo no interior (50%: {p50:.2%} > 95%: {p95:.2%})"))
res.append(ok(ES.resolver("U/UTP", C.CABOS["U/UTP"], 0.85)["penetracao"] > 0.99, "sem blindagem: 100% do campo chega aos condutores"))
print("\nTudo certo." if all(res) else "\nHá verificações com falha.")
