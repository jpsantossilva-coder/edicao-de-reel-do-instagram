"""Plano 6 (narração 63.55 a 68.45 s): a chave afunda no mar escuro e volta para dentro do bolso; o último quadro é o primeiro"""
from mathutils import Euler
from base import *; import cena_bolso as B, cena_leilao as Q
from chave import pendura
J = Q.JF; RZ = 1.25 / Q.E; VOLTA = 68.6                                    # 68.45 na narração = -0.15 no plano 1
K = [(63.4, (.0, -1.2, 19.2)), (63.62, (.0, -1.2, 18.9)), (64.6, (.25, -1.3, 15.6)), (65.6, (-.2, -1.2, 10.8)), (66.4, (-.05, -1.0, 6.9)), (67.0, (.02, -.62, 3.9)), (67.42, (.02, -.16, 1.55)), (67.66, (.02, -.10, .80)), (67.85, (.02, -.10, .84)), (68.6, (.02, -.10, .84))]
def _cam():
    r = lambda t: (lambda v, k: tuple(k[i] + (v[i] - Q.KP[i]) * RZ for i in range(3)) + tuple(k[i] + (v[3 + i] - Q.KP[i]) * RZ for i in range(3)) + (v[6],))(trilho(Q.CAM, t), trilho(K, t))
    return [(63.4, r(63.4)), (63.62, r(63.62)), (64.6, (.55, -9.4, 16.3, .15, 0, 15.6, 33)), (65.6, (.75, -9.6, 11.6, -.05, 0, 11.0, 32)), (66.4, (.70, -9.8, 7.4, 0, 0, 6.9, 31)), (67.0, (.62, -9.95, 4.0, 0, 0, 3.7, 30)), (67.6, (.58, -9.95, 1.55, 0, 0, 1.55, 29)), (68.45, B.CAM[0][1])]
CAM = _cam()
def monta():
    c = B.monta(); Q.mundo_azul(c, True); [setattr(o, 'hide_render', True) for o in c['pal'].children_recursive]; c['mar'].o.hide_render = True; c['g_'] = c['gotas']; c['gotas'] = []
    for g in c['g_']: [setattr(o, 'hide_render', True) for o in (getattr(g, 'o', None), ) if o]; [setattr(o[0] if isinstance(o, tuple) else o, 'hide_render', True) for o in getattr(g, 'L', [])]
    rd = random.Random(21); s = Nos('neve_mar'); s.set(Base_Color=(.40, .55, .60), Roughness=.9, Emission_Color=(.30, .60, .72), Emission_Strength=.10); b = torno('grao', [(math.sin(a) or 1e-4, -math.cos(a)) for a in (PI * i / 8 for i in range(9))], s.m, 10); me = b.data; bpy.data.objects.remove(b); c['neve'] = []
    for i in range(900): o = poe(bpy.data.objects.new('grao', me)); r = rd.uniform(.008, .030) * (1 if rd.random() < .93 else 2.0); o.scale = (r, r * rd.uniform(.5, 1), r); c['neve'].append((o, rd.uniform(-7, 7), rd.uniform(-8.6, 5), rd.uniform(1, 25), rd.uniform(0, 6)))
    s = Nos('bolha'); s.set(Base_Color=(1, 1, 1), Roughness=0., IOR=1.33, Transmission_Weight=1.); b = torno('bolha', [(math.sin(a) or 1e-4, -math.cos(a)) for a in (PI * i / 24 for i in range(25))], s.m, 36); bm_ = b.data; bpy.data.objects.remove(b); c['bol'] = []
    for i in range(150): o = poe(bpy.data.objects.new('bolha', bm_)); t0 = 63.35 + 3.2 * rd.random() ** 1.7; r = rd.uniform(.015, .055) * (1 if rd.random() < .85 else 1.9); c['bol'].append((o, t0, r, rd.uniform(-.55, .55), rd.uniform(-.5, .4), rd.uniform(-.5, 1.6), rd.uniform(0, 6), rd.uniform(2.6, 4.4)))
    c['ag'] = [luz((3.4, -4.6, 30), (0, 0, 10), 0, (.55, .86, 1), 8), luz((-9, -8, 12), (0, 0, 11), 0, (.12, .45, .80), 6)]; [setattr(l, 'visible_camera', False) for l in c['ag']]; c['acomp'] = [Vector((.3, -.3, 1.6)) * RZ, Vector((-.9, -.7, .2)) * RZ]; c['movem'] += c['ag']; return c
def anima(c, t):
    cam = c['cam']; B.anima(c, min(t - VOLTA, 1.0)); k, p = c['k'], c['pend']; fim = suave(rampa(t, 67.0, 67.75)); fm = suave(rampa(t, 67.52, 67.95)); c['mar_f'].default_value = 1 - fm; c['mar_v'].default_value = lerp(1., .9, fm); c['mar'].o.hide_render = t < 67.5
    rk0, rp0, pl0 = k.rotation_euler.to_quaternion(), p.rotation_euler.copy(), p.location.copy()
    if t < 67.95:
        P = Vector(trilho(K, t)); k.location = P; q = max(0, t - J); a = suave(rampa(t, 66.2, 67.3)); r0 = Euler((.42 * math.sin(q * 1.5) * min(1, q * 1.4), .85 * math.sin(q * 1.15) * min(1, q), 1.5 * math.sin(q * .75) * min(1, q))).to_quaternion(); k.rotation_euler = r0.slerp(rk0, a).to_euler(); k.scale = (1.25,) * 3; p.location = Vector((0, -.06, .62)).lerp(pl0, a); pendura(k, p, (-.35 * min(1, q) * (1 - a), .25 * math.sin(q * 2.3) * (1 - a), k.rotation_euler.z * (1 - a))); pa = p.rotation_euler.to_quaternion(); q2 = max(0, t - 67.66); alvo = Euler((rp0.x, rp0.y + .22 * math.sin(q2 * 13) * math.exp(-q2 * 6), rp0.z)).to_quaternion(); p.rotation_euler = pa.slerp(alvo, suave(rampa(t, 67.2, 67.6))).to_euler()
    for l, e in c['luz']: l.data.energy = e * fim
    kl = Vector(k.location)
    for l, o, e in zip(c['ag'], c['acomp'], (95 * RZ ** 2, 30 * RZ ** 2)): l.location = kl + o; l.rotation_euler = (kl + Vector((0, 0, .12 * RZ)) - l.location).to_track_quat('-Z', 'Y').to_euler(); l.data.size = .65 * RZ; l.data.energy = e * (1 - fim) * suave(rampa(t, 60, 61))
    for o, x, y, z, f in c['neve']: o.location = (x + .15 * math.sin(t * .8 + f), y, z + .12 * math.sin(t * .6 + f * 2) - .1 * (t - 65)); o.hide_render = fim > .97
    for o, t0, r, x, y, z, f, v in c['bol']: q = t - t0; K0 = Vector(trilho(K, t0)); vis = 0 < q < 2.6 and fim < .9; o.hide_render = not vis; o.location = K0 + Vector((x + .10 * math.sin(q * 6 + f), y, z + v * q)); o.scale = (r * min(1, q * 5) + 1e-4,) * 3
    foco = Vector(k.location) + Vector((0, -.1, .4)); f0 = Vector((0, -.42, 1.)); filma(cam, CAM, t, foco.lerp(f0, suave(rampa(t, 67.1, 67.8))), trilho([(63.4, (.016 * RZ,)), (64.4, (.12,)), (66.5, (.08,)), (68.2, (.055,))], t)[0])
