# Sonidos del faro, sintetizados (sin grabaciones de terceros). Uso: sonidos.py <dir_trabajo> <dir_salida>. Escribe mar.mp3 (bucle) y sonidos.mp3 (sueltos).
import sys, numpy as np, subprocess, wave, json
WORK, OUT = sys.argv[1:3]; SR = 44100; rng = np.random.default_rng(11)
def band(n, lo, hi, tilt=0):      # ruido de banda, periodico: el final empalma con el principio
    f = np.fft.rfftfreq(n, 1 / SR); s = np.fft.rfft(rng.standard_normal(n)); g = 1 / (1 + (lo / np.maximum(f, 1)) ** 6) / (1 + (f / hi) ** 6); x = np.fft.irfft(s * g * np.maximum(f, 20) ** tilt, n); return x / x.std()
def save(name, x, rate):
    x = np.clip(x, -1, 1); w = wave.open(f'{WORK}/{name}.wav', 'wb'); w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32000).astype('<i2').tobytes()); w.close(); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{WORK}/{name}.wav', '-c:a', 'libmp3lame', '-b:a', rate, f'{OUT}/{name}.mp3'], check=True)
# ---- mar: fondo parejo + olas que rompen y se retiran sobre la piedra
L = 26; n = L * SR; t = np.arange(n) / SR; sea = np.zeros((n, 2))
for c in (0, 1): sea[:, c] += .050 * band(n, 60, 420, -.5) + .014 * band(n, 500, 2600, -.4) + .010 * band(n, 180, 700, -.3) * (1 + .5 * np.sin(2 * np.pi * t * 3 / L + c))      # rumor + viento
for k, (at, amp, pan) in enumerate([(1.0, .9, -.3), (6.6, .6, .35), (11.2, 1.0, 0), (16.4, .55, -.5), (20.6, .8, .3)]):
    d = 9.; m = int(d * SR); u = np.arange(m) / SR; idx = (int(at * SR) + np.arange(m)) % n; up = lambda a, b: np.clip((u - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((u - a) / (b - a), 0, 1))
    swell = up(0, 2.2) * np.exp(-np.maximum(u - 2.2, 0) * 1.1); crash = up(1.7, 2.5) * np.exp(-np.maximum(u - 2.5, 0) * 1.5); hiss = up(2.3, 3.6) * np.exp(-np.maximum(u - 3.6, 0) * .75); fizz = .7 + .3 * band(m, 2, 14)
    for c in (0, 1): g = np.sqrt(.5 * (1 + (pan if c else -pan))) * 1.2 * amp; sea[idx, c] += g * np.sin(np.pi * np.clip(u / d, 0, 1)) ** .3 * (.085 * swell * band(m, 50, 260) + .080 * crash * band(m, 200, 1900, -.35) + .034 * hiss * fizz * band(m, 1500, 7500, -.4))
sea *= .75 / np.abs(sea).max(); ext = np.concatenate([sea, sea[:int(.6 * SR)]]); save('mar', ext, '80k')
# ---- sueltos, cada uno en su tramo
def env(u, a, r): return np.clip(u / a, 0, 1) * np.clip((u[-1] - u) / r, 0, 1)
def room(x, wet, secs=1.6, cut=2600): m = int(secs * SR); ir = band(m, 200, cut) * np.exp(-np.arange(m) / SR * 5 / secs); ir /= np.sqrt((ir ** 2).sum()); N = len(x) + m; y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N); return np.concatenate([x, np.zeros(m)]) + wet * y
def gull(calls, f0):
    out = np.zeros(int((sum(c[0] + c[1] for c in calls) + .1) * SR)); p = 0
    for d, gap, amp, hi in calls:
        m = int(d * SR); u = np.linspace(0, 1, m); f = f0 * hi * (.72 + .42 * np.sin(np.pi * np.clip(u * 1.25, 0, 1)) ** .7 - .20 * u) * (1 + .012 * np.sin(2 * np.pi * 34 * u * d) + .008 * band(m, 5, 40)); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.zeros(m)
        for h in range(1, 9): fh = f * h; x += np.sin(h * ph + h) * (np.exp(-((fh - 1500) / 750) ** 2) + .75 * np.exp(-((fh - 3100) / 800) ** 2) + .10 / h)
        x = np.tanh(x * 1.5 * (1 + .25 * band(m, 40, 140))) + .05 * band(m, 1200, 4500); out[p:p + m] += amp * x * np.sin(np.pi * u ** .6) ** .8; p += m + int(gap * SR)
    return room(out, .55, 1.5, 3200)
