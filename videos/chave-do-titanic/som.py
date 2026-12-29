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
cama(11.2, 15.0, [31, 43, 50, 55, 58], .22, 560); cama(15.0, 19.6, [38, 50, 53, 57, 60], .17, 900); cama(19.6, 21.0, [36, 48, 52, 55], .14, 700)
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
def papel_(d): n = filt(ruido(d), 'band', [1200, 9000]); a = np.interp(np.linspace(0, 1, len(n)), np.linspace(0, 1, 60), rng.uniform(.1, 1, 60) ** 2.2); return n * a * env(d, .08, .15)
def agua_(d, a=250, b=2600, q=4.): return filt(ruido(d), 'band', [a, b]) * np.exp(-t_(d) * q) * env(d, .02, .3)
def rangido(d, f=310): t = t_(d); p = 2 * np.pi * np.cumsum(f * (1 + .25 * np.sin(2 * np.pi * 1.3 * t) + .06 * np.sin(2 * np.pi * 11 * t))) / SR; return filt(np.sign(np.sin(p)) * (.6 + .4 * np.sin(2 * np.pi * 23 * t)), 'band', [350, 2400]) * env(d, .05, .1)
# 1. bolso, salto, mar
poe(sfx, chaveiro(.9), .74, .07, envio=.3); poe(sfx, filt(ruido(.5), 'band', [500, 2600]) * np.sin(np.linspace(0, np.pi, 24000)) ** 2, 1.30, .11); poe(sfx, chaveiro(1.4), 1.44, .12, pan=.1, envio=.4); vento(1.72, .7, .42); vento(2.5, .8, .20, a=250, b=1500)
poe(sfx, mar_(3.0, .9) * env(3.0, .9, .7), 2.3, .10); poe(sfx, subida(.95), 2.62, .24); poe(sfx, agua_(1.3, 180, 2200, 2.6), 3.52, .30, envio=.3); poe(sfx, boom(1.2, 70, 32, 1.1), 3.55, .45); impacto(4.12, 1.0); poe(sfx, sino(880, 1.6, 3), 4.12, .06, envio=.5); poe(sfx, agua_(1.4, 300, 4200, 3.), 4.16, .26, envio=.35); poe(sfx, bolhas(1.2, 34), 4.3, .06, envio=.2)
vento(4.72, .7, .34, a=300, b=3000)
# 2. convés e rampa
poe(sfx, mar_(10.2, .7) * env(10.2, .6, .9), 4.9, .05, envio=.1); poe(sfx, sopro(.55, 3200, 700, False), 5.0, .14); poe(sfx, madeira(330, .12, 1.4), 5.55, .30, envio=.12); poe(sfx, chaveiro(1.1), 5.56, .11, envio=.35)
vento(6.10, .4, .22); poe(sfx, boom(.9, 90, 46, 1.1), 6.30, .46); poe(sfx, madeira(120, .4, 1.2), 6.30, .45, envio=.2); poe(sfx, sino(1560, 1.3, 4), 6.31, .045, envio=.4); vento(8.35, .9, .16, a=220, b=1400)
vento(9.30, .4, .16); poe(sfx, rangido(.35, 260), 9.62, .035, envio=.2); poe(sfx, boom(.9, 84, 42, 1.1), 10.02, .42); poe(sfx, madeira(110, .4, 1.1), 10.02, .5, envio=.2); vento(10.35, .5, .2, a=1500, b=200, volta=False)
def andado(t): r = min(1, max(0, (t - 9.92) / 4.03)); return 3.95 / .88 * (r * r / .24 if r < .12 else (r - .06 if r < .88 else .88 - (1 - r) ** 2 / .24))
gr = np.arange(9.92, 13.96, .005); dd = np.array([andado(x) for x in gr])
for i, p in enumerate(np.arange(.62, 3.95, .62)): poe(sfx, madeira((150 if p < 1.3 else 112) + 12 * (i % 2), .28, .9), gr[np.searchsorted(dd, p)], .34, pan=-.25 + i * .09, envio=.12)
poe(sfx, madeira(128, .28, .8), 13.93, .26, envio=.12); [poe(sfx, chaveiro(.6), x, .035, envio=.3) for x in (10.6, 11.7, 12.8)]; poe(sfx, rangido(.5, 170), 11.55, .018, envio=.3); poe(sfx, subida(1.2, 120, 1600), 13.68, .16); poe(sfx, chaveiro(1.5), 14.86, .12, envio=.5)
# 3. armário, gávea, partida
vento(15.2, .6, .2); poe(sfx, clique(), 15.62, .28); poe(sfx, clique() * 1.2, 15.98, .55, envio=.25); poe(sfx, madeira(150, .3, .9), 16.0, .28, envio=.2); poe(sfx, chaveiro(.9), 16.02, .06, envio=.3)
vento(17.1, .8, .30); poe(sfx, filt(ruido(4.4), 'band', [300, 1100]) * env(4.4, .8, .9) * (1 + .4 * np.sin(2 * np.pi * .8 * t_(4.4))), 16.8, .055); poe(sfx, sino(1500, 1.4, 3), 18.2, .035, envio=.5); vento(19.75, .9, .34, a=240, b=2000)
ap = sum(np.tanh(1.6 * np.sin(2 * np.pi * f * t_(1.7))) * g for f, g in ((87.3, .6), (110, .5), (130.8, .35), (174.6, .2))); poe(sfx, filt(ap, 'low', 900) * env(1.7, .12, .5), 19.70, .055, envio=.45); poe(sfx, mar_(4.2) * env(4.2, .5, .8), 19.4, .10)
poe(sfx, subida(.4), 20.62, .08); poe(sfx, agua_(1.4, 180, 2400, 2.6), 20.96, .28, envio=.3); impacto(21.08, .85, 33); poe(sfx, agua_(1.0, 160, 1500, 3.), 22.38, .20, envio=.3); vento(22.62, .6, .22, a=1800, b=220, volta=False)
# 4. a noite cai
vento(23.15, .9, .30, a=2200, b=180, volta=False); poe(sfx, boom(1.4, 70, 34, 1.), 23.2, .36, envio=.3); [poe(sfx, clique(.09), x, .13, pan=p, envio=.25) for x, p in zip(np.linspace(23.06, 23.62, 8), np.linspace(-.7, .7, 8))]
poe(sfx, mar_(4.8, .6) * env(4.8, .6, 1.2), 23.2, .07); poe(sfx, sino(1760, 2., 2.2), 24.0, .035, envio=.7); poe(sfx, boom(1.0, 56, 28, 1.) * .8, 25.42, .36); vento(25.5, .6, .13, a=1800, b=220, volta=False); vento(27.05, .8, .34, a=220, b=2200)
poe(sfx, boom(1., 92, 46, 1.1), 28.18, .32); poe(sfx, rangido(.5, 190), 28.42, .022, envio=.3); poe(sfx, subida(1.35, 90, 2600), 29.1, .24)
for x in (29.62, 29.93, 30.24): poe(sfx, sino(620, 3.4, 1.1), x, .15, pan=.15, envio=.7)
vento(30.15, .6, .34); impacto(30.56, 1.12, 36); poe(sfx, sum(np.roll(np.pad(filt(ruido(.3), 'band', [700, 5200]) * np.exp(-t_(.3) * 40), (0, SR)), int(q * SR)) * g for q, g in ((0, 1), (.07, .6), (.13, .8), (.24, .4), (.41, .3))), 30.6, .24, envio=.4)
# luzes: quase silêncio
[poe(sfx, sino(rng.uniform(900, 2100), 1.0, 5), x, .010, pan=rng.uniform(-.8, .8), envio=.9) for x in 31.4 + np.sort(rng.uniform(0, .6, 18))]; poe(sfx, filt(ruido(2.4), 'band', [220, 700]) * env(2.4, .8, .8), 31.5, .035, envio=.3)
[poe(sfx, sino(rng.uniform(1400, 3000), .7, 6), x, .010, pan=rng.uniform(-.8, .8), envio=.8) for x in 32.75 + np.sort(rng.uniform(0, .85, 26))]
# 5. interrogatório
poe(sfx, clique(), 33.98, .45); poe(sfx, clique(), 34.10, .28); zum = np.sin(2 * np.pi * 120 * t_(6.4)) * .6 + np.sin(2 * np.pi * 240 * t_(6.4)) * .25; poe(sfx, zum * env(6.4, .05, .8), 34.1, .012); vento(34.4, .5, .14, a=900, b=200, volta=False); poe(sfx, madeira(210, .2), 34.92, .16); vento(35.7, .6, .12)
vento(36.7, .6, .24); poe(sfx, madeira(130, .3), 37.06, .32); poe(sfx, clique(.09), 37.1, .2); vento(38.9, .5, .2, a=1400, b=260, volta=False); poe(sfx, madeira(170, .25), 39.28, .26); vento(41.0, .7, .24)
poe(sfx, mar_(3.4) * env(3.4, .6, .6), 41.2, .06); [poe(sfx, tique(2300 + i * 14, .05), 42.5 + i * .055, .04) for i in range(26)]; poe(sfx, rangido(.5, 420), 43.2, .014, envio=.2); vento(43.0, .7, .14)
poe(sfx, papel_(1.0), 44.70, .20, envio=.15); poe(sfx, subida(.6), 45.08, .20); impacto(45.72, .72, 38); poe(sfx, papel_(.3), 45.68, .22, envio=.2); vento(46.65, .8, .36)
poe(sfx, clique(), 47.42, .45); poe(sfx, rangido(.34, 520), 47.48, .028, envio=.3); vento(47.62, .4, .16); poe(sfx, madeira(135, .35, 1.2), 48.88, .62, envio=.25); poe(sfx, chaveiro(.9), 48.9, .08, envio=.3); poe(sfx, clique(), 49.2, .4); poe(sfx, rangido(.26, 560), 49.26, .022, envio=.3)
tr = np.zeros(int(SR * 1.0))
for i in range(19):
    b = sino(1240 if i % 2 else 1420, .35, 7, ((1, 1), (2.76, .5), (5.4, .25))); j = int(i * .045 * SR); tr[j:j + len(b)] += b[:len(tr) - j]
