"""Armário dos vigias, telefone, balança, martelo e redoma. Frente virada para -Y"""
from base import *; import figura as F, rampa as R
@material
def tinta_branca(): s = Nos('tinta_branca'); a = s.ruido(9, 7, .6); q = s.rampa(s.quina(.004), (.006, 0.), (.05, 1.)); l = s.rampa(s.ruido(38, 5, .7), (.54, 0.), (.66, 1.)); d = s.mat('MULTIPLY', q, l); return s.set(Base_Color=s.mistura(d, s.mistura(s.rampa(a, (.35, 0.), (.8, .35)), (.74, .73, .69), (.56, .53, .46)), (.16, .10, .06)), Roughness=s.mat('ADD', .30, s.mat('MULTIPLY', a, .2)), Normal=s.relevo(d, .5, -.0008, s.relevo(a, .15, .002)), Coat_Weight=.35, Coat_Roughness=.18).m
@material
def feltro(cor=(.010, .016, .030)): s = Nos('feltro'); f = s.ruido(260, 4, .7); return s.set(Base_Color=s.mistura(f, tuple(x * .6 for x in cor), tuple(x * 1.5 for x in cor)), Roughness=.95, Sheen_Weight=.5, Normal=s.relevo(f, .5, .001)).m
lat = lambda: F.liso('latao_o', (.72, .47, .17), .24, 1.)
def gravada(txt, larg, alt, tam, pai=None, prof=.004):
    """plaquinha de latão com letras gravadas (rebaixo escuro)"""
    g = vazio('placa', pai); caixa('chapa', (larg, prof, alt), (0, 0, 0), lat(), g, .0015, 3); fo = bpy.data.fonts.load(os.path.join(PASTA, 'franklin.ttf'), check_existing=True); c = bpy.data.curves.new(txt, 'FONT'); c.body = txt; c.font = fo; c.size = tam; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_character = 1.08; c.extrude = .0002; o = poe(bpy.data.objects.new(txt, c), g); c.materials.append(F.liso('gravado_o', (.030, .018, .008), .7, .2)); o.rotation_euler = (PI / 2, 0, 0); o.location = (0, -prof / 2 - .0002, 0)
    for x in (-1, 1): b = torno('paraf', [(0, .0016), (.0022, .0013), (.0030, 0)], lat(), 16, g); b.rotation_euler = (PI / 2, 0, 0); b.location = (x * (larg / 2 - .006), -prof / 2, 0)
    return g
def armario(L=.46, H=.64, P=.24):
    """devolve (grupo, porta, fenda): a porta gira no vazio 'porta' (dobradiça à esquerda); fenda = ponto da fechadura no espaço da porta"""
    g = vazio('armario'); b = tinta_branca(); e = .018
    for n, t, l in (('cima', (L, P, e), (0, 0, H / 2 - e / 2)), ('baixo', (L, P, e), (0, 0, -H / 2 + e / 2)), ('esq', (e, P - .001, H - 2 * e + .002), (-L / 2 + e / 2, .0005, 0)), ('dir', (e, P - .001, H - 2 * e + .002), (L / 2 - e / 2, .0005, 0)), ('fundo', (L - 2 * e + .002, e, H - 2 * e + .002), (0, P / 2 - e / 2, 0))): caixa(n, t, l, b, g, .004, 4)
    caixa('forro', (L - 2 * e - .002, .004, H - 2 * e - .002), (0, P / 2 - e - .003, 0), feltro(), g, 0); caixa('aba', (L + .05, P + .05, .020), (0, -.01, H / 2 + .009), b, g, .006, 4)
    p = vazio('porta', g, (-L / 2, -P / 2, 0)); w = L; caixa('folha', (w, .022, H), (w / 2, -.011, 0), b, p, .004, 4)
    for t, l in (((w - .07, .008, .016), (w / 2, -.025, H / 2 - .045)), ((w - .07, .008, .016), (w / 2, -.025, -H / 2 + .045)), ((.016, .008, H - .09), (.035, -.025, 0)), ((.016, .008, H - .09), (w - .035, -.025, 0))): caixa('friso', t, l, b, p, .003, 3)
    for z in (-.2, .2): caixa('dobra', (.055, .004, .05), (.020, -.024, z), lat(), p, .0012, 2); torno('pino', [(.007, -.03), (.007, .03), (0, .032)], lat(), 20, p).location = (-.004, -.024, z)
    pl = gravada("CROW'S NEST", .24, .052, .030, p); pl.location = (w / 2, -.025, .155); fx = Vector((w - .115, -.024, -.035)); es = torno('espelho', curva([(0, .0030), (.028, .0032), (.032, .0050), (.036, .0050), (.040, .0020), (.041, 0)], 24), lat(), 48, p); es.location = fx; es.rotation_euler = (PI / 2, 0, 0)
    ne = F.liso('buraco', (.002, .002, .002), .9); bu = torno('furo', [(0, .0036), (.0062, .0036)], ne, 24, p); bu.location = fx; bu.rotation_euler = (PI / 2, 0, 0); caixa('fenda', (.0052, .0006, .022), fx + Vector((0, -.0036, -.012)), ne, p, 0)
    return g, p, fx
