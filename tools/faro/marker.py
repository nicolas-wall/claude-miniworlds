# Marcador en blanco y negro puro, estilo xilografia: un mapa antiguo que se abre al medio. No muestra nada de lo que hay adentro.
# Mar oscuro y tierra clara, para que el tracker no lo confunda con la puerta del taller de Santa. Uso: marker.py <salida.png>
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from grabado import *
OUT = sys.argv[1]; rng = np.random.default_rng(8); warp, fine = fbm(4, 5, 3, 21), fbm(16, 20, 3, 22); rot = lambda q, a, x, y, k=1: [(x + k * (u * np.cos(a) - v * np.sin(a)), y + k * (u * np.sin(a) + v * np.cos(a))) for u, v in q]
# ── costas: manchas de tierra deformadas por ruido; el mar se graba con lineas que siguen la orilla
blob = lambda x, y, a, b: 1 - np.hypot((X - x) / a, (Y - y) / b)
land = np.maximum.reduce([blob(1130, 640, 330, 300), blob(1330, 860, 170, 190), blob(60, 1010, 300, 330), blob(1560, 1330, 210, 170), blob(690, 1000, 100, 75), blob(700, 1880, 260, 120), blob(560, 560, 80, 60)]) + .42 * fbm(6, 7, 5, 40); LD = (cv2.GaussianBlur(land, (0, 0), 3) > .06).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(LD, connectivity=8); LD = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 1400]).astype(np.uint8); out = cv2.distanceTransform(1 - LD, cv2.DIST_L2, 5); inn = cv2.distanceTransform(LD, cv2.DIST_L2, 5)
sea = carve((out + 3 * fine) / 25 + .15, np.clip(.74 - out / 260, 0, 1)); wv = carve((Y + 12 * np.sin(X / 34 + 3 * warp) + 30 * warp) / 46, .20 * (fbm(9, 12, 2, 44) > .02)); img = np.where(out > 120, np.maximum(sea * (out < 150), wv), sea)
img = np.where(LD > 0, 1, img).astype(np.float32); img = np.where((inn > 0) & (inn < 8), 0, img); img = np.where((LD > 0) & (inn > 14) & (inn < 46) & (carve((X + Y * .5) / 17, .62) < .5) & (warp + fine * .5 > .02), 0, img)
# ── rumbos que salen de la rosa de los vientos
CX, CY = 400, 1480
for k in range(16): a = k * PI / 8 + .09; img = lay(img, stroke([(CX, CY), (CX + 2600 * np.cos(a), CY + 2600 * np.sin(a))], 5) * (LD == 0), 1)
# ── cerros y bosques sobre la tierra
def free(x, y, r): return LD[int(max(y - r, 60)):int(y + r * .5), int(max(x - r, 60)):int(min(x + r, 1540))].min() > 0
XM = (1105, 610); used = [(*XM, 130)]
def hill(x, y, h, w):
    global img; top = (x + w * .06, y - h); L_ = spl([(x - w, y), (x - w * .45, y - h * .45), top], 8); R_ = spl([top, (x + w * .35, y - h * .60), (x + w, y)], 8); img = lay(img, poly([*L_, *R_]), 1); sh = poly([*R_, (x + w * .30, y), (x + w * .10, y - h * .45), top]); img = lay(img, sh, carve((X * .7 + Y) / 15, .34)); img = lay(img, stroke([*L_, *R_], 8), 0)
def tree(x, y, h):
    global img; img = lay(img, disc(x, y - h * .62, h * .44 + 5), 1); img = lay(img, stroke([(x, y), (x, y - h * .5)], 7), 0); img = lay(img, disc(x, y - h * .62, h * .42), 0); img = lay(img, disc(x - h * .12, y - h * .72, h * .17), 1)
todo = []
for kind, r, cnt in (('h', 74, 9), ('t', 38, 34)):
    for _ in range(4000):
        if cnt == 0: break
        x, y = rng.uniform(80, 1520), rng.uniform(330, 1920)
        if free(x, y, r + 8) and all(np.hypot(x - a, (y - b) * 1.25) > r + c for a, b, c in used): used.append((x, y, r * .8)); todo.append((y, x, kind)); cnt -= 1
