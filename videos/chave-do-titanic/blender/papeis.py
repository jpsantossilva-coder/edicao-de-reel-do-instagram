"""Papéis das cenas: carta náutica, verso com VIRA e fotos de arquivo cortadas. Uso: python papeis.py <pasta das texturas> <pasta das fotos>"""
import sys, math, random; import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
d, fotos = sys.argv[1:3]; rd = random.Random(4); r = np.random.default_rng(4); W, H = 2400, 2960; F = lambda n, t: ImageFont.truetype(f'{d}/{n}.ttf', t)
def nuvem(w, h, esc, o=5): a = sum(np.asarray(Image.fromarray(r.random((max(2, int(h / esc * 2 ** k)), max(2, int(w / esc * 2 ** k)))).astype(np.float32)).resize((w, h), Image.BICUBIC)) / 2 ** k for k in range(o)); return (a - a.min()) / (a.max() - a.min())
def papel(w, h, cor=(233, 219, 188)):
    n, f = nuvem(w, h, 900), nuvem(w, h, 14, 3); y, x = np.mgrid[0:h, 0:w]; b = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / 260.; q = (.86 + .16 * n + .05 * (f - .5)) * (1 - .22 * np.exp(-b * 2.2) * (.5 + n))
    for dx in (w / 3, 2 * w / 3): q *= 1 - .07 * np.exp(-((x - dx) / 5) ** 2)
    for dy in (h / 4, h / 2, 3 * h / 4): q *= 1 - .07 * np.exp(-((y - dy) / 5) ** 2)
    c = np.array(cor)[None, None] * q[..., None]; c[..., 2] *= (.93 + .1 * n); return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))
# carta: oeste para cima (o rumo do navio), norte à direita
im = papel(W, H); g = ImageDraw.Draw(im, 'RGBA'); tinta = (38, 44, 58, 215); m = 110; g.rectangle((m, m, W - m, H - m), outline=tinta, width=7); g.rectangle((m + 34, m + 34, W - m - 34, H - m - 34), outline=tinta, width=3)
for i in range(1, 6): x = m + (W - 2 * m) * i / 6; g.line((x, m, x, H - m), fill=(38, 44, 58, 70), width=3)
for i in range(1, 8): y = m + (H - 2 * m) * i / 8; g.line((m, y, W - m, y), fill=(38, 44, 58, 70), width=3)
def deitado(t, x, y, f, cor=tinta): q = Image.new('L', (len(t) * f.size + 20, f.size * 2), 0); ImageDraw.Draw(q).text((10, 10), t, font=f, fill=255); q = q.crop(q.getbbox()).rotate(-90, expand=True); im.paste(Image.new('RGB', q.size, cor[:3]), (int(x), int(y)), q.point(lambda v: int(v * cor[3] / 255)))
fn = F('franklin', 34); z = nuvem(W, H, 1500, 3); 
for nivel in (.38, .5, .62):                                       # linhas de profundidade
    a = (z > nivel); e = a ^ np.roll(a, 1, 0) | (a ^ np.roll(a, 1, 1)); q = Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)); im.paste(Image.new('RGB', (W, H), (92, 118, 140)), (0, 0), q.point(lambda v: v // 2))
for _ in range(330):
    x, y = rd.randint(m + 60, W - m - 100), rd.randint(m + 60, H - m - 100)
    if abs(x - W / 2) > 150: deitado(str(int(40 + 1900 * z[y, x] ** 1.6)), x, y, F('franklin', 25), (38, 44, 58, 130))
for i in range(6): deitado(f"{44 - i}°", W - m - 150 - (W - 2 * m) * i / 6, H - m - 100, fn); 
for i in range(1, 8): deitado(f"{46 + i}°", W - m - 80, H - m - (H - 2 * m) * i / 8 - 20, fn)
deitado('NORTH  ATLANTIC  OCEAN', 420, 1720, F('franklin', 84)); deitado('STEAMSHIP TRACK, WESTBOUND', 320, 1900, F('franklin', 40), (38, 44, 58, 190))
cx, cy = 1900, 2360
for k in range(32): a = k * math.pi / 16; R = 210 if k % 8 == 0 else 165 if k % 4 == 0 else 120; g.polygon([(cx + R * math.cos(a), cy + R * math.sin(a)), (cx + 26 * math.cos(a + .35), cy + 26 * math.sin(a + .35)), (cx, cy)], fill=(140, 28, 24, 200) if k % 8 == 0 else (38, 44, 58, 170))
for R in (232, 246): g.ellipse((cx - R, cy - R, cx + R, cy + R), outline=tinta, width=4)
deitado('N', cx + 262, cy - 22, F('franklin', 60), (140, 28, 24, 230)); y = H - m - 40
while y > m + 60: g.line((W / 2, y, W / 2, y - 46), fill=(30, 34, 46, 235), width=9); y -= 78
im.save(d + '/carta.png')
v = papel(W, H // 2, (228, 213, 182)); q = ImageDraw.Draw(v); f = F('gothic', 1150); b = q.textbbox((0, 0), 'VIRA', font=f); t = Image.new('L', (b[2] - b[0] + 40, b[3] - b[1] + 40), 0); ImageDraw.Draw(t).text((20 - b[0], 20 - b[1]), 'VIRA', font=f, fill=255); t = t.resize((1800, 1030), Image.LANCZOS); n = nuvem(1800, 1030, 26, 4); t = Image.fromarray((np.asarray(t) * np.clip((n - .16) * 9, .35, 1)).astype(np.uint8)); v.paste(Image.new('RGB', t.size, (150, 14, 10)), ((W - 1800) // 2, (H // 2 - 1030) // 2), t); v.save(d + '/vira.png')
im = Image.open(fotos + '/fleet.jpg').convert('L'); w, h = im.size; im = im.crop((365, 0, 1265, h)); ImageOps.colorize(im, (22, 17, 13), (240, 229, 208), mid=(134, 122, 106)).save(d + '/foto-fleet.png')
im = Image.open(fotos + '/navio.jpg').convert('L'); ImageOps.colorize(im, (22, 17, 13), (236, 224, 200), mid=(130, 118, 102)).save(d + '/foto-navio.png'); print(im.size)
