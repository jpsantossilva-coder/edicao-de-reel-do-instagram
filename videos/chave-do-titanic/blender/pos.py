"""Acabamento: junta os planos (com emendas de poucos quadros), brilho, máscara do binóculo, vinheta, grão e legendas.
python pos.py <pasta dos quadros> <pasta das legendas> <saida.mp4> <de> <ate> [escala] [passo]   (passo 2 = prévia com metade dos quadros)"""
import sys, os, math, subprocess, functools, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
Q, LEG, SAI, DE, ATE = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]); ESC = float(sys.argv[6]) if len(sys.argv) > 6 else 1.; PASSO = int(sys.argv[7]) if len(sys.argv) > 7 else 1; W, H = int(1080 * ESC) // 2 * 2, int(1920 * ESC) // 2 * 2
ORDEM = ['cena_bolso', 'cena_conves', 'cena_mar', 'cena_sala', 'cena_binoculo', 'cena_leilao', 'cena_fundo']; EMENDA = [(4.98, 3), (14.87, 4), (33.97, 6), (52.015, 2), (54.48, 2), (63.62, 7)]   # (instante, quadros da emenda)
clamp = lambda x: min(1., max(0., x)); suave = lambda k: k * k * (3 - 2 * k); ramp = lambda t, a, b: clamp((t - a) / (b - a)); Y, X = np.mgrid[0:H, 0:W].astype(np.float32) / (1080 * ESC); VIN = 1 - .20 * np.clip((np.hypot((X - .5) / .5 * .62, (Y - .889) / .889) - .55) / .75, 0, 1)[..., None] ** 1.6; rg = np.random.default_rng(5); GR = [gaussian_filter(rg.standard_normal((H, W)), .55).astype(np.float32) for _ in range(7)]; GR = [g / g.std() for g in GR]
@functools.lru_cache(8)
def quadro(cena, n):
    for k in ([0] if PASSO == 1 else [0, -1, 1]):
        f = f'{Q}/{cena}/{n + k:05d}.png'
        if os.path.exists(f):
            im = Image.open(f).convert('RGB'); a = np.asarray(im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS), np.float32) / 255
            if im.size[0] < W and ESC == 1: a = a + .55 * (a - np.stack([gaussian_filter(a[..., c], 1.1) for c in range(3)], -1))       # devolve a nitidez perdida na ampliação
            return np.clip(a, 0, 1)
    return None
def mascara(t):
    if t < 45: return suave(ramp(t, 36.92, 37.30)) * (1 - suave(ramp(t, 38.62, 39.0))), .400, .150
    return (1. if 51.99 < t < 54.485 else 0.), .335, .185
def monta(n):
    t = n / 30 - .15; i = sum(t >= a for a, _ in EMENDA); a = quadro(ORDEM[i], n)
    for j, (c, d) in enumerate(EMENDA):
        w = (t - c) * 30 / d + .5
        if 0 < w < 1:
            p, q = quadro(ORDEM[j], n), quadro(ORDEM[j + 1], n)
            if p is not None and q is not None: w = suave(w); a = np.sqrt(p ** 2 * (1 - w) + q ** 2 * w)
    if a is None: return np.zeros((H, W, 3), np.float32) + np.array([.4, 0, .4], np.float32)
    # brilho das luzes fortes
    l = a[::4, ::4]; b = np.clip(l.max(-1, keepdims=True) - .80, 0, 1) / .20 * l; e = ESC; b = sum(np.stack([gaussian_filter(b[..., c], s * e) for c in range(3)], -1) * g for s, g in ((3, .10), (11, .10), (34, .09))); b = np.stack([np.asarray(Image.fromarray(b[..., c].astype(np.float32)).resize((W, H), Image.BILINEAR)) for c in range(3)], -1); a = 1 - (1 - a) * (1 - np.clip(b, 0, 1))
    k, r, dx = mascara(t)
    if k > 0:
        if t > 45: a = 1 - (1 - a) ** 1.55                                  # o escuro continua escuro, mas aparece na tela do celular
        if t > 45: ab = suave(ramp(t, 52.05, 52.35)) * (1 - suave(ramp(t, 54.25, 54.46))); jx, jy = .012 * math.sin(t * 2.3), .010 * math.sin(t * 3.1 + 1)
        else: ab, jx, jy = 1, 0, 0
        R = r * (1 + 2.2 * (1 - k)) if t < 45 else r * (.94 + .06 * ab); d = np.minimum(np.hypot(X - .5 - jx + dx, Y - .889 - jy), np.hypot(X - .5 - jx - dx, Y - .889 - jy)); m = np.clip((R - d) / .030, 0, 1); m = m * m * (3 - 2 * m); m = m * (1 - .45 * np.clip(d / R, 0, 1) ** 5); a = a * (m * ab)[..., None]
    a = a * VIN; a = a + (GR[n % 7] * .0105 * (.55 + .9 * a.mean(-1)))[..., None]; f = f'{LEG}/{n:05d}.png'
    if os.path.exists(f): im = Image.open(f); c = np.asarray(im if ESC == 1 else im.resize((W, H), Image.LANCZOS), np.float32) / 255; a = a * (1 - c[..., 3:]) + c[..., :3] * c[..., 3:]
    return np.clip(a, 0, 1)
if __name__ == '__main__':
    if SAI.endswith('.png'): Image.fromarray((monta(DE) * 255 + .5).astype(np.uint8)).save(SAI); sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '9' if ESC == 1 else '20', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-f', 'mp4', SAI + '.parte'], stdin=subprocess.PIPE)
    for n in range(DE, ATE): ff.stdin.write((monta(n) * 255 + .5).astype(np.uint8).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; os.replace(SAI + '.parte', SAI)
