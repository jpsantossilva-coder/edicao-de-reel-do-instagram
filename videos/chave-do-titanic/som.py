"""Trilha e efeitos sintetizados (sem amostras de terceiros) + narração. Uso: python som.py <saida.wav>"""
import subprocess, sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve

SR, DUR, AT = 48000, 68.6, .15
N = int(SR * DUR); rng = np.random.default_rng(7)
mus, sfx, rev = (np.zeros((N, 2)) for _ in range(3))
t_ = lambda d: np.arange(int(SR * d)) / SR
def filt(x, tipo, f, o=2): return sosfilt(butter(o, f, tipo, fs=SR, output='sos'), x, axis=0)
def poe(bus, x, t, g=1., pan=0., envio=0.):
    """soma x no instante t (tempo da narração); pan -1..1; envio = quantidade de reverberação"""
    i = int((t + AT) * SR); x = np.atleast_1d(x)
    if x.ndim == 1: x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.2
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, N - i)]; bus[i:i + len(x)] += x * g
    if envio: rev[i:i + len(x)] += x * g * envio
def env(d, a=.005, r=.05):
    e = np.ones(int(SR * d)); na, nr = int(a * SR), int(r * SR); e[:na] = np.linspace(0, 1, na) ** 2 if na else 1; e[-nr:] *= np.linspace(1, 0, nr) ** 2; return e
def ruido(d): return rng.standard_normal(int(SR * d))
def passeio(x, fs_, q=1.4):
    """filtro passa-faixa com centro que se move; fs_ = curva de frequências"""
    b = 512; j = np.hanning(2 * b); out = np.zeros(len(x) + 2 * b); fr = np.fft.rfftfreq(2 * b, 1 / SR) + 1
    for i in range(0, len(x) - 2 * b, b):
        fc = fs_[min(len(fs_) - 1, int(i / len(x) * len(fs_)))]; out[i:i + 2 * b] += np.fft.irfft(np.fft.rfft(x[i:i + 2 * b] * j) * np.exp(-(np.log2(fr / fc) * q) ** 2))
    return out[:len(x)]
nota = lambda m: 440 * 2 ** ((m - 69) / 12)

# ---------- instrumentos ----------
def boom(d=2.2, f0=105, f1=34, dist=1.6):
    t = t_(d); f = f1 + (f0 - f1) * np.exp(-t * 16); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.3); n = filt(ruido(d), 'low', 240) * np.exp(-t * 11) * 2.2; k = filt(ruido(d), 'band', [900, 4200]) * np.exp(-t * 55) * .55; return np.tanh((s + n + k) * dist) * env(d, .001, .4)
def metal(m, d=2.4, br=2600):  # ataque grave de metais
    t = t_(d); x = sum(np.sign(np.sin(2 * np.pi * nota(m + o) * (1 + dt) * t + p)) * g for o, dt, p, g in [(0, .0021, 0, .5), (0, -.0025, 1, .5), (12, .001, 2, .36), (19, -.001, .4, .16), (-12, 0, 0, .6)]); lo, hi = filt(x, 'low', 320), filt(x, 'low', br); e = np.exp(-t * 2.1); return np.tanh((lo * .8 + hi * e ** 2.2) * .8) * e ** .5 * env(d, .02, .7)
def sopro(d=.6, a=300, b=3800, volta=True):
    n = int(d * 90); k = np.linspace(0, 1, n); c = np.sin(k * np.pi) if volta else k; w = passeio(ruido(d + .03), a * (b / a) ** c, 1.1)[:int(SR * d)]; t = np.linspace(0, 1, len(w)); return w * np.sin(np.pi * t ** 1.3) ** 2 * 1.5
def subida(d, a=180, b=5200):
    t = np.linspace(0, 1, int(SR * d)); w = passeio(ruido(d + .03), a * (b / a) ** np.linspace(0, 1, 200), 1.2)[:len(t)]; f = 110 * 2 ** (t * 2); return (w * 1.1 + .16 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * t ** 2.6
def pluck(m, d=.9, br=1.):
    f, t = nota(m), t_(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 5.5) + .42 * br * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 17) + .16 * br * np.sin(2 * np.pi * f * 9.1 * t) * np.exp(-t * 38)) * env(d, .0015, .1)
