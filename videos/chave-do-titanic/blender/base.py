"""Ferramentas comuns: malhas, materiais, luz e render no Blender (Cycles). Eixos do Blender: Z para cima, câmera olhando para +Y."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, noise
PASTA = os.environ.get('PC_TEX', ''); PI = math.pi
lerp = lambda a, b, k: a + (b - a) * k
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
suave = lambda k: k * k * (3 - 2 * k)
def limpa(): bpy.ops.wm.read_factory_settings(use_empty=True)
def poe(o, pai=None):
    bpy.context.scene.collection.objects.link(o)
    if pai: o.parent = pai
    return o
def vazio(nome, pai=None, loc=(0, 0, 0)): o = bpy.data.objects.new(nome, None); o.location = loc; return poe(o, pai)
def malha(nome, v, f, mat=None, pai=None, liso=True, uv=None):
    me = bpy.data.meshes.new(nome); me.from_pydata(v, [], f); me.update()
    if liso: me.shade_smooth()
    if uv: l = me.uv_layers.new(); [setattr(l.data[i], 'uv', uv[me.loops[i].vertex_index]) for i in range(len(me.loops))]
    o = bpy.data.objects.new(nome, me)
    if mat: me.materials.append(mat)
    return poe(o, pai)
def torno(nome, perfil, mat, n=96, pai=None):
    v, f = [], []
    for r, z in perfil: v += [(r * math.cos(a), r * math.sin(a), z) for a in (2 * PI * i / n for i in range(n))]
    for j in range(len(perfil) - 1): f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    return malha(nome, v, f, mat, pai)
def curva(pts, n=60):
    """Catmull-Rom por pontos (qualquer dimensão)"""
    P = [pts[0]] + list(pts) + [pts[-1]]; out = []; seg = len(pts) - 1
    for i in range(n + 1):
        t = i / n * seg; k = min(int(t), seg - 1); u = t - k; a, b, c, d = P[k:k + 4]
        out.append(tuple(.5 * (2 * q + (r - p) * u + (2 * p - 5 * q + 4 * r - s) * u * u + (3 * q - p - 3 * r + s) * u ** 3) for p, q, r, s in zip(a, b, c, d)))
    return out
def tubo(nome, pts, raio, mat, pai=None, fechado=False, res=12):
    c = bpy.data.curves.new(nome, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = raio; c.bevel_resolution = res; c.use_fill_caps = True; s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = fechado
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_smooth = True; o = bpy.data.objects.new(nome, c); c.materials.append(mat); return poe(o, pai)
def caixa(nome, tam, loc, mat, pai=None, chanfro=.01, seg=4, rot=(0, 0, 0)):
    x, y, z = (t / 2 for t in tam); o = malha(nome, [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, pai); o.location = loc; o.rotation_euler = rot
    if chanfro: m = o.modifiers.new('b', 'BEVEL'); m.width = chanfro; m.segments = seg; m.harden_normals = False
    return o

# ---------- nós ----------
class Nos:
    def __init__(s, nome):
        s.m = bpy.data.materials.new(nome); s.m.use_nodes = True; s.t = s.m.node_tree; s.n = s.t.nodes; s.b = s.n['Principled BSDF']; s.out = s.n['Material Output']
    def no(s, tipo, ent=None, **p):
        n = s.n.new(tipo); [setattr(n, k, v) for k, v in p.items()]
        for k, v in (ent or {}).items(): s.liga(v, n.inputs[k])
        return n
    def liga(s, v, e):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, e)
        elif isinstance(v, bpy.types.Node): s.t.links.new(v.outputs[0], e)
        else: e.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and e.type == 'RGBA' else v
    def set(s, **k): [s.liga(v, s.b.inputs[n.replace('_', ' ')]) for n, v in k.items()]; return s
    def mat(s, op, a, b=0., c=0., lim=False): n = s.no('ShaderNodeMath', operation=op, use_clamp=lim); s.liga(a, n.inputs[0]); s.liga(b, n.inputs[1]); s.liga(c, n.inputs[2]); return n.outputs[0]
    def rampa(s, f, *pts): n = s.no('ShaderNodeValToRGB', {'Fac': f}); e = n.color_ramp.elements; [e.new(.5) for _ in range(len(pts) - 2)]; [(setattr(x, 'position', p), setattr(x, 'color', (*c, 1) if isinstance(c, tuple) else (c, c, c, 1))) for x, (p, c) in zip(e, pts)]; return n.outputs[0]
    def mistura(s, f, a, b, modo='MIX'): n = s.no('ShaderNodeMix', data_type='RGBA', blend_type=modo); s.liga(f, n.inputs[0]); [s.liga((*v, 1) if isinstance(v, tuple) else v, n.inputs[i]) for v, i in ((a, 6), (b, 7))]; return n.outputs[2]
    def obj(s, esc=(1, 1, 1), rot=(0, 0, 0), uv=False): c = s.no('ShaderNodeTexCoord'); return s.no('ShaderNodeMapping', {'Vector': c.outputs['UV' if uv else 'Object'], 'Scale': esc, 'Rotation': rot}).outputs[0]
    def ruido(s, esc, det=6, rug=.6, v=None, dist=0.): return s.no('ShaderNodeTexNoise', {'Vector': v or s.obj(), 'Scale': esc, 'Detail': det, 'Roughness': rug, 'Distortion': dist}).outputs[0]
    def relevo(s, h, forca=.2, dist=.01, normal=None): n = s.no('ShaderNodeBump', {'Height': h, 'Strength': forca, 'Distance': dist}); normal and s.liga(normal, n.inputs['Normal']); return n.outputs[0]
    def quina(s, r=.012): # realce de arestas gastas: diferença entre a normal arredondada e a original
        g, b = s.no('ShaderNodeNewGeometry'), s.no('ShaderNodeBevel', {'Radius': r}, samples=6); d = s.no('ShaderNodeVectorMath', {0: g.outputs['Normal'], 1: b.outputs[0]}, operation='DOT_PRODUCT'); return s.mat('SUBTRACT', 1., d.outputs['Value'])
    def imagem(s, arq, v, cor=False, inter='Cubic'): n = s.no('ShaderNodeTexImage', {'Vector': v}, interpolation=inter); n.image = bpy.data.images.load(os.path.join(PASTA, arq), check_existing=True); n.image.colorspace_settings.name = 'sRGB' if cor else 'Non-Color'; return n.outputs[0]
_m = {}
def material(f):
    def g(*a, **k):
        c = (f.__name__, a, tuple(sorted(k.items())))
        if c not in _m or _m[c].name not in bpy.data.materials: _m[c] = f(*a, **k)
        return _m[c]
    return g
@material
def ferro(e=1.):
    s = Nos('ferro'); v = s.obj(); a, f = s.ruido(3.2, 8, .62, v), s.ruido(34, 5, .7, v); q = s.rampa(s.quina(.016 * e), (.004, 0.), (.05, 1.)); risco = s.ruido(9, 3, .7, s.obj((26, 26, 1.4)))
    sujo = s.rampa(a, (.36, (.030, .024, .019)), (.52, (.105, .105, .108)), (.72, (.20, .205, .212))); cor = s.mistura(s.mat('MULTIPLY', q, s.rampa(f, (.3, .35), (.6, 1.))), sujo, (.50, .50, .50))
    rug = s.mat('ADD', s.rampa(a, (.3, .52), (.7, .30)), s.mat('MULTIPLY', s.mat('SUBTRACT', f, .5), .28)); rug = s.mat('SUBTRACT', rug, s.mat('MULTIPLY', q, .12), lim=True)
    n = s.relevo(s.ruido(7, 4, .5, v), .35, .02 * e); n = s.relevo(f, .16, .008 * e, n); n = s.relevo(risco, .10, .004 * e, n)
    return s.set(Base_Color=cor, Metallic=1., Roughness=rug, Normal=n).m
@material
def latao(gravado=False, e=1.):
    s = Nos('latao'); v = s.obj(); a, f = s.ruido(4.5, 8, .65, v), s.ruido(60, 4, .7, v); q = s.rampa(s.quina(.01 * e), (.004, 0.), (.05, 1.)); risco = s.ruido(14, 2, .6, s.obj((2.2, 30, 30), (0, .5, .3))); r2 = s.ruido(11, 2, .6, s.obj((30, 2, 24), (0, -.35, .9)))
    cor = s.rampa(a, (.32, (.20, .105, .030)), (.5, (.52, .315, .095)), (.72, (.69, .44, .155))); cor = s.mistura(s.mat('MULTIPLY', q, .8), cor, (.88, .62, .27)); rug = s.mat('ADD', s.rampa(a, (.3, .44), (.7, .22)), s.mat('MULTIPLY', s.mat('SUBTRACT', f, .5), .22), lim=True)
    n = s.relevo(s.ruido(5, 3, .5, v), .22, .02 * e); n = s.relevo(risco, .12, .0035 * e, n); n = s.relevo(r2, .10, .003 * e, n)
    return s.set(Base_Color=cor, Metallic=1., Roughness=rug, Normal=n).m
@material
def gravacao(e=1.): s = Nos('gravacao'); f = s.ruido(40, 5); return s.set(Base_Color=s.rampa(f, (.35, (.012, .007, .003)), (.7, (.065, .035, .012))), Metallic=.35, Roughness=.72, Normal=s.relevo(f, .4, .01 * e)).m
@material
def la(cor=(.0075, .0135, .031), esc=1.35, claro=1.):
    """sarja de lã do uniforme: trama tecida + fiapos"""
    s = Nos('la'); v = s.obj((esc, esc, esc), uv=False); c = s.no('ShaderNodeTexCoord').outputs['Object']; r = s.no('ShaderNodeMapping', {'Vector': c, 'Rotation': (PI / 2, 0, 0), 'Scale': (esc,) * 3}).outputs[0]
    h, t = s.imagem('sarja-altura.png', r), s.imagem('sarja-cor.png', r); g = s.ruido(1.1, 5, .6); pelo = s.ruido(150, 3, .8)
    base = s.mistura(1., tuple(x * claro for x in cor), s.rampa(t, (.12, .22), (.85, 1.75)), 'MULTIPLY'); base = s.mistura(s.rampa(g, (.3, 0.), (.75, .32)), base, tuple(x * 1.7 for x in cor)); base = s.mistura(s.rampa(pelo, (.62, 0.), (.75, .16)), base, (.05, .07, .12))
    n = s.relevo(g, .25, .05); n = s.relevo(h, .75, .008, n); n = s.relevo(pelo, .25, .006, n)
    return s.set(Base_Color=base, Roughness=.88, Normal=n, Sheen_Weight=.16, Sheen_Roughness=.5, Sheen_Tint=(.5, .62, .9, 1), Specular_IOR_Level=.25).m
@material
def linha(cor=(.16, .25, .42)):
    s = Nos('linha'); o = s.no('ShaderNodeTexWave', {'Vector': s.obj((1, 1, 1), (0, .9, 0)), 'Scale': 34., 'Distortion': .6}, wave_type='BANDS'); return s.set(Base_Color=s.mistura(s.rampa(o.outputs[1], (.1, 0.), (.8, 1.)), tuple(x * .35 for x in cor), cor), Roughness=.7, Sheen_Weight=.4, Normal=s.relevo(o.outputs[1], .7, .008)).m

# ---------- luz, câmera e render ----------
def olhar(o, alvo): o.rotation_euler = (Vector(alvo) - Vector(o.location)).to_track_quat('-Z', 'Y').to_euler()
def luz(loc, alvo, forca, cor, tam, forma='RECTANGLE', tam2=None, espalha=PI, nome='luz'):
    l = bpy.data.lights.new(nome, 'AREA'); l.energy = forca; l.color = cor; l.shape = forma; l.size = tam; l.size_y = tam2 or tam; l.spread = espalha; o = bpy.data.objects.new(nome, l); o.location = loc; olhar(o, alvo); return poe(o)
def mundo(cor=(.05, .06, .08), forca=1., hdr=None, giro=0.):
    w = bpy.data.worlds.new('mundo'); bpy.context.scene.world = w; w.use_nodes = True; n = w.node_tree.nodes; b = n['Background']; b.inputs[0].default_value = (*cor, 1); b.inputs[1].default_value = forca
    if hdr: t = w.node_tree; c, m, e = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeMapping'), n.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(hdr); m.inputs['Rotation'].default_value = (0, 0, giro); t.links.new(c.outputs['Generated'], m.inputs[0]); t.links.new(m.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], b.inputs[0])
def camera(loc, alvo, fov=28, foco=None, abertura=.05):
    c = bpy.data.cameras.new('cam'); c.sensor_fit = 'VERTICAL'; c.angle = math.radians(fov); o = poe(bpy.data.objects.new('cam', c)); o.location = loc; olhar(o, alvo); bpy.context.scene.camera = o
    if foco: c.dof.use_dof = True; c.dof.focus_distance = (Vector(foco) - Vector(loc)).length; c.dof.aperture_fstop = c.lens / 1000 / (2 * abertura); c.dof.aperture_blades = 0
    return o
def render(arq, am=64, esc=1., corte=.02, olhar_='AgX - Medium High Contrast', exp=0.):
    s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = am; c.use_adaptive_sampling = True; c.adaptive_threshold = corte; c.adaptive_min_samples = 12; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'
    c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.transmission_bounces = 6; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True
    r.resolution_x = 1080; r.resolution_y = 1920; r.resolution_percentage = int(esc * 100); s.view_settings.view_transform = 'AgX'; s.view_settings.look = olhar_; s.view_settings.exposure = exp; r.filepath = arq; r.image_settings.file_format = 'PNG'
    import time; t = time.time(); bpy.ops.render.render(write_still=True); print('TEMPO', os.path.basename(arq), round(time.time() - t, 1), 's', flush=True)

# ---------- plano-sequência ----------
import numpy as np
rampa = lambda t, a, b: clamp((t - a) / (b - a))
sai = lambda k: 1 - (1 - k) ** 3
entra = lambda k: k ** 3
def trilho(ch, t):
    """interpola [(tempo, (valores...)), ...] com velocidade contínua (Hermite monotônico): a câmera nunca para em seco nem passa do ponto"""
    T = [c[0] for c in ch]
    if t <= T[0]: return ch[0][1]
    if t >= T[-1]: return ch[-1][1]
    i = max(k for k in range(len(T)) if T[k] <= t); h = T[i + 1] - T[i]; u = (t - T[i]) / h; out = []
    def m(k, j):
        if k <= 0 or k >= len(T) - 1: return 0.
        a, b = (ch[k][1][j] - ch[k - 1][1][j]) / (T[k] - T[k - 1]), (ch[k + 1][1][j] - ch[k][1][j]) / (T[k + 1] - T[k])
        if a * b <= 0: return 0.
        w1, w2 = 2 * (T[k + 1] - T[k]) + T[k] - T[k - 1], T[k + 1] - T[k] + 2 * (T[k] - T[k - 1]); return (w1 + w2) / (w1 / a + w2 / b)
    for j in range(len(ch[0][1])): p, q = ch[i][1][j], ch[i + 1][1][j]; out.append((2 * u ** 3 - 3 * u * u + 1) * p + (u ** 3 - 2 * u * u + u) * h * m(i, j) + (-2 * u ** 3 + 3 * u * u) * q + (u ** 3 - u * u) * h * m(i + 1, j))
    return tuple(out)
def filma(cam, ch, t, foco=None, ab=None, rola=0.):
    """chaves: (tempo, (x, y, z, alvo x, y, z, fov))"""
    v = trilho(ch, t); cam.location = v[:3]; olhar(cam, v[3:6]); cam.data.angle = math.radians(v[6])
    if rola: cam.rotation_euler = (cam.rotation_euler.to_matrix() @ Matrix.Rotation(rola, 3, 'Z')).to_euler()
    if foco is not None: cam.data.dof.use_dof = True; cam.data.dof.focus_distance = max(.02, (Vector(foco) - cam.location).dot(cam.rotation_euler.to_matrix() @ Vector((0, 0, -1))))
    if ab: cam.data.dof.aperture_fstop = max(.05, cam.data.lens / 1000 / (2 * ab))
@material
def esmalte(cor, nome='esmalte', rug=.22, verniz=.7, brilho=.5): s = Nos(nome); f = s.ruido(3, 5, .6); return s.set(Base_Color=s.mistura(s.rampa(f, (.3, 0.), (.75, .35)), cor, tuple(x * .55 for x in cor)), Roughness=s.mat('ADD', rug - .05, s.mat('MULTIPLY', f, .16)), Coat_Weight=verniz, Specular_IOR_Level=brilho, Coat_Roughness=.06, Normal=s.relevo(f, .12, .02)).m
def letreiro(txt, alt, mat, prof=.3, fonte='gothic.ttf', pai=None, chanfro=.02, espaco=1.03, separado=False):
    """palavra em 3D com altura de letra 'alt', de pé no plano XZ, base em z=0, centrada em x"""
    f = bpy.data.fonts.load(os.path.join(PASTA, fonte), check_existing=True); c = bpy.data.curves.new(txt, 'FONT'); c.body = txt; c.font = f; c.size = 1; c.align_x = 'CENTER'; c.space_character = espaco; c.resolution_u = 8; o = bpy.data.objects.new(txt, c); poe(o); bpy.context.view_layer.update(); me = o.data; k = None
    d = bpy.data.objects.new('H', bpy.data.curves.new('H', 'FONT')); d.data.body = 'H'; d.data.font = f; d.data.size = 1; poe(d); bpy.context.view_layer.update(); k = alt / d.dimensions.y; bpy.data.objects.remove(d); c.size = k; c.extrude = alt * prof / 2; c.bevel_depth = alt * chanfro; c.bevel_resolution = 4; bpy.context.view_layer.update()
    m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); m.transform(Matrix.Rotation(PI / 2, 4, 'X')); m.materials.clear(); m.materials.append(mat); m.shade_smooth_by_angle(math.radians(35)) if hasattr(m, 'shade_smooth_by_angle') else None
    return poe(bpy.data.objects.new(txt, m), pai)
class Agua:
    """superfície do mar: malha deslocada por ondas e anéis de impacto; espuma por vértice"""
    def __init__(s, tam=(60, 60), n=(260, 260), centro=(0, 0), z=0., escala=1., cor=(.004, .014, .020), dens=1.):
        X, Y = np.meshgrid(np.linspace(-1, 1, n[0]), np.linspace(-1, 1, n[1])); f = lambda u: np.sign(u) * np.abs(u) ** dens; s.x = (f(X) * tam[0] / 2 + centro[0]).ravel(); s.y = (f(Y) * tam[1] / 2 + centro[1]).ravel(); s.z0, s.e = z, escala; nx = n[0]
        s.o = malha('agua', list(zip(s.x.tolist(), s.y.tolist(), [z] * len(s.x))), [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(n[1] - 1) for i in range(nx - 1)], None); a = s.o.data.attributes.new('espuma', 'FLOAT', 'POINT'); m = Nos('mar'); s.m = m
        s.w = m.no('ShaderNodeValue'); p = m.obj((1 / escala,) * 3); no4 = lambda e, d, r: (lambda q: q.outputs[0])(m.no('ShaderNodeTexNoise', {'Vector': p, 'Scale': e, 'Detail': d, 'Roughness': r, 'W': s.w.outputs[0]}, noise_dimensions='4D'))
        at = m.no('ShaderNodeAttribute'); at.attribute_name = 'espuma'; es = m.mat('MULTIPLY', at.outputs['Fac'], m.rampa(no4(3.5, 8, .7), (.35, 0.), (.62, 1.))); s.fz = m.no('ShaderNodeValue'); s.fz.outputs[0].default_value = 1.; h = m.mat('ADD', m.mat('MULTIPLY', no4(.55, 3, .5), 1.), m.mat('MULTIPLY', no4(2.6, 5, .6), .28)); bp = m.no('ShaderNodeBump', {'Height': h, 'Distance': .20 * escala}); m.liga(m.mat('MULTIPLY', s.fz.outputs[0], .55), bp.inputs['Strength'])
        m.set(Base_Color=m.mistura(es, cor, (.75, .82, .85)), Roughness=m.mistura(es, (.045,) * 3, (.6,) * 3), IOR=1.333, Normal=bp.outputs[0], Specular_IOR_Level=.5); s.o.data.materials.append(m.m)
    def move(s, t, ondas=.06, aneis=(), espuma=None, forca=1.):
        """aneis = [(x, y, instante, altura)]"""
        z = np.zeros_like(s.x); es = np.zeros_like(s.x)
        for k, (dx, dy, L, v) in enumerate(((.9, .4, 7., 1.1), (-.5, .85, 4.3, .9), (.2, -1, 2.6, .8), (.75, -.6, 1.7, .7))): z += ondas * (.55 ** k) * np.sin((s.x * dx + s.y * dy) / s.e * 2 * PI / L + v * t * 2 + k * 1.7)
        for x, y, t0, a in aneis:
            q = t - t0
            if q <= 0: continue
            r = np.hypot(s.x - x, s.y - y) / s.e; fr = 3.2 * q; env = np.exp(-((r - fr * .8) / (.7 + .9 * q)) ** 2) * np.exp(-q * .9); z += a * env * np.cos((r - fr) * 3.1); es += np.clip(env * 1.1, 0, 1) * np.exp(-q * .8)
        if espuma is not None: es += espuma(s.x, s.y)
        co = np.empty(len(s.x) * 3, np.float32); co[0::3] = s.x; co[1::3] = s.y; co[2::3] = s.z0 + z * s.e; me = s.o.data; me.vertices.foreach_set('co', co); me.attributes['espuma'].data.foreach_set('value', np.clip(es, 0, 1).astype(np.float32)); me.update(); s.w.outputs[0].default_value = t * .55; s.fz.outputs[0].default_value = forca
class Gotas:
    """respingos: gotas em voo balístico a partir de um impacto"""
    def __init__(s, n, centro, t0, vel=4., raio=.035, sem=1, larg=.6, g=9.8, z=0.):
        rd = random.Random(sem); m = Nos('gota'); m.set(Base_Color=(.85, .92, .95), Roughness=.05, Transmission_Weight=.92, IOR=1.33); b = torno('gt', [(math.sin(a) or 1e-4, -math.cos(a)) for a in (PI * i / 9 for i in range(10))], m.m, 12); me = b.data; bpy.data.objects.remove(b); s.L = []; s.t0, s.g, s.z = t0, g, z
        for i in range(n): o = poe(bpy.data.objects.new('gota', me)); a = rd.uniform(0, 2 * PI); v = vel * rd.uniform(.25, 1) ** .8; ab = rd.uniform(.08, .5); s.L.append((o, Vector(centro) + Vector((rd.uniform(-larg, larg), rd.uniform(-.1, .1) * larg, 0)), Vector((math.cos(a) * v * ab, math.sin(a) * v * ab, v)), raio * rd.uniform(.25, 1.) ** 1.6, rd.uniform(0, .12)))
    def move(s, t):
        for o, p, v, r, d in s.L:
            q = t - s.t0 - d; w = p + v * q - Vector((0, 0, s.g * q * q / 2)); viva = q > 0 and w.z > s.z - .1; o.hide_render = o.hide_viewport = not viva
            if viva: vz = (v - Vector((0, 0, s.g * q))); o.location = w; e = 1 + min(1.6, vz.length * .10); o.scale = (r, r, r * e); o.rotation_euler = vz.to_track_quat('Z', 'Y').to_euler()
def ceu(arq, forca=1., giro=0.): mundo(forca=forca, hdr=os.path.join(os.environ.get('PC_PH', ''), 'hdr', arq + '.hdr'), giro=giro)
def objeto(nome, pai=None, so=None):
    """traz um objeto do Poly Haven (CC0) preso a um vazio na origem"""
    p = os.path.join(os.environ.get('PC_PH', ''), nome, nome + '.blend'); g = vazio(nome, pai)
    with bpy.data.libraries.load(p) as (a, b): b.objects = [o for o in a.objects if not so or o in so]
    for o in b.objects:
        poe(o)
        if o.parent is None: o.parent = g
    return g, list(b.objects)
def tex(nome, esc=(1, 1, 1), rot=(0, 0, 0), tom=(1, 1, 1), rug=1., rel=1., uv=False, verniz=0., coord='Object', escuro=1.):
    """material com textura do Poly Haven (cor, aspereza e relevo), em coordenadas do objeto"""
    s = Nos(nome); d = os.path.join(os.environ.get('PC_PH', ''), 'tex', nome); v = s.obj(esc, rot, uv)
    im = lambda k, cor: (lambda n: (setattr(n, 'image', bpy.data.images.load(d + '_' + k + '.jpg', check_existing=True)), setattr(n.image.colorspace_settings, 'name', 'sRGB' if cor else 'Non-Color'), n.outputs[0])[2])(s.no('ShaderNodeTexImage', {'Vector': v}, projection='BOX', projection_blend=.15))
    c = s.mistura(1., im('cor', True), tuple(x * escuro for x in tom), 'MULTIPLY'); r = s.mat('MULTIPLY', im('rug', False), rug, lim=True); n = s.relevo(im('alt', False), .5 * rel, .01); return s.set(Base_Color=c, Roughness=r, Normal=n, Coat_Weight=verniz, Coat_Roughness=.15).m
def movimento(anima, t, movem, dt, vezes=1):
    """dois instantes viram quadros-chave: o Cycles calcula o borrão entre eles (dt = tempo de obturador)"""
    sc = bpy.context.scene; alvo = []; pose = []
    for o in movem:
        if o.type == 'ARMATURE': alvo += [(b, ('location', 'rotation_euler')) for b in o.pose.bones]
        alvo.append((o, ('location', 'rotation_euler', 'scale')))
        if o.type == 'CAMERA': alvo.append((o.data, ('sensor_height', 'lens')))
    for q in (t - dt / 2, t + dt / 2):
        for _ in range(vezes): anima(q); bpy.context.view_layer.update()    # vezes=2 quando algo depende da mão ou da câmera já na pose nova
        pose.append([[getattr(a, p) if isinstance(getattr(a, p), float) else getattr(a, p).copy() for p in ps] for a, ps in alvo])
    for k, fr in ((0, 1), (1, 3)):                                          # só agora grava: com curvas já criadas, cada atualização desfaria a pose
        for (a, ps), v0, v1 in zip(alvo, pose[0], pose[k]):
            for p, x0, x in zip(ps, v0, v1):
                if p == 'rotation_euler': x = x.copy(); x.make_compatible(x0)   # +180 e -180 graus são o mesmo lugar, não uma volta inteira
                setattr(a, p, x); a.keyframe_insert(p, frame=fr)
    for ac in bpy.data.actions:
        for cv in fcurvas(ac): [setattr(k, 'interpolation', 'LINEAR') for k in cv.keyframe_points]
    sc.frame_set(2); sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 2.
def fcurvas(ac):
    if hasattr(ac, 'fcurves'): return list(ac.fcurves)
    return [c for l in ac.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
def solta_movimento():
    for ac in list(bpy.data.actions): bpy.data.actions.remove(ac)
    bpy.context.scene.render.use_motion_blur = False