for y, x, k in sorted(todo): hill(x, y, rng.uniform(80, 122), rng.uniform(58, 78)) if k == 'h' else tree(x, y, rng.uniform(46, 60))
# ── derrotero punteado hasta la X
rt = spl([(CX + 190, CY - 110), (720, 1270), (930, 1290), (1040, 1110), (870, 930), (930, 760), (1060, 650)], 60); acc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(rt, axis=0).T))])
for d in np.arange(0, acc[-1] - 40, 58): a, b = [np.array([np.interp(q, acc, rt[:, 0]), np.interp(q, acc, rt[:, 1])]) for q in (d, d + 32)]; img = lay(img, stroke([a, b], 32), 1); img = lay(img, stroke([a, b], 15), 0)
img = lay(img, disc(*XM, 112), 1)
for a in (.70, 2.42): c, s = np.cos(a), np.sin(a); img = lay(img, poly(spl([(XM[0] - 92 * c, XM[1] - 92 * s), (XM[0] + 15 * s, XM[1] - 17 * c), (XM[0] + 98 * c, XM[1] + 94 * s), (XM[0] - 17 * s, XM[1] + 15 * c), (XM[0] - 92 * c, XM[1] - 92 * s)])), 0)
img = lay(img, stroke([(XM[0] - 66, XM[1] - 58), (XM[0] + 68, XM[1] + 58)], 24), 0); img = lay(img, stroke([(XM[0] + 66, XM[1] - 62), (XM[0] - 64, XM[1] + 60)], 24), 0)
# ── rosa de los vientos
img = lay(img, disc(CX, CY, 262), 0); img = lay(img, disc(CX, CY, 250), 1); ring = np.hypot(X - CX, Y - CY); an = np.arctan2(Y - CY, X - CX) - .09; img = lay(img, S(3, -3, np.abs(ring - 222) - 13), carve(an * 16 / PI, .5, .05)); img = lay(img, S(2, -2, np.abs(ring - 200) - 4), 0); img = lay(img, S(2, -2, np.abs(ring - 242) - 4), 0)
for k0, L, w in ((.5, 176, 30), (0, 268, 46)):
    for k in range(4):
        a = (k + k0) * PI / 2 + .09; L2 = 330 if (k0 == 0 and k == 3) else L; tip = (CX + L2 * np.cos(a), CY + L2 * np.sin(a)); A = [(CX + w * 1.414 * np.cos(a + s * PI / 4), CY + w * 1.414 * np.sin(a + s * PI / 4)) for s in (-1, 1)]; m = poly([(CX, CY), A[0], tip, A[1]]); img = lay(img, grow(m, 15), 1); img = lay(img, m, 0); img = lay(img, shrink(poly([(CX, CY), A[1], tip]), 11), 1)
img = lay(img, disc(CX, CY, 30), 0); img = lay(img, disc(CX, CY, 17), 1)
# ── serpiente marina
def serp(x, y, k):
    global img; bodies = [(-10, 175, 118, 40), (215, 150, 92, 33), (395, 112, 64, 25)]
    for bx, w, h, t in bodies:
        c = spl([(x + k * (bx - w / 2), y + 26), (x + k * (bx - w * .40), y - h * .55), (x + k * bx, y - h), (x + k * (bx + w * .40), y - h * .55), (x + k * (bx + w / 2), y + 26)], 20); img = lay(img, stroke(c, int(t * 2 + 22)), 0); m = stroke(c, t * 2); img = lay(img, m, 1); mid = stroke(c, int(t * 1.0)); cr = np.arctan2(Y - y - 10, X - x - k * bx); img = lay(img, m * (1 - mid) * (np.hypot(X - x - k * bx, Y - y - 10) < h + 4), carve(cr * 7, .50)); img = lay(img, stroke(c, 5), 0)
        for q in (.30, .5, .70): i = int(q * (len(c) - 1)); p, d = c[i], c[min(i + 1, len(c) - 1)] - c[i]; nrm = np.array([d[1], -d[0]]) / (np.hypot(*d) + 1e-6); nrm *= np.sign(-nrm[1]) or 1; tt = np.array([nrm[1], -nrm[0]]); f_ = poly([p + nrm * (t - 3) - tt * 15, p + nrm * (t + 30) + tt * 12, p + nrm * (t - 3) + tt * 17]); img = lay(img, grow(f_, 11), 0); img = lay(img, f_, 1)
    nk = spl([(x - k * 150, y + 30), (x - k * 168, y - 90), (x - k * 118, y - 190), (x - k * 170, y - 262), (x - k * 238, y - 248)], 20); img = lay(img, stroke(nk, 90), 0); m = stroke(nk, 68); img = lay(img, m, 1); img = lay(img, m * (X * k > (x - k * 150) * k), carve((Y + X * .3) / 19, .52))
    hd = [(-150, -300), (-205, -318), (-262, -292), (-330, -268), (-338, -246), (-280, -240), (-326, -216), (-318, -200), (-240, -206), (-176, -218)]; m = poly(spl([(x + k * a, y + b) for a, b in hd + hd[:1]])); img = lay(img, grow(m, 19), 0); img = lay(img, m, 1); img = lay(img, disc(x - k * 222, y - 276, 15), 0); img = lay(img, disc(x - k * 226, y - 280, 5), 1); img = lay(img, stroke([(x - k * 322, y - 236), (x - k * 236, y - 238)], 7), 0)
    ear = poly([(x - k * 168, y - 300), (x - k * 120, y - 352), (x - k * 138, y - 262)]); img = lay(img, grow(ear, 13), 0); img = lay(img, ear, 1)
    tl = poly([(x + k * 462, y + 20), (x + k * 486, y - 62), (x + k * 448, y - 112), (x + k * 506, y - 88), (x + k * 556, y - 124), (x + k * 520, y - 54), (x + k * 500, y + 20)]); img = lay(img, grow(tl, 17), 0); img = lay(img, tl, 1)
    for i, (a, b, l) in enumerate(((-120, 34, 230), (130, 30, 170), (330, 32, 130), (480, 30, 120), (0, 60, 420), (300, 62, 260))): c = spl([(x + k * (a - l / 2), y + b), (x + k * (a - l / 4), y + b - 11), (x + k * a, y + b), (x + k * (a + l / 4), y + b - 11), (x + k * (a + l / 2), y + b)]); img = lay(img, stroke(c, 30), 0); img = lay(img, stroke(c, 11), 1)