poe(sfx, tr, 49.58, .065, envio=.35); [poe(sfx, clique(.06), x, .22) for x in (50.42, 50.52)]; vento(51.2, 1.2, .34, a=1400, b=110, volta=False)
# 6. pelo binóculo, no escuro
poe(sfx, boom(1.6, 80, 28), 52.04, .50, envio=.4); poe(sfx, clique() * 1.1, 52.05, .35, envio=.3); poe(sfx, mar_(2.5, .7) * env(2.5, .4, .5), 52.05, .06); poe(sfx, sopro(.5, 700, 260, False), 53.2, .10)
# 7. balança
poe(sfx, clique() * 1.2, 54.50, .5, envio=.25); poe(sfx, clique(), 54.61, .3); vento(55.6, .35, .26); poe(sfx, boom(.9, 100, 50, 1.2), 55.74, .5); poe(sfx, chaveiro(.9), 55.74, .10, envio=.3); vento(56.08, .35, .28); poe(sfx, boom(.9, 90, 44, 1.2), 56.22, .5); poe(sfx, chaveiro(.9), 56.24, .10, envio=.3)
[poe(sfx, rangido(.30, 340 - 30 * i), 56.42 + i * .46, .018 * .75 ** i, pan=(-1) ** i * .4, envio=.3) for i in range(4)]; vento(58.75, .8, .34); poe(sfx, chaveiro(.8), 58.34, .07, envio=.3)
# 8. leilão
mu = sum(filt(ruido(3.6), 'band', [f, f * 1.5]) * (1 + .7 * np.sin(2 * np.pi * r * t_(3.6) + f)) for f, r in ((260, 3.1), (410, 4.3), (620, 5.2), (900, 6.1))); poe(sfx, mu * env(3.6, .6, .3), 58.8, .020, envio=.5); poe(sfx, boom(1., 92, 46, 1.1), 59.12, .45); poe(sfx, sino(1560, 1.3, 4), 59.12, .04, envio=.4); poe(sfx, madeira(230, .2), 59.20, .22); poe(sfx, chaveiro(.9), 59.20, .09, envio=.4)
vento(59.85, .5, .14); poe(sfx, sino(2350, 1.8, 2.6), 60.10, .055, envio=.6); poe(sfx, madeira(190, .2), 60.10, .2)
for x, g in ((60.36, .75), (62.36, 1.0)): poe(sfx, madeira(240, .35, 1.1), x, .95 * g, envio=.45); poe(sfx, madeira(130, .35, .6), x, .5 * g)
[poe(sfx, sopro(.2, 400, 1500), x - .02, .16, pan=p) or poe(sfx, madeira(320, .1), x + .20, .10, pan=p) for x, p in ((60.78, -.5), (61.00, .5), (61.20, -.1), (61.36, .25))]
poe(sfx, subida(.7), 60.80, .22); impacto(61.50, 1.0, 38); [poe(sfx, sino(1900 * 1.06 ** i, .3, 12), 61.5 + i * .06, .035, pan=.2, envio=.2) for i in range(9)]; poe(sfx, sino(2637, 1.6, 3), 62.0, .05, envio=.5)
# 9. fundo do mar e volta ao bolso
vento(63.2, .8, .34, a=2400, b=160, volta=False); poe(sfx, agua_(1.3), 63.38, .30, envio=.35); poe(sfx, boom(1.4, 76, 30), 63.40, .45); poe(sfx, bolhas(3.2, 130), 63.42, .11, envio=.3); poe(sfx, filt(ruido(4.0), 'low', 180) * env(4.0, .3, 1.2), 63.3, .11)
[poe(sfx, sino(rng.uniform(900, 1700), 1.6, 3), x, .012, pan=rng.uniform(-.6, .6), envio=.9) for x in (64.6, 65.1, 65.7)]; vento(66.95, .7, .2, a=300, b=1500); poe(sfx, filt(ruido(.3), 'band', [400, 1900]) * np.sin(np.linspace(0, np.pi, 14400)) ** 1.5, 67.36, .16); poe(sfx, madeira(105, .3, 1.0), 67.64, .34); poe(sfx, chaveiro(1.4), 67.66, .11, envio=.5)