def sino(f, d=3.2, dec=1.5, par=((1, 1), (2.0, .62), (2.41, .4), (3.01, .34), (4.52, .24), (5.43, .16), (8.2, .08))):
    t = t_(d); return sum(g * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * dec * (.7 + r * .42)) for r, g in par) * env(d, .0008, .3)
def tique(f=2600, d=.05): t = t_(d); return (np.sin(2 * np.pi * f * t) * .5 + filt(ruido(d), 'high', 3000) * .6) * np.exp(-t * 130)
def madeira(f=210, d=.25, a=.5): t = t_(d); return (np.sin(2 * np.pi * f * t * (1 + .25 * np.exp(-t * 60))) * np.exp(-t * 28) + a * filt(ruido(d), 'band', [300, 1800]) * np.exp(-t * 60)) * env(d, .0008, .04)
def clique(d=.09): t = t_(d); return filt(ruido(d), 'band', [1500, 7000]) * (np.exp(-t * 240) + .7 * (t > .022) * np.exp(-(t - .022).clip(0) * 200)) * 1.6
def chaveiro(d=1.1, g=1.): return sum(sino(f, d, 3.4, ((1, 1), (1.51, .6), (2.3, .5), (3.7, .3))) * a for f, a in [(2350, .5), (3120, .4), (4410, .22)]) * g
def bolhas(d, n):
    x = np.zeros(int(SR * d))
    for _ in range(n):
        f, l = rng.uniform(260, 1500), rng.uniform(.03, .11); t = t_(l); b = np.sin(2 * np.pi * (f * t + f * 3.2 * t * t)) * np.exp(-t * 34) * env(l, .003, .01) * rng.uniform(.2, 1); i = int(rng.uniform(0, 1) ** 1.8 * (len(x) - len(b))); x[i:i + len(b)] += b
    return x
def mar_(d, forca=1.):
    t = t_(d); n = filt(ruido(d), 'low', 520) * 1.3 + filt(ruido(d), 'band', [900, 3000]) * .16; return n * (.55 + .45 * np.sin(2 * np.pi * t / 4.3 + 1)) * forca
def almofada(ms, d, corte=900, a=1.2, r=1.4, vib=.12):
    t = t_(d); L, R = np.zeros(len(t)), np.zeros(len(t))
    for m in ms:
        for k, dt in enumerate([-.0032, -.001, .0014, .0034]):
            p = 2 * np.pi * nota(m) * (1 + dt) * t + rng.uniform(0, 6) + vib * np.sin(2 * np.pi * (.17 + .05 * k) * t); s = sum(np.sin(p * h) / h ** 1.15 for h in range(1, 9)); (L if k % 2 else R)[:] += s
    x = np.stack([L, R], 1) / (len(ms) * 2); return filt(x, 'low', corte) * env(d, a, r)[:, None]

