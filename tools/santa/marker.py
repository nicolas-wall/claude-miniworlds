# Marcador en blanco y negro puro, estilo xilografia: la puerta cerrada del mundo. No muestra nada de lo que hay adentro.
# La union de las dos hojas cae justo en el medio, que es por donde se abre en la experiencia. Uso: marker.py <salida.png>
import sys, json, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
from grabado import *
OUT = sys.argv[1]; rng = np.random.default_rng(31); warp, fine = fbm(4, 5, 3, 5), fbm(14, 18, 3, 6)
KX, KY = 905, 1120      # ojo de la cerradura

# ── tablas: cada una con su tono y su veta, con nudos
edges = [58, 250, 402, 610, 800, 968, 1190, 1352, 1542]; tone = [.34, .62, .28, .50, .56, .30, .66, .38]; f = X + 26 * warp + 7 * fine; t = np.zeros((H, W), np.float32)
for i, (a, b) in enumerate(zip(edges, edges[1:])): f = np.where((X >= a) & (X < b), f + 40 * fbm(3, 4, 2, 50 + i) + i * 97, f); t = np.where((X >= a) & (X < b), tone[i], t)
for x, y, r in ((325, 1130, 46), (150, 560, 34), (700, 640, 40), (690, 1590, 50), (1085, 1330, 44), (1270, 930, 38), (1455, 1210, 48), (1450, 610, 32), (160, 1500, 40), (1080, 440, 30)):
    d = np.hypot((X - x) * 1.7, Y - y); k = np.exp(-(d / (r * 2.2)) ** 2); f = f * (1 - k) + (f[y, x] + d * 1.05) * k; t = np.where(d < r * .42, 0, t)
# rayos de luz que salen por la cerradura
an = np.arctan2(Y - KY, X - KX); d = np.hypot(X - KX, Y - KY); ray = carve(an / (2 * PI) * 17 + .22 * np.sin(an * 3 + 1) + .2, .52, .10); reach = S(640, 170, d + 130 * np.sin(an * 5 + .7)); lit = ray * reach
img = carve(f / 21, np.clip(t + .16 * warp + .10 * fine, .10, .82), .16); img = np.where(lit > .5, 1, np.where((reach > .30) & (lit <= .5), img * (carve(f / 21, .30, .16)), img)); img = img.astype(np.float32)
for e in edges[1:-1]: img = lay(img, S(9, 6, np.abs(X - e + 3 * fine)), 0); img = lay(img, S(3.2, 1.2, np.abs(X - e - 10 + 3 * fine)), 1 * (reach < .3))
img = lay(img, S(17, 14, np.abs(X - 800)), 0); img = lay(img, S(4, 2, np.abs(X - 800)) * (Y > 420), 1)      # la rendija, con luz

# ── herrajes: bisagras con volutas, distintas en cada hoja
def iron(m, seed=0): 
    global img; img = lay(img, grow(m, 17), 1); img = lay(img, m, 0); inn = cv2.erode(m.astype(np.float32), ell(17)); img = lay(img, inn * carve((X - Y) / 17, .42), 1)
def hinge(y, s, L, w):
    x0 = 58 if s > 0 else 1542; P = lambda q: [(x0 + s * a, y + b) for a, b in q]; m = poly(P([(0, -w), (L * .55, -w * .62), (L * .80, -w * .40), (L, 0), (L * .80, w * .40), (L * .55, w * .62), (0, w)]))
    for q in (-1, 1): m = np.maximum(m, stroke(P(spl([(L * .50, q * w * .4), (L * .66, q * w * 1.5), (L * .60, q * w * 2.5), (L * .47, q * w * 2.4), (L * .47, q * w * 1.7), (L * .54, q * w * 1.75)])), 17))
    iron(m)
    global img
    for a in (.10, .30, .50, .70): img = lay(img, disc(x0 + s * L * a, y, 15), 1); img = lay(img, disc(x0 + s * L * a, y, 8), 0)
hinge(560, 1, 250, 40); hinge(1610, 1, 470, 50); hinge(560, -1, 400, 42); hinge(1290, -1, 300, 40)