def telefone():
    """telefone de bordo: caixa de mogno, campainhas, bocal e fone de latão. ~0,46 m de altura"""
    g = vazio('telefone'); mg = tex('black_walnut_veneer_01', (3, 3, 3), rug=.6, tom=(.44, .20, .12), verniz=.7); l = lat(); pt = F.liso('baquelite', (.012, .011, .011), .22, 0., .8)
    caixa('caixa', (.20, .10, .36), (0, 0, 0), mg, g, .012, 5); caixa('base', (.235, .012, .42), (0, .052, 0), mg, g, .008, 4); caixa('tampa', (.165, .012, .20), (0, -.052, -.055), mg, g, .005, 4)
    for x in (-.048, .048): b = torno('sino', curva([(0, .030), (.018, .028), (.033, .018), (.039, .004), (.041, 0), (.038, -.001)], 30), l, 48, g); b.location = (x, -.052, .118); b.rotation_euler = (PI / 2, 0, 0); q = torno('eixo', [(0, .040), (.005, .039), (.006, .030)], l, 20, g); q.location = (x, -.052, .118); q.rotation_euler = (PI / 2, 0, 0)
    tubo('badalo', [(0, -.055, .085), (0, -.066, .112)], .0024, l, g); esf = torno('bola', [(.0075 * math.sin(a) or 1e-5, -.0075 * math.cos(a)) for a in (PI * i / 14 for i in range(15))], l, 20, g); esf.location = (0, -.067, .116)
    c = vazio('bocal', g, (0, -.055, -.03)); c.rotation_euler = (PI / 2, 0, 0); torno('corneta', curva([(.020, 0), (.022, .006), (.013, .012), (.012, .055), (.017, .070), (.030, .092), (.044, .110), (.047, .112), (.043, .109), (.028, .090), (.012, .070), (.006, .060)], 70), l, 64, c); torno('tela', [(0, .072), (.017, .073)], pt, 32, c); torno('flange', curva([(0, .004), (.030, .004), (.034, .002), (.035, 0)], 12), l, 48, c)
    ch = vazio('fone', g, (-.128, -.012, .02)); torno('fone', curva([(0, .112), (.024, .112), (.027, .106), (.026, .098), (.014, .086), (.012, .02), (.013, .012), (.017, .008), (.016, -.002), (.006, -.008), (0, -.008)], 60), pt, 48, ch); [torno('anel', [(r, z - .002), (r + .002, z), (r, z + .002)], l, 48, ch) for r, z in ((.0265, .102), (.0125, .080), (.0165, .004))]; tubo('gancho', [(-.10, -.012, .075), (-.118, -.012, .075), (-.128, -.030, .078), (-.128, -.036, .088)], .0045, l, g)
    tubo('fio', [(-.128, -.012, .012), (-.130, -.014, -.05), (-.118, -.03, -.15), (-.075, -.045, -.19), (-.02, -.04, -.185), (0, -.02, -.178)], .0032, F.liso('fio_t', (.05, .02, .012), .8), g); mn = vazio('manivela', g, (.102, -.01, -.02)); tubo('braco', [(0, 0, 0), (.016, 0, 0), (.020, 0, -.006), (.020, 0, -.048), (.024, 0, -.052), (.030, 0, -.052)], .0042, l, mn); torno('punho', curva([(0, 0), (.009, .001), (.011, .012), (.008, .028), (0, .030)], 20), pt, 28, mn).matrix_local = Matrix.Translation((.028, 0, -.052)) @ Matrix.Rotation(PI / 2, 4, 'Y')
    for x in (-.085, .085): [setattr(o, 'location', (x, -.053, z)) or setattr(o, 'rotation_euler', (PI / 2, 0, 0)) for z in (-.165, .165) for o in [torno('pf', [(0, .002), (.004, .0015), (.005, 0)], l, 16, g)]]
    return g
