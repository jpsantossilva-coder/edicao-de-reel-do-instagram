"""O oficial desce a rampa do navio com a chave na mão (narração 11.0 a 15.0 s)"""
from base import *; import figura as F; from chave import chave
A, GIRO = .34, math.radians(58)
@material
def madeira(tom=1.):
    s = Nos('madeira'); inf = s.no('ShaderNodeObjectInfo').outputs['Random']; v = s.no('ShaderNodeVectorMath', {0: s.obj((9, 1.1, 9)), 1: s.no('ShaderNodeCombineXYZ', {0: s.mat('MULTIPLY', inf, 37.), 1: s.mat('MULTIPLY', inf, 11.)})}, operation='ADD').outputs[0]; g = s.ruido(7, 8, .65, v, 1.2); f = s.ruido(60, 3, .7, v)
    c = s.rampa(g, (.3, (.050 * tom, .026 * tom, .013 * tom)), (.52, (.15 * tom, .078 * tom, .036 * tom)), (.72, (.27 * tom, .155 * tom, .078 * tom))); c = s.mistura(1., c, s.rampa(inf, (0., .62), (1., 1.15)), 'MULTIPLY'); return s.set(Base_Color=c, Roughness=s.mat('ADD', .42, s.mat('MULTIPLY', g, .3)), Normal=s.relevo(f, .25, .002, s.relevo(g, .5, .006)), Coat_Weight=.25, Coat_Roughness=.25).m
@material
def casco():
    s = Nos('casco'); a = s.ruido(1.6, 8, .62); esc = s.ruido(3.2, 6, .65, s.obj((3.4, 3.4, .28))); fer = s.rampa(s.mat('MULTIPLY', a, esc), (.27, 0.), (.40, 1.)); c = s.mistura(s.rampa(a, (.3, 0.), (.7, 1.)), (.010, .014, .021), (.024, .032, .044)); c = s.mistura(s.mat('MULTIPLY', fer, .75), c, (.115, .042, .016)); return s.set(Base_Color=c, Roughness=s.mat('ADD', .26, s.mat('MULTIPLY', a, .34)), Normal=s.relevo(s.ruido(26, 4), .12, .004, s.relevo(s.ruido(.9, 3), .35, .05)), Specular_IOR_Level=.6).m
@material
def corda():
    s = Nos('corda'); w = s.no('ShaderNodeTexWave', {'Vector': s.obj((1, 1, 1), (.6, .3, 0)), 'Scale': 26., 'Distortion': 1.}, wave_type='BANDS').outputs[1]; return s.set(Base_Color=s.mistura(w, (.16, .10, .05), (.55, .42, .26)), Roughness=.85, Normal=s.relevo(w, .8, .006)).m
@material
def calcada():
    s = Nos('calcada'); v = s.obj((1, 1, 1)); vo = s.no('ShaderNodeTexVoronoi', {'Vector': s.no('ShaderNodeMapping', {'Vector': v, 'Scale': (4.2, 6.4, 1)}), 'Scale': 1., 'Randomness': .38}, feature='DISTANCE_TO_EDGE').outputs[0]; ce = s.no('ShaderNodeTexVoronoi', {'Vector': s.no('ShaderNodeMapping', {'Vector': v, 'Scale': (4.2, 6.4, 1)}), 'Scale': 1., 'Randomness': .38}).outputs['Color']
    al = s.rampa(vo, (.02, 0.), (.16, .8), (.4, 1.)); po = s.rampa(s.ruido(.55, 4, .55), (.44, 0.), (.56, 1.)); g = s.ruido(18, 6, .65); c = s.mistura(al, (.006, .007, .008), s.mistura(.35, s.rampa(g, (.3, (.028, .032, .038)), (.7, (.085, .092, .102))), ce, 'MULTIPLY')); c = s.mistura(s.mat('MULTIPLY', po, .55), c, (.006, .008, .011))
    return s.set(Base_Color=c, Roughness=s.mistura(po, s.rampa(g, (.3, .30), (.7, .58)), (.035, .035, .035)), Normal=s.relevo(g, .2, .004, s.relevo(al, s.mat('SUBTRACT', .95, s.mat('MULTIPLY', po, .85)), .035)), Specular_IOR_Level=.6).m
