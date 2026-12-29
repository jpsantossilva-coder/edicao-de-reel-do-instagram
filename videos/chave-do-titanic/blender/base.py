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
def ferro():
    s = Nos('ferro'); v = s.obj(); a, f = s.ruido(3.2, 8, .62, v), s.ruido(34, 5, .7, v); q = s.rampa(s.quina(.016), (.004, 0.), (.05, 1.)); risco = s.ruido(9, 3, .7, s.obj((26, 26, 1.4)))
    sujo = s.rampa(a, (.36, (.030, .024, .019)), (.52, (.105, .105, .108)), (.72, (.20, .205, .212))); cor = s.mistura(s.mat('MULTIPLY', q, s.rampa(f, (.3, .35), (.6, 1.))), sujo, (.50, .50, .50))
    rug = s.mat('ADD', s.rampa(a, (.3, .52), (.7, .30)), s.mat('MULTIPLY', s.mat('SUBTRACT', f, .5), .28)); rug = s.mat('SUBTRACT', rug, s.mat('MULTIPLY', q, .12), lim=True)
    n = s.relevo(s.ruido(7, 4, .5, v), .35, .02); n = s.relevo(f, .16, .008, n); n = s.relevo(risco, .10, .004, n)
    return s.set(Base_Color=cor, Metallic=1., Roughness=rug, Normal=n).m
@material
def latao(gravado=False):
    s = Nos('latao'); v = s.obj(); a, f = s.ruido(4.5, 8, .65, v), s.ruido(60, 4, .7, v); q = s.rampa(s.quina(.01), (.004, 0.), (.05, 1.)); risco = s.ruido(14, 2, .6, s.obj((2.2, 30, 30), (0, .5, .3))); r2 = s.ruido(11, 2, .6, s.obj((30, 2, 24), (0, -.35, .9)))
    cor = s.rampa(a, (.32, (.20, .105, .030)), (.5, (.52, .315, .095)), (.72, (.69, .44, .155))); cor = s.mistura(s.mat('MULTIPLY', q, .8), cor, (.88, .62, .27)); rug = s.mat('ADD', s.rampa(a, (.3, .44), (.7, .22)), s.mat('MULTIPLY', s.mat('SUBTRACT', f, .5), .22), lim=True)
    n = s.relevo(s.ruido(5, 3, .5, v), .22, .02); n = s.relevo(risco, .12, .0035, n); n = s.relevo(r2, .10, .003, n)
    return s.set(Base_Color=cor, Metallic=1., Roughness=rug, Normal=n).m
@material
def gravacao(): s = Nos('gravacao'); f = s.ruido(40, 5); return s.set(Base_Color=s.rampa(f, (.35, (.012, .007, .003)), (.7, (.065, .035, .012))), Metallic=.35, Roughness=.72, Normal=s.relevo(f, .4, .01)).m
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