# ── ventanita con dos ojos que espian
wx, wy = 1235, 820; fr = disc(wx, wy, 168); img = lay(img, disc(wx, wy, 184), 1); img = lay(img, fr, 0); img = lay(img, disc(wx, wy, 160) - disc(wx, wy, 128), carve(np.arctan2(Y - wy, X - wx) * 9 / PI * 2, .74)); img = lay(img, disc(wx, wy, 120), 0)
for ex, r in ((-44, 35), (43, 39)):
    img = lay(img, disc(wx + ex, wy + 4, r, r * 1.18), 1); img = lay(img, disc(wx + ex - 13, wy + 12, r * .54), 0); img = lay(img, disc(wx + ex - 19, wy + 3, r * .17), 1); img = lay(img, stroke(spl([(wx + ex - 36, wy - 52 + (ex > 0) * 6), (wx + ex, wy - 68), (wx + ex + 34, wy - 54 - (ex > 0) * 6)]), 9), 1)
sn = poly(spl([(wx - 128, wy + 86), (wx - 70, wy + 74), (wx - 20, wy + 98), (wx + 50, wy + 84), (wx + 124, wy + 92)]).tolist() + [(wx + 90, wy + 140), (wx, wy + 168), (wx - 90, wy + 142)]); img = lay(img, sn, 1); img = lay(img, stroke(spl([(wx - 128, wy + 86), (wx - 70, wy + 74), (wx - 20, wy + 98), (wx + 50, wy + 84), (wx + 124, wy + 92)]), 5), 0)

# ── corona de pino con lazo, en la hoja izquierda
cx, cy, R = 430, 800, 172; img = lay(img, S(4, -4, np.abs(np.hypot(X - cx, Y - cy) - R) - 74), 0)
def leaf(x, y, q, l, w): c, s_ = np.cos(q), np.sin(q); return [np.round(np.array([(x + u * l * c - v * w * s_, y + u * l * s_ + v * w * c)]) * 16).astype(np.int32)[0] for u, v in ((0, 0), (.25, .8), (.55, 1), (.82, .5), (1, 0), (.82, -.5), (.55, -1), (.25, -.8))]
nd = (np.clip(img, 0, 1) * 255).astype(np.uint8).copy()
for k, (r0, side_) in enumerate(((44, 1), (-40, -1), (6, .25))):
    for i in range(30 if k != 1 else 22):
        a = i / (30 if k != 1 else 22) * 2 * PI + rng.uniform(-.04, .04) + k * .1; rr = R + r0 * .35; x, y = cx + rr * np.cos(a), cy + rr * np.sin(a); q = a + PI / 2 - side_ * .85 + rng.uniform(-.12, .12); l = rng.uniform(74, 92) if k != 1 else rng.uniform(56, 68)
        cv2.fillPoly(nd, [np.array(leaf(x - 5 * np.cos(q), y - 5 * np.sin(q), q, l + 14, 19))], 0, cv2.LINE_AA, 4); cv2.fillPoly(nd, [np.array(leaf(x, y, q, l, 11.5))], 255, cv2.LINE_AA, 4); cv2.line(nd, (int(x + 10 * np.cos(q)), int(y + 10 * np.sin(q))), (int(x + l * .72 * np.cos(q)), int(y + l * .72 * np.sin(q))), 0, 4, cv2.LINE_AA)
img = nd / 255.
for a, r in ((.3, 24), (1.0, 17), (2.4, 26), (3.2, 18), (3.9, 25), (4.6, 17), (5.5, 29)): x, y = cx + (R + 8) * np.cos(a), cy + (R - 6) * np.sin(a); img = lay(img, disc(x, y, r + 9), 0); img = lay(img, disc(x, y, r), 1); img = lay(img, disc(x + r * .25, y + r * .25, r * .62) * carve((X + Y) / 11, .5), 0)
bx, by = 400, 985
for s, k in ((-1, 1.), (1, .86)):
    tail = poly([(bx, by), (bx + s * 46 * k, by + 60), (bx + s * 78, by + 190 * k), (bx + s * 40, by + 168 * k), (bx + s * 12, by + 200 * k), (bx + s * 6, by + 70)]); loop = poly(spl([(bx, by), (bx + s * 70 * k, by - 74), (bx + s * 142 * k, by - 58), (bx + s * 146 * k, by + 34), (bx + s * 74 * k, by + 52), (bx, by)]))
    for m, w in ((tail, .62), (loop, .70)): img = lay(img, grow(m, 21), 0); img = lay(img, m, carve((X * s * .8 + Y * .5) / 24, w))
img = lay(img, disc(bx, by, 36), 0); img = lay(img, disc(bx, by, 27), 1); img = lay(img, stroke([(bx - 10, by - 14), (bx - 4, by + 16)], 5), 0)