@material
def brilho(cor, f): s = Nos('brilho'); return s.set(Base_Color=(0, 0, 0), Emission_Color=cor, Emission_Strength=f).m
def navio():
    g = vazio('navio', None, (0, 3.0, 0)); g.rotation_euler = (0, 0, -.10); reb = []; rd = random.Random(5)
    for j in range(5):
        for i in range(-2, 4):
            x, z = i * 2.6 + (j % 2) * 1.3 - 1, -1.2 + j * 1.45; fora = j % 2; caixa('chapa', (2.62, .03, 1.56), (x, -.03 * fora, z), casco(), g, .008, 2)
            for k in range(26): reb.append((x - 1.25 + k * .1, -.03 * fora - .015, z + .70))
            for k in range(26): fora and reb.append((x - 1.25 + k * .1, -.03 * fora - .015, z - .70))
            for k in range(14): reb += [(x + 1.25, -.03 * fora - .015, z - .66 + k * .1)]
    r0 = torno('reb', [(0, .013)] + [(.024 * math.sin(a), .013 * math.cos(a)) for a in (PI / 2 * i / 6 for i in range(1, 7))], casco(), 16); me = r0.data; bpy.data.objects.remove(r0)
    for p in reb: o = poe(bpy.data.objects.new('r', me), g); o.location = p; o.rotation_euler = (PI / 2, 0, 0)
    for x, z in ((-2.55, 3.05), (-1.0, 3.05), (.55, 3.05), (2.1, 3.05), (3.65, 3.05), (2.1, 1.25), (3.65, 1.25)):
        e = torno('vigia', curva([(.150, 0), (.150, .05), (.165, .062), (.195, .062), (.215, .045), (.22, 0)], 30), F.liso('latao2', (.55, .36, .14), .3, 1.), 64, g); e.location = (x, -.045, z); e.rotation_euler = (PI / 2, 0, 0); d = torno('vidro', [(0, .012), (.155, .012)], brilho((1, .60, .26), 5.5), 48, g); d.location = (x, -.045, z); d.rotation_euler = (PI / 2, 0, 0)
        for k in range(8): o = poe(bpy.data.objects.new('r', me), g); a = k * PI / 4 + .2; o.location = (x + .182 * math.cos(a), -.105, z + .182 * math.sin(a)); o.rotation_euler = (PI / 2, 0, 0); o.scale = (.55,) * 3
