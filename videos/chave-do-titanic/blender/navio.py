"""O Titanic em tamanho real (metros). Proa para -Y, linha d'água em z=0"""
from base import *; import figura as F, rampa as R
LUZES = {}
@material
def janela():
    s = Nos('janela'); v = s.no('ShaderNodeValue'); v.name = 'acesa'; i = s.no('ShaderNodeObjectInfo').outputs['Random']; e = s.mat('MULTIPLY', v.outputs[0], s.rampa(i, (.0, .0), (.16, .02), (.18, .55), (1., 1.))); return s.set(Base_Color=(.02, .03, .04), Roughness=.08, Emission_Color=(1, .60, .25), Emission_Strength=e).m
def acende(f): bpy.data.materials['janela'].node_tree.nodes['acesa'].outputs[0].default_value = f
@material
def pintura(nome, cor, suja=.35, rug=.42): s = Nos(nome); a = s.ruido(.35, 8, .62); e = s.ruido(1.1, 6, .65, s.obj((1.6, 1.6, .16))); f = s.rampa(s.mat('MULTIPLY', a, e), (.26, 0.), (.42, 1.)); return s.set(Base_Color=s.mistura(s.mat('MULTIPLY', f, suja), cor, (.13, .075, .045)), Roughness=s.mat('ADD', rug - .08, s.mat('MULTIPLY', a, .22)), Normal=s.relevo(a, .15, .06)).m
@material
def costado():
    s = Nos('costado'); p = s.obj(); a = s.ruido(.30, 8, .62); e = s.ruido(1.0, 6, .65, s.obj((1.4, 1.4, .14))); f = s.rampa(s.mat('MULTIPLY', a, e), (.27, 0.), (.42, 1.)); z = s.no('ShaderNodeSeparateXYZ', {0: p}).outputs[2]
    tij = s.no('ShaderNodeTexBrick', {'Vector': s.no('ShaderNodeCombineXYZ', {0: s.no('ShaderNodeSeparateXYZ', {0: p}).outputs[1], 1: z}), 'Scale': 1., 'Mortar Size': .035, 'Mortar Smooth': .4, 'Brick Width': 9., 'Row Height': 1.9}); ch = tij.outputs[1]
    c = s.mistura(s.rampa(a, (.3, 0.), (.7, 1.)), (.0085, .0100, .0130), (.020, .024, .030)); c = s.mistura(s.mat('MULTIPLY', f, .30), c, (.085, .040, .022)); c = s.mistura(s.rampa(z, (.0, 0.), (.0001, 0.)), c, c); ver = s.mat('LESS_THAN', z, .9); c = s.mistura(ver, c, (.12, .020, .014)); return s.set(Base_Color=c, Roughness=s.mat('ADD', .30, s.mat('MULTIPLY', a, .25)), Normal=s.relevo(ch, .5, -.05, s.relevo(a, .2, .08))).m
PROA, POPA = -134.5, 134.5
def meia(y, z):
    """meia-boca do casco na posição y e altura z"""
    u = (y - PROA) / 269; h = clamp(z / 15.); pf = clamp(u / lerp(.40, .26, h)); b = math.sin(pf * PI / 2) ** lerp(.95, .72, h); r = clamp((1 - u) / lerp(.34, .17, h)); b *= math.sin(r * PI / 2) ** lerp(1.05, .50, h) if r < 1 else 1; f = 1 if z > -6 else math.sqrt(max(0, 1 - ((z + 6) / 5) ** 2 * .7)); return 14.1 * b * f
