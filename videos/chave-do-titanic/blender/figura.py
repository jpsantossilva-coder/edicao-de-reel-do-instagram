"""Oficial de corpo inteiro: corpo humano CC0 (Blender Human Base Meshes, "Body Male - Stylized"), esqueleto, farda, quepe e sapatos.
PC_CORPO = caminho do human_base_meshes_bundle.blend"""
from base import *
import numpy as np
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
CORPO = os.environ.get('PC_CORPO', '')
DEDOS = {'polegar': (359, 285, 284), 'indicador': (278, 283, 282), 'medio': (277, 279, 272), 'anelar': (280, 274, 275), 'minimo': (281, 286, 276)}
@material
def pele(tom=1., cabelo=(.020, .012, .008)):
    s = Nos('pele'); v = s.obj(); a, p = s.ruido(9, 5, .6, v), s.ruido(420, 2, .6, v); z = s.no('ShaderNodeVertexColor'); z.layer_name = 'tinta'; m = s.no('ShaderNodeSeparateColor', {'Color': z.outputs[0]})
    c = s.mistura(s.rampa(a, (.3, 0.), (.75, .45)), (.50 * tom, .275 * tom, .185 * tom), (.56 * tom, .27 * tom, .19 * tom)); c = s.mistura(m.outputs[0], c, (.50 * tom, .155 * tom, .115 * tom)); cab = s.ruido(60, 4, .7, s.obj((1, 1, .16))); c = s.mistura(m.outputs[1], c, s.rampa(cab, (.35, tuple(x * .5 for x in cabelo)), (.7, tuple(x * 2.4 for x in cabelo))))
    n = s.relevo(p, .10, .0006); n = s.relevo(s.mat('MULTIPLY', cab, m.outputs[1]), .6, .003, n)
    s.set(Base_Color=c, Roughness=s.mat('ADD', .43, s.mat('MULTIPLY', m.outputs[1], .15)), Normal=n, Subsurface_Weight=.22, Subsurface_Radius=(.012, .005, .003), Subsurface_Scale=1., Specular_IOR_Level=.45, Coat_Weight=.06, Coat_Roughness=.35); return s.m
@material
def olho():
    s = Nos('olho'); d = s.no('ShaderNodeSeparateXYZ', {0: s.obj()}); r = s.mat('SQRT', s.mat('ADD', s.mat('POWER', d.outputs[0], 2.), s.mat('POWER', d.outputs[2], 2.))); f = s.mat('LESS_THAN', d.outputs[1], 0.)
    c = s.rampa(s.mat('DIVIDE', r, .038), (.0, .004), (.17, .004), (.19, (.045, .075, .10)), (.36, (.10, .16, .20)), (.40, (.02, .025, .03)), (.44, (.62, .58, .55)), (1., (.55, .45, .42))); return s.set(Base_Color=s.mistura(f, (.6, .55, .52), c), Roughness=.08, Coat_Weight=1., Coat_Roughness=.02).m
@material
def pano(cor, esc=60., rug=.85, brilho=.12):
    s = Nos('pano'); t = s.no('ShaderNodeTexCoord').outputs['Object']; u = s.no('ShaderNodeMapping', {'Vector': t, 'Rotation': (PI / 2, 0, .4), 'Scale': (esc / 3.2,) * 3}).outputs[0]; h, k = s.imagem('sarja-altura.png', u), s.imagem('sarja-cor.png', u); g = s.ruido(9, 5, .6); pelo = s.ruido(900, 2, .7)
    b = s.mistura(1., cor, s.rampa(k, (.12, .35), (.85, 1.6)), 'MULTIPLY'); b = s.mistura(s.rampa(g, (.3, 0.), (.75, .25)), b, tuple(x * 1.6 for x in cor)); n = s.relevo(s.ruido(16, 4, .55, None, .6), .28, .012); n = s.relevo(h, .5, .0012, n); n = s.relevo(pelo, .2, .0008, n)
    return s.set(Base_Color=b, Roughness=rug, Normal=n, Sheen_Weight=brilho, Sheen_Roughness=.45, Sheen_Tint=(.6, .7, .95, 1), Specular_IOR_Level=.3).m
@material
def liso(nome, cor, rug=.4, metal=0., verniz=0.):
    s = Nos(nome); f = s.ruido(30, 5, .6); return s.set(Base_Color=cor, Metallic=metal, Roughness=s.mat('ADD', rug - .06, s.mat('MULTIPLY', f, .14)), Coat_Weight=verniz, Coat_Roughness=.12, Normal=s.relevo(f, .05, .002)).m
azul = lambda: pano((.012, .020, .043)); calca_m = lambda: pano((.010, .016, .034));
COR = {'oficial': ((.012, .020, .043), (.010, .016, .034)), 'vigia': ((.016, .022, .036), (.020, .021, .024)), 'terno': ((.050, .036, .026), (.044, .032, .024))}
branco = lambda: pano((.72, .73, .72), 90., .8, .1); ouro = lambda: liso('ouro', (.83, .56, .20), .26, 1.); couro = lambda: liso('couro', (.012, .012, .014), .22, 0., .7)

def _aplica(o, *mods):
    """aplica modificadores (tipo, {opções}) de uma vez"""
    for t, p in mods: m = o.modifiers.new(t, t); [setattr(m, k, v) for k, v in p.items()]
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); velha = o.data; o.data = me; me.shade_smooth(); return o
def _junta(obs, nome, mat):
    bm = bmesh.new()
    for o in obs: me = o.data.copy(); me.transform(o.matrix_world); bm.from_mesh(me); bpy.data.objects.remove(o)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(mat); return poe(bpy.data.objects.new(nome, me))
def _loft(nome, aneis, tampa=True):
    n = len(aneis[0]); v = [p for a in aneis for p in a]; f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(aneis) - 1) for i in range(n)]
    if tampa: f += [tuple(reversed(range(n))), tuple(range((len(aneis) - 1) * n, len(aneis) * n))]
    return malha(nome, v, f)
def _cano(nome, eixo, raios, n=40, achata=1.):
    """tubo com raio variável ao longo de um eixo 3D"""
    E, R = curva(eixo, 40), curva([(r,) for r in raios], 40); an = []
    for i, p in enumerate(E):
        t = (Vector(E[min(40, i + 1)]) - Vector(E[max(0, i - 1)])).normalized(); a = t.cross(Vector((0, 1, 0))).normalized(); b = t.cross(a); an.append([tuple(Vector(p) + a * math.cos(q) * R[i][0] + b * math.sin(q) * R[i][0] * achata) for q in (2 * PI * k / n for k in range(n))])
    return _loft(nome, an)
