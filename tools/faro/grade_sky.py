# Etalonado de los cielos: crop_<estado>.npy (lineal) -> cielo_<estado>.jpg (sRGB, listo para la web). Uso: grade_sky.py <dir_trabajo> <dir_salida>
import sys, numpy as np
from PIL import Image
W, OUT = sys.argv[1:3]; AZ, LO, HI = 100, -4, 60
S = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); C = lambda *c: np.array(c, np.float32); R = np.random.default_rng(1)
for st in ('dia', 'tarde', 'noche'):
    x = np.load(f'{W}/crop_{st}.npy').astype(np.float32); h, w, _ = x.shape
    el = np.linspace(HI, LO, h)[:, None, None]; az = np.linspace(-AZ, AZ, w)[None, :, None]; near = S(35, -100, az); low = 1 - S(0, 30, el)
    if st == 'dia':
        haze = C(.70, .84, .98); x = x * 1.02 * C(.86, .97, 1.10); k = 1 - .98 * (1 - S(1.2, 10, el)); sat = 1.22
    if st == 'tarde':
        haze = (1 - near) * C(1.05, .36, .27) + near * C(2.1, .82, .26); x = x * 1.45 * (1 + low * C(.62, -.13, -.42)) * C(1.05, .92, 1.0); k = 1 - .95 * (1 - S(.2, 13, el)) ** 1.2; sat = 1.25
    if st == 'noche':
        x = x * .85; haze = C(.026, .046, .092); k = 1 - .97 * (1 - S(1.2, 10, el)); sat = 1.05
    x = haze * (1 - k) + x * k
    if st == 'noche':
        # estrellas: solo donde el cielo esta despejado
        base = np.median(x, axis=1, keepdims=True); clear = 1 - S(1.15, 1.7, x.sum(-1, keepdims=True) / np.percentile(x.sum(-1, keepdims=True), 22, axis=1, keepdims=True))
        star = np.zeros((h, w, 3), np.float32); n = 5200; ys, xs = R.integers(3, h - 3, n), R.integers(3, w - 3, n); b = R.pareto(1.7, n) * .10 + .05; tint = np.stack([1 + R.normal(0, .16, n), np.ones(n), 1 + R.normal(.08, .16, n)], 1)
        for y, q, v, c in zip(ys, xs, np.minimum(b, 2.2), tint):
            r = .58 + .24 * min(v, 1.6); yy, xx = np.mgrid[-3:4, -3:4]; star[y - 3:y + 4, q - 3:q + 4] += (np.exp(-(yy ** 2 + xx ** 2) / (2 * r * r))[..., None] * v * c).astype(np.float32)
        x = x + star * clear * S(2, 14, el)
    x = x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14); x = np.clip(x, 0, 1) ** (1 / 2.2)
    g = x.mean(-1, keepdims=True); x = np.clip(g + (x - g) * sat, 0, 1); x += R.normal(0, .5 / 255, x.shape)     # el ruido evita bandas en el degrade
    im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).resize((4096, 1312), Image.LANCZOS); im.save(f'{OUT}/cielo_{st}.jpg', quality=84, optimize=True, progressive=True)