# ---------- música: ré menor, 96 bpm no trecho com pulso ----------
D, F, G, A, Bb, C = 50, 53, 55, 57, 58, 60
def cama(t0, t1, ms, g=.2, corte=800, **k): poe(mus, almofada(ms, t1 - t0 + 1.0, corte, **k), t0 - .3, g, envio=.35)
cama(-.15, 3.95, [38, 50, 57], .17, 520, a=.25); cama(3.98, 7.9, [38, 50, 53, 57], .2, 900, a=.05); cama(7.9, 11.2, [34, 46, 53, 58], .19, 850)
cama(11.2, 15.0, [31, 43, 50, 55, 58], .22, 560); cama(15.0, 19.6, [38, 50, 53, 57, 60], .17, 900); cama(19.6, 21.0, [36, 48, 52, 55], .2, 1200)
cama(21.06, 23.2, [33, 45], .2, 420, a=.02); cama(23.2, 27.3, [38, 50, 57, 64, 69], .16, 1500); cama(27.3, 30.45, [37, 49, 56, 61], .2, 900)
cama(31.8, 34.1, [50, 57, 62, 65, 69], .16, 1300, a=.7, r=1.2); cama(34.1, 36.7, [38, 45, 50], .2, 420); cama(36.7, 41.0, [36, 43, 51], .2, 480)
cama(41.0, 45.5, [34, 46, 53, 62], .18, 1000); cama(46.35, 50.4, [38, 50, 53, 57, 60], .17, 1000); cama(50.4, 52.1, [36, 48, 55, 60], .17, 1000, r=.3)
cama(52.2, 54.6, [26, 38, 39], .26, 300, a=.3); cama(54.6, 58.4, [33, 45, 52, 57], .16, 900); cama(58.5, 61.3, [34, 46, 53, 58, 62], .2, 1000)
cama(61.4, 63.0, [38, 50, 57, 62, 65], .26, 2200, a=.02, r=.4); cama(63.0, 65.6, [31, 43, 50, 58], .24, 420, a=.4); cama(65.4, 68.4, [38, 50, 57, 62, 65], .2, 900, a=.9, r=.35)
OST = [[0, 7, 12, 15, 14, 12, 7, 3], [0, 7, 12, 17, 15, 12, 10, 7], [-4, 3, 8, 12, 15, 12, 8, 3]]
def ostinato(t0, t1, seq, g=.12, pas=.3125 / 2 * 2, base=62, br=1.):
    i = 0; t = t0
    while t < t1 - .05:
        m = base + OST[seq][i % 8]; k = min(1, (t - t0) / .8 + .45) * (1.25 if i % 4 == 0 else .85); poe(mus, pluck(m, br=br), t, g * k, pan=.45 * (-1) ** i, envio=.3)
        if i % 4 == 0: poe(mus, pluck(m - 24, 1.2, .4), t, g * 1.5, envio=.1)
        i += 1; t += pas
ostinato(2.0, 3.9, 0, .09, .25); ostinato(5.3, 7.9, 0); ostinato(7.95, 10.9, 2); ostinato(15.12, 19.6, 1); ostinato(41.0, 45.3, 2, .1); ostinato(46.5, 50.3, 0); ostinato(50.5, 52.1, 1, .1); ostinato(58.7, 61.3, 1, .1, .234)
def coracao(t0, t1, pas=.92, g=.5):
    t = t0
    while t < t1:
        for q, a in ((0, 1), (.19, .65)): poe(mus, boom(.45, 74, 44, 1.) * a, t + q, g)
        t += pas
coracao(0.02, 1.9, .98, .4); coracao(27.4, 30.3, .78, .5); coracao(65.6, 67.4, .98, .34)
for t in np.arange(34.6, 40.8, .5): poe(sfx, tique(2100 if int(round(t * 2)) % 2 else 1700), t, .16, pan=-.3, envio=.3)

