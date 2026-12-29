"""Plano 1 (narração -0.15 a 5.0 s): a chave no bolso salta por cima do casaco, cai no mar e derruba a palavra TITANIC"""
from base import *; import figura as F
from chave import chave, bolso, _on
CEU = ('belfast_sunset_puresky', .9, 2.2)
def monta():
    c = {}; ceu(*CEU); bolso(); g, k, p, _ = chave(); g.scale = (1.25,) * 3; c.update(k=g, corpo=k, pend=p)
    # borda de cima do casaco: o pano dobra para trás
    n, m = 200, 26; v = []; top = 4.5; g_ = 5
    for j in range(-g_, m + 1):                                             # as primeiras fileiras entram por baixo do pano da frente: sem fresta
        a = PI * max(0, j) / m; s_ = max(0, -j) / g_
        for i in range(n + 1): x = (i / n - .5) * 9; z0 = top - .30 * s_; y0 = -(_on(x, z0) - .1) + .012 * min(1, s_ * 3) - .004 * (1 - min(1, s_ * 3)); v.append((x, y0 + .16 * (1 - math.cos(a)), z0 + .16 * math.sin(a) + .02 * math.sin(x * 2) * math.sin(a)))
    m += g_
    malha('gola', v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], la()); malha('costas', [(-4.5, .8, -4.5), (4.5, .8, -4.5), (4.5, .8, 4.4), (-4.5, .8, 4.4)], [(0, 1, 2, 3)], la())
    L = [luz((-5.2, -5.5, 6.6), (0, 0, 1), 1050, (1, .85, .68), 3.0), luz((5.5, -2.6, 3.4), (0, 0, 1.2), 520, (.55, .74, 1), 1.0, tam2=4.5), luz((-1.2, -8.5, 4.6), (0, -.4, .9), 330, (1, .90, .76), 3.2, tam2=1.1), luz((-6, -1.5, .4), (0, 0, .8), 150, (.7, .82, 1), .7, tam2=4)]
    for l in L: l.visible_camera = False
    c['luz'] = [(l, l.data.energy) for l in L]
    c['mar'] = Agua((190, 190), (420, 420), (0, 60), -3.2, 1.6, dens=1.9); c['pal'] = vazio('palavra'); w = letreiro('TITANIC', 4.1, esmalte((.34, .010, .008), 'vermelho'), .28, pai=c['pal']); w.location = (0, 0, -1.6); w.scale.x = .72
    c['gotas'] = [Gotas(900, (0, 41.0, -3.1), 3.60, 9, .075, 1, 4.4, z=-3.2), Gotas(900, (1.2, 40.6, -3.0), 4.14, 12, .085, 2, 1.3, z=-3.2)]
    s1 = luz((-14, 18, 22), (0, 42, 1), 15000, (1, .80, .58), 9); s1.visible_camera = False; c['cam'] = camera((.55, -9.6, 1.05), (0, 0, 1.3), fov=28, foco=(0, -.42, 1.), abertura=.055); c['movem'] = [g, k, p, c['cam'], c['pal']]; return c
CAM = [(-.15, (.55, -9.75, 1.05, 0, 0, 1.30, 28)), (1.35, (.12, -8.95, 1.10, 0, 0, 1.34, 28)), (1.95, (.0, -9.0, 4.1, 0, .5, 4.9, 29)), (2.6, (0, -6.2, 7.2, 0, 12, 6.8, 31)), (3.45, (-.2, 4.4, 5.4, 0, 40, .9, 33)), (4.15, (-.9, 10.6, 2.0, 0, 40, .6, 33)), (4.62, (-.6, 14.4, 1.6, 0, 40, 3.8, 34)), (5.0, (0, 18.0, 2.2, 0, 31, 22.0, 34))]
VOO = [(1.42, (.02, -.10, .84)), (1.62, (.02, -.25, 2.6)), (1.95, (.05, -.6, 6.0)), (2.45, (.10, 6, 9.2)), (3.0, (.3, 19, 8.6)), (3.55, (.7, 32, 5.2)), (4.12, (1.15, 40.6, 1.7)), (4.36, (.95, 37, 4.4)), (4.62, (.55, 33, 7.6)), (4.82, (.3, 30, 11.6)), (5.08, (.1, 27, 18.6))]
def anima(c, t):
    k, p = c['k'], c['pend']; mexe = .05 * math.sin(rampa(t, .72, 1.3) * PI); v = trilho(VOO, t) if t > 1.42 else (.02, -.1, .84 + mexe); k.location = v
    q = max(0, t - 1.42); s = suave(rampa(t, 1.55, 2.2)); k.rotation_euler = (s * q * 4.6, .1 + .25 * math.sin(q * 9) * math.exp(-q * 2) + s * q * 1.3, s * q * 2.1)
    if t > 4.12: r = t - 4.12; k.rotation_euler = (12.4 + r * 13, 3.4 + r * 5, 5.7 + r * 3)
    e = lerp(1.25, 1.75, suave(rampa(t, 2.2, 3.6))); k.scale = (e,) * 3
    p.location.y = lerp(-.2, -.06, rampa(t, 1.42, 1.6)); p.rotation_euler = (.06 + .5 * s * math.sin(q * 11), -.04 + .10 * math.sin(t * 4.2 + .8) * math.exp(-(t + .2) * .8) * (t < 1.42) + .35 * math.sin(q * 13) * math.exp(-q) + .28 * math.sin(rampa(t, .72, 1.5) * PI * 3) * math.exp(-rampa(t, .72, 1.5) * 3) * (.72 < t < 1.5), 0)
    # a palavra emerge, leva a pancada, inclina e afunda de proa
    sobe = rampa(t, 3.52, 3.98); y = 1 - math.exp(-sobe * 5.2) * math.cos(sobe * 7.5); af = suave(rampa(t, 4.2, 5.3)); trem = math.exp(-max(0, t - 4.12) * 7) * math.sin(max(0, t - 4.12) * 46) * (t > 4.12)
    c['pal'].location = (0, 42, -3.2 + lerp(-3.4, 1.55, y) - af * 3.4); c['pal'].rotation_euler = (.05 * trem, .34 * af + .035 * trem, .02 * trem); c['pal'].hide_render = False
    for o in bpy.data.objects:
        if o.name.startswith('TITANIC'): o.hide_render = t < 3.45
    f0 = clamp(1 - (t - 3.55) / 2.2) * rampa(t, 3.5, 3.75); esp = lambda x, y_: f0 * np.exp(-((np.abs(x) / 6.0) ** 6)) * np.exp(-((y_ - 41.6) / 1.5) ** 2) * .8
    if t > 1.7: c['mar'].move(t, .13, [(0, 41.5, 3.55, .34), (1.15, 40.5, 4.13, .55)], esp)
    for g in c['gotas']: g.move(t)
    for l, e_ in c['luz']: l.data.energy = e_ * (1 - rampa(t, 2.4, 2.9))
    foco = Vector((0, lerp(-.42, -.1, rampa(t, 1.3, 1.6)), 1.0 if t < 1.42 else v[2])) if t < 1.9 else Vector(v).lerp(Vector((0, 41, 0)), suave(rampa(t, 2.6, 3.4)) * (1 - suave(rampa(t, 4.3, 4.6))))
    filma(c['cam'], CAM, t, foco, trilho([(1.4, (.055,)), (2.4, (.05,)), (3.4, (.09,)), (4.4, (.07,))], t)[0])
