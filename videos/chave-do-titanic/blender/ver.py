"""Prova rápida: blender -b -P ver.py -- <cena> <saida_%.png> <amostras> <escala> <borrao 0|1> <tempos...>"""
import sys, importlib, time; from base import *
a = sys.argv[sys.argv.index('--') + 1:]; m = importlib.import_module(a[0]); limpa(); t0 = time.time(); c = m.monta(); print('MONTA', round(time.time() - t0, 1), 's')
for t in a[5:]:
    T = float(t); movimento(lambda q: m.anima(c, q), T, c['movem'], .5 / 30) if a[4] == '1' else m.anima(c, T); render(a[1].replace('%', t), int(a[2]), float(a[3]), exp=getattr(m, 'exposicao', lambda t: 0.)(T)); solta_movimento()