# ---------- efeitos ----------
def impacto(t, g=1., m=38): poe(sfx, boom(), t, .92 * g); poe(mus, metal(m), t, .30 * g, envio=.4); poe(sfx, filt(ruido(.5), 'high', 2500) * np.exp(-t_(.5) * 14), t, .12 * g, envio=.3)
def vento(t, d=.6, g=.35, **k): poe(sfx, sopro(d, **k), t - d * .55, g, pan=rng.uniform(-.4, .4), envio=.15)
# bolso e chave
poe(sfx, chaveiro(.9), .74, .07, envio=.3); poe(sfx, filt(ruido(.5), 'band', [500, 2600]) * np.sin(np.linspace(0, np.pi, 24000)) ** 2, 1.35, .10); vento(1.9, .6, .42); poe(sfx, chaveiro(1.4), 1.95, .13, pan=.2, envio=.4)
vento(3.0, .7, .2, a=200, b=1800); [poe(sfx, madeira(900 + 130 * i, .12, .3), 3.42 + i * .09, .12, pan=-.3 + i * .2) for i in range(4)]; poe(sfx, subida(1.0), 2.96, .26); impacto(3.98, 1.0)
vento(5.05, .55, .3); poe(sfx, sino(1180, 1.2, 4), 4.9, .035, envio=.4)
poe(sfx, madeira(150, .3), 5.35, .34, envio=.15); vento(6.16, .4, .22); poe(sfx, boom(.9, 90, 48, 1.1), 6.2, .4); poe(sfx, sino(3300, .8, 5), 6.95, .025, envio=.5); vento(7.85, .6, .26)
for i in range(6): poe(sfx, madeira(175 + 9 * i, .22), 8.05 + i * .075 + .34, .26, pan=[-.4, .4, -.7, -.2, .2, .7][i], envio=.1)
poe(sfx, clique(), 8.3, .15); poe(sfx, clique(.09), 9.43, .5); poe(sfx, madeira(95, .5, 1.2), 9.47, .7, envio=.25); vento(9.72, .55, .34, a=2400, b=260, volta=False); poe(sfx, boom(1.0, 70, 38), 10.32, .32, envio=.5); vento(11.12, .7, .42, a=1800, b=160, volta=False)
# cais
poe(sfx, mar_(4.2, .8) * env(4.2, .5, .8), 11.1, .085, envio=.1); [poe(sfx, madeira(118 + 14 * (i % 2), .3, .8), 11.36 + i * .299, .26 * (1 - i * .06), pan=-.4 + i * .1, envio=.12) for i in range(8)]
[poe(sfx, chaveiro(.6), 11.9 + i * .6, .03, envio=.3) for i in range(4)]; poe(sfx, subida(1.3, 120, 1600), 13.65, .16); poe(sfx, chaveiro(1.6), 14.94, .15, envio=.5); vento(15.5, .7, .2)
poe(sfx, clique(), 16.08, .35); poe(sfx, madeira(330, .12), 16.2, .18); poe(sfx, clique(), 16.42, .3); poe(sfx, clique() * 1.2, 16.6, .55, envio=.25); poe(sfx, madeira(120, .3, .9), 16.62, .32, envio=.2)
vento(17.25, .6, .4); vento(17.8, .5, .16, a=500, b=1600); poe(sfx, sino(1500, 1.4, 3), 18.06, .04, envio=.5); poe(sfx, filt(ruido(1.9), 'band', [300, 1100]) * env(1.9, .4, .5) * (1 + .4 * np.sin(2 * np.pi * .8 * t_(1.9))), 18.0, .045); vento(19.66, .55, .36)
# partida: apito de navio, mar
ap = sum(np.tanh(1.6 * np.sin(2 * np.pi * f * t_(1.5))) * g for f, g in ((87.3, .6), (110, .5), (130.8, .35), (174.6, .2))); poe(sfx, filt(ap, 'low', 900) * env(1.5, .12, .5), 19.72, .085, envio=.6); poe(sfx, mar_(1.5) * env(1.5, .2, .2), 19.6, .13)
poe(sfx, subida(.5), 20.56, .09); impacto(21.06, .80, 33); vento(22.7, .55, .3, a=2600, b=240, volta=False); vento(23.12, .6, .3)
# quatro noites
[poe(sfx, clique(), x, .24, envio=.15) for x in (23.5, 23.74, 23.94, 24.14)]; [poe(sfx, sopro(.22, 500, 2600), x - .1, .13) for x in (23.62, 23.84, 24.04, 24.26)]; poe(sfx, boom(1.0, 84, 44, 1.1), 24.36, .42, envio=.3)
poe(sfx, mar_(4.6, .6) * env(4.6, .6, .9), 23.2, .075); poe(sfx, sino(1760, 2., 2.2), 25.0, .03, envio=.7); poe(sfx, boom(.8, 60, 30, 1.) * .8, 25.48, .35); vento(25.7, .5, .13, a=1800, b=220, volta=False); vento(27.28, .6, .36)
poe(sfx, boom(1., 92, 46, 1.1), 28.18, .48); vento(28.98, .7, .34); poe(sfx, subida(1.6, 90, 2600), 28.95, .3)
for x in (29.62, 29.93, 30.24): poe(sfx, sino(620, 3.4, 1.1), x, .15, pan=.15, envio=.7)
impacto(30.56, 1.12, 36); poe(sfx, sum(np.roll(np.pad(filt(ruido(.3), 'band', [700, 5200]) * np.exp(-t_(.3) * 40), (0, SR)), int(q * SR)) * g for q, g in ((0, 1), (.07, .6), (.13, .8), (.24, .4), (.41, .3))), 30.6, .24, envio=.4)
# luzes: quase silêncio
poe(sfx, filt(ruido(2.6), 'band', [220, 700]) * env(2.6, .8, .9), 31.7, .035, envio=.3); [poe(sfx, sino(rng.uniform(1400, 3000), .7, 6), x, .010, pan=rng.uniform(-.8, .8), envio=.8) for x in 32.5 + np.sort(rng.uniform(0, 1.05, 26))]
poe(sfx, clique(), 34.1, .45); poe(sfx, clique(), 34.22, .3); zum = np.sin(2 * np.pi * 120 * t_(6.4)) * .6 + np.sin(2 * np.pi * 240 * t_(6.4)) * .25; poe(sfx, zum * env(6.4, .05, .8), 34.24, .012)
vento(37.0, .6, .24); poe(sfx, madeira(130, .3), 37.18, .3); poe(sfx, clique(.09), 39.2, .12); vento(41.02, .6, .28)
[poe(sfx, tique(1500 + i * 25, .05), 41.05 + i * .035, .07) for i in range(14)]; [poe(sfx, tique(2300 + i * 18, .05), 42.42 + i * .03, .055) for i in range(18)]; poe(sfx, mar_(2.6) * env(2.6, .5, .6), 42.5, .08)
poe(sfx, subida(.6), 45.2, .22); vento(45.72, .55, .5, a=200, b=2600); impacto(45.93, .72, 38); vento(46.32, .5, .38)
rg = passeio(ruido(.75), 420 * (1.9 ** np.linspace(0, 1, 60)), 4.5) * env(.75, .1, .2); poe(sfx, rg, 46.6, .16, envio=.2); poe(sfx, clique(), 46.56, .4)
poe(sfx, filt(ruido(.9), 'high', 4200) * env(.9, .25, .5), 47.75, .045, envio=.6); poe(sfx, madeira(150, .3), 49.06, .28); poe(sfx, chaveiro(1.), 49.1, .06, envio=.3); vento(49.62, .4, .14)
tr = np.zeros(int(SR * 1.3)); 
for i in range(17):
    b = sino(1240 if i % 2 else 1420, .35, 7, ((1, 1), (2.76, .5), (5.4, .25))); j = int(i * .045 * SR); tr[j:j + len(b)] += b[:len(tr) - j]