serp(1130, 1750, .72)
# ── cartela con el titulo
sx, sy, dg = 436, 262, 4; bd = np.zeros((330, 740), np.uint8); cv2.fillPoly(bd, [fix(spl([(40, 60), (200, 44), (370, 58), (540, 40), (700, 58), (690, 160), (704, 268), (540, 252), (370, 272), (200, 256), (38, 270), (52, 165), (40, 60)]))], 255, cv2.LINE_AA, 4); b = tilt(bd, sx, sy, dg)
for s in (-1, 1): rl = poly(rot([(s * 300, -84), (s * 356, -60), (s * 362, 120), (s * 300, 132)], -np.radians(dg), sx, sy)); img = lay(img, grow(rl, 23), 0); img = lay(img, rl, carve(X / 15, .5))
img = lay(img, grow(b, 29), 0); img = lay(img, b, 1); img = lay(img, shrink(b, 21) - shrink(b, 29), 0); img = lay(img, tilt(words(700, 240, [('TIERRA', 76, 66, 0), ('INCÓGNITA', 74, 146, 0)]), sx, sy, dg), 0)
# ── leyenda junto a la X
lx, ly = 1235, 392; tg = poly(rot([(-235, -50), (225, -56), (262, -2), (228, 52), (-232, 50), (-205, 0)], .07, lx, ly)); img = lay(img, grow(tg, 25), 0); img = lay(img, tg, 1); img = lay(img, tilt(words(460, 110, [('¿QUÉ HAY ACÁ?', 50, 57, 0)]), lx + 12, ly, -4), 0)
# ── papel viejo: bordes quemados, pliegue del medio y graduacion en dos lados
ed = np.minimum.reduce([X - 58, 1541 - X, Y - 58, 1941 - Y]); q = ed + 16 * fine + 10 * warp; img = lay(img, S(34, 30, q), 1); img = lay(img, S(26, 22, q), 0)
for cx, cy, r in ((1560, 40, 210), (40, 1960, 170), (1530, 1960, 90)): b_ = np.hypot(X - cx, Y - cy) + 46 * fine + 40 * warp - r; img = lay(img, S(26, 22, b_), 1); img = lay(img, S(8, 4, b_), 0); img = np.where((b_ < -20) & (b_ > -95), carve(b_ / 26, .34), img)
img = lay(img, S(10, 7, np.abs(X - 800 + 5 * fine)), 0); img = lay(img, S(3.5, 1.5, np.abs(X - 800 + 5 * fine)), 1)
for y in (735, 1385): m = S(6, 3, np.abs(Y - y + 6 * fine + 8 * warp)) * (np.sin(X / 37 + 9 * warp) > -.35); img = lay(img, m, np.where(cv2.GaussianBlur(img.astype(np.float32), (0, 0), 14) > .5, 0, 1))
finish(img, 1300, OUT)
