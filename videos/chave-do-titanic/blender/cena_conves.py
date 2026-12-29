"""Plano 2 (narração 4.95 a 15.0 s): a chave cai do céu na mão do David, a equipe o tira do navio e ele desce a rampa"""
from base import *; import figura as F, rampa as R
from chave import chave, macro
from mathutils import Euler
import cena_bolso as B1; CEU = B1.CEU
A, G0 = .34, math.radians(72); PISO = 1.692; TOPO = 1.90; TG = math.tan(A); ANDA = 1.30; E = .062     # a linha do passo: convés até y=TOPO, depois a rampa
chao = lambda d: 0. if d < ANDA else -(d - ANDA) * TG
def _baliza(pai, x, y, z=0): h = vazio('h', pai, (x, y, z)); torno('balaustre', curva([(.034, -.03), (.034, .02), (.020, .045), (.017, .10), (.017, .82), (.024, .86), (.024, .885), (.017, .90), (.030, .935), (.033, .955), (.022, .985), (0, .992)], 80), F.liso('latao2', (.55, .36, .14), .3, 1.), 28, h); return h
def _cabo(a, b, cai=.13, pai=None): a, b = Vector(a), Vector(b); return tubo('corda', [tuple(a.lerp(b, k / 24) - Vector((0, 0, cai * (1 - (2 * k / 24 - 1) ** 2)))) for k in range(25)], .0155, R.corda(), pai)
@material
def branco_navio(): s = Nos('branco_navio'); a = s.ruido(2.2, 7, .6); esc = s.ruido(4, 6, .65, s.obj((5, 5, .35))); f = s.rampa(s.mat('MULTIPLY', a, esc), (.30, 0.), (.44, 1.)); return s.set(Base_Color=s.mistura(s.mat('MULTIPLY', f, .35), (.62, .61, .57), (.33, .24, .16)), Roughness=s.mat('ADD', .30, s.mat('MULTIPLY', a, .25)), Normal=s.relevo(a, .12, .02), Coat_Weight=.3, Coat_Roughness=.2).m
def _boia(pai, loc):
    b = vazio('boia', pai, loc); N, Q = 96, 28; m = Nos('boia'); f = m.ruido(40, 4); m.set(Base_Color=m.mistura(m.rampa(f, (.3, 0.), (.8, .3)), (.78, .76, .70), (.55, .50, .42)), Roughness=.6, Normal=m.relevo(f, .2, .004))
    malha('anel', [((.30 + .075 * math.cos(q)) * math.cos(a), .060 * math.sin(q), (.30 + .075 * math.cos(q)) * math.sin(a)) for a in (2 * PI * i / N for i in range(N)) for q in (2 * PI * j / Q for j in range(Q))], [(i * Q + j, ((i + 1) % N) * Q + j, ((i + 1) % N) * Q + (j + 1) % Q, i * Q + (j + 1) % Q) for i in range(N) for j in range(Q)], m.m, b)
    for k in range(4):
        a0 = PI / 4 + k * PI / 2; malha('faixa', [((.30 + .078 * math.cos(q)) * math.cos(a), .063 * math.sin(q), (.30 + .078 * math.cos(q)) * math.sin(a)) for a in np.linspace(a0 - .13, a0 + .13, 9) for q in (2 * PI * j / Q for j in range(Q))], [(i * Q + j, (i + 1) * Q + j, (i + 1) * Q + (j + 1) % Q, i * Q + (j + 1) % Q) for i in range(8) for j in range(Q)], F.pano((.30, .02, .016), 60.), b)
    fo = bpy.data.fonts.load(os.path.join(PASTA, 'franklin.ttf'), check_existing=True)
    for txt, ac, s_, tam in (('R.M.S. TITANIC', PI / 2, -1, .062), ('9 ABR 1912', -PI / 2, 1, .062)):
        la_ = tam * .72; t0 = ac - s_ * -1 * 0
        for i, ch in enumerate(txt):
            if ch == ' ': continue
            a = ac + s_ * (i - (len(txt) - 1) / 2) * la_ / .30; c = bpy.data.curves.new('l', 'FONT'); c.body = ch; c.font = fo; c.size = tam; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .0015; o = poe(bpy.data.objects.new('l', c), b); c.materials.append(F.liso('tinta', (.02, .02, .025), .5)); o.location = (.30 * math.cos(a), -.0615, .30 * math.sin(a)); o.rotation_euler = (Matrix.Rotation(-(a - PI / 2) if s_ < 0 else -(a + PI / 2), 3, 'Y') @ Matrix.Rotation(PI / 2, 3, 'X')).to_euler()
    return b