poe(sfx, tr, 49.56, .06, envio=.35); vento(50.44, .55, .36)
# escuro
poe(sfx, clique() * 1.3, 52.13, .6, envio=.3); poe(sfx, boom(1.6, 80, 28), 52.14, .55, envio=.4); poe(sfx, sopro(.6, 1200, 130, False), 52.15, .24); vento(52.98, .5, .26); [(poe(sfx, clique(), x, .35), poe(sfx, sopro(.18, 700, 2200), x - .03, .14)) for x in (53.46, 53.88)]
# balança
vento(54.75, .7, .34); vento(55.3, .5, .3); poe(sfx, boom(.9, 100, 50, 1.2), 55.66, .5); poe(sfx, chaveiro(.8), 55.66, .07, envio=.3); vento(56.1, .35, .34); poe(sfx, boom(.9, 90, 44, 1.2), 56.22, .5); poe(sfx, chaveiro(.8), 56.24, .07, envio=.3)
[poe(sfx, sopro(.5, 220, 900), 56.62 + i * .436, .16 * .6 ** i, pan=(-1) ** i * .5) for i in range(4)]; vento(58.48, .6, .34)
# leilão
mu = sum(filt(ruido(3.0), 'band', [f, f * 1.5]) * (1 + .7 * np.sin(2 * np.pi * r * t_(3.0) + f)) for f, r in ((260, 3.1), (410, 4.3), (620, 5.2), (900, 6.1))); poe(sfx, mu * env(3.0, .6, .15), 58.6, .018, envio=.5); poe(sfx, boom(1., 92, 46, 1.1), 58.98, .45)
[poe(sfx, sopro(.2, 400, 1500), x - .05, .16, pan=p) or poe(sfx, madeira(260, .1), x + .12, .16, pan=p) for x, p in ((60.22, -.6), (60.46, .2), (60.72, .6), (60.98, -.2))]
poe(sfx, subida(.8), 60.6, .26); impacto(61.4, 1.0, 38); [poe(sfx, sino(1900 * 1.06 ** i, .3, 12), 61.42 + i * .06, .04, pan=.2, envio=.2) for i in range(9)]; poe(sfx, sino(2637, 1.6, 3), 61.96, .05, envio=.5)
poe(sfx, madeira(240, .35, 1.1), 62.3, .95, envio=.45); poe(sfx, madeira(130, .35, .6), 62.3, .5)
# água
vento(62.95, .5, .35, a=2400, b=200, volta=False); sp = filt(ruido(1.2), 'band', [250, 2600]) * np.exp(-t_(1.2) * 4.5) * env(1.2, .004, .3); poe(sfx, sp, 63.02, .32, envio=.35); poe(sfx, boom(1.2, 80, 34), 63.02, .45); poe(sfx, bolhas(2.6, 120), 63.06, .11, envio=.3); poe(sfx, filt(ruido(3.0), 'low', 180) * env(3.0, .1, 1.), 63.0, .12)
# volta ao bolso
vento(67.4, .5, .2, a=1600, b=300, volta=False); poe(sfx, madeira(105, .3, 1.0), 67.6, .34); poe(sfx, chaveiro(1.4), 67.62, .11, envio=.5); poe(sfx, filt(ruido(.25), 'band', [400, 1800]) * np.exp(-t_(.25) * 16), 67.6, .13)

