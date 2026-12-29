"""Quadros finais, um arquivo por quadro (retoma de onde parou).
blender -b -P filme.py -- <cena> <pasta> <amostras> <limiar> <escala> <resto> <de> [t0 t1]"""
import sys, importlib, time, os; from base import *
CENAS = {'cena_bolso': (-.15, 5.10), 'cena_conves': (4.90, 14.96), 'cena_mar': (14.78, 34.08), 'cena_sala': (33.86, 52.05), 'cena_binoculo': (51.98, 54.50), 'cena_leilao': (54.46, 63.74), 'cena_fundo': (63.50, 68.42)}
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; cena, pasta, am, lim, esc, resto, de = a[0], a[1], int(a[2]), float(a[3]), float(a[4]), int(a[5]), int(a[6]); t0, t1 = (float(a[7]), float(a[8])) if len(a) > 8 else CENAS[cena]; os.makedirs(pasta, exist_ok=True); m = importlib.import_module(cena); limpa(); c = m.monta(); fim = time.time() + float(os.environ.get('PC_LIMITE', 1e9))
    vz = 2                                                                  # o primeiro quadro sai da pose de montagem: precisa de duas voltas
    for n in range(math.ceil((t0 + .15) * 30 - 1e-6), math.floor((t1 + .15) * 30 + 1e-6) + 1):
        f = f'{pasta}/{n:05d}.png'
        if n % de != resto or os.path.exists(f): continue
        if time.time() > fim: break
        T = n / 30 - .15; t = time.time(); movimento(lambda q: m.anima(c, q), T, c['movem'], .5 / 30, vz); vz = getattr(m, 'VEZES', 1); render(f[:-4] + f'.{resto}.tmp.png', am, esc, lim, exp=getattr(m, 'exposicao', lambda t: 0.)(T)); solta_movimento(); os.replace(f[:-4] + f'.{resto}.tmp.png', f); print('QUADRO', cena, n, round(time.time() - t, 1), flush=True)
    print('FIM', cena, resto, flush=True)
