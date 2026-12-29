# Marcador en blanco y negro puro, estilo xilografia: el cerco visto desde afuera, tapado de hojas, con un cartel de peligro aranado y el candado abierto. No muestra que hay del otro lado.
# Hojas grandes de tres clases, en todas direcciones, para que el tracker no lo confunda con la puerta (vetas), el mapa (costas) ni la carta (lajas). Uso: marker.py <salida.png>
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from grabado import *
OUT = sys.argv[1]; rng = np.random.default_rng(31); warp, fine = fbm(4, 5, 3, 91), fbm(16, 20, 3, 92)
def rot(q, deg, x, y, k=1): a = np.radians(deg); return [(x + k * (u * np.cos(a) - v * np.sin(a)), y + k * (u * np.sin(a) + v * np.cos(a))) for u, v in q]
def put(m, v=1, edge=17, rim=0):      # figura con contorno
    global img; img = lay(img, grow(m, 2 * edge + 1), rim); img = lay(img, m, v)
img = carve(np.hypot(X + 200, Y - 2300) / 30 + .8 * warp, .16).astype(np.float32)

# ── hojas: a lo largo de u, ancho v; dg = hacia donde apunta
def axes(x, y, dg): a = np.radians(dg); return (X - x) * np.cos(a) + (Y - y) * np.sin(a), -(X - x) * np.sin(a) + (Y - y) * np.cos(a)
def ancha(x, y, dg, L, bend=0, w=.27, dark=.6):      # de platano: nervios finos
    global img; q = np.linspace(0, 1, 40); mid = np.stack([q * L, bend * L * q ** 2], 1); wd = L * w * np.sin(PI * q ** .72) ** .8; m = poly(rot([*(mid + np.stack([0 * wd, wd], 1)), *(mid - np.stack([0 * wd, wd], 1))[::-1]], dg, x, y)); u, v = axes(x, y, dg); v = v - bend * u ** 2 / L
    put(m, 1, 11); img = lay(img, shrink(m, 19), carve((u - np.abs(v) * .75) / 27 + .15 * warp, np.where(v > 0, dark, .36))); img = lay(img, stroke(rot(mid, dg, x, y), 27) * m, 0); img = lay(img, stroke(rot(mid, dg, x, y), 11), 1)
def monstera(x, y, dg, L):      # con tajos y agujeros
    global img; q = spl([(0, 0), (-.06, .22), (.10, .44), (.40, .50), (.72, .34), (1, 0), (.72, -.34), (.40, -.50), (.10, -.44), (-.06, -.22), (0, 0)]); m = poly(rot(q * L, dg, x, y)); u, v = axes(x, y, dg)
    for s in (-1, 1):
        for k, (a, b) in enumerate(((.14, .52), (.32, .60), (.50, .56), (.66, .42))): c = [(a * L, s * .15 * L), ((a + .10) * L, s * b * L), ((a + .185) * L, s * b * L)]; m = m * (1 - poly(rot(c, dg, x, y)))
    put(m, 1, 11); inner = shrink(m, 21)
    for s in (-1, 1): img = lay(img, inner * (v * s > 0), carve((u * 1.0 + np.abs(v) * -.9) / 23, .74 if s > 0 else .44))
    img = lay(img, stroke(rot([(0, 0), (.93 * L, 0)], dg, x, y), 23), 0); img = lay(img, stroke(rot([(-.1 * L, 0), (.93 * L, 0)], dg, x, y), 11), 1)
    for s in (-1, 1):
        for a in (.22, .43, .61): e = rot([(a * L, s * .075 * L)], dg, x, y)[0]; img = lay(img, disc(*e, .030 * L), 0)
def helecho(x, y, dg, L, bend):      # fronda de hojitas
    global img; q = np.linspace(0, 1, 26); mid = np.stack([q * L, bend * L * q ** 2], 1)
    for i in range(2, 26):
        t = np.degrees(np.arctan2(*(mid[i] - mid[i - 1])[::-1])); l = L * .26 * np.sin(PI * (q[i] * .86 + .12)) ** .7
        for s in (-1, 1): leaf = [(0, -.10 * l), (.45 * l, -.17 * l), (l, 0), (.45 * l, .14 * l), (0, .10 * l)]; p = rot(rot(leaf, t + s * 62, *mid[i]), dg, x, y); m = poly(p); img = lay(img, grow(m, 15), 0); img = lay(img, m, 1)
    img = lay(img, stroke(rot(mid, dg, x, y), 21), 0); img = lay(img, stroke(rot(mid, dg, x, y), 9), 1)
