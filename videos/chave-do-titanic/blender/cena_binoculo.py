"""Entre os planos 4 e 5 (narração 51.95 a 54.55 s): o mar sem lua visto pelo binóculo. A máscara de dois círculos entra na pós"""
from base import *; import cena_mar as M
def monta():
    c = M.monta(); fora = [o for o in bpy.data.objects if o.name.startswith(('titanic', 'fleet', 'lee', 'cesto', 'armario', 'chave', 'sino', 'puf', 'lz', 'lua', 'SEM', 'ICEBERG', 'pilar', 'palavra'))]; todos = set()
    for o in fora: todos.add(o); todos.update(o.children_recursive)
    c['fora'] = [o for o in todos if o.type != 'ARMATURE']; c['movem'] = [c['cam']]; return c
def exposicao(t): return .75
def mascara(t): return suave(rampa(t, 52.0, 52.2)) if t < 54 else 1 - suave(rampa(t, 54.28, 54.46))
def anima(c, t):
    if 'feito' not in c: M.anima(c, 26.3); c['noite'].default_value = 1; c['forca'].default_value = 1.; [setattr(l, 'hide_render', True) for l in [c['sol'], *c['perto'], *c['gl']]]; c['lua_l'].hide_render = False; c['lua_l'].data.energy = 5e5; [setattr(o, 'hide_render', True) for o in c['fora']]; c['gelo'].hide_render = False; c['feito'] = 1
    c['mar'].move(t, .010, [], None, .22); g = lerp(-3.2, 9.5, suave(rampa(t, 51.7, 54.9))) + .30 * math.sin(t * 2.1) + .12 * math.sin(t * 5.3); e = -.9 + .28 * math.sin(t * 1.7 + 1) + .10 * math.sin(t * 6.1); a, b = math.radians(g), math.radians(e); p = Vector((0, -150, 27)); d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))
    al = p + d * 300; filma(c['cam'], [(0, (*p, *al, 13)), (99, (*p, *al, 13))], t, al, .05, .02 * math.sin(t * 1.3))
