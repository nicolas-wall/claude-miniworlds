# Marcador en blanco y negro puro, estilo xilografia, dibujado a partir del render (luz, normales, profundidad, objeto).
# Uso: marker.py <dir_trabajo> <salida.png>. Mismo metodo que el del faro, con otra composicion para que el tracker no los confunda:
# cielo negro con copos grandes y aurora, montanias talladas y el taller al medio.
import sys, numpy as np, cv2
W, OUT = sys.argv[1:3]; L = lambda n: np.load(f'{W}/smk_{n}.npy').astype(np.float32)
luz, nor, idd, z = L('luz'), L('normal') * 2 - 1, np.rint(L('id')[..., 0]).astype(int), L('z')[..., 0]; H, Wd = idd.shape
rng = np.random.default_rng(12); Y, X = np.mgrid[0:H, 0:Wd].astype(np.float32); S = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
def fbm(cx, cy, oct_=4, seed=0, rough=.5):
    r = np.random.default_rng(seed); out = np.zeros((H, Wd), np.float32); amp = 1; tot = 0
    for o in range(oct_): g = r.random((int(cy * 2 ** o) + 3, int(cx * 2 ** o) + 3), np.float32); out += amp * cv2.resize(g, (Wd, H), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= rough
    return (out / tot - .5) * 2
GROUND, VEG, BUILD, TOY = 1, 2, 3, 4
# los adornos de la lengua de nieve vienen con el indice del suelo: se separan por color
R_, G_, B_ = luz[..., 0], luz[..., 1], luz[..., 2]; deco = (idd == GROUND) & (z < 2.298) & (Y > 1400) & (Y < 1790) & ((R_ > 1.15 * B_) | (G_ > 1.25 * B_) | (luz.max(-1) < .10)) & ~((B_ > 1.9 * R_)); deco = cv2.morphologyEx(cv2.medianBlur(deco.astype(np.uint8), 5), cv2.MORPH_CLOSE, np.ones((5, 5))) > 0; idd[deco] = TOY
def carve(phase, white, soft=.10): f = phase - np.floor(phase); return S(-soft, soft, white - np.abs(f - .5) * 2)
warp = fbm(4, 6, 4, 31); warp2 = fbm(13, 17, 3, 32); jit = fbm(60, 75, 2, 33)
lum = luz @ np.array([.30, .58, .12], np.float32); curve = lambda k: (lambda g: (g / (1 + g)) ** .62)(np.clip(lum * k, 0, None)); sky = idd == 0; img = np.zeros((H, Wd), np.float32)
# ── cielo negro: aurora de cortinas y copos de seis puntas de distinto tamanio
base = 330 + 105 * np.sin(X / 210 + .8) + 60 * np.sin(X / 83 + 2) + 40 * warp; v = (Y - base) / 210; cur = S(-1.25, .05, v) * S(.30, .0, v)
aur = carve((X + 60 * warp + 24 * np.sin(Y / 47 + warp2 * 3)) / (25 + 9 * np.sin(X / 260)), np.clip(cur * (.80 + .5 * warp2) - .04, 0, .9), .14) * (cur > .10); img = np.where(sky, aur, img)
fl = np.zeros((H, Wd), np.uint8); put = []
def flake(cx, cy, r, a0, t):
    for k in range(6):
        a = a0 + k * np.pi / 3; e = (cx + r * np.cos(a), cy + r * np.sin(a)); cv2.line(fl, (int(cx), int(cy)), (int(e[0]), int(e[1])), 255, t, cv2.LINE_AA)
        for q, l in ((.52, .34), (.80, .22)):
            for s in (-1, 1): p = (cx + r * q * np.cos(a), cy + r * q * np.sin(a)); cv2.line(fl, (int(p[0]), int(p[1])), (int(p[0] + r * l * np.cos(a + s * .95)), int(p[1] + r * l * np.sin(a + s * .95))), 255, max(2, t - 1), cv2.LINE_AA)
free = cv2.erode(sky.astype(np.uint8), np.ones((9, 9)))
for r, n in ((62, 5), (42, 10), (26, 26), (0, 150)):
    for _ in range(n * 60):
        if n <= 0: break
        cx, cy = rng.uniform(75, Wd - 75), rng.uniform(75, 1000); R = r * rng.uniform(.85, 1.15) if r else rng.uniform(4, 9)
        if any((cx - a) ** 2 + (cy - b) ** 2 < (R + c + 14) ** 2 for a, b, c in put): continue
        y0, y1, x0, x1 = int(cy - R), int(cy + R), int(cx - R), int(cx + R)
        if free[y0:y1, x0:x1].min() == 0: continue
        put.append((cx, cy, R)); n -= 1
        if r: cv2.circle(img, (int(cx), int(cy)), int(R + 9), 0, -1); flake(cx, cy, R, rng.uniform(0, 1), 6 if r > 40 else 4)
        else: cv2.circle(img, (int(cx), int(cy)), int(R + 6), 0, -1); cv2.circle(fl, (int(cx), int(cy)), int(R), 255, -1, cv2.LINE_AA)
img = np.where(sky & (fl > 127), 1, img)
# ── nieve: blanco pleno en la luz y surcos que siguen la pendiente en la sombra; hielo del corte: negro con vetas
t = curve(1.7); loc = cv2.GaussianBlur(t, (0, 0), 55); q = np.clip(.52 + (t - loc) * 4.2 + (loc - .55) * .9 + .10 * warp2, 0, 1); q = cv2.GaussianBlur(q, (0, 0), 2.6); ang = 1.1 * nor[..., 0] + .6 * warp + .35
sn = carve((X * np.sin(ang) + Y * np.cos(ang)) / 20 + .9 * warp2 + .3 * jit, np.clip((q - .36) / .30, 0, 1), .16); sn = np.where(q > .68, 1, np.where(q < .36, 0, sn)); blue = luz[..., 2] > luz[..., 0] * 1.9; ice = (idd == GROUND) & blue & (Y > 1650)
ic = carve((Y + .5 * X * np.sin(X / 300) + 44 * warp + 20 * warp2) / 40, np.clip(.10 + .9 * (t - .38) + .35 * warp, 0, .55), .2); img = np.where(idd == GROUND, np.where(ice, ic, sn), img)
# ── arboles: negros con nieve en las puntas
tv = curve(2.2); tl = cv2.GaussianBlur(tv, (0, 0), 16); td = cv2.GaussianBlur(tv, (0, 0), 1.6) - tl; img = np.where(idd == VEG, ((td > .035) | (tv > .60)).astype(np.float32), img)
# ── taller, juguetes y gente: por luz; los rojos y verdes se vuelven trama para que no se fundan
deep = z > 2.99; km = np.where(deco, 9, np.where(idd == TOY, 3.2, np.where(deep & (z < 4.2), 6.5, 2.6))); g = np.clip(lum * km, 0, None); c = (g / (1 + g)) ** .62; far = cv2.GaussianBlur(c, (0, 0), 60); b = np.clip((c - .36 + (c - far) * .8) / .40, 0, 1); mx = luz.max(-1); rg_ = luz[..., 0] / (luz[..., 1] + 1e-4); red = (rg_ > 4.6) & (mx > .012); yel = (luz[..., 1] > luz[..., 2] * 3) & (rg_ < 2.6) & (c > .42)
bl = carve((Y + 5 * warp2) / 11, b, .2); bl = np.where(b > .60, 1, np.where(b < .17, 0, bl)); bl = np.where(red, carve((Y + X * .35) / 12, .10 + .50 * S(.15, .9, b), .2), bl); bl = np.where(yel, np.where(b > .30, 1, carve((X - Y) / 11, .40 + b, .2)), bl)
# ladrillo: hiladas dibujadas en su lugar del mundo; claras adentro, oscuras en la fachada, para que las maquinas se recorten
wx, wz, wy = (X / 1600 - .5) * z / 2.3, (1000 - Y) / 1600 * z / 2.3, z - 2.3; side_w = np.abs(nor[..., 0]) > .6; along = np.where(side_w, wy, wx); rows = wz / .0195 + .06 * jit; ro = np.floor(rows); vert = along / .056 + .5 * (ro % 2); fr_ = np.abs(rows - ro - .5) * 2; fv = np.abs(vert - np.floor(vert) - .5) * 2; brick = cv2.medianBlur(((rg_ > 2.2) & (rg_ < 4.6) & (idd == BUILD) & (np.abs(nor[..., 2]) < .5) & (luz[..., 0] > luz[..., 2] * 3)).astype(np.uint8), 7) > 0
px = 1600 * 2.3 / np.maximum(z, 1) ; joint = np.maximum(S(1 - 5.5 / (.0195 * px) , 1 - 2.5 / (.0195 * px), fr_), S(1 - 5.5 / (.056 * px), 1 - 2.5 / (.056 * px), fv)); tone_ = np.modf(np.abs(np.sin(ro * 12.9 + np.floor(vert) * 78.2) * 43758.5))[0]; shade = cv2.GaussianBlur(b, (0, 0), 9)
inn = np.where(tone_ < .16 + .55 * S(.55, .15, shade), carve((X + Y) / 9, .45, .2), 1) * (1 - joint); outb = np.where(tone_ > .80 - .45 * S(.3, .8, shade), carve((X - Y) / 9, .5, .2), 0); outb = np.maximum(outb, joint * .9); bl = np.where(brick, np.where(deep, inn, outb), bl)
img = np.where(np.isin(idd, (BUILD, TOY)), bl, img)
# ── contornos y filo blanco alrededor de las figuras
zz = np.where(z <= 0, 60, np.minimum(z, 60)); lz = np.log(zz + .3); gz = np.maximum(np.abs(cv2.Sobel(lz, cv2.CV_32F, 1, 0)), np.abs(cv2.Sobel(lz, cv2.CV_32F, 0, 1))); nn = cv2.GaussianBlur(nor, (0, 0), 1.2); gn = sum(np.abs(cv2.Sobel(nn[..., i], cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(nn[..., i], cv2.CV_32F, 0, 1)) for i in range(3))
solid = np.isin(idd, (BUILD, TOY)); k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); ido = idd.astype(np.float32); gi = cv2.dilate(ido, np.ones((3, 3))) != cv2.erode(ido, np.ones((3, 3)))
line = cv2.dilate(((gz > .05) & (idd != VEG) | gi & (idd != VEG) | (solid & (gn > 2.6) & ~brick)).astype(np.uint8), k(3)); fig = np.isin(idd, (BUILD, TOY)).astype(np.uint8); toy = (idd == TOY).astype(np.uint8)
halo = ((cv2.dilate(fig, k(15)) > 0) & (fig == 0)) | ((cv2.dilate((idd == VEG).astype(np.uint8), k(7)) > 0) & sky) | ((cv2.dilate(toy, k(11)) > 0) & (idd == BUILD)); mount = (cv2.dilate((idd == GROUND).astype(np.uint8), k(9)) > 0) & sky; img = np.where(mount, 1, img); img = np.where(line > 0, 0, img); img = np.where(halo & (line == 0), 1, img)
# ── marco: tacos irregulares, distintos en cada lado
img = cv2.GaussianBlur(img.astype(np.float32), (0, 0), 1.1); m = 58; frame = np.zeros((H, Wd), bool); frame[:m] = frame[-m:] = True; frame[:, :m] = frame[:, -m:] = True
per = np.where((Y < m) | (Y > H - m), X, Y + 411); side = np.select([Y < m, Y > H - m, X < m], [0, 1, 2], 3); dist = np.minimum.reduce([X, Y, Wd - 1 - X, H - 1 - Y]); cuts = [np.cumsum(np.random.default_rng(90 + s).uniform(30, 105, 70)) for s in range(4)]; seg = sum(np.where(side == s, np.searchsorted(cuts[s], per.ravel()).reshape(H, Wd), 0) for s in range(4)); hh = lambda q: np.modf(np.abs(np.sin(q * 12.9898 + side * 41.7 + 5.1) * 43758.5453))[0]; kind = hh(seg)
loc_ = per - np.select([side == s for s in range(4)], [np.concatenate([[0], cuts[s]])[np.minimum(seg, 69)] for s in range(4)]); dia = np.abs(loc_ - 30) + np.abs(dist - 27) < 20 + 6 * hh(seg + 3)
fr = np.where(kind < .28, 1, np.where(kind < .52, dia.astype(np.float32), np.where(kind < .80, (((per - dist * 1.1) / 19 % 1) < .5).astype(np.float32), 0))); fr = np.where((dist < 9) | (dist > m - 12), 0, fr); img = np.where(frame, cv2.GaussianBlur(fr.astype(np.float32), (0, 0), .9), img)
bw = (img > .5).astype(np.uint8) * 255
for v_ in (0, 1):      # motas que la impresora pierde
    n, lab, st, _ = cv2.connectedComponentsWithStats((bw == 255 * v_).astype(np.uint8), connectivity=8); bad = st[:, 4] < 22; bad[0] = False; bw[bad[lab]] = 255 * (1 - v_)
big = cv2.resize(bw, (Wd * 2, H * 2), interpolation=cv2.INTER_CUBIC); big = cv2.GaussianBlur(big, (0, 0), 1.3); big = ((big > 127) * 255).astype(np.uint8); cv2.imwrite(OUT, big); print(OUT, big.shape, 'blanco', round((bw > 0).mean(), 2))