for x, y, dg, L, b in ((60, 420, -62, 430, .3), (420, 330, -100, 380, -.3), (1530, 560, -118, 470, .25), (760, 260, -70, 300, .2), (1120, 300, -48, 420, .3), (1560, 1240, -160, 460, -.2), (60, 1300, 30, 430, -.3), (820, 1500, 60, 470, .2), (1210, 1960, -75, 430, .2), (560, 1980, -115, 420, .25), (930, 120, 148, 400, .2), (60, 1230, 14, 420, -.2)): helecho(x, y, dg, L, b)
for x, y, dg, L, b, w, k in ((-40, 760, -38, 500, .15, .24, .62), (1640, 250, 168, 540, -.2, .22, .5), (760, 40, 160, 420, .2, .25, .66), (1650, 940, 200, 420, .2, .27, .58), (-60, 1640, -28, 560, .2, .24, .64), (1660, 1720, 205, 560, -.15, .23, .55), (640, 1330, 118, 520, -.15, .25, .60), (330, 2060, -48, 520, .2, .22, .5), (560, 420, -28, 560, .15, .22, .56), (420, 1230, 8, 640, .12, .17, .62), (1010, 1420, 160, 420, .2, .24, .5), (1080, 2080, -38, 420, .2, .25, .62), (60, 2010, -20, 420, .2, .22, .55)): ancha(x, y, dg, L, b, w, k)
for x, y, dg, L in ((230, 300, -140, 330), (1330, 180, -28, 330), (1440, 1420, 62, 360), (180, 1420, 128, 330), (900, 1800, 100, 330), (900, 330, -152, 300), (640, 1960, -60, 330)): monstera(x, y, dg, L)

# ── tres cables del cerco, con sus aisladores en el poste
for k, (y0, y1, sag) in enumerate(((560, 470, 60), (1010, 1050, 46), (1330, 1250, 70))):
    p = [(x, y0 + (y1 - y0) * x / W + sag * np.sin(PI * x / W)) for x in range(-20, W + 40, 20)]; img = lay(img, stroke(p, 43), 0); l = stroke(p, 21); img = lay(img, l, carve((X + Y * .8) / 27, .62))
PX = 1330; post = poly([(PX - 62, -10), (PX + 58, -10), (PX + 84, H + 10), (PX - 50, H + 10)]); put(post, 1, 13); img = lay(img, post * S(20, 14, X - PX - 12 * warp + 8), carve((Y + 26 * warp + 9 * fine) / 29, .60)); img = lay(img, post * S(30, 36, X - PX + 8 * fine), carve((X * .3 - Y) / 17, .34))
for y in (486, 1050, 1262): put(poly([(PX - 92, y - 46), (PX + 96, y - 38), (PX + 96, y + 40), (PX - 92, y + 34)]), 0, 9, 1); [exec('img = lay(img, stroke([(PX + q, y - 34), (PX + q, y + 28)], 13), 1)', globals(), dict(q=q, y=y)) for q in (-62, -22, 22, 66)]

# ── el cartel, torcido, con una punta doblada
SX, SY, DG = 690, 800, 7; w, h = 560, 372; q = [(-w, -h), (w - 150, -h), (w, -h + 128), (w, h), (-w, h)]; R_ = lambda p: rot(p, DG, SX, SY); img = lay(img, grow(poly(rot(q, DG, SX + 26, SY + 36)), 21), 0); sign = poly(R_(q)); put(sign, 1, 15); U, V = axes(SX, SY, DG)
fold = poly(R_([(w - 150, -h), (w - 128, -h + 150), (w, -h + 128)])); inr = shrink(sign, 37); img = lay(img, inr - shrink(inr, 25), 0)
band_ = inr * (V < -h + 300) * (V > -h + 40); bb = poly(R_([(-w + 44, -h + 44), (w - 44, -h + 44), (w - 44, -h + 268), (-w + 44, -h + 268)])) * sign; img = lay(img, bb, 0)
def text(rows, x, y, w_, h_, v): return tilt(words(w_, h_, rows, 'C:/Windows/Fonts/ROCKB.TTF'), *R_([(x, y)])[0], -DG)
img = lay(img, text([('PELIGRO', 178, 105, 0)], -46, -h + 156, 1000, 210, 1), 1)
tri = lambda k: R_([(-352, 92 - 146 * k), (-352 + 150 * k, 92 + 118 * k), (-352 - 150 * k, 92 + 118 * k)]); img = lay(img, grow(poly(tri(1)), 17), 0); img = lay(img, poly(tri(.80)), 1); img = lay(img, poly(R_([(-338, 6), (-392, 104), (-358, 104), (-374, 172), (-308, 74), (-344, 74), (-318, 6)])), 0)
img = lay(img, text([('NO ACERCARSE', 82, 60, 0), ('AL CERCO', 82, 152, 0)], 150, 62, 720, 215, 0), 0); img = lay(img, text([('10.000 VOLTIOS', 56, 40, 0)], 150, 236, 620, 80, 0), 0); img = lay(img, stroke(R_([(-150, 190), (450, 190)]), 9), 0)
img = lay(img, sign * S(262, 320, U + V * .4 + 40 * warp) * S(30, 90, V), np.minimum(img, carve((U * .8 + V) / 19, .66)))      # chapa gastada
img = lay(img, grow(fold, 17), 0); img = lay(img, fold, carve((U + V) / 17, .55))
for x, y in ((-w + 66, -h + 70), (-w + 66, h - 64), (w - 66, h - 64)): e = R_([(x, y)])[0]; img = lay(img, disc(*e, 25), 1); img = lay(img, disc(*e, 17), 0); img = lay(img, stroke(rot([(-10, 5), (10, -5)], DG + x, *e), 6), 1)
# los aranazos: cruzan la chapa de lado a lado
for x0, y0, x1, y1, t in ((120, -330, -190, 330, 25), (236, -350, -66, 372, 33), (352, -318, 60, 350, 27)):
    c = spl([(x0, y0), ((x0 + x1) / 2 + 46, (y0 + y1) / 2), (x1, y1)], 24); n = len(c); nr = np.gradient(c, axis=0); nr = np.stack([-nr[:, 1], nr[:, 0]], 1) / np.hypot(*nr.T)[:, None]; wd = (t * np.sin(PI * np.linspace(0, 1, n)) ** .55 * (1 + .25 * np.sin(np.arange(n) * 1.7 + x0)))[:, None]; m = poly(R_([*(c + nr * wd), *(c - nr * wd)[::-1]])); img = lay(img, grow(m, 17) * sign, 1); img = lay(img, m, 0); img = lay(img, poly(R_([*(c + nr * wd * .55), *(c + nr * wd * .05)[::-1]])), 1)

