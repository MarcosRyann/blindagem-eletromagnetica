"""Simulador visual de blindagem eletromagnética — ponto de entrada.

Execução:
    py -m pip install -r requirements.txt
    py blindagem_fdtd.py

Teclas: 1 / 2 / 3 trocam de aba • espaço pausa • R reinicia • F tela cheia.
"""
from blindagem.app import main

if __name__ == "__main__":
    main()
