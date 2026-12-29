# Marcador en blanco y negro puro, estilo xilografia: la carta cerrada, con los zapatos, el pasto y el agua que se dejan la noche del 5. No muestra nada de lo que hay adentro.
# Piso de lajas irregulares, cada una con su rayado, para que el tracker no lo confunda con la puerta (vetas) ni con el mapa (costas). Uso: marker.py <salida.png>
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from grabado import *
OUT = sys.argv[1]; rng = np.random.default_rng(12); warp, fine = fbm(4, 5, 3, 61), fbm(16, 20, 3, 62)
def rot(q, deg, x, y, k=1): a = np.radians(deg); return [(x + k * (u * np.cos(a) - v * np.sin(a)), y + k * (u * np.sin(a) + v * np.cos(a))) for u, v in q]
def put(m, v=1, edge=17, rim=0):      # figura con contorno
    global img; img = lay(img, grow(m, 2 * edge + 1), rim); img = lay(img, m, v)

# ── piso de lajas
pts = []
while len(pts) < 62:
    q = rng.uniform((20, 20), (1580, 1980))
    if all(np.hypot(*(q - p)) > 172 for p in pts) or rng.random() < .0004: pts.append(q)
wx, wy = X + 16 * warp + 5 * fine, Y + 16 * fbm(5, 6, 3, 63) + 5 * fine; d1 = np.full((H, W), 1e9, np.float32); d2 = d1.copy(); who = np.zeros((H, W), int)
for i, (x, y) in enumerate(pts): d = np.hypot(wx - x, wy - y); near = d < d1; d2 = np.where(near, d1, np.minimum(d2, d)); who = np.where(near, i, who); d1 = np.where(near, d, d1)
gap = d2 - d1; img = np.zeros((H, W), np.float32)
for i, (x, y) in enumerate(pts):
    a, w, p = rng.uniform(0, PI), rng.choice([.20, .30, .42, .55, .66]), rng.uniform(21, 28); kind = i % 4; u = (X - x) * np.cos(a) + (Y - y) * np.sin(a)
    f = u / p + .5 * warp + .25 * fine if kind < 2 else np.hypot(X - x - 60 * np.cos(a), Y - y - 60 * np.sin(a)) / p + .4 * fine if kind == 2 else u / p + .55 * np.sin((-(X - x) * np.sin(a) + (Y - y) * np.cos(a)) / 34)
    img = np.where(who == i, carve(f, np.clip(w + .18 * fine, .14, .74)), img)
img = np.where((gap > 20) & (gap < 34), 1, np.where(gap <= 20, 0, img)).astype(np.float32)      # canto claro y junta oscura

# ── la carta, del lado de la solapa
EX, EY, DG, EW, EH = 800, 690, -5, 1290, 860; R_ = lambda q: rot(q, DG, EX, EY); w, h = EW / 2, EH / 2
sh = poly(rot([(-w, -h), (w, -h), (w, h), (-w, h)], DG, EX + 26, EY + 34)); img = lay(img, grow(sh, 25), 0)
env = poly(R_([(-w, -h), (w, -h), (w, h), (-w, h)])); put(env, 1, 15)
c, s_ = np.cos(np.radians(DG)), np.sin(np.radians(DG)); U = (X - EX) * c + (Y - EY) * s_; V = -(X - EX) * s_ + (Y - EY) * c      # coordenadas sobre el papel
# borde de correo aereo, con el ritmo cambiado en cada lado
ed = np.minimum(w - np.abs(U), h - np.abs(V)); per = np.where(w - np.abs(U) < h - np.abs(V), V * np.sign(U) * 1.13, U * np.sign(V)); img = lay(img, env * S(5, 9, ed) * S(47, 43, ed), carve((per + ed * .8) / np.where(V < 0, 62, 79), np.where(U < 0, .50, .62), .04)); img = lay(img, env * S(3, 0, np.abs(ed - 52) - 3), 0)
# dobleces de abajo y solapa
for q in ([(-w + 58, h - 58), (-40, 40)], [(w - 58, h - 58), (60, 34)]): img = lay(img, stroke(R_(q), 7), 0)
flap = poly(R_(spl([(-w + 54, -h + 54), (-w * .52, -h * .36), (-90, 78), (0, 120), (96, 74), (w * .52, -h * .36), (w - 54, -h + 54)]))); shade = grow(flap, 61) * (1 - flap) * env * (ed > 52); img = lay(img, shade, carve((U * .5 + V) / 17, .50)); img = lay(img, grow(flap, 15) * (1 - flap) * (ed > 52), 0); img = lay(img, flap, 1); img = lay(img, (shrink(flap, 27) - shrink(flap, 37)) * (V > -h + 74), 0)
side_ = env * (1 - grow(flap, 71)) * (ed > 74) * (V < 372 - (w - 58 - np.abs(U)) * .60 - 24); img = lay(img, side_ * S(150, 190, np.abs(U)), carve((V + 7 * np.sin(U / 60 + (U > 0) * 2) + 12 * warp) / np.where(U < 0, 25, 31), np.clip(1.02 - (np.abs(U) - 150) / 900, .50, .82)))      # sombra de los costados
# firulete a pluma en la solapa
for k in (-1, 1):
    for q, t in (([(70, -250), (190, -318), (330, -300), (372, -238), (310, -206), (268, -244), (300, -272)], 11), ([(120, -210), (200, -196), (250, -150), (214, -112), (170, -130), (186, -160)], 9), ([(392, -330), (450, -340), (496, -320)], 9)): img = lay(img, stroke(R_(spl([(k * a, b - 30 + (k > 0) * 10) for a, b in q])), t), 0)