# ── cadena y candado abierto
path = spl([(-30, 1500), (200, 1590), (440, 1580), (640, 1500), (820, 1450), (1010, 1500), (1140, 1590)], 30); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(path, axis=0).T))]); at = np.arange(20, d[-1], 74)
for i, s in enumerate(at):
    x, y = np.interp(s, d, path[:, 0]), np.interp(s, d, path[:, 1]); x2, y2 = np.interp(s + 8, d, path[:, 0]), np.interp(s + 8, d, path[:, 1]); a = np.degrees(np.arctan2(y2 - y, x2 - x)); u, v = axes(x, y, a)
    if i % 2: m = poly(rot([(-56, -13), (56, -13), (56, 13), (-56, 13)], a, x, y)); put(m, 1, 9)
    else: r = np.hypot(np.maximum(np.abs(u) - 26, 0), v); put(S(2, -2, np.abs(r - 26) - 11), 1, 7)
KX, KY, KD = 1000, 1730, 14; u, v = axes(KX, KY, KD); sh = spl([(-88, -70), (-92, -190), (-40, -262), (40, -262), (92, -196), (92, -150)], 16); L = rot(sh, KD - 9, KX - 6, KY - 12); img = lay(img, stroke(L, 73), 0); img = lay(img, stroke(L, 43), 1); img = lay(img, stroke(rot(sh[3:-3], KD - 9, KX + 3, KY - 8), 9), 0)
body = poly(rot(spl([(-146, -96), (0, -112), (146, -96), (158, 40), (126, 138), (0, 164), (-126, 138), (-158, 40), (-146, -96)], 10), KD, KX, KY)); put(body, 1, 17); img = lay(img, shrink(body, 27) - shrink(body, 39), 0); img = lay(img, shrink(body, 47) * S(-20, 10, u - 34), carve(v / 21 + .2 * warp, .56))
kh = np.maximum(disc(*rot([(-26, 0)], KD, KX, KY)[0], 33), poly(rot([(-40, 10), (-12, 10), (0, 92), (-52, 92)], KD, KX, KY))); img = lay(img, grow(kh, 27), 1); img = lay(img, kh, 0)

# ── linterna olvidada, y un cartelito
def linterna(x, y, dg, k):
    global img; P = lambda q: rot(q, dg, x, y, k); u, v = axes(x, y, dg); u, v = u / k, v / k
    tube = poly(P([(-250, -44), (70, -44), (150, -92), (236, -92), (236, 92), (150, 92), (70, 44), (-250, 44)])); put(tube, 1, 15); img = lay(img, tube * (u < 66) * (u > -236) * (v > -30), carve((u + v) / 25, .52)); img = lay(img, tube * (v > -30) * (np.abs(((u + 190) % 74) - 37) < 9) * (u < 40), 0)
    img = lay(img, tube * (u > 66) * (u < 150) * (v > 0), carve(u / 14, .5)); img = lay(img, tube * S(3, -3, np.abs(u - 158) - 5), 0); img = lay(img, tube * S(3, -3, np.abs(u - 72) - 5), 0); btn = poly(P([(-60, -62), (10, -62), (10, -34), (-60, -34)])); put(btn, 0, 7, 1)
    lens = S(2, -2, np.hypot((u - 236) / 34, v / 92) * 60 - 60); put(lens, 1, 11); img = lay(img, S(2, -2, np.hypot((u - 238) / 22, v / 70) * 60 - 60), 0)
linterna(420, 1800, -17, 1.08)
tg = poly(rot([(-282, -72), (268, -78), (278, 66), (-274, 74)], -5, 1236, 1530)); put(tg, 1, 13); img = lay(img, shrink(tg, 17) - shrink(tg, 25), 0); img = lay(img, tilt(words(540, 130, [('¿QUIÉN ANDA AHÍ?', 52, 68, 0)]), 1236, 1528, 5), 0)
finish(img, 3300, OUT)