# ---------- mistura ----------
ir = np.stack([rng.standard_normal(int(SR * 2.2)) for _ in range(2)], 1) * np.exp(-t_(2.2) * 2.9)[:, None]; ir = filt(filt(ir, 'low', 5200), 'high', 180); ir /= np.sqrt((ir ** 2).sum(0)); molhado = np.stack([fftconvolve(rev[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
# o cabeçalho do WAV do AI Studio traz um campo errado que o scipy recusa; o ffmpeg lê normalmente
v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'audio/narracao.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float); voz = np.zeros(N); i = int(AT * SR); voz[i:i + len(v)] = v[:N - i]
voz = sosfiltfilt(butter(2, 70, 'high', fs=SR, output='sos'), voz); voz += .22 * filt(voz, 'band', [2600, 6500])        # presença
e = np.sqrt(np.maximum(1e-9, filt(voz ** 2, 'low', 12, 1))); g = np.minimum(1, (.13 / np.maximum(e, 1e-4)) ** .42); g = filt(np.concatenate([[1] * 2000, g]), 'low', 20, 1)[2000:]; voz = voz * g; voz /= np.abs(voz).max() / .86   # compressão leve
fala = np.sqrt(np.maximum(0, sosfiltfilt(butter(1, 4, 'low', fs=SR, output='sos'), (np.abs(voz) > .02).astype(float)))); fala = np.clip(fala * 1.25, 0, 1)[:, None]   # sem atraso: abre espaço antes da palavra
mus = filt(mus, 'high', 62) + .55 * filt(mus, 'band', [170, 900], 1); sfx = filt(sfx, 'high', 30)   # menos subgrave, mais corpo que o celular reproduz
fundo = mus * (1 - .70 * fala) * .95 + sfx * (1 - .55 * fala) * .92 + molhado * .5 * (1 - .55 * fala)
fundo = fundo - .78 * fala * sosfiltfilt(butter(1, [600, 5000], 'band', fs=SR, output='sos'), fundo, axis=0)   # durante a fala, tira do fundo a faixa das consoantes
fim = np.ones(N); k = int(.28 * SR); fim[-k:] = np.linspace(1, 0, k) ** 1.5; ini = int(.02 * SR); fim[:ini] = np.linspace(0, 1, ini)
mix = (voz[:, None] * 1.0 + fundo * .80) * fim[:, None]; mix = np.tanh(mix * .95) / np.tanh(.95)
def grava(p, x): wavfile.write(p, SR, (np.clip(x / max(1, np.abs(x).max() / .97), -1, 1) * 32767).astype(np.int16))
s = sys.argv[1]; grava(s, mix); grava(s.replace('.wav', '-fundo.wav'), fundo * .8 * fim[:, None])
fx = lambda x: sosfilt(butter(4, [300, 4000], 'band', fs=SR, output='sos'), x, axis=0); rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); f = fala[:, 0] > .6; print('voz', round(rms(voz[f]), 1), 'fundo sob a voz', round(rms(fundo[f] * .8), 1), 'fundo nas pausas', round(rms(fundo[~f] * .8), 1), 'pico', round(np.abs(mix).max(), 2), '| faixa da fala: voz', round(rms(fx(voz)[f]), 1), 'fundo', round(rms(fx(fundo)[f] * .8), 1))