def monta():
    G = vazio('rampa', None, (.15, 0, 1.02)); G.rotation_euler = (0, 0, GIRO); R = vazio('plano', G); R.rotation_euler = (A, 0, 0); m = madeira(); navio(); rd = random.Random(8); f = F.liso('ferro_pintado', (.022, .026, .032), .35, .6)
    for i in range(44): y = 3.6 - i * .152; caixa('tabua', (1.06, .144, .042), (rd.uniform(-.006, .006), y, -.021 + rd.uniform(-.002, .002)), m, R, .005, 3, (0, 0, rd.uniform(-.006, .006))); i % 3 == 1 and caixa('ripa', (.96, .034, .022), (0, y, .010), madeira(.7), R, .004, 2)
    for x in (-.56, .56): caixa('viga', (.075, 6.9, .17), (x, .35, -.075), madeira(.6), R, .01, 3)
    for x in (-.56, .56):
        ys = [3.3 - k * 1.05 for k in range(7)]; P = []
        for y in ys: h = vazio('h', R, (x, y, 0)); h.rotation_euler = (-A, 0, 0); torno('balaustre', curva([(.034, -.03), (.034, .02), (.020, .045), (.017, .10), (.017, .82), (.024, .86), (.024, .885), (.017, .90), (.030, .935), (.033, .955), (.022, .985), (0, .992)], 80), F.liso('latao2', (.55, .36, .14), .3, 1.), 28, h); P.append((x, y, .87))
        inv = lambda x, y, z: (x, y + z * math.sin(A), z * math.cos(A))
        for a, b in zip(P, P[1:]): tubo('corda', [inv(x, lerp(a[1], b[1], k / 24), .87 - .13 * (1 - (2 * k / 24 - 1) ** 2)) for k in range(25)], .0155, corda(), R)
    ch = malha('cais', [(-14, -14, -.62), (14, -14, -.62), (14, 6, -.62), (-14, 6, -.62)], [(0, 1, 2, 3)], calcada())
    o = F.Oficial(); o.a.parent = G; k, corpo, pend, _ = chave(); k.scale = (.062,) * 3
    luz((3.4, -3.6, 4.6), (0, 0, 1.6), 520, (1, .74, .46), .9); luz((-4.5, -2.2, 3.4), (0, 0, 1.6), 260, (.44, .63, 1), .8, tam2=3.2); luz((-1.5, 2.2, 5.6), (0, .2, 1.8), 420, (.50, .68, 1), 1.0, tam2=2.5); luz((1.2, -6, 1.8), (0, 0, 1.6), 150, (1, .86, .70), 1.6)
    mundo((.030, .050, .090), .8); cam = camera((1, -7, 2), (0, 0, 1.6), fov=26, foco=(0, 0, 1.6), abertura=.03); return dict(G=G, o=o, k=k, pend=pend, cam=cam)
def anima(c, t):
    o, k = c['o'], c['k']; r = clamp((t - 11.0) / 2.75); d = 2.9 * (r - .10 * math.sin(2 * PI * r) / (2 * PI)) ; y = 1.75 - d; bx, osc = F.passo(o, d, lambda x: -x * math.tan(A))
    o.a.location = (0, y, math.tan(A) * y + bx); o.a.rotation_euler = (0, 0, 0)
    o.rot('cabeca', .20, .0, .05); o.rot('pescoco', .10, .10, 0); o.rot('ombro.R', 0, 0, .0); o.rot('ombro.L', 0, 0, 0)
    o.rot('braco.L', -.10 + .42 * osc, 0, .30); o.rot('ante.L', .38 + .20 * max(0, osc), 0, 0); o.mao('.L', .42, .35)
    o.rot('braco.R', .52 - .06 * osc, 0, -.22); o.rot('ante.R', 1.35 + .04 * osc, 0, .10); o.rot('mao.R', .1, .0, 0); o.mao('.R', .95, .75, {'indicador': .80})
    bpy.context.view_layer.update(); M = o.a.matrix_world; a, b = M @ o.p['indicador3.R'].tail, M @ o.p['polegar3.R'].tail; g = a.lerp(b, .5); k.location = g - Vector((0, 0, 1.30 * .062)); k.rotation_euler = (.05 * osc, .10 * math.sin(t * 9), GIRO - .9); c['pega'] = g; c['pend'].rotation_euler = (.08, .16 * math.sin(t * 9 + 1), 0)
    P = M @ Vector((0, 0, 1.15)); cam = c['cam']; cam.location = (P.x * .55 + 1.15, -5.6, 1.62); olhar(cam, (P.x * .8 + .1, 0, P.z * .55 + .62)); cam.data.dof.focus_distance = (Vector(g) - cam.location).length
if __name__ == '__main__':
    import sys, time; a = sys.argv[sys.argv.index('--') + 1:]; limpa(); t0 = time.time(); c = monta(); print('MONTA', round(time.time() - t0, 1)); cl = float(a[3])
    for t in a[4:]: anima(c, float(t)); render(a[0].replace('%', t), int(a[1]), float(a[2])) if cl == 0 else None