# ── cerradura: chapa con el ojo iluminado y un picaporte de aro en la otra hoja
pl = poly(spl([(KX, KY - 150), (KX + 40, KY - 112), (KX + 58, KY - 60), (KX + 50, KY), (KX + 62, KY + 62), (KX + 38, KY + 116), (KX, KY + 158), (KX - 38, KY + 116), (KX - 62, KY + 62), (KX - 50, KY), (KX - 58, KY - 60), (KX - 40, KY - 112), (KX, KY - 150)])); img = lay(img, grow(pl, 17), 1); img = lay(img, pl, 0)
kh = np.maximum(disc(KX, KY - 18, 25), poly([(KX - 11, KY - 8), (KX + 11, KY - 8), (KX + 22, KY + 58), (KX - 22, KY + 58)])); img = lay(img, kh, 1)
for y in (-100, 104): img = lay(img, disc(KX, KY + y, 11), 1)
rx, ry = 700, 1130; img = lay(img, disc(rx, ry - 62, 50), 1); img = lay(img, disc(rx, ry - 62, 42), 0); rg_ = S(2, -2, np.abs(np.hypot(X - rx, Y - ry - 18) - 74) - 14); img = lay(img, grow(rg_, 17), 1); img = lay(img, rg_, 0); img = lay(img, disc(rx - 8, ry - 70, 13), 1)

# ── textos: se dibujan aparte y se inclinan
sx, sy, dg = 372, 1395, 6; w, h = 540, 262; bd = np.zeros((h + 40, w + 40), np.uint8); cv2.fillPoly(bd, [np.array([(26, 30), (180, 20), (380, 27), (556, 18), (562, 120), (554, 278), (400, 272), (200, 281), (18, 274), (24, 150)])], 255, cv2.LINE_AA); board = tilt(bd, sx, sy, dg)
img = lay(img, grow(board, 25), 0); img = lay(img, board, 1); img = lay(img, tilt(words(w, h, [('NO ABRIR', 92, 88, 0), ('HASTA NAVIDAD', 54, 190, 0)]), sx, sy, dg), 0); img = lay(img, tilt(words(w, h, [('', 10, 0, 0)]) + cv2.line(np.zeros((h, w), np.uint8), (54, 146), (486, 146), 255, 7), sx, sy, dg), 0)

[exec('img = lay(img, disc(q, z_, 12), 0); img = lay(img, disc(q - 3, z_ - 3, 4), 1)') for q, z_ in ((sx - 246, sy - 82), (sx + 226, sy - 132))]

# ── carta asomando por el buzon
mx, my = 1175, 1545; slot = poly([(mx - 170, my - 48), (mx + 170, my - 48), (mx + 170, my + 48), (mx - 170, my + 48)]); img = lay(img, grow(slot, 19), 1); img = lay(img, slot, 0); img = lay(img, cv2.erode(slot.astype(np.float32), ell(15)) - cv2.erode(slot.astype(np.float32), ell(23)), 1); [exec('img = lay(img, disc(mx + q, my, 9), 1)') for q in (-142, 142)]
ev = [(mx - 96, my + 4), (mx + 92, my - 8), (mx + 112, my + 122), (mx - 80, my + 138)]; e_ = poly(ev); img = lay(img, grow(e_, 19), 0); img = lay(img, e_, 1); img = lay(img, stroke([ev[3], (mx + 6, my + 58), ev[2]], 7), 0); img = lay(img, disc(mx + 7, my + 62, 21), 0); img = lay(img, stroke([(mx - 2, my + 62), (mx + 5, my + 70), (mx + 17, my + 54)], 5), 1)

