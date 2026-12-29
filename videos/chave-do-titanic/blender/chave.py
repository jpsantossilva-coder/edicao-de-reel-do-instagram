"""Chave de ferro com plaquinha de latão e o bolso do uniforme"""
from base import *
def _placa(nome, linhas, pai, verso=False, e=1.):
    n = 160; v, f = [], []; esp = .028; anel = lambda e, z: [(math.cos(2 * PI * i / n) * (.43 + e), z, math.sin(2 * PI * i / n) * (.29 + e)) for i in range(n)]
    perfil = [(-.012, -esp), (0, -esp + .010), (0, esp - .010), (-.012, esp)]
    for e, z in perfil: v += anel(e, -z)
    for j in range(3): f += [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for i in range(n)]
    f += [tuple(range(n)), tuple(reversed(range(3 * n, 4 * n)))]; o = malha(nome, v, f, latao(e=e), None, liso=False); o.data.materials.append(gravacao(e)); b0 = bmesh.new(); b0.from_mesh(o.data); bmesh.ops.recalc_face_normals(b0, faces=b0.faces); b0.to_mesh(o.data); b0.free()
    fonte = bpy.data.fonts.load(os.path.join(PASTA, 'franklin.ttf'), check_existing=True); cortes = []
    for face, ls in enumerate(linhas):
        s = 1 if face == 0 else -1
        for txt, z, tam in ls:
            c = bpy.data.curves.new(txt, 'FONT'); c.body = txt; c.font = fonte; c.size = tam; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_character = 1.09; c.extrude = .013; c.resolution_u = 6; t = poe(bpy.data.objects.new(txt, c)); t.location = (0, -esp * s, z); t.rotation_euler = (PI / 2, 0, 0 if s > 0 else PI); cortes.append(t)
        a = bpy.data.meshes.new('filete'); vv, ff = [], []
        for e, y in ((-.052, -.009), (-.060, -.009), (-.060, .009), (-.052, .009)): vv += [(x, y2 + y - esp * s, z) for x, y2, z in anel(e, 0)]
        for j in range(4): ff += [(j * n + i, ((j + 1) % 4) * n + i, ((j + 1) % 4) * n + (i + 1) % n, j * n + (i + 1) % n) for i in range(n)]
        a.from_pydata(vv, [], ff); a.update(); cortes.append(poe(bpy.data.objects.new('filete', a)))
    furo = torno('furo', [(0, -.1), (.032, -.1), (.032, .1), (0, .1)], None, 48); furo.rotation_euler = (PI / 2, 0, 0); furo.location = (0, 0, .225)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for k, t in enumerate(cortes + [furo]):
        me = bpy.data.meshes.new_from_object(t.evaluated_get(dg)); me.transform(t.matrix_world); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(latao(e=e)); me.materials.append(gravacao(e))
        for p in me.polygons: p.material_index = 1 if t is not furo else 0
        q = poe(bpy.data.objects.new('corte', me)); m = o.modifiers.new('c%d' % k, 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = q; m.solver = 'EXACT'; q.hide_render = q.hide_viewport = False; q.display_type = 'WIRE'; cortes[k:k + 1] = [q] if k < len(cortes) else []; bpy.data.objects.remove(t)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ob = o.evaluated_get(dg); novo = bpy.data.meshes.new_from_object(ob); o.modifiers.clear(); o.data = novo; [bpy.data.objects.remove(x) for x in list(bpy.data.objects) if x.name.startswith('corte')]
    novo.shade_smooth_by_angle(math.radians(32)) if hasattr(novo, 'shade_smooth_by_angle') else None
    o.parent = pai; return o
def chave(e=1.):
    """e = escala final do objeto na cena (só para o relevo do metal)"""
    g = vazio('chave'); k = vazio('corpo', g); fe = ferro(e)
    v, f, N, Q = [], [], 160, 40
    for i in range(N):
        a = 2 * PI * i / N; gr = 1 + .10 * math.sin(a) ** 2 * (1 if math.sin(a) < 0 else .4)            # a argola engrossa perto da haste, como peça forjada
        for j in range(Q): b = 2 * PI * j / Q; r = .37 + .062 * gr * math.cos(b); v.append((r * 1.12 * math.cos(a), .059 * gr * math.sin(b), .96 + r * .92 * math.sin(a)))
    f = [(i * Q + j, ((i + 1) % N) * Q + j, ((i + 1) % N) * Q + (j + 1) % Q, i * Q + (j + 1) % Q) for i in range(N) for j in range(Q)]; malha('argola', v, f, fe, k)
    ponta = [(.0555 * math.sin(i / 32 * PI), -.9 - .08 * math.cos(i / 32 * PI)) for i in range(17)]
    torno('haste', ponta + curva([(.055, -.86), (.066, -.6), (.066, .2), (.070, .33), (.098, .375), (.104, .395), (.098, .415), (.080, .435), (.088, .47), (.12, .50), (.128, .53), (.12, .56), (.090, .60), (.074, .65), (.05, .70)], 150), fe, 96, k)
    caixa('base', (.12, .085, .66), (.1, 0, -.52), fe, k, .016, 5); dentes = [caixa('dente%d' % i, (.27, .08, .098), (.275, 0, -.795 + i * .183), fe, k, .014, 5) for i in range(4)]
    p = vazio('pend', g, (0, -.06, .62)); elo = tubo('elo', [(.125 * math.cos(a), 0, .125 * math.sin(a)) for a in (2 * PI * i / 64 for i in range(64))], .015, latao(e=e), p, True); elo.location = (0, -.02, -.02); elo.rotation_euler = (.25, 0, PI / 2.15)
    pl = vazio('plaq', p, (0, -.115, -.33)); _placa('plaquinha', [[('R.M.S.', .075, .115), ('TITANIC', -.062, .183)], [('CROWS NEST', .092, .108), ('TELEPHONE', -.022, .128), ('KEY', -.148, .098)]], pl, e=e)
    return g, k, p, dentes
def pendura(k, p, balanco=(0, 0, 0)):
    """a plaquinha obedece à gravidade seja qual for a posição da chave"""
    from mathutils import Euler
    p.rotation_euler = (k.rotation_euler.to_matrix().inverted() @ Euler(balanco).to_matrix()).to_euler()
def macro(cam, plaq, dist=.075, esc=.062):
    """posição e rotação da câmera colada na plaquinha: o latão enche a tela e esconde a troca de cenário"""
    bpy.context.view_layer.update(); P = plaq.matrix_world; R = P.to_3x3().normalized(); return P @ Vector((0, -.028 - dist / esc, 0)), (R @ Matrix.Rotation(PI / 2, 3, 'X')).to_quaternion()
def _on(x, z): return .05 * math.sin(x * 1.1 + z * .5) + .035 * math.sin(z * 1.9 - x * .6 + 1) + .02 * math.sin(x * 3.1 + z * 2.2) + .03 * noise.noise(Vector((x * 1.3, z * .9, 3)))
LW, AH = 2.7, 2.9
def _forma(u, w):
    x, z = (u - .5) * LW, (w - .5) * AH; rr = .42; cx, cz = LW / 2 - rr, -AH / 2 + rr
    if abs(x) > cx and z < cz:
        dx, dz = abs(x) - cx, cz - z; d, l = max(dx, dz), math.hypot(dx, dz)
        if l > 0: x, z = math.copysign(cx + dx / l * d, x), cz - dz / l * d
    return x, z + .05 * (x / LW) ** 2 * w
def _alt(x, z):
    u, v = clamp(1 - abs(x) / (LW / 2)), clamp((z + AH / 2) / AH); b = math.pow(math.sin(min(1, u * 1.9) * PI / 2), .8) * math.pow(max(0, math.sin(min(1, v * 1.6) * PI / 2)), .8)
    d = min((1 - abs(x) / (LW / 2)) * LW / 2, z + AH / 2, AH / 2 - z); costura = .022 * math.exp(-((d - .145) / .030) ** 2) * (.75 + .25 * math.sin((x + z) * 2 * PI / .115))   # o ponto puxa o tecido
    fr = .018 * math.sin(x * 9 + 2 * math.sin(z * 2)) * math.exp(-max(0, d) / .28)                                                                                             # franzido junto da costura
    return .05 + .2 * b + .06 * v * math.cos(x * 1.1) + .016 * noise.noise(Vector((x * 2.2, z * 1.6, 7))) + _on(x, z) * .5 - costura + fr
def bolso():
    g = vazio('bolso'); n = 420; v = [((i / n - .5) * 9, -(_on((i / n - .5) * 9, (j / n - .5) * 9) - .1), (j / n - .5) * 9) for j in range(n + 1) for i in range(n + 1)]; malha('casaco', v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], la(), g)
    nx = 380; v = []
    for j in range(nx + 1):
        for i in range(nx + 1): x, z = _forma(i / nx, j / nx); v.append((x, -_alt(x, z), z))
    o = malha('aba', v, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nx) for i in range(nx)], la(claro=1.12), g); m = o.modifiers.new('esp', 'SOLIDIFY'); m.thickness = .05; m.offset = -1
    pt = lambda u, w, d=0.: (lambda x, z: (x, -_alt(x, z) - d, z))(*_forma(u, w))
    # debrum: tira de tecido dobrada, com espessura irregular
    def debrum(nome, pts, r, achata=.62):
        v, f, q = [], [], 20
        for i, p in enumerate(pts):
            p = Vector(p); a, b = Vector(pts[max(0, i - 1)]), Vector(pts[min(len(pts) - 1, i + 1)]); t = (b - a).normalized(); s = t.cross(Vector((0, -1, 0))).normalized(); k = r * (1 + .10 * noise.noise(p * 5) + .05 * math.sin(i * .9))
            for j in range(q): c = 2 * PI * j / q; v.append(p + s * math.cos(c) * k * 1.25 + Vector((0, -1, 0)) * math.sin(c) * k * achata)
        f = [(i * q + j, i * q + (j + 1) % q, (i + 1) * q + (j + 1) % q, (i + 1) * q + j) for i in range(len(pts) - 1) for j in range(q)]; malha(nome, [tuple(x) for x in v], f, la(claro=1.12), g)
    debrum('boca', [pt(i / 240, 1, 0) for i in range(241)], .050); debrum('lados', [pt(0, 1 - j / 160, -.03) for j in range(161)] + [pt(i / 160, 0, -.03) for i in range(1, 161)] + [pt(1, j / 160, -.03) for j in range(1, 161)], .046)
    # pespontos: cada ponto é um pedaço de linha torcida que entra no tecido
    cap = torno('ponto', [(0, -.047)] + [(.0115 * math.sin(i / 8 * PI / 2), -.036 - .011 * math.cos(i / 8 * PI / 2)) for i in range(1, 9)] + [(.0125, 0)] + [(.0115 * math.cos(i / 8 * PI / 2), .036 + .011 * math.sin(i / 8 * PI / 2)) for i in range(9)], linha(), 16); me = cap.data; bpy.data.objects.remove(cap)
    a, b = .145 / LW, .145 / AH; topo = [pt(lerp(a, 1 - a, i / 200), 1 - b, 0) for i in range(201)]; volta = [pt(a, lerp(1 - b, b, i / 200), 0) for i in range(201)] + [pt(lerp(a, 1 - a, i / 160), b, 0) for i in range(1, 161)] + [pt(1 - a, lerp(b, 1 - b, i / 200), 0) for i in range(1, 201)]; rd = random.Random(4)
    for cam in (topo, volta):
        P = [Vector(p) for p in cam]; ac = [0.]; [ac.append(ac[-1] + (P[i + 1] - P[i]).length) for i in range(len(P) - 1)]; s = .06; k = 0
        while s < ac[-1] - .05:
            while ac[k + 1] < s: k += 1
            p = P[k].lerp(P[k + 1], (s - ac[k]) / (ac[k + 1] - ac[k])); d = (P[k + 1] - P[k]).normalized(); o = poe(bpy.data.objects.new('p', me), g); o.location = p + Vector((0, -.004, 0)); o.rotation_euler = (d.to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(rd.uniform(-.09, .09), 3, 'X')).to_euler(); o.scale = (rd.uniform(.92, 1.1),) * 2 + (rd.uniform(.9, 1.06),); s += .115
    return g