g1 = gull([(.34, .16, .7, 1), (.30, .12, 1, 1.08), (.26, .10, .95, 1.10), (.24, .10, .85, 1.08), (.22, .10, .7, 1.03), (.22, .1, .5, .98)], 780); g2 = gull([(.48, .3, 1, 1.0), (.40, .1, .7, .94)], 860); g3 = gull([(.16, .09, .8, .8), (.15, .10, 1, .82), (.17, .1, .8, .78)], 700)
u = np.arange(int(2.8 * SR)) / SR; e = np.clip(u / .18, 0, 1) * np.clip((2.8 - u) / .35, 0, 1); fr = 116 * (1 - .10 * np.clip((u - 2.25) / .5, 0, 1)); ph = 2 * np.pi * np.cumsum(fr) / SR; horn = sum(np.sin(h * ph + .3 * h) * a for h, a in ((1, 1), (2, .75), (3, .5), (4, .22), (5, .14), (6, .06))) * e * (1 + .05 * np.sin(2 * np.pi * 5.5 * u)); horn = room(horn, .8, 3.0, 900)
u = np.arange(int(3.2 * SR)) / SR; hit = lambda a: sum(np.sin(2 * np.pi * 540 * r * u + r) * np.exp(-u * k) * w for r, k, w in ((.5, .9, .5), (1, 1.2, 1), (1.19, 1.7, .6), (1.56, 2.4, .45), (2, 2.6, .5), (2.74, 4, .3), (3.76, 6, .2))) * a; bell = hit(1) * np.clip(u / .003, 0, 1); q = int(1.05 * SR); bell[q:] += (hit(.55) * np.clip(u / .003, 0, 1))[:-q]; bell = room(bell, .5, 2.0, 2400)
# puerta: traba, bisagra que cruje, aire que sale y golpecito al final
D = 3.9; m = int(D * SR); u = np.arange(m) / SR; door = np.zeros(m); click = lambda at, a, fq, k: np.where(u > at, np.sin(2 * np.pi * fq * (u - at)) * np.exp(-np.maximum(u - at, 0) * k) * a, 0); door += click(.02, .5, 310, 60) + click(.02, .35, 1750, 160) + click(.09, .3, 240, 70); speed = np.interp(u, [0, .1, .7, .85, 1.7, 2.7, 3.1, D], [0, .25, .12, .35, 1, .45, .05, 0]); rate = 26 + 95 * speed * (1 + .25 * band(m, 1, 6)); pulses = np.diff(np.floor(np.cumsum(np.maximum(rate, 5)) / SR), prepend=0) > 0; exc = pulses * (.6 + .4 * rng.random(m)) * np.clip(speed * 3, 0, 1)
fq = np.fft.rfftfreq(m * 2, 1 / SR); res = sum(a / (1 + 1j * qf * (fq / f - f / np.maximum(fq, 1))) for f, qf, a in ((420, 9, .8), (760, 14, 1), (1180, 16, .8), (1950, 18, .45), (2900, 16, .2))); creak = np.fft.irfft(np.fft.rfft(exc, m * 2) * res, m * 2)[:m]; creak /= np.abs(creak).max(); door += .34 * creak; air = np.exp(-((u - 1.55) / .62) ** 2); door += air * (.13 * band(m, 90, 700, -.3) + .035 * band(m, 900, 4200, -.3)) + click(3.0, .35, 95, 22) + click(3.0, .12, 420, 50); door = room(door, .35, 1.0, 2200)
parts = dict(gaviota1=(g1, .55), gaviota2=(g2, .55), gaviota3=(g3, .5), sirena=(horn, .8), campana=(bell, .55), puerta=(door, .85)); seq, cues, at = [np.zeros(int(.2 * SR))], {}, .2
for k, (x, pk) in parts.items(): f = int(.08 * SR); x = x / np.abs(x).max() * pk; x[-f:] *= np.linspace(1, 0, f); cues[k] = [round(at, 3), round(len(x) / SR + .05, 3)]; gap = np.zeros(int(.25 * SR)); seq += [x, gap]; at += (len(x) + len(gap)) / SR
allx = np.concatenate(seq); save('sonidos', allx[:, None], '56k'); json.dump(cues, open(f'{WORK}/cues.json', 'w')); print(json.dumps(cues), 'mar', L)
