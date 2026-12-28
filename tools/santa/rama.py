# Dibuja la textura de ramas de pino: 1024 x 1024, abajo verde y arriba nevada, con el tallo de izquierda a derecha. Solo usa numpy, asi corre dentro de Blender.
import math, random
import numpy as np

def sprig_image(path):
    import bpy
    W, H, SS = 1024, 512, 1; rg = random.Random(7); full = np.zeros((1024, 1024, 4), np.float32)
    for half in (0, 1):
        im = np.zeros((H, W, 4), np.float32); im[..., :3] = (.10, .20, .11) if not half else (.5, .56, .6)
        def line(x0, y0, x1, y1, r0, r1, col):
            n = max(2, int(math.hypot(x1 - x0, y1 - y0) / max(.8, min(r0, r1) * .8)))
            for i in range(n + 1):
                t = i / n; x, y, r = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t; a, b, c, d = int(max(0, x - r - 1)), int(min(W, x + r + 2)), int(max(0, y - r - 1)), int(min(H, y + r + 2))
                if a >= b or c >= d: continue
                yy, xx = np.mgrid[c:d, a:b]; k = np.clip(r + .5 - np.hypot(xx - x, yy - y), 0, 1)[..., None]; q = im[c:d, a:b]; q[..., :3] = q[..., :3] * (1 - k) + np.array(col, np.float32) * k; q[..., 3:] = np.maximum(q[..., 3:], k)
        twigs = [(0, 256, 985, 256, 6)]
        for i in range(17):
            t = .03 + i / 17 * .93; L = 235 * (1 - t) ** .60 * rg.uniform(.85, 1.08) + 22
            for s in (-1, 1): a = s * rg.uniform(.72, .95); x = t * 985; twigs.append((x, 256, min(1010, x + L * math.cos(a)), 256 + L * math.sin(a), 3.2))
        for x0, y0, x1, y1, r in twigs: line(x0, y0, x1, y1, r, r * .5, (.16, .10, .06))
        for x0, y0, x1, y1, r in twigs:
            L = math.hypot(x1 - x0, y1 - y0); base = math.atan2(y1 - y0, x1 - x0)
            for i in range(int(L / 4.2)):
                t = (i + rg.random()) / (L / 4.2); x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; g = rg.uniform(.65, 1.35) * (.8 + .5 * t)
                for s in (-1, 1): a = base + s * rg.uniform(.45, .95); n = rg.uniform(24, 36); line(x, y, x + n * math.cos(a), y + n * math.sin(a), 2.3, 1.1, (.045 * g, .125 * g, .052 * g))
        if half:
            for x0, y0, x1, y1, r in twigs[1:] + twigs[:1]:
                L = math.hypot(x1 - x0, y1 - y0)
                for i in range(int(L / 9)):
                    t = i / (L / 9)
                    if rg.random() < .80: x, y = x0 + (x1 - x0) * t + rg.uniform(-5, 5), y0 + (y1 - y0) * t + rg.uniform(-5, 5); w = rg.uniform(.86, 1.); line(x, y, x + rg.uniform(-9, 9), y + rg.uniform(-9, 9), rg.uniform(6, 13), rg.uniform(4, 9), (.80 * w, .86 * w, .94 * w))
        full[half * 512:(half + 1) * 512] = im
    o = bpy.data.images.new('rama', 1024, 1024, alpha=True, float_buffer=False); full[..., :3] = np.where(full[..., :3] <= .0031308, full[..., :3] * 12.92, 1.055 * np.maximum(full[..., :3], 1e-6) ** (1 / 2.4) - .055); o.alpha_mode = 'CHANNEL_PACKED'; o.pixels.foreach_set(full.ravel()); o.filepath_raw = path; o.file_format = 'PNG'; o.save(); bpy.data.images.remove(o)
