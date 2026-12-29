# Pasa la luz horneada a las texturas de la escena. Uso: texturas.py <dir_trabajo>
import sys, os, numpy as np, cv2
from PIL import Image
WORK = sys.argv[1]; DST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mundos', 'auto')
def film(x): return np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1)
for st, expo in (('dia', .62), ('noche', 1.5)):
    a = np.load(f'{WORK}/horno_{st}.npy')[:, :, :3]; lum = a.mean(2); on = lum > 1e-5; print(st, 'percentiles', np.round(np.percentile(lum[on], (5, 50, 95)), 3))
    c = film(a * expo) ** (1 / 2.2); g = c.mean(2, keepdims=True); c = np.clip(g + (c - g) * 1.12, 0, 1); im = cv2.bilateralFilter((c * 255).astype(np.uint8), 5, 9, 2); Image.fromarray(im).save(f'{DST}/{st}.webp', quality=84, method=6); print(os.path.getsize(f'{DST}/{st}.webp'))