def _preso(m):
    """cópia do material que lê a posição de repouso: a textura acompanha o corpo em vez de escorregar"""
    n = m.name + '_preso'
    if n in bpy.data.materials: return bpy.data.materials[n]
    c = m.copy(); c.name = n; t = c.node_tree; a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'repouso'
    for l in [l for l in t.links if l.from_node.type == 'TEX_COORD' and l.from_socket.name == 'Object']: t.links.new(a.outputs['Vector'], l.to_socket)
    return c
class Oficial:
    def __init__(s, nome='oficial', roupa='oficial', rosto=(1., 1., 1.), tom=1., cabelo=(.020, .012, .008), barba=None, triste=0., bone=True):
        """roupa: oficial | vigia | terno; rosto = (nariz, queixo, orelhas); tom = cor da pele; barba: None | 'bigode' | 'cheia'"""
        s.roupa_, s.rosto_, s.barba, s.cabelo, s.triste, s.bone = roupa, rosto, barba, cabelo, triste, bone
        with bpy.data.libraries.load(CORPO) as (a, b): b.objects = [n for n in a.objects if n.startswith('GEO-body_male_stylized')]
        obs = {o.name.split('.')[1] + o.name.split('.')[2][0] if '.eye' in o.name else 'corpo': o for o in b.objects}; s.c = c = obs['corpo']; [poe(o) for o in obs.values()]; c.location = (0, 0, 0); s.nome = nome; me = c.data; me.materials.clear(); me.materials.append(pele(tom, cabelo)); me.shade_smooth(); s._feicao(me)
        s.v = v = np.array([p.co[:] for p in me.vertices]); fs = np.empty(len(me.polygons), int); me.attributes['.sculpt_face_set'].data.foreach_get('value', fs); s.set = {}
        for p, k in zip(me.polygons, fs): s.set.setdefault(int(k), set()).update(p.vertices)
        s._esqueleto(); s._pesos(); s._roupa(); s._rosto(obs)
        # some com o corpo que a farda cobre
        cob = {k for k in s.set if k in (256, 257, 258, 259, 260, 263, 262, 288, 316, 317, 318, 319, 320, 321, 322)}; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); cen = [f.calc_center_median() for f in bm.faces]; fora = [bm.faces[i] for i, k in enumerate(fs) if (int(k) in cob and not (int(k) == 262 and cen[i].z < .96)) or (s.bone and cen[i].z > 1.735) or (1.0 < cen[i].z < 1.462)]; bmesh.ops.delete(bm, geom=fora, context='FACES'); bm.to_mesh(me); bm.free(); s.bone or s._cabeleira(me); s._repouso(c)
    def _cabeleira(s, me):
        """sem chapéu: o cabelo ganha volume, com mechas penteadas para trás"""
        a = me.attributes['tinta']; g = np.zeros(len(me.vertices)); k = np.zeros(len(me.vertices)); alvo = range(len(me.vertices)) if a.domain == 'POINT' else [l.vertex_index for l in me.loops]
        for i, d in zip(alvo, a.data): g[i] += d.color[1]; k[i] += 1
        g /= np.maximum(k, 1); ns = [v.normal.copy() for v in me.vertices]
        for v, m, n in zip(me.vertices, g, ns):
            if m > .02 and v.co.z > 1.60: p = v.co; al = clamp((p.z - 1.62) / .12); me_ = noise.noise(Vector((p.x * 95, p.y * 9, p.z * 22))) * .0035; v.co = p + n * m * (.004 + .013 * al + me_)
    def _feicao(s, me):
        nz, qx, orl = s.rosto_
        for p in me.vertices:
            c = p.co; x, y, z = c
            if z < 1.45: continue
            k = math.exp(-(x / .030) ** 2 - ((z - 1.592) / .026) ** 2) * clamp((-y - .115) / .03); c.y += (y + .125) * (nz - 1) * k; c.x *= 1 + (nz - 1) * .7 * k
            k = clamp((1.575 - z) / .05) * clamp((z - 1.47) / .03) * clamp((-y + .02) / .05); c.x *= 1 + (qx - 1) * k; c.y -= .03 * (qx - 1) * k * clamp(-y / .1)
            k = clamp((abs(x) - .098) / .012) * clamp((.045 - abs(y + .004)) / .01); c.x -= math.copysign((abs(x) - .098) * (1 - orl) * k, x)
            if s.triste: a = abs(x); k = math.exp(-((a - .034) / .013) ** 2 - ((z - 1.541) / .012) ** 2) * (y < -.09); c.z -= .0085 * k * s.triste; k = math.exp(-((a - .040) / .034) ** 2 - ((z - 1.655) / .013) ** 2) * (y < -.08); c.z -= (.0055 * k) * s.triste * (.4 + a / .04 * .6)
    def _elo(s, a, b, lado=1): i = [k for k in s.set[a] & s.set[b] if s.v[k, 0] * lado > 0]; return Vector(s.v[i].mean(0))
    def _esqueleto(s):
        A = bpy.data.armatures.new(s.nome); s.a = poe(bpy.data.objects.new(s.nome, A)); bpy.context.view_layer.objects.active = s.a; bpy.ops.object.mode_set(mode='EDIT'); E = A.edit_bones; s.J = J = {}
        def osso(n, a, b, pai=None, z=(0, -1, 0), cola=False): e = E.new(n); e.head, e.tail = a, b; e.align_roll(Vector(z)); e.parent = E[pai] if pai else None; e.use_connect = cola; J[n] = (Vector(a), Vector(b)); return e
        osso('quadril', (0, .005, .92), (0, .0, 1.05)); osso('coluna', (0, 0, 1.05), (0, .0, 1.22), 'quadril'); osso('peito', (0, 0, 1.22), (0, .015, 1.43), 'coluna'); osso('pescoco', (0, .015, 1.44), (0, -.01, 1.535), 'peito'); osso('cabeca', (0, -.01, 1.535), (0, -.02, 1.79), 'pescoco')
        for L, k in (('.L', 1), ('.R', -1)):
            m = lambda p: Vector((p.x * k, p.y, p.z)) if False else p; ob = Vector((.168 * k, .022, 1.365)); co, pu = s._elo(263, 262, k), s._elo(262, 273, k); jo, to = s._elo(256, 257, k), s._elo(257, 288, k); to.z = .085; to.y += .012; qa = Vector((.082 * k, .0, .885)); bo = Vector((.135 * k, -.105, .022)); po = Vector((.150 * k, -.180, .016))
            osso('ombro' + L, (.03 * k, .01, 1.40), ob, 'peito'); osso('braco' + L, ob, co, 'ombro' + L); osso('ante' + L, co, pu, 'braco' + L); pm = Vector(s.v[[i for i in s.set[273] if s.v[i, 0] * k > 0]].mean(0)); mo = pu + (pm - pu) * 1.7; dentro = (-k, 0, -.35); osso('mao' + L, pu, mo, 'ante' + L, dentro)
            for d, q in DEDOS.items():
                j0 = s._elo(273, q[0], k); j1, j2 = s._elo(q[0], q[1], k), s._elo(q[1], q[2], k); P = s.v[[i for i in s.set[q[2]] if s.v[i, 0] * k > 0]]; j3 = Vector(P[np.argmax(((P - np.array(j2)) ** 2).sum(1))]); z = dentro if d != 'polegar' else (-.4 * k, 1, 0); osso(d + '1' + L, j0, j1, 'mao' + L, z); osso(d + '2' + L, j1, j2, d + '1' + L, z); osso(d + '3' + L, j2, j3, d + '2' + L, z)
            osso('coxa' + L, qa, jo, 'quadril'); osso('canela' + L, jo, to, 'coxa' + L); osso('pe' + L, to, bo, 'canela' + L, (0, 0, 1)); osso('bico' + L, bo, po, 'pe' + L, (0, 0, 1))
        bpy.ops.object.mode_set(mode='OBJECT'); s.p = s.a.pose.bones
        for b in s.p: b.rotation_mode = 'XYZ'
    def _pesos(s):
        bpy.ops.object.select_all(action='DESELECT'); s.c.select_set(True); s.a.select_set(True); bpy.context.view_layer.objects.active = s.a; bpy.ops.object.parent_set(type='ARMATURE_AUTO'); s.kd = KDTree(len(s.v)); [s.kd.insert(p, i) for i, p in enumerate(s.v)]; s.kd.balance(); s.w = [{s.c.vertex_groups[g.group].name: g.weight for g in p.groups if g.weight > .004} for p in s.c.data.vertices]
    def veste(s, o, osso=None, mapa=None):
        """prende uma peça ao esqueleto: um osso só, ou pesos copiados do corpo"""
        gr = {}
        for i, p in enumerate(o.data.vertices):
            w = {osso: 1.} if osso else {}
            if not osso:
                for _, k, d in s.kd.find_n(p.co, 10):
                    for n, x in s.w[k].items(): w[n] = w.get(n, 0) + x / (d * d + 2e-4)
                if mapa: w = mapa(p.co, w)
                t = sum(w.values()); w = {n: x / t for n, x in w.items() if x / t > .01}
            for n, x in w.items(): (gr.get(n) or gr.setdefault(n, o.vertex_groups.new(name=n))).add([i], x, 'REPLACE')
        s._repouso(o); m = o.modifiers.new('osso', 'ARMATURE'); m.object = s.a; o.parent = s.a; return o
    def _repouso(s, o):
        me = o.data; a = me.attributes.new('repouso', 'FLOAT_VECTOR', 'POINT'); c = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', c); a.data.foreach_set('vector', c); [me.materials.__setitem__(i, _preso(m)) for i, m in enumerate(me.materials) if m]
    def _raio(s, z, sets, jan=.018):
        I = np.array([i for k in sets for i in s.set[k]]); P = s.v[I]; P = P[np.abs(P[:, 2] - z) < jan]; q = np.arctan2(P[:, 1] + .015, P[:, 0]); r = np.hypot(P[:, 0], P[:, 1] + .015); T = np.linspace(-PI, PI, 72, False); out = np.array([max([x for x, a in zip(r, q) if abs((a - t + PI) % (2 * PI) - PI) < .16] or [0]) for t in T]); g = np.exp(-(np.arange(-9, 10) / 3.) ** 2); g /= g.sum(); return np.convolve(np.r_[out[-9:], out, out[:9]], g, 'valid')
    def _roupa(s):
        A_, C_ = COR[s.roupa_]; azul, calca_m = (lambda: pano(A_)), (lambda: pano(C_)); of = s.roupa_ == 'oficial'; vg = s.roupa_ == 'vigia'
        T = np.linspace(-PI, PI, 72, False); anel = lambda r, z: [(math.cos(t) * a, math.sin(t) * a - .015, z) for t, a in zip(T, r)]; J = s.J
        # paletó: tronco + mangas fundidos numa peça só
        zs = np.linspace(.745, 1.445, 36); R = np.array([s._raio(z, (259, 258, 256) if z < 1.33 else (259, 6)) for z in zs]); g = np.exp(-(np.arange(-4, 5) / 1.8) ** 2); g /= g.sum(); R = np.apply_along_axis(lambda c: np.convolve(np.r_[[c[0]] * 4, c, [c[-1]] * 4], g, 'valid'), 0, R); folga = np.interp(zs, [.745, .9, 1.04, 1.25, 1.38, 1.445], [.040, .028, .024, .024, .016, .006]); an = [anel(r + f, z) for r, f, z in zip(R, folga, zs)]; pcs = [_loft('t', an)]
        for L, k in (('.L', 1), ('.R', -1)): o, c, p = J['braco' + L][0], J['ante' + L][0], J['mao' + L][0]; d = (p - c).normalized(); pcs.append(_cano('m', [tuple(o + Vector((-.055 * k, 0, .012))), tuple(o + Vector((.012 * k, 0, -.012))), tuple(o.lerp(c, .5)), tuple(c), tuple(c.lerp(p, .55)), tuple(p + d * .012)], [.066, .073, .066, .059, .054, .050])); pcs.append(_cano('i', [(.0, .012, 1.392), (.05 * k, .012, 1.392), (.11 * k, .016, 1.378), (.165 * k, .020, 1.352)], [.050, .056, .060, .062], achata=1.12))
        pal = _aplica(_junta(pcs, 'paleto', azul()), ('REMESH', dict(mode='VOXEL', voxel_size=.0065)), ('SMOOTH', dict(factor=.5, iterations=14))); pal.data.materials.clear(); pal.data.materials.append(azul()); s.pal = pal
        bv = BVHTree.FromObject(pal, bpy.context.evaluated_depsgraph_get()); s.bv = bv
        def cola(nome, poli, mat, d=.003, esp=.004, passo=.006, chanfro=.0012):
            """peça chata recortada (contorno em x,z) e colada na frente do paletó"""
            from mathutils.geometry import delaunay_2d_cdt as tri, intersect_point_tri_2d
            P = [Vector(p) for p in poli]; bor = []; [bor.extend([a.lerp(b, i / n) for i in range(n)]) for a, b in zip(P, P[1:] + P[:1]) for n in [max(1, int((b - a).length / passo))]]; x0, x1, z0, z1 = min(p.x for p in P), max(p.x for p in P), min(p.y for p in P), max(p.y for p in P)
            def den(q): c = False; [c := not c for a, b in zip(P, P[1:] + P[:1]) if (a.y > q.y) != (b.y > q.y) and q.x < (b.x - a.x) * (q.y - a.y) / (b.y - a.y) + a.x]; return c
            mi = [q for i in range(int((x1 - x0) / passo)) for j in range(int((z1 - z0) / passo)) for q in [Vector((x0 + (i + .5) * passo, z0 + (j + .5) * passo))] if den(q) and min((q - b).length for b in bor) > passo * .6]; n = len(bor); vv, _, ff, *_ = tri(bor + mi, [(i, (i + 1) % n) for i in range(n)], [], 1, 1e-5); V = []
            for q in vv: h = bv.ray_cast(Vector((q.x, -1, q.y)), Vector((0, 1, 0))); hp = h[0] or bv.find_nearest(Vector((q.x, -.1, q.y)))[0]; no = h[1] or Vector((0, -1, 0)); V.append(tuple(hp + no * (d + esp)))
            o = malha(nome, V, [tuple(f) for f in ff], mat); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); (sum(f.normal.y for f in bm.faces) > 0) and bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return _aplica(o, ('SOLIDIFY', dict(thickness=esp + d + .002, offset=-1)), ('BEVEL', dict(width=chanfro, segments=2, limit_method='ANGLE', angle_limit=.9)))
        so = []; so.append(cola('camisa', [(-.050, 1.450), (.050, 1.450), (.030, 1.33), (.004, 1.235), (-.012, 1.24), (-.036, 1.33)], branco(), .0, .002)); so.append(cola('gravata', [(-.011, 1.432), (.011, 1.432), (.013, 1.40), (.021, 1.27), (.0, 1.236), (-.021, 1.27), (-.013, 1.40)], liso('seda', (.010, .012, .018), .35), .003, .004))
        frente = [(-.020, 1.235), (.046, 1.33), (.100, 1.20), (.098, 1.0), (.092, .755), (-.030, .752)]; so.append(cola('trespasse', [(.0, 1.232), (.075, 1.262), (.103, 1.17), (.100, 1.0), (.094, .752), (-.086, .752), (-.090, 1.0), (-.080, 1.13)], azul(), .0005, .0035))
        so.append(cola('lapelaE', [(.050, 1.452), (.066, 1.442), (.080, 1.395), (.074, 1.383), (.122, 1.372), (.098, 1.285), (.045, 1.232), (.0, 1.208), (.012, 1.26), (.036, 1.345)], azul(), .004, .005)); so.append(cola('lapelaD', [(-x, z) for x, z in [(.050, 1.452), (.066, 1.442), (.080, 1.395), (.074, 1.383), (.122, 1.372), (.098, 1.285), (.045, 1.222), (.010, 1.20), (.012, 1.26), (.036, 1.345)]], azul(), .003, .005))
        for k in (-1, 1): so.append(cola('bolso', [(k * .068, .905), (k * .150, .912), (k * .150, .872), (k * .068, .864)], azul(), .001, .004))
        s.presas = so
        # gola dobrada, colarinho e nó
        def volta(nome, pts, mat, r0, r1): a = [[(math.cos(t) * r, math.sin(t) * r * .98 - .005 + dy, z - .030 * max(0, -math.sin(t)) ** 2) for t in T] for r, z, dy in pts]; return _aplica(_loft(nome, a, False), ('SOLIDIFY', dict(thickness=.004, offset=0))) if mat is None else (lambda o: (o.data.materials.append(mat), _aplica(o, ('SOLIDIFY', dict(thickness=.004, offset=0))))[1])(_loft(nome, a, False))
        s.veste(volta('colarinho', [(.071, 1.440, .012), (.068, 1.470, .006), (.067, 1.494, .0), (.070, 1.497, .0), (.076, 1.470, .006)], branco(), 0, 0), 'pescoco'); s.veste(volta('gola', [(.074, 1.445, .014), (.074, 1.472, .010), (.079, 1.480, .010), (.090, 1.462, .014), (.104, 1.436, .018)], azul(), 0, 0), 'peito')
        no = torno('no', curva([(0, -.016), (.010, -.014), (.015, .004), (.017, .013), (0, .018)], 20), liso('seda', (.010, .012, .018), .35), 24); no.data.transform(Matrix.Translation((0, -.094, 1.437)) @ Matrix.Diagonal((1, .7, 1, 1))); s.veste(no, 'peito')
        if vg:                                                                             # cachecol de lã em duas voltas
            tr_ = pano((.13, .030, .022), 34., .95, .3)
            for q, (r0, z0, inc, esp) in enumerate(((.090, 1.462, .30, .024), (.095, 1.436, .22, .025))): cx_ = _cano('cachecol', [(math.cos(a) * r0 * 1.05, math.sin(a) * r0 * 1.0 - .012, z0 + inc * .1 * math.sin(a + q)) for a in np.linspace(-PI / 2 + q, 1.5 * PI + q, 26)], [esp] * 26, 18, 1.25); cx_.data.materials.append(tr_); s.veste(cx_, 'pescoco' if q == 0 else 'peito')
            pt_ = _cano('ponta', [(.030, -.100, 1.43), (.040, -.150, 1.38), (.050, -.158, 1.28), (.052, -.150, 1.18)], [.018, .030, .034, .034], 18, .35); pt_.data.materials.append(tr_); s.veste(pt_, 'peito')
        # botões e galões
        bt = [(0, .0058)] + [(.0118 * math.sin(a), .0010 + .0048 * math.cos(a)) for a in (PI / 2 * i / 8 for i in range(1, 8))] + [(.0125, .0004), (.0138, .0012), (.0142, .0), (.0135, -.0015), (.0, -.0015)]
        for z in (1.185, 1.085, .985, .885):
            for x in (-.058, .066): h = bv.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0))); b = torno('botao', bt, ouro() if of else liso('chifre', (.03, .02, .015), .35), 32); b.data.transform(Matrix.Translation(h[0] + h[1] * .0065) @ h[1].to_track_quat('Z', 'Y').to_matrix().to_4x4()); s.veste(b)
        for L, k in (('.L', 1), ('.R', -1)):
            c, p = J['ante' + L][0], J['mao' + L][0]; d = (p - c).normalized()
            for q in ((.030, .046) if of else ()): o = p - d * q; a = d.cross(Vector((0, 1, 0))).normalized(); b = d.cross(a); lin = []; [lin.append((lambda h: tuple(h[0] + h[1] * .0012))(bv.find_nearest(o + (a * math.cos(t) + b * math.sin(t)) * .09))) for t in np.linspace(0, 2 * PI, 64, False)]; g_ = tubo('galao', lin, .0036, ouro(), None, True, 4); m_ = bpy.data.meshes.new_from_object(g_.evaluated_get((bpy.context.view_layer.update(), bpy.context.evaluated_depsgraph_get())[1])); bpy.data.objects.remove(g_); gl = poe(bpy.data.objects.new('galao', m_)); m_.shade_smooth(); s.veste(gl, 'ante' + L)
            cos = torno('forro', [(.046, -.004), (.049, .0), (.049, .004)], couro(), 40)
            bpy.data.objects.remove(cos)
        # barra do paletó aberta: tira a tampa de baixo e dá espessura
        def abre(o, z, esp): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < z], context='FACES'); bm.to_mesh(o.data); bm.free(); return _aplica(o, ('SOLIDIFY', dict(thickness=esp, offset=-1)))
        def pesa(p, w):
            L = '.L' if p.x > 0 else '.R'; o, c = J['braco' + L]; pu = J['ante' + L][1]; u, v = (c - o).normalized(), (pu - c).normalized(); q = clamp(((p - o).dot(u) - .045) / .08) * (1 if abs(p.x) > .17 + .0 * p.z else 0)
            if q > 0 and (p - c).length < .32 and abs(p.x) > .20: e = suave(clamp(((p - c).dot((u + v).normalized()) + .055) / .11)); m = {'braco' + L: 1 - e, 'ante' + L: e}; t = sum(w.values()); w = {n: w.get(n, 0) / t * (1 - q) + m.get(n, 0) * q for n in {**w, **m}}
            elif p.z < 1.0 and abs(p.x) < .24: t = sum(w.values()); b = lerp(.85, .5, clamp((.95 - p.z) / .2)) * suave(clamp((1.02 - p.z) / .10)); w = {n: x / t * (1 - b) for n, x in w.items() if not n.startswith(('mao', 'ante', 'braco'))}; w['quadril'] = w.get('quadril', 0) + b
            return w
        abre(pal, .752, .005); s.veste(pal, None, pesa); [s.veste(o, None, pesa) for o in s.presas]
        # calça
        zc = np.linspace(.80, 1.0, 12); pcs = [_loft('q', [anel(s._raio(z, (258, 256, 259)) + .012, z) for z in zc])]
        for L, k in (('.L', 1), ('.R', -1)): q, j, t = J['coxa' + L][0], J['canela' + L][0], J['pe' + L][0]; pcs.append(_cano('c', [(q.x - .004 * k, q.y, .93), (q.x, q.y - .005, .82), tuple(q.lerp(j, .55)), tuple(j), tuple(j.lerp(t, .5)), (t.x, t.y - .006, .030)], [.070, .092, .083, .072, .070, .078], achata=1.06))
        cal = _aplica(_junta(pcs, 'calca', calca_m()), ('REMESH', dict(mode='VOXEL', voxel_size=.0065)), ('SMOOTH', dict(factor=.5, iterations=10))); cal.data.materials.clear(); cal.data.materials.append(calca_m()); V = cal.data.vertices
        for p in V:                                                                       # vinco na frente e dobra sobre o sapato
            L = '.L' if p.co.x > 0 else '.R'; j, t, q = J['canela' + L][0], J['pe' + L][0], J['coxa' + L][0]; z = p.co.z; cx = lerp(t.x, j.x, clamp((z - t.z) / (j.z - t.z))) if z < j.z else lerp(j.x, q.x, clamp((z - j.z) / (q.z - j.z))); vin = math.exp(-((p.co.x - cx) / .011) ** 2) * clamp((.84 - z) / .1) * .007; p.co.y += vin * (-1 if p.co.y < .01 else 1); a = math.atan2(p.co.y - .03, p.co.x - cx); p.co += Vector((math.cos(a), math.sin(a), 0)) * .006 * math.sin((z - .05) * 95 + 1.6 * math.cos(a * 1.5)) * math.exp(-((z - .105) / .055) ** 2)
        cheia = poe(bpy.data.objects.new('calca_cheia', cal.data.copy())); s.veste(cheia); cheia.hide_render = True; abre(cal, .038, .004); s.cal = cal; s.veste(cal)
        for o, d in [(pal, .007)] + [(o, .013) for o in s.presas]:                          # a perna empurra o paletó em vez de furar
            g = o.vertex_groups.new(name='barra'); [g.add([p.index], clamp((1.0 - p.co.z) / .06), 'REPLACE') for p in o.data.vertices if p.co.z < 1.0 and abs(p.co.x) < .26]; m = o.modifiers.new('fora', 'SHRINKWRAP'); m.target = cheia; m.wrap_method = 'NEAREST_SURFACEPOINT'; m.wrap_mode = 'OUTSIDE'; m.offset = d; m.vertex_group = 'barra'; m = o.modifiers.new('alisa', 'SMOOTH'); m.factor = .5; m.iterations = 6; m.vertex_group = 'barra'
        # sapatos: pé inflado e alisado + sola
        for L, k in (('.L', 1), ('.R', -1)):
            I = sorted(i for q in (288, 316, 317, 318, 319, 320, 321, 322) for i in s.set[q] if s.v[i, 0] * k > 0); bm = bmesh.new(); bm.from_mesh(s.c.data); I = set(I); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(q.index in I for q in f.verts)], context='FACES'); bmesh.ops.delete(bm, geom=[q for q in bm.verts if not q.link_faces], context='VERTS'); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary]); [setattr(q, 'co', q.co + q.normal * .0095) for q in bm.verts]; me = bpy.data.meshes.new('sapato'); bm.to_mesh(me); bm.free()
            sp = _aplica(poe(bpy.data.objects.new('sapato', me)), ('REMESH', dict(mode='VOXEL', voxel_size=.005)), ('SMOOTH', dict(factor=.5, iterations=26))); sp.data.materials.clear(); sp.data.materials.append(couro()); [setattr(p.co, 'z', max(p.co.z, .006)) for p in sp.data.vertices]; s.veste(sp)
            from mathutils.geometry import convex_hull_2d
            P = [Vector((p.co.x, p.co.y)) for p in sp.data.vertices if p.co.z < .045]; H = [P[i] for i in convex_hull_2d(P)]; cx = sum(H, Vector((0, 0))) / len(H); sola = _loft('sola', [[(cx.x + (p.x - cx.x) * e, cx.y + (p.y - cx.y) * e, z) for p in H] for e, z in ((.97, -.006), (1.02, -.004), (1.025, .008), (.99, .012))]); sola.data.materials.append(liso('sola', (.018, .012, .009), .6)); sola.data.shade_flat(); s.veste(sola)
    def _rosto(s, obs):
        c = s.c; me = c.data; t = me.color_attributes.new('tinta', 'FLOAT_COLOR', 'POINT'); boca = [Vector(s.v[i]) for i in s.set[49]]
        for p in me.vertices:                                                             # pálpebra de cima mais baixa: olhar calmo
            if p.co.y < -.08: p.co.z -= .0085 * math.exp(-((p.co.z - 1.652) / .011) ** 2 - ((abs(p.co.x) - .0406) / .030) ** 2); p.co.y -= .002 * math.exp(-((p.co.z - 1.645) / .008) ** 2 - ((abs(p.co.x) - .0406) / .026) ** 2)
        labio = set(s.set[47]) | set(s.set[48])
        for i, p in enumerate(me.vertices):
            x, y, z = p.co; r = 0.
            if z > 1.45: r = .55 * math.exp(-((abs(x) - .062) / .026) ** 2 - ((z - 1.585) / .024) ** 2) * (y < -.05) + .5 * math.exp(-(x / .02) ** 2 - ((z - 1.588) / .016) ** 2) * (y < -.14); r += .8 * math.exp(-(max(0, abs(x) - .018) / .012) ** 2 - ((z - 1.541) / .0085) ** 2) * (y < -.12)
            if z < .95 and abs(x) > .3: r = max(r, .35)
            linha_ = 1.655 + .035 * suave(clamp((-y - .02) / .10)); cab = suave(clamp((z - linha_) / .012)) if y < .0 else suave(clamp((z - lerp(1.655, 1.545, clamp(y / .05))) / .014)); cos_ = suave(clamp((z - 1.605) / .02)) * suave(clamp((y + .055) / .015)) * (abs(x) > .085); orelha = i in s.set[29]; h = 0. if orelha else max(cab, cos_)
            t.data[i].color = (clamp(r), h, 0, 1)
        for k, L in (('eyeL', 1), ('eyeR', -1)): o = obs[k]; o.data.materials.clear(); o.data.materials.append(olho()); o.data.shade_smooth(); m_ = o.matrix_world.copy(); o.parent = None; o.matrix_world = m_; s.veste(o, 'cabeca')
        # sobrancelhas: fios
        bv = BVHTree.FromObject(c, bpy.context.evaluated_depsgraph_get()); rd = random.Random(2); cu = bpy.data.curves.new('fios', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .00055; cu.bevel_resolution = 1
        for k in (-1, 1):
            for i in range(210):
                u = rd.random() ** 1.15; x = lerp(.017, .066, u); z = 1.670 + .012 * math.sin(u * PI * .72) - .010 * u ** 3 + rd.uniform(-.0052, .0052) * (1 - .6 * u); h = bv.ray_cast(Vector((x * k, -1, z)), Vector((0, 1, 0)))
                if not h[0]: continue
                d = Vector((k * (.5 + u), 0, .75 * (1 - u * 1.3))).normalized(); sp = cu.splines.new('POLY'); sp.points.add(2); c0 = rd.uniform(.007, .012)
                for j, q in enumerate(sp.points): f = j / 2; q.co = (*(h[0] + d * c0 * f + h[1] * (.0008 + .0022 * f * (1 - f * .5))), 1); q.radius = 1 - f * .75
        def fio(h, d, c0, r=.0006, caido=.0):
            sp = cu.splines.new('POLY'); sp.points.add(3)
            for j, q in enumerate(sp.points): f = j / 3; q.co = (*(h[0] + d * c0 * f + h[1] * (.0008 + .0040 * f * (1 - f * .6)) + Vector((0, 0, -caido * c0 * f * f))), 1); q.radius = (1 - f * .75) * r / .00055
        if s.barba:
            for i in range(1500): x = rd.uniform(-.036, .036); z = 1.5605 - .008 * (abs(x) / .036) ** 1.5 + rd.uniform(-.0055, .0060); h = bv.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0))); h[0] and fio(h, Vector((math.copysign(.9, x) * min(1, abs(x) / .01), -.1, -.55)).normalized(), rd.uniform(.010, .016), caido=.3)
        if s.barba == 'cheia':
            for i in range(9000):
                a = rd.uniform(-1.95, 1.95); z = rd.uniform(1.475, 1.60); lim = lerp(1.520, 1.612, clamp((abs(a) - .35) / 1.1)); bx = math.sin(a); 
                if z > lim or (abs(a) < .42 and 1.527 < z): continue
                o_ = Vector((bx * .4, -.03 - math.cos(a) * .4, z)); h = bv.ray_cast(o_, (Vector((0, -.03, z)) - o_).normalized())
                if h[0] and h[0].z < 1.63: fio(h, Vector((bx * .25, -.25, -1)).normalized(), rd.uniform(.014, .024), .0007, .2)
        cu.materials.append(liso('pelo%.3f' % s.cabelo[0], tuple(x * (1.6 if s.barba else 1) for x in s.cabelo), .5)); o = poe(bpy.data.objects.new('fios', cu)); bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); s.veste(poe(bpy.data.objects.new('sobrancelha', m)), 'cabeca')
        if not s.bone: return
        if s.roupa_ != 'oficial': return s._gorro()
        # quepe
        T = [2 * PI * i / 96 for i in range(96)]; cy = -.020; M = Matrix.Translation((0, 0, 1.690)) @ Matrix.Rotation(-.10, 4, 'X') @ Matrix.Translation((0, 0, -1.690)); s.quepe = []
        def an(rx, ry, z, dz=0, dy=0): return [tuple(M @ Vector((math.cos(t) * rx, math.sin(t) * ry + cy + dy, z + dz * -math.sin(t)))) for t in T]
        def peca(nome, a, mat, tampa=False, esp=None): o = _loft(nome, a, tampa); o.data.materials.append(mat); esp and _aplica(o, ('SOLIDIFY', dict(thickness=esp, offset=0)), ('BEVEL', dict(width=.0008, segments=2))); s.quepe.append(s.veste(o, 'cabeca')); return o
        peca('faixa', [an(.1085, .1275, 1.686), an(.1095, .1285, 1.690), an(.1095, .1285, 1.728), an(.1085, .1275, 1.733)], pano((.010, .011, .014), 90.), esp=.003)
        cop = curva([(.107, .126, 1.730, 0), (.116, .136, 1.737, .002), (.137, .160, 1.757, .008), (.143, .166, 1.770, .011), (.138, .161, 1.779, .012), (.110, .130, 1.785, .011), (.06, .07, 1.787, .009), (.002, .002, 1.787, .008)], 40); peca('copa', [an(a, b, z, d, -.004) for a, b, z, d in cop], branco()); peca('vivo', [an(.1435 + .002 * math.cos(q), .1665 + .002 * math.cos(q), 1.770 + .002 * math.sin(q), .011, -.004) for q in (2 * PI * i / 8 for i in range(9))], branco())
        V, F, nu, nw = [], [], 48, 12
        for j in range(nw + 1):
            for i in range(nu + 1): a = -PI / 2 + (i / nu - .5) * 2.25; w = j / nw; al = .062 * math.cos((i / nu - .5) * PI) ** .7 if 0 < i < nu else 0; V.append(tuple(M @ Vector((math.cos(a) * (.1085 + al * w * .9), math.sin(a) * (.1275 + al * w) + cy, 1.690 - .034 * w ** 1.25 * al / .062 + .010 * abs((i / nu - .5) * 2) ** 2 * w))))
        F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nw) for i in range(nu)]; ab = malha('aba', V, F, couro()); _aplica(ab, ('SOLIDIFY', dict(thickness=.0035, offset=0)), ('BEVEL', dict(width=.0012, segments=3))); s.quepe.append(s.veste(ab, 'cabeca'))
        cord = [tuple(M @ Vector((math.cos(a) * .1125, math.sin(a) * .1315 + cy, 1.6965))) for a in (-PI / 2 + (i / 60 - .5) * 2.4 for i in range(61))]
        def solido(o): bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); m.transform(o.matrix_world); n = o.name; bpy.data.objects.remove(o); m.shade_smooth(); s.quepe.append(s.veste(poe(bpy.data.objects.new(n, m)), 'cabeca'))
        solido(tubo('cordao', cord, .0032, ouro(), None, False, 6))
        for k in (-1, 1): b = torno('bq', [(0, .003), (.004, .0025), (.006, 0), (0, 0)], ouro(), 20); p = cord[0 if k < 0 else -1]; b.data.transform(Matrix.Translation(p) @ Vector((k, -.4, 0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()); s.quepe.append(s.veste(b, 'cabeca'))
        # emblema: coroa de louros e âncora
        F0 = M @ Matrix.Translation((0, -.1515, 1.712)); lou = []
        for k in (-1, 1):
            for i in range(9): a = -PI / 2 + k * (.25 + i * .30); f = torno('f', curva([(0, -.0052), (.0019, -.001), (.0014, .003), (0, .0056)], 10), ouro(), 10); f.data.transform(F0 @ Matrix.Translation((math.cos(a) * .0135, 0, math.sin(a) * .0135)) @ Matrix.Rotation(-(a + k * PI / 2) + k * .35 + PI / 2, 4, 'Y')); lou.append(f)
        pts = lambda P: [tuple(F0 @ Vector((x, -.001, z))) for x, z in P]
        for o in lou: s.quepe.append(s.veste(o, 'cabeca'))
        for P, r, fe in (([(0, -.0075), (0, .0065)], .0011, 0), ([(-.0042, .0035), (.0042, .0035)], .0009, 0), ([(.0062 * math.cos(a), -.002 + .0062 * math.sin(a)) for a in (PI + PI * i / 14 for i in range(15))], .0011, 0), ([(.0017 * math.cos(a), .0082 + .0017 * math.sin(a)) for a in (2 * PI * i / 14 for i in range(14))], .0007, 1)): solido(tubo('ancora', pts(P), r, ouro(), None, bool(fe), 4))
    def _gorro(s):
        T = [2 * PI * i / 120 for i in range(120)]
        if s.roupa_ == 'vigia':                                                              # gorro de tricô com barra dobrada
            m = Nos('trico' + s.nome); at = m.obj((1, 1, 1)); w = m.no('ShaderNodeTexWave', {'Vector': at, 'Scale': 1.}, wave_type='BANDS').outputs[1]; f = m.ruido(240, 3, .7); m.set(Base_Color=m.mistura(f, (.012, .018, .032), (.035, .048, .078)), Roughness=.95, Normal=m.relevo(f, .5, .002), Sheen_Weight=.4); m = m.m
            perf = curva([(.1075, .1265, 1.672), (.1150, .1340, 1.676), (.1165, .1355, 1.700), (.1140, .1330, 1.722), (.1085, .1275, 1.724), (.1100, .1290, 1.745), (.1020, .1200, 1.785), (.080, .095, 1.818), (.045, .054, 1.836), (.001, .001, 1.840)], 70)
            an = [[(math.cos(t) * a * (1 + .010 * math.cos(60 * t) * min(1, a / .06)), math.sin(t) * b * (1 + .010 * math.cos(60 * t) * min(1, a / .06)) - .018, z - .022 * math.sin(t) * -1 * .4 + .0015 * math.sin(z * 900)) for t in T] for a, b, z in perf]; o = _loft('gorro', an, False); o.data.materials.append(m); s.veste(o, 'cabeca'); return
        m = pano((.060, .046, .034), 60.); M = Matrix.Translation((0, 0, 1.69)) @ Matrix.Rotation(-.12, 4, 'X') @ Matrix.Translation((0, 0, -1.69))    # boina de aba
        perf = curva([(.108, .127, 1.688, 0, 0), (.112, .131, 1.700, 0, 0), (.135, .158, 1.722, .004, -.012), (.138, .166, 1.742, .010, -.018), (.118, .145, 1.764, .016, -.014), (.07, .09, 1.776, .012, -.008), (.001, .001, 1.779, .006, -.004)], 50); o = _loft('boina', [[tuple(M @ Vector((math.cos(t) * a, math.sin(t) * b - .020 + dy, z + dz * math.sin(t) * -1 * -1 + .004 * noise.noise(Vector((math.cos(t) * a * 30, math.sin(t) * b * 30, z * 30))))) ) for t in T] for a, b, z, dz, dy in perf], False); o.data.materials.append(m); s.veste(o, 'cabeca')
        nu, nw = 40, 8; V = []
        for j in range(nw + 1):
            for i in range(nu + 1): u = i / nu - .5; a = -PI / 2 + u * 2.1; w = j / nw; al = .050 * max(0, math.cos(u * PI)) ** .6; V.append(tuple(M @ Vector((math.cos(a) * (.110 + al * w * .8), math.sin(a) * (.129 + al * w) - .020, 1.692 - .020 * w ** 1.3 * al / .05))))
        ab = malha('aba', V, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nw) for i in range(nu)], m); _aplica(ab, ('SOLIDIFY', dict(thickness=.007, offset=0)), ('BEVEL', dict(width=.002, segments=3))); s.veste(ab, 'cabeca')
    # ---------- pose ----------
    def alcanca(s, L, alvo, cotovelo=(0, 0, -1), palma=None, dedos=None):
        """leva o pulso até 'alvo' (mundo); cotovelo = para onde o cotovelo aponta; palma e dedos = direções (mundo) da palma e dos dedos"""
        bpy.context.view_layer.update(); W = s.a.matrix_world; inv = W.inverted(); R3 = inv.to_3x3(); T = inv @ Vector(alvo); o = s.p['braco' + L].head.copy(); a, b = s.p['braco' + L].bone.length, s.p['ante' + L].bone.length; d = T - o; n = clamp(d.length, abs(a - b) + .01, (a + b) * .998); u = d.normalized(); T = o + u * n
        cv = R3 @ Vector(cotovelo); cv = (cv - u * cv.dot(u)).normalized(); ca = clamp((a * a + n * n - b * b) / (2 * a * n), -1, 1); E = o + u * a * ca + cv * a * math.sqrt(1 - ca * ca)
        def poe_(nm, y, z, loc): y = y.normalized(); z = (z - y * z.dot(y)).normalized(); x = y.cross(z); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = loc; s.p[nm].matrix = M; bpy.context.view_layer.update()
        fr = -cv; poe_('braco' + L, E - o, fr, o); poe_('ante' + L, T - E, fr, E)
        if palma is not None: dd = R3 @ Vector(dedos) if dedos is not None else T - E; poe_('mao' + L, dd, R3 @ Vector(palma), T)
    def ponta(s, L, dedo='indicador', j='3'): return s.a.matrix_world @ s.p[dedo + j + L].tail
    def olha(s, alvo, peso=1., torce=.35):
        """vira pescoço e cabeça para um ponto do mundo"""
        bpy.context.view_layer.update(); q = s.p['cabeca']; B = (s.a.matrix_world @ s.p['peito'].matrix @ s.p['peito'].bone.matrix_local.inverted()).to_3x3(); d = B.inverted() @ (Vector(alvo) - s.a.matrix_world @ (q.head + Vector((0, 0, .1)))); d.normalize(); yaw = clamp(math.atan2(d.x, -d.y), -1.2, 1.2) * peso; pit = clamp(math.asin(-d.z), -.6, .8) * peso
        s.rot('pescoco', pit * torce, -yaw * torce, 0); s.rot('cabeca', pit * (1 - torce), -yaw * (1 - torce), 0)
    def zera(s):
        for b in s.p: b.rotation_euler = (0, 0, 0); b.location = (0, 0, 0)
    def rot(s, n, x=0, y=0, z=0): s.p[n].rotation_euler = (x, y, z)
    def mao(s, L, curl=.35, pol=.3, cada=None):
        for i, d in enumerate(('indicador', 'medio', 'anelar', 'minimo')): c = (cada or {}).get(d, curl * (1 + .08 * i)); [s.rot(d + str(j) + L, c * f) for j, f in ((1, .8), (2, 1.1), (3, .75))]
        [s.rot('polegar' + str(j) + L, pol * f) for j, f in ((1, .5), (2, .6), (3, .7))]
    def perna(s, L, alvo, pe=0., quad=(0, 0, 0), bico=0.):
        """alvo = tornozelo (y para a frente negativo, z) no espaço do corpo; ângulos por lei dos cossenos"""
        q, j, t = s.J['coxa' + L][0], s.J['canela' + L][0], s.J['pe' + L][0]; a, b = (j - q).length, (t - j).length; dy, dz = alvo[0] - q.y - quad[1], alvo[1] - q.z - quad[2]; d = clamp(math.hypot(dy, dz), .1, (a + b) * .9995); th = math.atan2(-dy, -dz); k0 = lambda u, v: math.atan2(-(v.y - u.y), -(v.z - u.z)); ang = math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1)); jo = math.acos(clamp((a * a + b * b - d * d) / (2 * a * b), -1, 1)); h = th + ang; c = h - (PI - jo)
        s.rot('coxa' + L, h - k0(q, j)); s.rot('canela' + L, (c - k0(j, t)) - (h - k0(q, j))); s.rot('pe' + L, pe - (c - k0(j, t))); s.rot('bico' + L, bico)
