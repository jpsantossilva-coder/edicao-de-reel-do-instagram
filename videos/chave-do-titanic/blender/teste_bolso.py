import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from base import *; from chave import *
a = sys.argv[sys.argv.index('--') + 1:]; limpa(); bolso(); g, k, p, _ = chave(); g.scale = (1.25,) * 3; g.location = (.02, -.1, .84); g.rotation_euler = (0, .1, 0); p.location.y = -.2; p.rotation_euler = (.06, -.04, 0)
luz((-5.2, -5.5, 6.6), (0, 0, 1), 1050, (1, .85, .68), 3.0); luz((5.5, -2.6, 3.4), (0, 0, 1.2), 520, (.55, .74, 1), 1.0, tam2=4.5); luz((-1.2, -8.5, 4.6), (0, -.4, .9), 330, (1, .90, .76), 3.2, tam2=1.1); luz((-6, -1.5, .4), (0, 0, .8), 150, (.7, .82, 1), .7, tam2=4)
mundo((.35, .45, .62), .10); camera((.4, -9.45, 1.05), (0, 0, 1.3), foco=(0, -.42, 1.0), abertura=.055); render(a[0], int(a[1]), float(a[2]))
