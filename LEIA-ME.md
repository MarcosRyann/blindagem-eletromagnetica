# Simulador de blindagem eletromagnética — v4

Aplicação interativa em Python para seminário, com **3 abas** que contam uma história:

1. **Onda × Barreira** — o mecanismo (FDTD 2D): reflexão, absorção na parede e vazamento por aberturas.
2. **Material (R + A + B)** — quanto uma chapa contínua blinda, em dB reais, por material, espessura e tipo de fonte.
3. **Cabo blindado** — o caso prático: onde o campo entra (furos da malha) e quanto ruído chega ao condutor (impedância de transferência Zt).

Mensagem central: **o metal quase nunca é o gargalo; as aberturas são.**

## Execução

```powershell
py -m pip install -r requirements.txt
py blindagem_fdtd.py
```

Teclas: `1` `2` `3` trocam de aba • `espaço` pausa • `R` reinicia • `F` tela cheia.
`py verificar.py` confere as fórmulas e o FDTD. `py gerar_capturas.py` salva PNGs em `capturas/`.

## O que mudou em relação à v3

- **Corrigido:** o rótulo de comprimento de onda estava errado (mostrava 56 células; o correto é ≈ 19,6 para f = 0,018, pois a frequência é em ciclos por passo de tempo).
- **Corrigido:** a tela de cabos usava só absorção (Aabs ≈ 10 dB para folha de 25 µm a 10 MHz), o que subestima muito a blindagem de um metal contínuo (reflexão domina, > 100 dB). Agora há o modelo completo R + A + B (aba 2) e a métrica própria de cabos, Zt (aba 3).
- Onda plana (feixe) como fonte padrão, mais fácil de entender que a fonte pontual (que continua disponível).
- Parede de **metal ideal**, **metal com perdas** (mostra o efeito pelicular) ou **isolante**, com espessura ajustável.
- Leitura em **dB** (e %), com espera até a onda entrar em regime.
- Cabos: vista descascada, corte transversal com **mapa de campo** nas aberturas, curva de Zt comparando todas as construções, exemplos prontos (celular no papel-alumínio etc.).

## Aba 1 — Onda × Barreira

FDTD 2D (modo TMz), unidades normalizadas, domínio com camada de amortecimento. O receptor é comparado com uma simulação de referência sem barreira: atenuação (dB) = 20·log10(RMS_livre / RMS_atual).

- A gaiola com abertura pode **reforçar** o campo: é ressonância da cavidade, efeito real em caixas com frestas.
- A espessura real de uma blindagem (µm) é muito menor que λ; por isso os dB reais vêm da aba 2, e esta aba é qualitativa.
- Verificação: no metal com perdas (t = 4, δ = 2 células) a atenuação medida (≈ 17 dB) concorda com A = 8,686·t/δ.

## Aba 2 — Material

Modelo de Schelkunoff para lâmina condutora: `SE = R + A + B`, com `A = 8,686·t/δ`, `R` nas duas faces e `B` (reflexões múltiplas). Fontes: onda plana, campo E próximo e campo H próximo (impedância de onda depende da distância).
Validado contra o limite de película fina e as fórmulas de Ott (`verificar.py`).

Cuidados: μr é tratado como constante (aço, mu-metal) — ordem de grandeza; o resultado é o **limite ideal** de chapa sem furos nem emendas.

## Aba 3 — Cabo blindado

- **Zt = Zd + jωLt.** Zd: difusão pela parede (Schelkunoff, tubo fino), cai quando t > δ. Lt: vazamento pelas aberturas, sobe 20 dB/década.
- **Mapa de campo:** equação de Laplace na seção transversal (o cabo é muito menor que λ), com campo externo uniforme. Mostra só o efeito geométrico das aberturas: folha contínua não deixa o campo entrar; malha deixa "dedos" de campo pelos furos (depende da cobertura).
- **Ruído induzido** = |Zt| · 1 A · 1 m (convenção de referência: corrente de 1 A na blindagem).

**Limitações assumidas (didáticas):** os valores de Lt (folha 0,5 nH/m; malha 6·(1−cobertura) nH/m; folha+malha 0,1 nH/m; folha por par reduz a 20%) são ordens de grandeza típicas, não medições. Não há terminações, aterramento, conectores, acoplamento entre pares nem o efeito do trançamento/receptor diferencial. U/UTP e U/FTP não têm Zt global. Para dados reais use medições (IEC 62153-4-x).

## Estrutura

```
blindagem_fdtd.py        ponto de entrada
blindagem/fisica.py      SE = R + A + B, materiais
blindagem/cabos.py       construções e Zt
blindagem/fdtd.py        FDTD 2D
blindagem/eletrostatica.py  campo na seção do cabo
blindagem/desenho_cabo.py   vista descascada e corte
blindagem/aba_*.py, app.py, ui.py   interface
```

## Referências (conferir edição antes de citar)

- Ott, H. W. *Electromagnetic Compatibility Engineering*. Wiley, 2009 (cap. 6).
- Schelkunoff, S. A. The electromagnetic theory of coaxial transmission lines and cylindrical shields. *Bell System Technical Journal*, 1934.
- Vance, E. F. *Coupling to Shielded Cables*. Wiley, 1978.
- IEC 62153-4 (medição de impedância de transferência).
- BICSI; Dätwyler IT Infra (designações U/UTP, F/UTP, S/FTP…), como na v3.
