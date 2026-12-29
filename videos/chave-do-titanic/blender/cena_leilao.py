"""Plano 5 (narração 54.4 a 63.9 s): a chave é o fiel da balança entre CULPADA e INOCENTE, depois vai a leilão"""
from base import *; import figura as F, objetos as O
from chave import chave, pendura
E = .11; PIV = Vector((0, -.055, 1.62)); PED = Vector((1.5, 0, 1.0)); KP = PED + Vector((0, 0, .03 + .955 * E)); JF = 63.62
AZUL = ((.0010, .0052, .0100), (.0060, .040, .062))                        # fundo do mar: embaixo e em cima
def mundo_azul(c, outro=None):
    """mundo que vai da sala escura (ou de outro fundo) ao azul do mar; c['mar_f'] controla"""
    w = bpy.context.scene.world; w = w if outro else bpy.data.worlds.new('leilao'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; n = t.nodes; L = t.links.new; b = n['Background']; z = n.new('ShaderNodeSeparateXYZ'); L(n.new('ShaderNodeTexCoord').outputs['Generated'], z.inputs[0]); r = n.new('ShaderNodeValToRGB'); mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -.5; mr.inputs[2].default_value = .7; L(z.outputs[2], mr.inputs[0]); L(mr.outputs[0], r.inputs[0]); r.color_ramp.elements[0].color = (*AZUL[0], 1); r.color_ramp.elements[1].color = (*AZUL[1], 1); m = n.new('ShaderNodeMix'); m.data_type = 'RGBA'
    if outro: L(b.inputs[0].links[0].from_socket, m.inputs[6])
    else: m.inputs[6].default_value = (.006, .008, .013, 1)
    L(r.outputs[0], m.inputs[7]); L(m.outputs[2], b.inputs[0]); c['mar_f'] = m.inputs[0]; c['mar_v'] = b.inputs[1]
@material
def vidro(): return Nos('vidro').set(Base_Color=(.97, .99, .99), Roughness=0., IOR=1.45, Transmission_Weight=1.).m
@material
def marfim(): s = Nos('marfim'); f = s.ruido(3, 5, .6); return s.set(Base_Color=s.mistura(f, (.66, .60, .47), (.80, .75, .63)), Roughness=.28, Coat_Weight=.6, Coat_Roughness=.08).m
def _balanca(c):
    l = O.lat(); torno('coluna', curva([(0, 1.0), (.17, 1.0), (.175, 1.012), (.165, 1.026), (.11, 1.034), (.075, 1.05), (.045, 1.075), (.026, 1.10), (.020, 1.16), (.030, 1.185), (.020, 1.21), (.015, 1.34), (.014, 1.52), (.024, 1.545), (.016, 1.565), (.016, 1.66), (.028, 1.675), (.030, 1.70), (.020, 1.722), (.008, 1.735), (.010, 1.75), (0, 1.758)], 160), l, 96)
    t = c['trav'] = vazio('travessao', None, (0, 0, PIV.z)); P = [(x, 0, .035 * math.cos(x / .30 * PI / 2) - .012 + .018 * (abs(x) / .30) ** 6) for x in np.linspace(-.30, .30, 41)]; tubo('braco', P, .0095, l, t); tubo('braco2', [(x, 0, .5 * z - .018) for x, _, z in P[4:-4]], .005, l, t); 
    for x in (-1, 1): torno('ponta', curva([(0, -.02), (.014, -.014), (.016, 0), (.010, .016), (0, .022)], 24), l, 32, t).location = (x * .30, 0, .006)
    d = torno('eixo', curva([(0, .012), (.018, .010), (.022, .002), (.022, -.05)], 20), l, 40, t); d.rotation_euler = (PI / 2, 0, 0); d.location = (0, -.026, 0); c['prato'] = []
    for sx, nome, mat in ((-1, 'CULPADA', esmalte((.62, .016, .012), 'vermelho')), (1, 'INOCENTE', marfim())):
        g = vazio('prato', None); torno('concha', curva([(0, -.440), (.05, -.438), (.10, -.426), (.128, -.408), (.134, -.403), (.131, -.399), (.122, -.403), (.05, -.404), (0, -.404)], 60), l, 96, g); [tubo('corrente', [(0, 0, -.01), (.131 * math.cos(a), .131 * math.sin(a), -.40)], .0020, l, g, res=5) for a in (PI / 2, PI / 2 + 2 * PI / 3, PI / 2 + 4 * PI / 3)]
        w = letreiro(nome, .088, mat, .30, pai=g, chanfro=.02); bpy.context.view_layer.update(); lw = max(o.dimensions.x for o in [w, *w.children_recursive]); w.scale.x *= min(1, .248 / lw) if lw > 0 else 1; c['prato'].append((sx, g, w))
    q = np.zeros(2400); a = v = 0.                                            # balanço de verdade: mola amortecida, um peso de cada vez
    for i in range(2400): T = 54 + i / 240; f = 6.5 * (T > 55.74) - 6.5 * (T > 56.22); v += (f - 24 * a - 2.6 * v) / 240; a += v / 240; q[i] = a
    c['bal'] = q
def _martelo():
    g = vazio('martelo'); m = tex('black_walnut_veneer_01', (4, 4, 4), rug=.5, tom=(.36, .17, .10), verniz=.8); l = O.lat(); torno('cabo', curva([(0, -.10), (.010, -.099), (.0125, -.08), (.0105, -.04), (.0085, .04), (.0080, .15), (.0105, .172)], 60), m, 40, g)
    h = torno('cabeca', curva([(0, -.050), (.020, -.050), (.027, -.045), (.029, -.036), (.026, -.030), (.0225, -.018), (.0225, .018), (.026, .030), (.029, .036), (.027, .045), (.020, .050), (0, .050)], 90), m, 56, g); h.location = (0, 0, .185); h.rotation_euler = (0, PI / 2, 0); a = torno('anel', [(.0232, -.007), (.0245, -.005), (.0245, .005), (.0232, .007)], l, 56, g); a.location = (0, 0, .185); a.rotation_euler = (0, PI / 2, 0); return g
def monta():
    c = {}; mundo_azul(c); ng = tex('black_walnut_veneer_01', (.9, .9, .9), rot=(0, 0, PI / 2), rug=.6, tom=(.27, .165, .11), verniz=.45); caixa('piso', (12, 6, .04), (1, 0, -.02), tex('wood_floor_deck', (.6, .6, .6), rug=.8, tom=(.40, .28, .20), verniz=.3), None, 0)
    # cortina de veludo
    nx, nz = 900, 14; v = [];
    for j in range(nz + 1):
        for i in range(nx + 1): x = lerp(-4, 6, i / nx); z = lerp(-.02, 3.6, j / nz); a = x * 17 + 1.3 * math.sin(x * 2.3) + .7 * math.sin(x * 5.1); v.append((x, 1.45 + .085 * math.sin(a) + .02 * math.sin(a * 2 + z) + .03 * (1 - z / 3.6) * math.sin(x * 3), z))
    ve = c['pano'] = tex('velour_velvet', (3, 3, 3), rug=1., tom=(.050, .115, .150)); bs = ve.node_tree.nodes.get('Principled BSDF'); bs.inputs['Sheen Weight'].default_value = .6; bs.inputs['Sheen Tint'].default_value = (.35, .75, .9, 1); c['cort'] = malha('cortina', v, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)], ve)
    caixa('bancada', (1.3, .62, .05), (0, 0, .975), ng, None, .012, 5); caixa('corpo', (1.16, .50, .95), (0, .02, .475), ng, None, .01); caixa('friso', (1.22, .56, .03), (0, .01, .93), ng, None, .010); _balanca(c)
    # pedestal, almofada, redoma
    torno('pedestal', curva([(.24, 0), (.24, .06), (.20, .10), (.165, .14), (.15, .22), (.145, .80), (.155, .88), (.19, .925), (.215, .945), (.22, .975), (.215, .995), (.19, 1.0), (0, 1.0)], 140), ng, 128).location = (PED.x, PED.y, 0); torno('almofada', curva([(0, .040), (.05, .039), (.09, .033), (.112, .020), (.115, .010), (.105, .001), (0, 0)], 60), F.pano((.016, .022, .060), 60.), 96).location = PED; torno('aro', curva([(.150, 0), (.172, .002), (.176, .010), (.170, .018), (.150, .020)], 30), O.lat(), 96).location = PED
    R0, H = .150, .37; pf = [(R0, .016)] + [(R0, z) for z in np.linspace(.03, H - R0, 12)] + [(R0 * math.cos(a), H - R0 + R0 * math.sin(a)) for a in np.linspace(.05, PI / 2 - .02, 26)] + [(1e-4, H)]; r2 = R0 - .0035; pi_ = [(1e-4, H - .0035)] + [(r2 * math.cos(a), H - R0 + r2 * math.sin(a)) for a in np.linspace(PI / 2 - .02, .05, 26)] + [(r2, z) for z in np.linspace(H - R0, .03, 12)] + [(r2, .016), (R0, .016)]; d = c['redoma'] = vazio('redoma', None); torno('vidro', pf + pi_, vidro(), 128, d); torno('pomo', curva([(0, H - .002), (.008, H), (.007, H + .008), (.014, H + .018), (.015, H + .026), (.008, H + .036), (0, H + .038)], 30), O.lat(), 40, d)
    # leiloeiro, púlpito, martelo
    u = c['le'] = F.Oficial('leiloeiro', roupa='terno', rosto=(.85, 1.05, .85), tom=1.04, cabelo=(.25, .24, .23), bone=False); LX = c['lx'] = 2.06; caixa('pulpito', (.50, .34, .95), (LX, -.02, .475), ng, None, .012); caixa('mesinha', (.58, .42, .035), (LX, -.03, .965), ng, None, .010, 5); torno('batente', curva([(0, .030), (.050, .030), (.056, .026), (.058, .012), (.062, .006), (.062, 0)], 40), tex('black_walnut_veneer_01', (4, 4, 4), rug=.5, tom=(.36, .17, .10), verniz=.8), 64).location = (LX - .13, -.10, .9825); c['bat'] = Vector((LX - .13, -.10, 1.0125)); c['mar'] = _martelo()
    # 2007 e o preço
    a = c['ano'] = letreiro('2007', .25, F.liso('ouro_letra', (.95, .66, .28), .16, 1.), .30, chanfro=.022); p = c['preco'] = letreiro('£90.000', .27, esmalte((.62, .016, .012), 'vermelho_fosco', .5, 0., .12), .30, chanfro=.022)
    # plaquinhas dos compradores
    c['pl'] = []; fo = bpy.data.fonts.load(os.path.join(PASTA, 'franklin.ttf'), check_existing=True)
    for num, x, y, t0, inc in ((17, 1.50, -1.45, 60.78, .10), (42, 1.96, -1.62, 61.00, -.12), (8, 1.67, -1.95, 61.20, .04), (61, 1.86, -1.20, 61.36, -.06)):
        g = vazio('lance', None); d_ = torno('disco', curva([(0, .004), (.052, .004), (.056, .002), (.056, -.002), (.052, -.004), (0, -.004)], 20), marfim(), 64, g); d_.rotation_euler = (PI / 2, 0, 0); caixa('cabo', (.018, .007, .22), (0, .001, -.155), ng, g, .003, 3); cu = bpy.data.curves.new('n', 'FONT'); cu.body = str(num); cu.font = fo; cu.size = .062; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .0004; o = poe(bpy.data.objects.new('n', cu), g); cu.materials.append(F.liso('tinta', (.02, .02, .025), .5)); o.rotation_euler = (PI / 2, 0, 0); o.location = (0, -.0045, 0); c['pl'].append((g, x, y, t0, inc))
    k, _, pd, _ = chave(E); k.scale = (E,) * 3; c.update(k=k, pend=pd)
    c['L'] = [(luz((-1.3, -2.2, 3.0), (0, 0, 1.4), 0, (1, .86, .68), .9), 62, 0), (luz((1.4, -1.4, 2.4), (0, 0, 1.4), 0, (.50, .68, 1), .6, tam2=1.6), 26, 0), (luz((.2, .9, 2.8), (0, 0, 1.4), 0, (1, .72, .45), .7), 30, 0), (luz((0, -.6, 3.1), (0, 1.45, 1.2), 0, (1, .80, .62), .5), 26, 0),
              (luz((.7, -2.4, 3.0), (1.7, .1, 1.2), 0, (1, .84, .64), .8), 74, 1), (luz((3.2, -1.8, 2.5), (1.8, .2, 1.3), 0, (.55, .72, 1), .6, tam2=1.6), 30, 1), (luz((1.9, 1.1, 2.9), (1.8, .2, 1.3), 0, (1, .74, .46), .7), 36, 1), (luz((1.75, -.6, 3.2), (1.75, 1.45, 1.4), 0, (1, .80, .62), .6), 34, 1)]
    c['foco'] = luz(PED + Vector((-.15, -.5, 1.9)), PED + Vector((0, 0, .1)), 0, (1, .90, .74), .25, 'DISK', espalha=.9); c['agua'] = [luz(PED + Vector((.3, -.3, 1.6)), PED + Vector((0, 0, .12)), 0, (.55, .86, 1), .7), luz(PED + Vector((-.9, -.7, .2)), PED + Vector((0, 0, .12)), 0, (.12, .45, .80), .6)]
    [(setattr(l, 'visible_glossy', False), setattr(l, 'visible_transmission', False)) for l in c['agua']]                                    # sem faixas azuis refletidas na redoma
    c['refl'] = luz((-.5, -3.6, 2.5), (0, 0, 1.3), 0, (.92, .95, 1), 1.8, tam2=1.0)
    for l in [c['refl']] + [x[0] for x in c['L']] + [c['foco'], *c['agua']]: l.visible_camera = False
    c['cam'] = camera((0, -3, 1.4), (0, 0, 1.4), fov=34, foco=(0, 0, 1.4), abertura=.02); c['movem'] = [c['cam'], k, pd, c['trav'], c['redoma'], a, p, c['mar'], u.a] + [g for _, g, _ in c['prato']] + [w for *_, w in c['prato']] + [x[0] for x in c['pl']]; return c