def star(x, y, r, a0=0, n=4, inn=.34): return poly(R_([(x + (r if i % 2 == 0 else r * inn) * np.sin(a0 + i * PI / n), y - (r if i % 2 == 0 else r * inn) * np.cos(a0 + i * PI / n)) for i in range(2 * n)]))
img = lay(img, star(0, -268, 58), 0); img = lay(img, star(-430, -262, 22, .3), 0)
# lacre con corona
LX, LY = R_([(4, 96)])[0]; an = np.arctan2(Y - LY, X - LX); rr = np.hypot(X - LX, Y - LY); blob = S(2, -2, rr - 142 - 11 * np.sin(an * 5 + 1) - 7 * np.sin(an * 9 + 2) - 5 * np.sin(an * 3)); put(blob, 0, 13, 1)
img = lay(img, S(2, -2, np.abs(rr - 118) - 4), 1); img = lay(img, blob * S(127, 131, rr) * S(-.2, .2, np.sin(an - 2.2)), 1 * (np.abs(np.sin(an * 14)) > .55))
cr = poly(rot([(-72, 42), (-84, -34), (-44, 0), (-28, -62), (0, -8), (30, -66), (46, -2), (84, -38), (72, 42)], DG - 4, LX, LY)); img = lay(img, cr, 1)
for x, y in ((-86, -46), (-28, -76), (31, -80), (86, -50)): img = lay(img, disc(*rot([(x, y)], DG - 4, LX, LY)[0], 11), 1)
img = lay(img, stroke(rot([(-70, 60), (70, 60)], DG - 4, LX, LY), 13), 1)
for x in (-40, 0, 40): img = lay(img, disc(*rot([(x, 22)], DG - 4, LX, LY)[0], 9), 0)
# destinatario
def text(rows, x, y, dg, w_, h_, font='C:/Windows/Fonts/ROCKB.TTF'): return tilt(words(w_, h_, rows, font), *R_([(x, y)])[0], dg - DG)
img = lay(img, text([('PARA LOS REYES MAGOS', 70, 60, 0)], 4, 322, 0, 960, 120), 0)
# estampilla y matasellos, sobre el angulo de arriba a la derecha
sx, sy = R_([(508, -330)])[0]; st = rot([(-100, -122), (100, -122), (100, 122), (-100, 122)], 9, sx, sy); stamp = poly(st)
for i in range(4):
    a, b = np.array(st[i]), np.array(st[(i + 1) % 4]); n = 6 if i % 2 == 0 else 7
    for k in range(n): stamp = stamp * (1 - disc(*(a + (b - a) * (k + .5) / n), 11))