def _solta(o): m = o.matrix_world.copy(); bpy.context.view_layer.update(); m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); return o
def passo(o, d, chao=lambda x: 0., C=1.24, apoio=.60, giro=.13, quad=-.045, peso=1.):
    """um instante da caminhada: d = distância andada, chao(d) = altura do piso; peso 0 = parado de pé. Devolve (altura do quadril em relação ao piso sob ele, balanço)"""
    f = d / C; h0 = chao(d); inc = lambda x: math.atan((chao(x - .05) - chao(x + .05)) / .1); incl = inc(d); baixo = (quad - .020 * (1 - math.cos(4 * PI * f)) / 2 - .02 * math.tan(incl)) * peso - .006; osc = math.sin(2 * PI * f) * peso; o.p['quadril'].location = (0, 0, 0)
    for L, df in (('.L', 0.), ('.R', .5)):
        p = (f + df) % 1.
        if p < apoio: rel = lerp(.5 * apoio, -.5 * apoio, p / apoio) * C; pt = lerp(.32, 0, suave(clamp(p / .10))) - .75 * suave(clamp((p - .38) / (apoio - .38))) ** 1.4; alt = 0
        else: u = (p - apoio) / (1 - apoio); rel = lerp(-.5 * apoio, .5 * apoio, u * u * (3 - 2 * u) * .75 + u * .25) * C; pt = lerp(-.75, .32, suave(clamp(u * 1.15))); alt = .075 * math.sin(PI * u) ** 1.2
        rel *= peso; pt *= peso; alt *= peso; cal, bal = .062, .125; i_ = inc(d + rel); y0 = -rel; z0 = chao(d + rel) - h0; a = pt - i_
        if pt < 0: py, pz = y0 - bal * math.cos(i_), z0 - bal * math.sin(i_); ank = (py + bal * math.cos(a) + .085 * math.sin(a), pz - bal * math.sin(a) + .085 * math.cos(a))
        else: py, pz = y0 + cal * math.cos(i_), z0 + cal * math.sin(i_); ank = (py - cal * math.cos(a) + .085 * math.sin(a), pz + cal * math.sin(a) + .085 * math.cos(a))
        bico = max(0, -pt) * (1.12 if p < apoio else 1 - suave(clamp((p - apoio) / (1 - apoio) * 2.2))); o.perna(L, (ank[0], ank[1] + alt + .10 * max(0, -pt) ** 2 * (.35 if p < apoio else 0) - baixo), a, bico=bico)
    o.rot('quadril', 0, giro * osc * .5, .03 * osc); o.rot('coluna', .05 * peso, -giro * osc * .8, -.03 * osc); o.rot('peito', .03 * peso, -giro * osc * .7, -.01 * osc); return baixo, osc