def monta():
    c = {}; ceu(*CEU); c['ceu'] = bpy.context.scene.world.node_tree.nodes['Background']; f = F.liso('ferro_pintado', (.022, .026, .032), .35, .6); br = branco_navio(); topo = Vector((-1.657, .587, PISO)); u = Vector((math.sin(G0), -math.cos(G0), 0)); c['u'], c['topo'] = u, topo
    # rampa
    G = vazio('rampa', None, topo - Vector((0, 0, 0))); G.rotation_euler = (0, 0, G0); P = vazio('plano', G); P.rotation_euler = (A, 0, 0); m = R.madeira(); rd = random.Random(8)
    for i in range(40): y = -.07 - i * .152; caixa('tabua', (1.06, .144, .042), (rd.uniform(-.006, .006), y, -.021 + rd.uniform(-.002, .002)), m, P, .005, 3, (0, 0, rd.uniform(-.006, .006))); i % 3 == 1 and caixa('ripa', (.96, .034, .022), (0, y, .010), R.madeira(.7), P, .004, 2)
    for x in (-.56, .56): caixa('viga', (.075, 6.1, .17), (x, -3.05, -.075), R.madeira(.6), P, .01, 3)
    inv = lambda x, y, z: (x, y + z * math.sin(A), z * math.cos(A))
    for x in (-.56, .56):
        ys = [-.12 - k * 1.05 for k in range(6)]
        for y in ys: h = _baliza(P, x, y); h.rotation_euler = (-A, 0, 0)
        for a, b in zip(ys, ys[1:]): _cabo(inv(x, a, .87), inv(x, b, .87), pai=P)
    # convés: tábuas claras calafetadas, borda e costado
    dk = tex('wood_floor_deck', (.55, .55, .55), rug=.8, verniz=.25, tom=(1.05, .92, .78)); caixa('conves', (9., 7.4, .12), (-1.66 - 4.5 + .02, 3.05, PISO - .06), dk, None, .01); caixa('conves2', (8, 5, .12), (-1.64 + 4, 4.27, PISO - .062), dk, None, .01); caixa('beira', (.10, 9.05, .16), (-1.66 - 4.5 + .02, -.68, PISO - .075), R.madeira(1.2), None, .02, rot=(0, 0, PI / 2)); caixa('lado', (.04, 2.3, .9), (-1.62, .5, PISO - .52), R.casco())
    # costado: chapas rebitadas; amurada alta só depois do vão da rampa
    rb = torno('reb', [(0, .012)] + [(.020 * math.sin(a), .012 * math.cos(a)) for a in (PI / 2 * i / 6 for i in range(1, 7))], R.casco(), 14); rm = rb.data; bpy.data.objects.remove(rb); X0 = -1.30
    def painel(x0, x1, z0, z1, k):
        y = 1.75 - .022 * (k % 2); caixa('chapa', (x1 - x0 + .02, .03, z1 - z0 + .02), ((x0 + x1) / 2, y, (z0 + z1) / 2), R.casco(), None, .006, 2)
        for i in range(int((x1 - x0) / .11)): [setattr(poe(bpy.data.objects.new('r', rm)), 'matrix_world', Matrix.Translation((x0 + .055 + i * .11, y - .016, z)) @ Matrix.Rotation(PI / 2, 4, 'X')) for z in (z0 + .05, z1 - .05)]
        for i in range(1, int((z1 - z0) / .11)): [setattr(poe(bpy.data.objects.new('r', rm)), 'matrix_world', Matrix.Translation((x, y - .016, z0 + i * .11)) @ Matrix.Rotation(PI / 2, 4, 'X')) for x in (x0 + .05, x1 - .05)]
    FI = [-1.9, -.55, .62, PISO + 1.05]
    for j in range(3): [painel(max(X0, X0 + i * 2.1 - (j % 2) * 1.05), X0 + (i + 1) * 2.1 - (j % 2) * 1.05, FI[j], FI[j + 1], i + j) for i in range(5)]
    for j, (z0, z1) in enumerate(((-1.9, -.1), (-.1, PISO - .15))): [painel(-9 + i * 2.6, -9 + (i + 1) * 2.6, z0, z1, i + j) for i in range(3)]
    caixa('topo_amurada', (.05, .10, 1.05), (X0, 1.74, PISO + .52), R.madeira(1.2), None, .01); caixa('talabardao', (.20, 10, .07), (X0 + 5, 1.75, PISO + 1.09), R.madeira(1.3), None, .02, rot=(0, 0, PI / 2))
    for x in (.55, 2.15, 3.75): e = torno('vigia', curva([(.150, 0), (.150, .05), (.165, .062), (.195, .062), (.215, .045), (.22, 0)], 30), F.liso('latao2', (.55, .36, .14), .3, 1.), 64); e.location = (x, 1.70, 1.42); e.rotation_euler = (PI / 2, 0, 0); d_ = torno('vidro', [(0, .012), (.155, .012)], R.brilho((1, .60, .26), 5.5), 48); d_.location = e.location; d_.rotation_euler = (PI / 2, 0, 0)
    # superestrutura branca com janelas acesas
    w = vazio('casa', None, (0, 5.6, PISO)); caixa('parede', (18, .1, 5.2), (0, .05, 2.6), br, w, .01); jan = R.brilho((1, .56, .22), 2.6)
    for i in range(-7, 6):
        x = i * 1.18 + .35; caixa('montante', (.05, .06, 5.2), (x - .59, -.03, 2.6), br, w, .008); 
        for z in (1.62, 4.2): caixa('moldura', (.62, .07, .86), (x, -.02, z), br, w, .05, 6); caixa('vidro_j', (.46, .02, .70), (x, -.062, z), jan, w, .04, 6); caixa('cruz', (.03, .03, .70), (x, -.075, z), br, w, .004, 2); caixa('cruz2', (.46, .03, .03), (x, -.075, z + .12), br, w, .004, 2)
    caixa('rodape', (18, .08, .22), (0, -.02, .11), R.madeira(1.1), w, .01); caixa('sanca', (18, .5, .10), (0, -.2, 2.95), br, w, .02); _boia(w, (-1.72, -.12, 1.42)); [tubo('duto', [(x, -.12, 0), (x, -.12, 2.9)], .035, br, w) for x in (-6.3, -3.75)]
    for x in (-5.2, -2.7): torno('lustre', curva([(0, 0), (.10, -.01), (.13, -.05), (.12, -.09), (.0, -.13)], 20), R.brilho((1, .72, .42), 14.), 32, w).location = (x, -.3, 2.86); luz((x, 5.1, PISO + 2.65), (x, 4.2, PISO), 34, (1, .66, .36), .35)
    # amurada da frente, com vão para a câmera ver o convés
    ps = [(-1.66 - .1, .0 + 1.25), (-1.70, 1.62)]; [_baliza(None, x, y, PISO) for x, y in ((-7.6, -.6), (-6.55, -.6), (-5.5, -.6))]; [_cabo((x, -.6, PISO + .87), (x + 1.05, -.6, PISO + .87)) for x in (-7.6, -6.55)]
    malha('cais', [(-14, -14, -.62), (14, -14, -.62), (14, 6, -.62), (-14, 6, -.62)], [(0, 1, 2, 3)], R.calcada())
    # elenco
    b = c['b'] = F.Oficial('blair', triste=.9); c['eq'] = [F.Oficial('capitao', rosto=(.8, 1.12, .7), tom=1.05, barba='cheia', cabelo=(.30, .29, .28)), F.Oficial('of2', rosto=(1.25, 1.10, .8), tom=.92, barba='bigode', cabelo=(.09, .045, .02)), F.Oficial('of3', rosto=(1.05, .92, .75), tom=.98, cabelo=(.05, .03, .015))]
    c['pos'] = [(-3.62, 1.42, .16), (-4.30, 1.18, .30), (-3.15, 2.35, .0)]; c['b0'] = topo - u * ANDA; n = c['nome'] = letreiro('BLAIR', .44, F.liso('ouro_letra', (.95, .66, .28), .16, 1.), .30, chanfro=.03); n.location = (c['b0'].x, c['b0'].y - .62, PISO)
    k, corpo, pend, _ = chave(E); k.scale = (E,) * 3; c.update(k=k, pend=pend)
    L = [luz((1.2, -4.6, 5.2), (-2.6, .8, 2.9), 330, (1, .76, .50), 1.1), luz((-7.5, -3.2, 4.6), (-2.6, .9, 2.9), 240, (.50, .68, 1), 1.0, tam2=3), luz((3.6, -3.4, 4.2), (0, 0, 1.4), 430, (1, .74, .46), .9), luz((-.8, 1.2, 5.2), (0, .1, 1.6), 260, (.50, .68, 1), .8, tam2=2.2)]; [setattr(l, 'visible_camera', False) for l in L]
    tc = camera((0, 0, 0), (0, 1, 0)); filma(tc, B1.CAM, J, None); e1 = 1.75; q = J - 1.42; r_ = J - 4.12; M1 = Matrix.Translation(trilho(B1.VOO, J)) @ Euler((12.4 + r_ * 13, 3.4 + r_ * 5, 5.7 + r_ * 3)).to_matrix().to_4x4(); C1 = tc.matrix_basis.copy(); filma(tc, CAM, J, None); rel = C1.inverted() @ M1; rel.translation *= E / e1; W0 = tc.matrix_basis @ rel; c['rel0'] = rel.translation.copy(); c['voo0'] = (W0.translation.copy(), W0.to_quaternion()); bpy.data.objects.remove(tc)
    c['cam'] = camera((0, -8, 3), (0, 0, 2), fov=26, foco=(0, 0, 1.6), abertura=.03); c['cam'].data.clip_start = .004; c['movem'] = [k, pend, c['cam'], n, b.a] + [o.a for o in c['eq']]; return c
