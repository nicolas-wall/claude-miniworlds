# Comprime las capas de selva y el suelo para el telefono. Uso: python tools/dinos/texturas.py
import os
import numpy as np
from PIL import Image, ImageFilter
RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); REF = os.path.join(RAIZ, 'ref', 'dinos'); SAL = os.path.join(RAIZ, 'mundos', 'dinos'); total = 0
def guardar(im, n, q, **k):
    global total; f = os.path.join(SAL, n); im.save(f, 'WEBP', quality=q, method=6, **k); total += os.path.getsize(f); print(n, im.size, os.path.getsize(f) // 1024, 'KB')
for n, ancho, q in (('a', 2560, 62), ('b', 2048, 52), ('c', 1536, 46)):
    d = Image.open(os.path.join(REF, 'capas', f'{n}-dia.png')); d = d.resize((ancho, round(d.height * ancho / d.width)), Image.LANCZOS); a = np.asarray(d).astype(float); al = a[..., 3:] / 255
    c = Image.fromarray(np.uint8(a[..., :3] * al)); m = Image.fromarray(np.uint8(al[..., 0] * 255)); r = np.asarray(c.filter(ImageFilter.GaussianBlur(5))).astype(float) / np.maximum(np.asarray(m.filter(ImageFilter.GaussianBlur(5))).astype(float)[..., None] / 255, .02)      # color corrido hacia lo transparente, sin borde oscuro
    rgb = np.clip(a[..., :3] * np.sqrt(al) + r * (1 - np.sqrt(al)), 0, 255); g = np.clip((rgb / 255) ** .82 * 255, 0, 255); guardar(Image.fromarray(np.dstack([g, al * 255]).astype(np.uint8)), f'selva-{n}.webp', q, alpha_quality=55, exact=True)
    l = Image.open(os.path.join(REF, 'capas', f'{n}-lampara.png')).convert('RGB').convert('L'); l = l.resize((ancho // 3, round(l.height * ancho / l.width / 3)), Image.LANCZOS); guardar(l, f'luz-{n}.webp', 55)
for n, s in (('barro', 'brown_mud_leaves_01'), ('hojarasca', 'forrest_ground_01')): guardar(Image.open(os.path.join(REF, 'ph', s, 'Diffuse.jpg')).convert('RGB').resize((1024, 1024), Image.LANCZOS), n + '.webp', 58)
print('total', total // 1024, 'KB')
