# Herramientas comunes para dibujar marcadores en blanco y negro puro, estilo xilografia (1600 x 2000)
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H, W = 2000, 1600; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); PI = np.pi
def S(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def carve(f, white, soft=.12): return S(-soft, soft, white - np.abs(f - np.floor(f) - .5) * 2)      # surcos: white = cuanto blanco
def fbm(cx, cy, oct_=4, seed=0):
    r = np.random.default_rng(seed); out = np.zeros((H, W), np.float32); amp = 1; tot = 0
    for o in range(oct_): g = r.random((int(cy * 2 ** o) + 3, int(cx * 2 ** o) + 3), np.float32); out += amp * cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= .5
    return (out / tot - .5) * 2
def ell(n): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
fix = lambda p: np.round(np.array(p, np.float64) * 16).astype(np.int32)
def poly(*ps):
    m = np.zeros((H, W), np.uint8)
    for p in ps: cv2.fillPoly(m, [fix(p)], 255, cv2.LINE_AA, 4)
    return m / 255.
def stroke(p, t): m = np.zeros((H, W), np.uint8); cv2.polylines(m, [fix(p)], False, 255, t, cv2.LINE_AA, 4); return m / 255.
def disc(x, y, r, ry=None): return S(1.5, -1.5, np.hypot(X - x, (Y - y) * r / (ry or r)) - r)
def grow(m, n): return cv2.dilate(m.astype(np.float32), ell(n))
def shrink(m, n): return cv2.erode(m.astype(np.float32), ell(n))
def lay(img, m, v): return img * (1 - m) + v * m
def spl(ps, k=14):
    ps = np.array(ps, float); q = np.vstack([2 * ps[0] - ps[1], ps, 2 * ps[-1] - ps[-2]]); t = np.linspace(0, 1, k, endpoint=False)[:, None]
    return np.vstack([.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])] + [ps[-1:]])
def tilt(m, x, y, deg): h, w = m.shape; A = cv2.getRotationMatrix2D((w / 2, h / 2), deg, 1); A[:, 2] += (x - w / 2, y - h / 2); return cv2.warpAffine(m, A, (W, H), flags=cv2.INTER_AREA) / 255.
def words(w, h, rows, font='C:/Windows/Fonts/ROCKB.TTF'):
    i = Image.new('L', (w, h)); d = ImageDraw.Draw(i)
    for s, z, y, dx in rows: d.text((w / 2 + dx, y), s, font=ImageFont.truetype(font, z), fill=255, anchor='mm')
    return np.array(i)
def finish(img, seed, out):
    """marco de tacos irregulares, distinto segun seed; saca las motas que la impresora pierde y guarda al doble de tamanio"""
    img = cv2.GaussianBlur(img.astype(np.float32), (0, 0), 1.1); m = 58; frame = (X < m) | (X >= W - m) | (Y < m) | (Y >= H - m); side = np.select([Y < m, Y >= H - m, X < m], [0, 1, 2], 3); per = np.where(side < 2, X, Y); dist = np.minimum.reduce([X, Y, W - 1 - X, H - 1 - Y]); fr = np.zeros((H, W), np.float32)
    for s in range(4):
        r = np.random.default_rng(seed + s); p = 0; last = -1
        while p < H: L = r.uniform(46, 170); k = r.choice([q for q in range(5) if q != last]); last = k; c = (side == s) & (per >= p) & (per < p + L); v = [np.ones((H, W)), np.zeros((H, W)), (np.abs((per - p) - L / 2) + np.abs(dist - 28) < 21), (per - p) % 34 < 17, np.where(dist < 28, 1, 0)][k]; fr = np.where(c, v, fr); p += L
    fr = np.where((dist < 9) | (dist > m - 12), 0, fr); img = np.where(frame, cv2.GaussianBlur(fr.astype(np.float32), (0, 0), .9), img); bw = (img > .5).astype(np.uint8) * 255
    for v_ in (0, 1): n, lab, st, _ = cv2.connectedComponentsWithStats((bw == 255 * v_).astype(np.uint8), connectivity=8); bad = st[:, 4] < 40; bad[0] = False; bw[bad[lab]] = 255 * (1 - v_)
    big = cv2.GaussianBlur(cv2.resize(bw, (W * 2, H * 2), interpolation=cv2.INTER_CUBIC), (0, 0), 1.3); big = ((big > 127) * 255).astype(np.uint8); cv2.imwrite(out, big); print(out, big.shape, 'blanco', round((bw > 0).mean(), 2))