# ── dintel con el logo, nieve encima y carambanos
lt = poly([(58, 58), (1542, 58), (1542, 404), (58, 404)]); img = lay(img, lt, 0); rowy = Y / 26 + .5 * warp; img = lay(img, lt * ((Y > 120) & (Y < 384)), carve(rowy, .17 + .14 * fine)); logo = json.load(open(f'{HERE}/logo.json')); LW, LX, LY = 640, 850, 268; m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(np.array([(LX + x * LW, LY - y * LW) for x, y in c]) * 16).astype(np.int32) for c in logo], 255, cv2.LINE_AA, 4); m = m / 255.
img = lay(img, grow(m, 41), 0); img = lay(img, m, 1)
xs = np.linspace(58, 1542, 260); edge = 92 + 16 * np.sin(xs / 97 + 1) + 9 * np.sin(xs / 41) + 46 * S(420, 120, xs) + 22 * S(1300, 1500, xs); snow = poly([(58, 58), (1542, 58)] + list(zip(xs[::-1], edge[::-1]))); img = lay(img, grow(snow, 15), 0); img = lay(img, snow, 1); [exec('img = lay(img, stroke(spl([(x, y), (x + l * .5, y + 7), (x + l, y - 2)]), 5), 0)') for x, y, l in ((110, 92, 120), (300, 84, 70), (560, 78, 90), (880, 80, 60), (1090, 76, 110), (1390, 86, 100))]
x = 74; ices = []
while x < 1500: q = rng.uniform(26, 50); L = rng.choice([50, 80, 120, 165, 70, 35]) * rng.uniform(.85, 1.15); L = min(L, 60) if 745 < x < 850 else L; ices.append((x, q, L)); x += q + rng.choice([8, 14, 40, 90, 130])
ic = lambda x, q, L: poly([(x, 398), (x + q, 398), (x + q * .66, 404 + L * .6), (x + q * .5, 406 + L), (x + q * .30, 404 + L * .55)])
for a in ices: img = lay(img, grow(ic(*a), 27), 0)
for x, q, L in ices: img = lay(img, ic(x, q, L), 1); img = lay(img, stroke([(x + q * .70, 414), (x + q * .55, 404 + L * .6)], 5), 0)
img = lay(img, S(8, 5, np.abs(Y - 400)) * lt.max(0)[None], 1)

# ── nieve al pie, con huellas chiquitas que van hasta la puerta
xs = np.linspace(58, 1542, 300); edge = 1772 + 26 * np.sin(xs / 150 + 2) + 11 * np.sin(xs / 47) - 78 * S(1230, 1520, xs) - 36 * S(300, 60, xs); pile = poly([(58, 1942), (1542, 1942)] + list(zip(xs[::-1], edge[::-1]))); img = lay(img, grow(pile, 19), 0); img = lay(img, pile, 1); dep = Y - np.interp(X, xs, edge); sh = carve((dep + 22 * warp + 6 * fine) / 27, .74 - .30 * S(30, 170, dep) + .35 * warp, .14); img = lay(img, pile * (dep > 26) * S(-.05, .25, warp + .30 * np.sin(X / 170 + 1)), sh)
for x, y, k, a in ((560, 1925, 1.15, .5), (640, 1892, 1.05, .35), (640, 1935, 1.1, .5), (730, 1866, .95, .25), (752, 1908, 1.0, .3), (822, 1836, .85, .1), (850, 1872, .9, .1)):
    P = lambda q: [(x + k * (u * np.cos(a) - v * np.sin(a)), y + k * (u * np.sin(a) + v * np.cos(a)) * .8) for u, v in q]; ft = np.maximum(poly(P(spl([(0, -27), (13, -16), (11, 5), (-11, 5), (-13, -16), (0, -27)]))), poly(P(spl([(-9, 12), (9, 12), (8, 27), (-8, 27), (-9, 12)])))); img = lay(img, grow(ft, 13), 1); img = lay(img, ft, 0)
# ── copos traidos por el viento, solo donde hay madera libre
def flake(x, y, r, a0):
    global img; m = np.zeros((H, W), np.uint8); T_ = max(4, int(r / 8))
    for k in range(6):
        a = a0 + k * PI / 3; cv2.line(m, (int(x), int(y)), (int(x + r * np.cos(a)), int(y + r * np.sin(a))), 255, T_, cv2.LINE_AA)
        for q, l in ((.5, .34), (.78, .24)): [cv2.line(m, (int(x + r * q * np.cos(a)), int(y + r * q * np.sin(a))), (int(x + r * q * np.cos(a) + r * l * np.cos(a + s * .95)), int(y + r * q * np.sin(a) + r * l * np.sin(a + s * .95))), 255, max(3, T_ - 1), cv2.LINE_AA) for s in (-1, 1)]
    img = lay(img, disc(x, y, r + 10), 0); img = lay(img, m / 255., 1)
for q in ((1440, 1040, 62, .2), (655, 590, 46, .1), (930, 620, 44, .4), (1010, 860, 30, 0), (135, 1010, 40, .3), (1450, 1480, 46, .5), (905, 1665, 40, .2), (1130, 1010, 26, .3), (590, 1690, 30, .1), (180, 700, 28, 0), (1470, 720, 30, .4), (720, 860, 26, .2), (1330, 1700, 30, .3)): flake(*q)

finish(img, 700, OUT)