def _mao_chave(c, t):
    """ponto de onde a chave pende, entre o polegar e o indicador"""
    b = c['b']; return b.ponta('.R', 'indicador').lerp(b.ponta('.R', 'polegar'), .5)
def anima(c, t):
    b, u, topo = c['b'], c['u'], c['topo']; d = 3.95 * (lambda r: r + (.12 / PI) * 0 if r <= 0 else (r * r / .24 if r < .12 else (r - .06 if r < .88 else .88 - (1 - r) ** 2 / .24 + 0)) / .88)(rampa(t, 9.92, 13.95)); an = suave(rampa(t, 9.86, 10.15)) * (1 - suave(rampa(t, 13.65, 13.98)))
    vira = suave(rampa(t, 9.45, 10.05)); yaw = lerp(.10, G0, vira); bx, osc = F.passo(b, d, chao, peso=an); p = c['b0'] + u * d; b.a.location = (p.x, p.y, PISO + chao(d) + bx); b.a.rotation_euler = (0, 0, yaw); resp = .010 * math.sin(t * 2.3)
    if an < .02: b.rot('coluna', .02 + resp); b.rot('peito', .01 + resp)
    f = Vector((math.sin(yaw), -math.cos(yaw), 0)); lat = Vector((math.cos(yaw), math.sin(yaw), 0)); O = Vector((p.x, p.y, PISO + chao(d) + bx)); up = Vector((0, 0, 1))
    # braço direito: sobe a mão aberta, pega a chave e a mantém diante do peito
    peg = suave(rampa(t, 5.15, 5.52)); ab = 1 - suave(rampa(t, 5.55, 5.75)); des = math.sin(PI * rampa(t, 5.55, 5.95)) * .07; tr = suave(rampa(t, 13.1, 14.0)); alvo = O - lat * lerp(.30, .13, peg) + f * lerp(.06, .36, peg) + up * (lerp(.92, 1.30, peg) - des + .015 * osc + .03 * tr)
    b.alcanca('.R', alvo, -lat * .8 - up * .55 + f * -.2, lat * .45 + f * -.1 + up * lerp(-.1, .75, ab * peg) - up * .35 * (1 - ab), f * .9 + lat * lerp(.1, .55, 1 - ab) + up * .15); b.mao('.R', lerp(.92, .28, ab), lerp(.72, .15, ab), {'indicador': lerp(.78, .25, ab)})
    b.rot('braco.L', -.02 + .42 * osc, 0, lerp(-.40, -.34, an)); b.rot('ante.L', .26 + .20 * max(0, osc), 0, 0); b.mao('.L', .40, .32)
    k = c['k']; g = _mao_chave(c, t); alto = Vector((0, 0, 1.30 * E)); cai = rampa(t, 4.9, 5.55); z = g.z + (1 - cai) * 5.4 + (1 - cai) ** 2 * 5
    if t < 5.55:
        p0, q0 = c['voo0']; h = rampa(t, J, 5.55); fim = g - alto; filma(c['cam'], CAM, t); bpy.context.view_layer.update(); r0 = c['rel0']; cm = c['cam'].matrix_basis @ Vector((r0.x * (1 - .7 * h), lerp(r0.y, .10, suave(rampa(t, J, 5.2))), r0.z * (1 + 1.2 * h))); k.location = cm.lerp(fim, suave(rampa(t, 5.12, 5.55))); q1 = Euler((0, 0, -.15)).to_quaternion(); w = t - J; k.rotation_euler = (q0.slerp(q1, suave(h)).to_matrix() @ Euler((w * 13 * (1 - h) , w * 5 * (1 - h), 0)).to_matrix()).to_euler(); c['pend'].rotation_euler = (.06 + .5 * math.sin((t - 1.42) * 11), .35 * math.sin((t - 1.42) * 13) * math.exp(1.42 - t), 0)
    else: q = t - 5.55; k.location = g - alto; k.rotation_euler = (.05 * osc + .35 * math.exp(-q * 2.6) * math.sin(q * 10), .10 * osc + .06 * math.sin(t * 3), lerp(-.15, .12, vira)); c['pend'].rotation_euler = (.08 * (1 - rampa(t, 13.6, 14.6)), .16 * math.sin(t * 9 + 1) * (.35 + .65 * an) * (1 - suave(rampa(t, 13.6, 14.6))) + .5 * math.exp(-q * 2.5) * math.sin(q * 13), 0)
    tr_ = Vector(k.location) + Vector((0, 0, .02)); cab = Vector((O.x, O.y, O.z + 1.6)); lon = Vector((c['cam'].location.x, c['cam'].location.y, 2.9)); og = suave(rampa(t, 6.3, 6.75)) * (1 - suave(rampa(t, 7.6, 8.1))); eqp = suave(rampa(t, 8.75, 9.05)) * (1 - suave(rampa(t, 9.35, 9.7))); b.olha(tr_.lerp(lon, og).lerp(Vector((-3.62, 1.4, 3.2)), eqp), .92)
    # a equipe: olha para a câmera, depois para o David; o capitão aponta a saída
    sg = suave(rampa(t, 9.05, 9.45))
    for i, (o, (x, y, r)) in enumerate(zip(c['eq'], c['pos'])):
        q = t + i * 1.7; o.zera(); F.passo(o, 0, peso=0); o.a.location = (x, y, PISO - .006); o.a.rotation_euler = (0, 0, r + sg * [.35, .25, .1][i]); o.rot('coluna', .01 + .008 * math.sin(q * 2.1)); o.rot('peito', .008 * math.sin(q * 2.1)); s_ = suave(rampa(t, 9.0 + i * .12, 9.4 + i * .12)); o.olha(Vector((x + .25 * math.sin(q * .5), -4, 3.1)).lerp(cab, s_), .9)
        for L_ in ('.L', '.R'): o.rot('braco' + L_, .0, 0, -.40 if L_ == '.L' else .40); o.rot('ante' + L_, .22, 0, 0); o.mao(L_, .42, .3)
        if i == 0: ap = suave(rampa(t, 9.25, 9.6)) * (1 - suave(rampa(t, 11.2, 11.8))); O2 = Vector((x, y, PISO)); a0 = O2 + Vector((.27, .02, .86)); a1 = O2 + Vector((.50, -.42, 1.38)); w_ = a0.lerp(a1, ap); ap > .01 and (o.alcanca('.L', w_, (.3, .5, -1), Vector((-1, 0, 0)).lerp(Vector((.2, .3, -1)), ap), Vector((.05, -.1, -1)).lerp(Vector((1, -.42, .05)), ap)), o.mao('.L', lerp(.42, 1.1, ap), .7 * ap + .2, {'indicador': lerp(.42, .04, ap)}))
    n = c['nome']; s_ = rampa(t, 6.02, 6.34); n.location.z = PISO + (1 - s_) ** 2 * 3.2 + (.05 * math.sin(PI * rampa(t, 6.34, 6.5))); tb = entra(rampa(t, 9.62, 10.08)); cq = max(0, t - 9.98); n.rotation_euler = (1.75 * tb + cq * 3.2, .05 * math.sin(rampa(t, 6.34, 6.9) * 14) * (1 - rampa(t, 6.34, 6.9)), .06); n.location.y = c['b0'].y - .62 - .25 * tb - cq * .9; n.location.z -= 4.9 * cq * cq; n.hide_render = t < 6.0 or t > 11
    c['ceu'].inputs[1].default_value = lerp(CEU[1], .26, suave(rampa(t, 5.12, 5.55)))
    bx_, by_, bz_ = O.x, O.y, O.z; kx = Vector(k.location) + Vector((0, 0, .62 * E)); fo = kx.lerp(cab, suave(rampa(t, 5.7, 6.0)) * (1 - suave(rampa(t, 12.8, 13.5)))) if t > 5.5 else Vector(k.location)
    filma(c['cam'], CAM, t, fo, trilho([(5, (.03,)), (7, (.030,)), (13, (.026,)), (14.8, (.012,))], t)[0])
    if t > 13.25:
        pq = next(o for o in c['pend'].children if o.name.startswith('plaq')); m = suave(rampa(t, 13.25, 14.86)); cam = c['cam']; fl, fr = macro(cam, pq, lerp(.62, .046, suave(rampa(t, 13.6, 14.86))), E); q0 = cam.rotation_euler.to_quaternion(); alv = (pq.matrix_world.translation - Vector(cam.location)); m2 = 1 - (1 - m) ** 1.6
        cam.location = Vector(cam.location).lerp(fl, m2); al = alv.to_track_quat('-Z', 'Y'); cam.rotation_mode = 'XYZ'; cam.rotation_euler = q0.slerp(al, suave(rampa(t, 13.25, 13.9))).slerp(fr, suave(rampa(t, 13.7, 14.8))).to_euler(); ds = (pq.matrix_world.translation - cam.location).length; cam.data.dof.focus_distance = ds - .0017; cam.data.clip_start = ds * lerp(.3, .82, rampa(t, 14.2, 14.4)); cam.data.dof.aperture_fstop = cam.data.lens / 1000 / (2 * lerp(.026, .0016, suave(rampa(t, 13.3, 14.6))))
