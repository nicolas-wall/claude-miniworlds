# Marcador en blanco y negro puro, estilo xilografia, dibujado a partir del render (luz, normales, profundidad, objeto).
# Uso: marker.py <dir_trabajo> <salida.png>.  1600x2000 = 16x20 cm. El tracker necesita manchas grandes, irregulares y con mucho contraste:
# por eso las lineas cambian de ancho y direccion todo el tiempo y no hay tramas regulares.
import sys, numpy as np, cv2
W, OUT = sys.argv[1:3]; L = lambda n: np.load(f'{W}/mk_{n}.npy').astype(np.float32)
luz, nor, idd, z = L('luz'), L('normal') * 2 - 1, np.rint(L('id')[..., 0]).astype(int), L('z')[..., 0]; H, Wd = idd.shape
rng = np.random.default_rng(4); Y, X = np.mgrid[0:H, 0:Wd].astype(np.float32); S = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
def fbm(cx, cy, oct_=4, seed=0, rough=.5):
    r = np.random.default_rng(seed); out = np.zeros((H, Wd), np.float32); amp = 1; tot = 0
    for o in range(oct_): g = r.random((int(cy * 2 ** o) + 3, int(cx * 2 ** o) + 3), np.float32); out += amp * cv2.resize(g, (Wd, H), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= rough
    return (out / tot - .5) * 2
SEA_, ROCK, STONE, BUILD, BOAT, VEG, COAST = 1, 2, 3, 4, 5, 6, 7
lum = luz @ np.array([.25, .60, .15], np.float32); g = np.clip(lum * 1.7, 0, None); g = (g / (1 + g)) ** .62; tone = np.clip((g - .16) / .60, 0, 1)
sky = idd == 0
# el horizonte del render cae donde termina el plano del mar
img = np.ones((H, Wd), np.float32)
def carve(phase, white, soft=.10):
    """trama de lineas: white = fraccion de blanco"""
    f = phase - np.floor(phase); return S(-soft, soft, white - np.abs(f - .5) * 2)
warp = fbm(5, 6, 4, 1); warp2 = fbm(14, 18, 3, 2); jit = fbm(60, 75, 2, 3)
hor = np.argmax((idd[:, 40:300] == SEA_).mean(1) > .5)
# ── cielo: sol con rayos anchos + nubes en bandas talladas
sx, sy = 415., 520.; dx, dy = X - sx, Y - sy; r = np.hypot(dx, dy); a = np.arctan2(dy, dx)
rays = carve(a / (2 * np.pi) * 34 + .35 * warp2 + .10 * np.sin(r / 90), .62 + .30 * np.sin(a * 5 + 1.3) * S(200, 700, r) - .30 * S(500, 1500, r) + .25 * warp, .16)
cl = fbm(3.2, 9, 5, 21, .55) + .20 * np.sin(Y / 160 + X / 700); cm = S(.02, .10, cl) * S(150, 330, r)
bands = carve((Y + 70 * warp + 26 * np.sin(X / 130 + warp * 5)) / 31, .30 + 1.5 * S(.04, .45, cl) + .25 * jit, .14)
skyim = np.where(cm > .5, bands, rays); edge = np.abs(cm - .5) < .30; skyim = np.where(edge & (cl > 0), 1, skyim); skyim = np.where(r < 128, 1, skyim); skyim = np.where((r > 128) & (r < 143), 0, skyim); skyim = np.where((r > 143) & (r < 160), 1, skyim)
img = np.where(sky, skyim, img)
# ── mar: olas que se agrandan hacia adelante, con reflejo del sol
d = np.clip((Y - hor) / (H - hor), 0, 1); ph = 26 * np.sqrt(d + .004) + (.55 * warp2 + .30 * np.sin(X / (60 + 190 * d) + 9 * warp)) * (.4 + 1.3 * d); glit = np.exp(-((X - sx) / (70 + 190 * d)) ** 2)
img = np.where(idd == SEA_, carve(ph, np.clip(.16 + .95 * tone * .55 + .55 * glit + .28 * fbm(26, 60, 2, 8) - .10 * d, .03, .95), .16), img)
# ── roca: trama que sigue la normal, negros plenos en la sombra y blancos plenos en la luz
loc = cv2.GaussianBlur(tone, (0, 0), 60); det = tone - loc; t2 = np.clip(.44 + det * 2.7 + (loc - .5) * .55, 0, 1)
rk = (idd == ROCK) | (idd == STONE) | (idd == COAST); ang = .55 * nor[..., 0] + .5 * warp
t2 = cv2.GaussianBlur(t2, (0, 0), 3.2); rl = carve((X * np.sin(ang + .5) + Y * np.cos(ang + .5)) / 19 + 1.0 * warp2 + .3 * jit, np.clip((t2 - .30) / .36, 0, 1), .16); rl = np.where(t2 < .33, 0, np.where(t2 > .64, 1, rl)); img = np.where(rk, rl, img)
# ── vegetacion: mancha negra con hojas blancas
img = np.where(idd == VEG, (t2 > .60).astype(np.float32), img)
# ── construcciones y barco: por color y luz
red = (luz[..., 0] > luz[..., 2] * 3.2) & (luz[..., 0] > .05); bl0 = np.where(idd == BOAT, 2.6, np.where((idd == BUILD) & (Y > 1500), 2.4, np.where((idd == BUILD) & (X < 1000), 1.7, 1.25))); q = np.clip(lum * 1.7 * bl0, 0, None); q = (q / (1 + q)) ** .62; bt = np.clip((q - .30) / .40, 0, 1)
bl = carve((Y + 5 * warp2) / 11, bt, .2); bl = np.where(bt > .62, 1, np.where(bt < .16, 0, bl)); bl = np.where(red, carve((Y + X * .25) / 13, .04 + .34 * S(.35, .8, bt), .2), bl); img = np.where((idd == BUILD) | (idd == BOAT), bl, img)
# ── contorno: cambios de objeto y saltos de profundidad y normal
zz = np.where(z <= 0, 60, z); lz = np.log(zz + .3); gz = np.maximum(np.abs(cv2.Sobel(lz, cv2.CV_32F, 1, 0)), np.abs(cv2.Sobel(lz, cv2.CV_32F, 0, 1)))
nn = cv2.GaussianBlur(nor, (0, 0), 1.2); gn = sum(np.abs(cv2.Sobel(nn[..., i], cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(nn[..., i], cv2.CV_32F, 0, 1)) for i in range(3)); solid = np.isin(idd, (BUILD, BOAT))
ido = np.where(idd == COAST, ROCK, idd).astype(np.float32); gi = (cv2.dilate(ido, np.ones((3, 3))) != cv2.erode(ido, np.ones((3, 3))))
line = (gz > .10) | gi | (solid & (gn > 2.2)); k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); line = cv2.dilate(line.astype(np.uint8), k(3)); outer = cv2.dilate((gi & ~np.isin(idd, (VEG,))).astype(np.uint8), k(7))
# filo blanco alrededor de las figuras para que se despeguen del fondo
fig = np.isin(idd, (BUILD, BOAT, VEG)).astype(np.uint8); fg2 = np.isin(idd, (BUILD, BOAT)).astype(np.uint8); near_ = z < 3.55; halo = ((cv2.dilate(fig, k(19)) > 0) & (fig == 0) & (sky | (idd == SEA_))) | ((cv2.dilate((fg2 > 0).astype(np.uint8) * near_, k(17)) > 0) & (idd == ROCK)) | ((cv2.dilate(fg2, k(11)) > 0) & (fg2 == 0) & (idd == VEG)); img = np.where(halo, 1, img); img = np.where((line > 0) | (outer > 0), 0, img)
# ── marco: listones irregulares, distintos en cada lado, para que el tracker no confunda la orientacion
img = cv2.GaussianBlur(img.astype(np.float32), (0, 0), 1.1); m = 58; frame = np.zeros((H, Wd), bool); frame[:m] = frame[-m:] = True; frame[:, :m] = frame[:, -m:] = True
fr = np.zeros((H, Wd), np.float32); per = np.where((Y < m) | (Y > H - m), X, Y + 777); side = np.select([Y < m, Y > H - m, X < m], [0, 1, 2], 3); dist = np.minimum.reduce([X, Y, Wd - 1 - X, H - 1 - Y])
cuts = [np.cumsum(np.random.default_rng(50 + s).uniform(34, 118, 60)) for s in range(4)]; seg = sum(np.where(side == s, np.searchsorted(cuts[s], per.ravel()).reshape(H, Wd), 0) for s in range(4)); hh = lambda q: np.modf(np.abs(np.sin(q * 12.9898 + side * 78.233) * 43758.5453))[0]
kind = hh(seg); fr = np.where(kind < .30, 1, np.where(kind < .55, (np.abs(dist - 27) < 9 + 8 * hh(seg + 9)).astype(np.float32), np.where(kind < .78, (((per + dist * (1 if True else 0)) / 15 % 1) < .5).astype(np.float32), 0))); fr = np.where((dist < 9) | (dist > m - 12), 0, fr); img = np.where(frame, cv2.GaussianBlur(fr.astype(np.float32), (0, 0), .9), img)
bw = (img > .5).astype(np.uint8) * 255
# limpia motas menores a ~0.4 mm que la impresora pierde
for v in (0, 1):
    n, lab, st, _ = cv2.connectedComponentsWithStats((bw == 255 * v).astype(np.uint8), connectivity=8); bad = st[:, 4] < 22; bad[0] = False; bw[bad[lab]] = 255 * (1 - v)
big = cv2.resize(bw, (Wd * 2, H * 2), interpolation=cv2.INTER_CUBIC); big = cv2.GaussianBlur(big, (0, 0), 1.3); big = ((big > 127) * 255).astype(np.uint8); cv2.imwrite(OUT, big); print(OUT, big.shape, 'blanco', round((bw > 0).mean(), 2), 'horizonte', hor)