put(stamp, 1, 13); inner = poly(rot([(-74, -96), (74, -96), (74, 96), (-74, 96)], 9, sx, sy)); img = lay(img, inner, 0)
moon = disc(sx - 8, sy - 22, 50) * (1 - disc(sx + 18, sy - 34, 44)); img = lay(img, moon, 1)
for x, y, r in ((42, -58, 8), (30, 4, 6), (-52, 38, 6), (52, -18, 5)): img = lay(img, disc(sx + x, sy + y, r), 1)
img = lay(img, tilt(words(150, 60, [('5 ENE', 44, 30, 0)]), sx - 10, sy + 64, -9), 1)
mx, my = R_([(268, -372)])[0]; r_ = np.hypot(X - mx, Y - my); pm = np.maximum(S(3, 0, np.abs(r_ - 78) - 4), S(3, 0, np.abs(r_ - 54) - 3)) * env; img = lay(img, disc(mx, my, 96) * env, 1); img = lay(img, pm, 0)
for k in range(4): img = lay(img, stroke([(mx + 82 + i * 7, my - 42 + k * 27 - i * .55 + 8 * np.sin(i * .62 + k * .3)) for i in range(18)], 7) * env * (1 - grow(stamp, 27)), 0)
img = lay(img, tilt(words(100, 50, [('8 PM', 33, 25, 0)]), mx, my, 6), 0)

# ── zapatos de chico, vistos de arriba
def shoe(x, y, dg, k, flip):
    global img; P = lambda q: rot([(a * flip, b) for a, b in q], dg, x, y, k); sole = poly(P(spl([(-6, -232), (58, -212), (92, -140), (88, -40), (66, 50), (72, 140), (52, 212), (0, 236), (-54, 212), (-72, 140), (-74, 40), (-92, -60), (-88, -150), (-52, -216), (-6, -232)]))); put(sole, 1, 15)
    up = shrink(sole, 31); img = lay(img, up, 0); img = lay(img, shrink(sole, 41), carve((X * .5 * flip + Y) / 19, .36)); toe = poly(P(spl([(-6, -196), (44, -182), (66, -128), (0, -104), (-66, -132), (-46, -184), (-6, -196)]))); img = lay(img, grow(toe, 13), 0); img = lay(img, toe, 1)
    hole = poly(P(spl([(0, 18), (42, 34), (48, 120), (34, 184), (0, 200), (-36, 184), (-48, 120), (-42, 34), (0, 18)]))); img = lay(img, grow(hole, 25), 1); img = lay(img, hole, 0); tongue = poly(P([(-30, -92), (30, -92), (36, 60), (0, 74), (-36, 60)])); img = lay(img, grow(tongue, 13), 0); img = lay(img, tongue, 1)
    for i in range(4): b = -76 + i * 32; img = lay(img, stroke(P([(-50, b), (50, b + 14)]), int(25 * k)), 0); img = lay(img, stroke(P([(-50, b), (50, b + 14)]), int(13 * k)), 1); [exec('img = lay(img, disc(*P([(q, z)])[0], 11 * k), 1); img = lay(img, disc(*P([(q, z)])[0], 5 * k), 0)', globals(), dict(P=P, q=q, z=z, k=k)) for q, z in ((-54, b), (54, b + 14))]
    for q in ([(0, 40), (-50, 6), (-96, 26), (-84, 66), (-34, 58), (0, 40)], [(0, 40), (46, 14), (98, 44), (80, 82), (30, 64), (0, 40)], [(0, 40), (-26, 92), (-64, 118)], [(0, 40), (34, 96), (52, 142)]): L = P(spl(q)); img = lay(img, stroke(L, int(27 * k)), 0); img = lay(img, stroke(L, int(12 * k)), 1)
shoe(268, 1590, -13, 1.10, 1); shoe(500, 1628, 8, 1.10, -1)