J = 4.98; VEZES = 2
CAM = [(4.95, (-2.75, -3.9, 3.05, -2.75, -3.9 + 13, 3.05 + 19.8, 34)), (5.02, (-2.75, -3.9, 3.05, -2.75, -3.9 + 13, 3.05 + 18.8, 34)), (5.22, (-2.75, -3.6, 3.08, -2.80, 2.2, 6.4, 32)), (5.5, (-2.75, -3.3, 3.12, -2.86, .9, 3.12, 28)), (6.0, (-2.75, -3.5, 3.05, -2.86, .9, 3.02, 27)), (6.6, (-2.70, -5.7, 2.9, -2.86, .9, 2.72, 27)), (7.8, (-2.85, -6.1, 2.9, -2.95, .9, 2.70, 27)), (8.7, (-3.22, -6.5, 3.0, -3.16, 1.0, 2.72, 28)), (9.7, (-3.05, -6.4, 3.0, -3.05, .9, 2.72, 28)), (11.2, (-1.25, -6.2, 2.75, -1.55, .3, 2.45, 28)), (12.5, (-.10, -5.7, 2.35, -.35, 0, 1.95, 28)), (13.6, (.85, -5.2, 2.0, .60, -.1, 1.62, 27)), (15, (1.0, -5.0, 1.9, .8, -.1, 1.6, 27))]