def borda(y): u = (y - PROA) / 269; return 12.6 + 3.4 * clamp((.24 - u) / .24) ** 1.7 + 2.0 * clamp((u - .80) / .20) ** 1.6     # tosamento
def topo(y): return borda(y) + (2.5 if y < -95.5 else (2.5 if y > 97 else 0))                                                              # castelo de proa e tombadilho
def navio(detalhe=True):
    g = vazio('titanic'); ys = [PROA + 269 * (.5 - .5 * math.cos(PI * i / 200)) for i in range(201)]; ys = sorted(set(ys + [-95.51, -95.49, 96.99, 97.01])); nz = 16; bn, am, bu, pr = pintura('branco_n', (.70, .69, .65), .25), pintura('linha_am', (.62, .36, .08), .1), pintura('chamine', (.50, .235, .085), .3), pintura('preto_n', (.014, .014, .016), .1)
    tk = tex('wood_floor_deck', (.12, .12, .12), rug=.9, tom=(1.0, .88, .74)); V, Fc = [], []
    for sx in (-1, 1):
        o = len(V)
        for y in ys:
            t = topo(y)
            for j in range(nz + 1): z = lerp(-9, t, (j / nz) ** .8); yy = y - (1.2 * clamp((z - 3) / 12) * clamp((.03 - (y - PROA) / 269) / .03)) + (3.0 * clamp(1 - z / 9) * clamp(((y - PROA) / 269 - .95) / .05) * -1); V.append((sx * meia(y, z), yy, z))
        n = nz + 1; Fc += [((o + i * n + j, o + (i + 1) * n + j, o + (i + 1) * n + j + 1, o + i * n + j + 1) if sx > 0 else (o + i * n + j, o + i * n + j + 1, o + (i + 1) * n + j + 1, o + (i + 1) * n + j)) for i in range(len(ys) - 1) for j in range(nz)]
    malha('casco', V, Fc, costado(), g)
    def faixa(nome, y0, y1, zf, larg, mat, esp=.06, n=90):                                    # tira que acompanha o costado
        for sx in (-1, 1): Y = np.linspace(y0, y1, n); v = []; [v.extend([(sx * (meia(y, zf(y)) + esp), y, zf(y) - larg / 2), (sx * (meia(y, zf(y)) + esp), y, zf(y) + larg / 2)]) for y in Y]; malha(nome, v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)], mat, g)
    faixa('fio', PROA + 1.5, POPA - 1.2, lambda y: borda(y) - .75, .26, am)
    def piso(y0, y1, z, mat, rec=.15, n=60): Y = np.linspace(y0, y1, n); v = []; [v.extend([(-(meia(y, z(y)) - rec), y, z(y)), (meia(y, z(y)) - rec, y, z(y))]) for y in Y]; return malha('piso', v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], mat, g)
    piso(PROA + .5, -95.5, lambda y: topo(y) - 1.0, tk); piso(-95.5, 97, lambda y: borda(y) - 1.1, tk); piso(97, POPA - .5, lambda y: topo(y) - 1.0, tk); caixa('antepara', (24, .3, 3.4), (0, -95.5, 13.6), bn, g, .02); caixa('antepara2', (24, .3, 3.4), (0, 97, 13.0), bn, g, .02)
    # conveses brancos: B, A e das baleeiras
    N = 12.4
    def bloco(y0, y1, z0, z1, rec, mat=bn, arr=3.):
        n = 60; pts = []
        for i in range(n + 1): y = lerp(y0, y1, i / n); e = min(1, math.sqrt(max(0, 1 - max(0, 1 - (y - y0) / arr) ** 2)) + .0); pts.append((max(.5, (meia(y, 13) - rec) * e), y))
        L = [(x, y) for x, y in pts] + [(-x, y) for x, y in reversed(pts)]; m = len(L); return malha('bloco', [(x, y, z) for z in (z0, z1) for x, y in L], [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [tuple(range(m, 2 * m))], mat, g, liso=False)
    ND = [(-70, 78, N - .5, N + 2.6, .25), (-68, 74, N + 2.6, N + 5.4, 1.4), (-66, 58, N + 5.4, N + 5.9, .2)]
    for a in ND: bloco(*a)
    bloco(-65.8, 57.8, N + 5.9, N + 5.98, .4, tk)
    for y0, y1, zt, w in ((-62, -50, 2.9, 17), (-46, -36, 2.7, 9), (-30, 18, 2.6, 10.5), (24, 34, 2.6, 9), (42, 53, 2.7, 10)): caixa('casa', (w, y1 - y0, zt), (0, (y0 + y1) / 2, N + 5.98 + zt / 2), bn, g, .15); caixa('teto', (w + .5, y1 - y0 + .5, .16), (0, (y0 + y1) / 2, N + 5.98 + zt), pintura('teto', (.42, .40, .36), .3), g, .04)
    ponte = N + 5.98; caixa('passadico', (25.5, 3.2, .18), (0, -61.5, ponte + 2.9), bn, g, .04); [caixa('asa', (2.2, 2.6, 2.6), (sx * 13.0, -61.5, ponte + 1.3), bn, g, .06) for sx in (-1, 1)]; caixa('cana', (6.5, 4, 2.2), (0, -56, ponte + 4.0), bn, g, .1)
    # janelas e vigias (instâncias)
    vj = torno('vj', [(0, .02), (.20, .02), (.24, 0)], janela(), 14); vm = vj.data; bpy.data.objects.remove(vj); jq = caixa('jq', (.05, .62, .92), (0, 0, 0), janela(), None, 0); jm = jq.data; bpy.data.objects.remove(jq); mo = caixa('mo', (.04, .86, 1.18), (0, 0, 0), pintura('madeira_n', (.16, .085, .045), .1), None, 0); mm = mo.data; bpy.data.objects.remove(mo)
    def poe_i(me, loc, rot): o = poe(bpy.data.objects.new('i', me), g); o.location = loc; o.rotation_euler = rot; return o
    for sx in (-1, 1):
        for z, y0, y1, dy in ((3.6, -110, 112, 2.6), (6.3, -118, 118, 2.2), (8.9, -122, 122, 2.0), (11.0, -90, 92, 2.4)):
            y = y0
            while y < y1: zz = z + borda(y) - 12.6; b_ = meia(y, zz); inc = math.atan((meia(y + .5, zz) - meia(y - .5, zz))); poe_i(vm, (sx * (b_ + .02), y, zz), (0, sx * PI / 2, -sx * inc)); y += dy * (1 if (int(y * 7) % 5) else 1.6)
        for z, rec, y0, y1, dy in ((N + 1.15, .25, -65, 74, 1.75), (N + 4.05, 1.4, -62, 70, 1.9)):
            for y in np.arange(y0, y1, dy): x = sx * (meia(y, 13) - rec); inc = -sx * math.atan(meia(y + .5, 13) - meia(y - .5, 13)); poe_i(mm, (x + sx * .01, y, z), (0, 0, inc)); poe_i(jm, (x + sx * .03, y, z), (0, 0, inc))
        for y in np.arange(-66, 72, 3.4): x = sx * (meia(y, 13) - .45); caixa('pilar', (.16, .16, 2.8), (x, y, N + 4.0), bn, g, 0)
        for y in np.arange(-60, 52, 1.7):                                                     # casas do convés das baleeiras
            for y0, y1, w in ((-62, -50, 17), (-46, -36, 9), (-30, 18, 10.5), (24, 34, 9), (42, 53, 10)):
                if y0 + .8 < y < y1 - .8: poe_i(jm, (sx * (w / 2 + .02), y, ponte + 1.5), (0, 0, 0))
    for x in np.arange(-7.5, 7.6, 1.25): poe_i(jm, (x, -62.03, ponte + 1.75), (0, 0, PI / 2))
    for x in np.arange(-11, 11.1, 1.6): poe_i(jm, (x, -70.2 + .010 * x * x, N + 1.2), (0, 0, PI / 2)); poe_i(jm, (x, -68.3 + .010 * x * x, N + 4.0), (0, 0, PI / 2))
    # chaminés
    c = 0
    for y in (-46, -17.5, 11, 39.5):
        an = [(lambda a: [(3.05 * math.cos(q) * a[0], 3.95 * math.sin(q) * a[0] + a[2], a[1]) for q in (2 * PI * i / 64 for i in range(64))])(a) for a in [(1.03, 0, 0), (1.03, .5, 0), (1., .6, 0), (1., 15.4, 0), (1.03, 15.5, 0), (1.03, 15.7, 0), (1., 15.8, 0), (1., 20.8, 0), (1.03, 20.9, 0), (1.035, 21.4, 0), (.97, 21.4, 0), (.95, 17, 0)]]; o = F._loft('chamine', an, False); o.data.materials.append(bu); o.data.materials.append(pr); o.parent = g; o.location = (0, y, ponte); o.rotation_euler = (-.16, 0, 0); [setattr(p, 'material_index', 1) for p in o.data.polygons if p.center.z > 15.75]; o.data.shade_smooth()
        for sx in (-1, 1): tubo('apito', [(sx * .5, y - 4.05 + z * -.0 + z * .16, ponte + z) for z in (0, 7, 15, 20.5)], .14, bu, g)
        for a in range(8): q = a * PI / 4 + .39; P = Vector((3.1 * math.cos(q), y + 4 * math.sin(q) + 18 * .16, ponte + 18)); tubo('estai', [tuple(P), (11.5 * math.copysign(1, math.cos(q)), y + 13 * math.sin(q), ponte + .3)], .035, pr, g, res=2)
    # baleeiras com turcos
    for sx in (-1, 1):
        for y in (-57, -47.5, -38, 26.5, 35.5, 44.5, 53.0, -28.5): 
            n, q = 20, 12; v = []
            for i in range(n + 1): u = i / n * 2 - 1; w = (1 - abs(u) ** 2.6); v += [(sx * 12.2 + 1.35 * w * math.sin(a), y + u * 4.4, ponte + 1.75 - 1.05 * w * math.cos(a) * 1. + .25 * u * u) for a in (-PI / 2 + PI * k / q for k in range(q + 1))]
            malha('baleeira', v, [(i * (q + 1) + k, (i + 1) * (q + 1) + k, (i + 1) * (q + 1) + k + 1, i * (q + 1) + k + 1) for i in range(n) for k in range(q)], bn, g); malha('lona', [(sx * 12.2 + 1.35 * (1 - abs(u) ** 2.6) * math.sin(a), y + u * 4.4, ponte + 1.75 + .25 * u * u + .4 * (1 - abs(u) ** 2.6) * math.cos(a)) for u in np.linspace(-1, 1, n + 1) for a in (-PI / 2 + PI * k / 8 for k in range(9))], [(i * 9 + k, i * 9 + k + 1, (i + 1) * 9 + k + 1, (i + 1) * 9 + k) for i in range(n) for k in range(8)], pintura('lona', (.46, .43, .37), .2), g)
            for dy in (-3.4, 3.4): tubo('turco', [(sx * 13.6, y + dy, ponte), (sx * 13.7, y + dy, ponte + 2.4), (sx * 13.2, y + dy, ponte + 3.2), (sx * 12.2, y + dy, ponte + 3.4)], .11, bn, g, res=4)
    # balaústres, ventiladores, guindastes, escotilhas
    def grade(P, alt=1.05, passo=1.6):
        for h in (alt, alt * .66, alt * .33): tubo('grade', [(x, y, z + h) for x, y, z in P], .022 if h < alt else .035, bn, g, res=2)
        for (x, y, z), (x2, y2, z2) in zip(P, P[1:]):
            L = math.dist((x, y, z), (x2, y2, z2))
            for k in range(max(1, int(L / passo))): q = k * passo / L; tubo('gr', [(lerp(x, x2, q), lerp(y, y2, q), lerp(z, z2, q)), (lerp(x, x2, q), lerp(y, y2, q), lerp(z, z2, q) + alt)], .025, bn, g, res=1)
    for sx in (-1, 1): grade([(sx * (meia(y, topo(y)) - .1), y, topo(y)) for y in np.linspace(-134, -96, 22)]); grade([(sx * (meia(y, 13) - .45), y, ponte) for y in np.linspace(-60, 57, 30)]); grade([(sx * (meia(y, topo(y)) - .1), y, topo(y)) for y in np.linspace(98, 134, 18)])
    rd = random.Random(3)
    for y, x in [(-33, 4), (-33, -4), (-8, 6.2), (-8, -6.2), (3, 6.4), (3, -6.4), (21, 3), (21, -3), (37, 5.6), (37, -5.6), (-49, 7), (-49, -7), (56, 4), (56, -4)]:
        tubo('vent', [(x, y, ponte), (x, y, ponte + 2.6), (x, y - .25, ponte + 3.1), (x, y - .8, ponte + 3.35)], .38, bn, g, res=8); d = torno('boca', [(.38, 0), (.62, .35), (.60, .36), (.3, .1)], bn, 24, g); d.location = (x, y - .7, ponte + 3.3); d.rotation_euler = (PI / 2 + .3, 0, 0)
    for y, z in ((-108, topo(-108) - 1), (-84, borda(-84) - 1.1), (86, borda(86) - 1.1)): caixa('escotilha', (5.5, 6, 1.1), (0, y, z + .55), pintura('lona', (.46, .43, .37), .2), g, .1)
    for x, y in ((6.5, -78), (-6.5, -78), (6.5, 84), (-6.5, 84)): z = borda(y) - 1; torno('gd', [(.6, 0), (.55, 3), (.3, 3.4)], bn, 20, g).location = (x, y, z); tubo('lanca', [(x, y, z + 3), (x * .8, y - 7, z + 9)], .16, bn, g, res=4)
    # mastros e cabos
    for y, z0, h in ((-86.5, 12, 50), (81, 12, 48)): m = torno('mastro', [(.42, 0), (.40, h * .5), (.24, h * .86), (.12, h), (0, h)], pintura('mastro', (.42, .235, .10), .3), 28, g); m.location = (0, y, z0); m.rotation_euler = (-.075, 0, 0)
    P1, P2 = Vector((0, -86.5 + .075 * 48, 60)), Vector((0, 81 + .075 * 46, 58)); [tubo('antena', [tuple(P1.lerp(P2, k / 30) - Vector((dx, 0, 4 * (1 - (2 * k / 30 - 1) ** 2) + 2))) for k in range(31)], .03, pr, g, res=1) for dx in (-1, 1)]; tubo('estai', [(0, -86.5 + 3.4, 57), (0, -131, topo(-131))], .04, pr, g, res=2); tubo('estai', [(0, 81 + 3.3, 55), (0, 131, topo(131))], .04, pr, g, res=2)
    for y, sg in ((-86.5, 1), (81, 1)):
        for sx in (-1, 1): [tubo('enxarcia', [(sx * .3, y + 2.1, 41), (sx * (meia(y + d, 13) - .3), y + d, borda(y + d))], .03, pr, g, res=1) for d in (1, 3, 5, 7)]
    return g