# ── atado de pasto
gx, gy = 850, 1560
for i in range(64):
    side = 1 if i % 5 else -1; a = rng.normal(0, .42) + .22; L = rng.uniform(210, 340) * (1 if side > 0 else .52); b = rng.uniform(-.35, .35); x0 = gx + rng.uniform(-34, 34); q = spl([(x0, gy), (x0 + side * L * .5 * np.sin(a), gy - side * L * .5 * np.cos(a)), (x0 + side * L * np.sin(a + b), gy - side * L * np.cos(a + b))], 10); n = len(q); nr = np.gradient(q, axis=0); nr = np.stack([-nr[:, 1], nr[:, 0]], 1) / (np.hypot(*nr.T)[:, None] + 1e-6); wd = (12 * (1 - np.linspace(0, 1, n) ** 2.2) + 1.5)[:, None]; m = poly([*(q + nr * wd), *(q - nr * wd)[::-1]]); img = lay(img, grow(m, 13), 0); img = lay(img, m, 1)
tie = poly(rot([(-62, -20), (64, -26), (66, 20), (-60, 26)], 6, gx, gy)); put(tie, 0, 9, 1); img = lay(img, shrink(tie, 9), carve((X + Y * .4) / 21, .55))
for q in ([(0, 0), (54, 44), (112, 30), (104, -16), (50, -14), (0, 0)], [(0, 0), (30, 70), (20, 128)], [(0, 0), (66, 64), (92, 122)]): L = rot(spl(q), 0, gx + 26, gy); img = lay(img, stroke(L, 27), 0); img = lay(img, stroke(L, 11), 1)

# ── balde con agua y un reflejo
bx, by = 1262, 1600; rr = np.hypot(X - bx, Y - by); an = np.arctan2(Y - by, X - bx); put(disc(bx, by, 222), 1, 15); img = lay(img, disc(bx, by, 208) - disc(bx, by, 180), carve(an * 23 / PI + .15 * warp, .60, .06)); img = lay(img, disc(bx, by, 172), 0)
q = np.hypot((X - bx + 46) * 1.0, (Y - by - 30) * 1.25); img = lay(img, disc(bx, by, 160), carve((q + 9 * np.sin(an * 3 + 1) + 14 * warp) / 37, np.clip(.62 - q / 420, .16, .6)))
gl = poly(spl([(bx + 36, by - 128), (bx + 98, by - 96), (bx + 128, by - 30), (bx + 104, by - 22), (bx + 76, by - 74), (bx + 28, by - 104), (bx + 36, by - 128)])); put(gl, 1, 11)
for s in (-1, 1): e = (bx + s * 226 * np.cos(.25), by + s * 226 * np.sin(.25)); put(disc(*e, 30), 1, 13); img = lay(img, disc(*e, 13), 0)
hd = spl([(bx - 219, by - 56), (bx - 214, by + 120), (bx - 90, by + 250), (bx + 90, by + 268), (bx + 206, by + 180), (bx + 219, by + 56)], 20); img = lay(img, stroke(hd, 45), 0); img = lay(img, stroke(hd, 19), 1)

# ── zanahorias para los que vienen con hambre, y migas
def carrot(x, y, dg, k):
    global img; m = poly(rot(spl([(0, -34), (90, -30), (200, -8), (232, 4), (196, 16), (86, 34), (0, 34), (-16, 0), (0, -34)]), dg, x, y, k))
    for q in ([(-8, 0), (-60, -30), (-120, -64)], [(-8, 0), (-76, 0), (-138, -8)], [(-8, 0), (-56, 34), (-104, 60)]): L = rot(spl(q), dg, x, y, k); img = lay(img, stroke(L, 43), 0); img = lay(img, stroke(L, 25), 1); img = lay(img, stroke(L[4:-4], 6), 0)
    put(m, 1, 13)
    for a, b in ((34, -1), (80, 1), (124, -1), (160, 1)): img = lay(img, stroke(rot([(a, b * 28), (a + 5, b * 4)], dg, x, y, k), 8), 0)
carrot(1010, 1268, 17, 1.0); carrot(980, 1852, -12, 1.05)
# ── cartelito
lx, ly = 316, 1262; tg = poly(rot([(-226, -54), (214, -60), (222, 50), (-220, 58)], 5, lx, ly)); put(tg, 1, 13); img = lay(img, shrink(tg, 17) - shrink(tg, 25), 0); img = lay(img, tilt(words(420, 100, [('¿YA LLEGARON?', 47, 52, 0)]), lx - 1, ly, -5), 0)
finish(img, 2100, OUT)