CAM = [(54.4, (.0, -3.45, 1.45, 0, 0, 1.40, 34)), (56.4, (.0, -3.08, 1.45, 0, 0, 1.41, 34)), (57.5, (.0, -3.04, 1.46, 0, 0, 1.42, 34)), (58.35, (.03, -2.92, 1.50, .02, 0, 1.45, 34)), (58.72, (.32, -2.80, 1.54, .42, 0, 1.52, 35)), (59.02, (1.38, -2.78, 1.49, 1.50, 0, 1.40, 37)), (59.45, (1.68, -2.85, 1.44, 1.70, 0, 1.33, 38)), (60.4, (1.76, -2.95, 1.42, 1.76, 0, 1.31, 38)), (61.5, (1.76, -2.85, 1.42, 1.75, 0, 1.33, 38)), (62.5, (1.72, -2.55, 1.40, 1.71, 0, 1.32, 38)), (63.15, (1.57, -1.35, 1.25, 1.51, 0, 1.165, 36)), (63.62, (1.53, -.80, 1.17, 1.5, 0, 1.15, 34)), (64.2, (1.52, -.72, 1.16, 1.5, 0, 1.15, 34))]
GOLPES = (60.36, 62.36)
def anima(c, t):
    k, p = c['k'], c['pend']; ac = suave(rampa(t, 54.50, 54.72)) * (1 - .6 * (54.56 < t < 54.60)); az = suave(rampa(t, 62.95, 63.45)); la = suave(rampa(t, 58.35, 59.0)); c['mar_f'].default_value = az; c['mar_v'].default_value = lerp(1., 1., az)
    for l, e, i in c['L']: l.data.energy = e * ac * (1 - az) * ((1 - la) if i == 0 else la)
    c['foco'].data.energy = 30 * suave(rampa(t, 59.4, 60.0)) * (1 - az); c['agua'][0].data.energy = 95 * az; c['agua'][1].data.energy = 30 * az; c['refl'].data.energy = 26 * ac * (1 - az); c['refl'].location.x = k.location.x - .5
    # balança
    th = float(np.interp(t, 54 + np.arange(2400) / 240, c['bal'])); c['trav'].rotation_euler = (0, -th, 0); R = Matrix.Rotation(-th, 3, 'Y')
    for (sx, g, w), t0 in zip(c['prato'], (55.68, 56.16)): g.location = Vector((0, 0, PIV.z)) + R @ Vector((sx * .30, 0, .0)); g.rotation_euler = (0, .25 * th + .02 * math.sin(t * 3 + sx), 0); q = rampa(t, t0 - .20, t0 + .06); w.location = (0, -.084, -.399 + .75 * (1 - q * q) + .012 * math.sin(PI * rampa(t, t0 + .06, t0 + .2))); w.rotation_euler = (0, sx * .25 * (1 - q), 0); [setattr(o, 'hide_render', t < t0 - .20) for o in [w, *w.children_recursive]]
    # a chave: fiel da balança, voa até a almofada
    q = rampa(t, 58.32, 59.18); s_ = suave(q); P0 = PIV + R @ Vector((0, 0, -.96 * E)); k.location = P0.lerp(KP, s_) + Vector((0, -.25 * math.sin(PI * s_), .26 * math.sin(PI * s_))); gir = 2 * PI * s_ + .10 * math.sin(max(0, t - 59.18) * 5) * math.exp(-max(0, t - 59.18) * 1.2) * (t > 59.18); k.rotation_euler = (.35 * math.sin(PI * s_), -th * (1 - s_), gir); qd = max(0, t - 59.18) * (t > 59.18); pendura(k, p, (0, .5 * th * (1 - s_) + .5 * math.sin(PI * s_) * math.sin(t * 9) + .30 * math.exp(-qd * 2) * math.sin(qd * 12), k.rotation_euler.z))
    c['redoma'].location = PED + Vector((0, 0, .0 + 1.5 * (1 - sai(rampa(t, 59.55, 60.12))) )); [setattr(o, 'hide_render', t < 59.5 or t > JF - .02) for o in c['redoma'].children_recursive]
    # leiloeiro
    u = c['le']; u.zera(); F.passo(u, 0, peso=0); u.a.location = (c['lx'] + .02, .42, -.10); u.a.rotation_euler = (0, 0, -.12); u.rot('coluna', .05 + .01 * math.sin(t * 2.2)); u.rot('peito', .06); O_ = Vector(u.a.location); alto = 0.
    for g0 in GOLPES: pr = suave(rampa(t, g0 - .42, g0 - .13)); ba = rampa(t, g0 - .13, g0) ** 2; vo = suave(rampa(t, g0 + .10, g0 + .42)); alto = max(alto, pr * (1 - ba) if t < g0 else 0.); base = .22 * vo if t > g0 else None
    ult = [g0 for g0 in GOLPES if t >= g0]; rep = .30 if not ult else .30 * suave(rampa(t, ult[-1] + .12, ult[-1] + .5)); prox = [g0 for g0 in GOLPES if t < g0]; 
    if prox and t > prox[0] - .42: g0 = prox[0]; rep = lerp(.30, 1., suave(rampa(t, g0 - .42, g0 - .13))) * (1 - rampa(t, g0 - .13, g0) ** 2)
    pit = lerp(-.92, .55, rep); fr = Vector((-.10, -1, 0)).normalized(); d = (fr * math.cos(pit) + Vector((0, 0, math.sin(pit)))).normalized(); up = (Vector((0, 0, 1)) - d * d.z).normalized(); eixo = (up * math.cos(.50) + d * math.sin(.50)).normalized(); 
    G0 = c['bat'] + Vector((0, 0, .0505)); pit0 = -.92; d0 = (fr * math.cos(pit0) + Vector((0, 0, math.sin(pit0)))).normalized(); u0 = (Vector((0, 0, 1)) - d0 * d0.z).normalized(); e0 = (u0 * math.cos(.50) + d0 * math.sin(.50)).normalized(); mao0 = G0 - e0 * .185; pulso = mao0 - d0 * .085 + Vector((.02 * rep, .05 * rep, .20 * rep)); u.mao('.R', 1.18, 1.0); pal = Vector((1, 0, 0)); centro = lambda: u.ponta('.R', 'medio', '1').lerp(u.ponta('.R', 'medio', '3'), .55)
    if 'corr' not in c:                                                     # acerta o punho para a cabeça do martelo tocar a base
        c['corr'] = Vector((0, 0, 0)); p00 = mao0 - d0 * .085
        for _ in range(6): u.alcanca('.R', p00 + c['corr'], (-.55, .25, -.8), pal, d0); bpy.context.view_layer.update(); c['corr'] += mao0 - centro()
    u.alcanca('.R', pulso + c['corr'], (-.55, .25, -.8), pal, d); bpy.context.view_layer.update(); m = c['mar']; m.location = centro(); ex = (d - eixo * d.dot(eixo)).normalized(); m.rotation_euler = Matrix((ex, eixo.cross(ex), eixo)).transposed().to_euler()
    u.alcanca('.L', (c['lx'] + .17, -.10 + .03, 1.012), (.8, .3, -.5), (0, 0, -1), (-.35, -1, -.05)); u.mao('.L', .22, .2); olh = Vector((1.5, -.1, 1.15)).lerp(Vector((1.75, -2.6, 1.3)), suave(rampa(t, 60.55, 60.9))).lerp(Vector(c['bat']), suave(rampa(t, 62.0, 62.2)) * (1 - suave(rampa(t, 62.5, 62.8)))); u.olha(olh, .7)
    # letreiros
    a, pr = c['ano'], c['preco']; s_ = rampa(t, 58.92, 59.26); y = 1 - math.exp(-s_ * 5.2) * math.cos(s_ * 7.5) if s_ > 0 else 0; fo_ = entra(rampa(t, 61.12, 61.42)); a.location = (1.75, .78, 1.74 + 1.3 * (1 - y) + 1.4 * fo_); a.rotation_euler = (0, 0, .0); [setattr(o, 'hide_render', not 58.9 < t < 61.44) for o in [a, *a.children_recursive]]
    s_ = rampa(t, 61.38, 61.78); y = 1 - math.exp(-s_ * 5.2) * math.cos(s_ * 7.5) if s_ > 0 else 0; so = 1 + .10 * math.exp(-max(0, t - 62.36) * 7) * (t > 62.36); pr.location = (1.75, .78, 1.72 + 1.3 * (1 - y)); pr.scale = (so,) * 3; [setattr(o, 'hide_render', not 61.36 < t < 63.5) for o in [pr, *pr.children_recursive]]
    for i, (g, x, yy, t0, inc) in enumerate(c['pl']): so = sai(rampa(t, t0, t0 + .32)); de = entra(rampa(t, 62.36 + i * .05, 62.72 + i * .05)); g.location = (x, yy, .55 + .46 * so - .5 * de + .006 * math.sin(t * 6 + i) + (yy + 1.95) * -.03 + i % 2 * .03); g.rotation_euler = (0, inc + .05 * math.sin(t * 4 + i * 2), inc); [setattr(o, 'hide_render', t < t0 or de >= 1) for o in g.children_recursive]
    for o in c['mar'].children_recursive: o.hide_render = False
    kx = Vector(k.location) + Vector((0, 0, .5 * E)); fo = kx.lerp(Vector((1.76, .1, 1.35)), suave(rampa(t, 59.7, 60.2)) * (1 - suave(rampa(t, 62.6, 63.0)))); filma(c['cam'], CAM, t, fo, trilho([(54.5, (.030,)), (57, (.028,)), (59, (.030,)), (60.2, (.028,)), (62.5, (.028,)), (63.3, (.016,)), (64, (.012,))], t)[0])
