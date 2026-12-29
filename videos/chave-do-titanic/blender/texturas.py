"""Gera a trama de sarja (altura e cor) usada no tecido do uniforme. Uso: python texturas.py <pasta>"""
import sys, numpy as np
from PIL import Image
P, K = 40, 48; N = P * K; r = np.random.default_rng(3)          # pixels por fio, fios por lado (múltiplo de 3: repete sem emenda)
y, x = np.mgrid[0:N, 0:N].astype(np.float32); i, j = (x // P).astype(int), (y // P).astype(int); u, v = (x % P) / P * 2 - 1, (y % P) / P * 2 - 1
cima = (i + j) % 3 != 0                                          # sarja 2/1: o fio da urdidura passa por cima de dois
fase = ((i + j) % 3 + (y % P) / P - 1) / 2                       # 0..1 ao longo do trecho aparente
urd = np.sqrt(np.clip(1 - (u * .96) ** 2, 0, 1)) * (.72 + .28 * np.sin(np.clip(fase, 0, 1) * np.pi)); tra = np.sqrt(np.clip(1 - (v * .96) ** 2, 0, 1)) * (.42 + .2 * np.cos(u * np.pi / 2))
fu, ft = r.uniform(.86, 1.08, K)[i], r.uniform(.86, 1.08, K)[j]
tor_u = .5 + .5 * np.sin((v * P / 2 + j * P + u * 16) * 2 * np.pi / 10); tor_t = .5 + .5 * np.sin((u * P / 2 + i * P + v * 16) * 2 * np.pi / 10)   # torção das fibras
h = np.where(cima, urd * fu * (.9 + .1 * tor_u), tra * ft * (.9 + .1 * tor_t)); f = np.fft.fft2(r.standard_normal((N, N))); k = np.hypot(*np.meshgrid(np.fft.fftfreq(N), np.fft.fftfreq(N))); pelo = np.real(np.fft.ifft2(f * np.exp(-(k * 9) ** 2))); pelo /= pelo.std(); h = np.clip(h + pelo * .03, 0, 1)
cor = np.where(cima, fu, ft * 1.25) * (.55 + .45 * h) * (1 + .06 * pelo); d = sys.argv[1]
Image.fromarray((h * 65535).astype(np.uint16)).save(d + '/sarja-altura.png'); Image.fromarray((np.clip(cor / 1.4, 0, 1) * 255).astype(np.uint8)).save(d + '/sarja-cor.png'); print(h.min(), h.max(), cor.max())
