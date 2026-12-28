# Horneados lineales -> JPG listos para la web, mapa de costa y marcador liviano. Uso: textures.py <dir_trabajo> <dir_salida>
import sys, numpy as np, cv2
from PIL import Image
W, OUT = sys.argv[1:3]; EXPO = {'dia': .80, 'tarde': 1.0, 'noche': 3.5}; SAT = {'dia': 1.12, 'tarde': 1.10, 'noche': 1.05}
for st in EXPO:
    for key, name in (('A', 'terreno'), ('B', 'objetos')):
        x = np.load(f'{W}/bake_{key}_{st}.npy'); empty = x.sum(-1) <= 1e-7; x = x * EXPO[st]
        if st == 'noche': x = cv2.bilateralFilter(np.log1p(x).astype(np.float32), 5, .12, 1.6); x = np.expm1(x)      # saca el grano de las luces chicas
        x = x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14); x = np.clip(x, 0, 1) ** (1 / 2.2); g = x.mean(-1, keepdims=True); x = np.clip(g + (x - g) * SAT[st], 0, 1)
        u = (x * 255 + .5).astype(np.uint8); s = u.copy(); s[empty] = 0; small = cv2.blur(s.astype(np.float32), (41, 41)) / np.maximum(cv2.blur((~empty).astype(np.float32), (41, 41)), 1e-3)[..., None]; u[empty] = np.clip(small, 0, 255)[empty].astype(np.uint8)
        Image.fromarray(u).save(f'{OUT}/{name}_{st}.jpg', quality=76, optimize=True, progressive=True)
s = np.load(f'{W}/shore.npy'); d = cv2.distanceTransform((1 - s).astype(np.uint8), cv2.DIST_L2, 5) * (2.4 / 512) / .16; d = cv2.GaussianBlur(np.clip(d, 0, 1), (0, 0), 1.6); cv2.imwrite(f'{OUT}/costa.png', (d * 255).astype(np.uint8))
m = cv2.imread(f'{W}/marcador.png', 0); cv2.imwrite(f'{OUT}/marcador.png', cv2.resize(m, (1600, 2000), interpolation=cv2.INTER_AREA) // 85 * 85, [cv2.IMWRITE_PNG_COMPRESSION, 9])
Image.fromarray((np.load(f'{W}/paleta.npy') * 255 + .5).astype(np.uint8)).save(f'{OUT}/paleta.png', optimize=True)
