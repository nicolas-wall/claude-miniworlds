# Horneados lineales -> JPG listos para la web, paleta de hojas y marcador liviano. Uso: textures.py <dir_trabajo> <dir_salida>
import sys, numpy as np, cv2, shutil, os
from PIL import Image
W, OUT = sys.argv[1:3]; EXPO = {'dia': .85, 'tarde': 1.0, 'noche': 3.5}; SAT = {'dia': 1.12, 'tarde': 1.10, 'noche': 1.05}
for st in EXPO:
    for key, name in (('A', 'terreno'), ('B', 'edificio'), ('C', 'entorno')):
        x = np.load(f'{W}/sbake_{key}_{st}.npy')
        if key == 'A': c = x[1166:1538, 1368:2046]; c[:] = np.maximum(c, cv2.GaussianBlur(np.median(c[:, 37:67], 1)[:, None], (1, 31), 5).reshape(-1, 1, 3) * .42)      # corte de hielo: la lengua le hace sombra negra, y se ve mientras va saliendo
        empty = x.sum(-1) <= 1e-7; x = x * EXPO[st]
        if st != 'dia': x = cv2.bilateralFilter(np.log1p(x).astype(np.float32), 5, .12 if st == 'noche' else .07, 1.4); x = np.expm1(x)      # saca el grano de las luces chicas
        x = x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14); x = np.clip(x, 0, 1) ** (1 / 2.2); g = x.mean(-1, keepdims=True); x = np.clip(g + (x - g) * SAT[st], 0, 1)
        u = (x * 255 + .5).astype(np.uint8); s = u.copy(); s[empty] = 0; small = cv2.blur(s.astype(np.float32), (41, 41)) / np.maximum(cv2.blur((~empty).astype(np.float32), (41, 41)), 1e-3)[..., None]; u[empty] = np.clip(small, 0, 255)[empty].astype(np.uint8)
        Image.fromarray(u).save(f'{OUT}/{name}_{st}.webp', quality=72, method=6); print(name, st, 'uso', round(1 - empty.mean(), 2), os.path.getsize(f'{OUT}/{name}_{st}.webp'))
    shutil.copy(f'{OUT}/../faro/cielo_{st}.jpg', OUT)
Image.fromarray((np.load(f'{W}/spaleta.npy') * 255 + .5).astype(np.uint8)).save(f'{OUT}/paleta.png', optimize=True)
Image.open(f'{W}/rama.png').save(f'{OUT}/rama.webp', quality=82, alpha_quality=70, method=6, exact=True); print('rama', os.path.getsize(f'{OUT}/rama.webp'))      # ramas de pino con transparencia