# ---------- mistura ----------
ir = np.stack([rng.standard_normal(int(SR * 2.2)) for _ in range(2)], 1) * np.exp(-t_(2.2) * 2.9)[:, None]; ir = filt(filt(ir, 'low', 5200), 'high', 180); ir /= np.sqrt((ir ** 2).sum(0)); molhado = np.stack([fftconvolve(rev[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
# o cabeçalho do WAV do AI Studio traz um campo errado que o scipy recusa; o ffmpeg lê normalmente
v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'audio/narracao.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float); voz = np.zeros(N); i = int(AT * SR); voz[i:i + len(v)] = v[:N - i]
voz = sosfiltfilt(butter(2, 70, 'high', fs=SR, output='sos'), voz); voz += .22 * filt(voz, 'band', [2600, 6500])        # presença
e = np.sqrt(np.maximum(1e-9, filt(voz ** 2, 'low', 12, 1))); g = np.minimum(1, (.13 / np.maximum(e, 1e-4)) ** .42); g = filt(np.concatenate([[1] * 2000, g]), 'low', 20, 1)[2000:]; voz = voz * g; voz /= np.abs(voz).max() / .86   # compressão leve
fala = np.sqrt(np.maximum(0, sosfiltfilt(butter(1, 4, 'low', fs=SR, output='sos'), (np.abs(voz) > .02).astype(float)))); fala = np.clip(fala * 1.25, 0, 1)[:, None]   # sem atraso: abre espaço antes da palavra
mus = filt(mus, 'high', 62) + .55 * filt(mus, 'band', [170, 900], 1); sfx = filt(sfx, 'high', 30)   # menos subgrave, mais corpo que o celular reproduz
fundo = mus * (1 - .66 * fala) * .92 + sfx * (1 - .42 * fala) * .90 + molhado * .5 * (1 - .55 * fala)
fundo = fundo - .55 * fala * sosfiltfilt(butter(1, [600, 5000], 'band', fs=SR, output='sos'), fundo, axis=0)   # durante a fala, tira do fundo a faixa das consoantes
fim = np.ones(N); k = int(.28 * SR); fim[-k:] = np.linspace(1, 0, k) ** 1.5; ini = int(.02 * SR); fim[:ini] = np.linspace(0, 1, ini)
mix = (voz[:, None] * 1.0 + fundo * .80) * fim[:, None]; mix = np.tanh(mix * .95) / np.tanh(.95)
def grava(p, x): wavfile.write(p, SR, (np.clip(x / max(1, np.abs(x).max() / .97), -1, 1) * 32767).astype(np.int16))
s = sys.argv[1]; grava(s, mix); grava(s.replace('.wav', '-fundo.wav'), fundo * .8 * fim[:, None])
fx = lambda x: sosfilt(butter(4, [300, 4000], 'band', fs=SR, output='sos'), x, axis=0); rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); f = fala[:, 0] > .6; print('voz', round(rms(voz[f]), 1), 'fundo sob a voz', round(rms(fundo[f] * .8), 1), 'fundo nas pausas', round(rms(fundo[~f] * .8), 1), 'pico', round(np.abs(mix).max(), 2), '| faixa da fala: voz', round(rms(fx(voz)[f]), 1), 'fundo', round(rms(fx(fundo)[f] * .8), 1))
