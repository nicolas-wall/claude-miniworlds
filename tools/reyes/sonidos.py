# Sonidos de los Reyes Magos, sintetizados (sin grabaciones de terceros). Uso: sonidos.py <dir_trabajo> <dir_salida>
# fondo.mp3: bucles (viento, grillos, marcha, nana). sonidos.mp3: sueltos. Anota los tramos en reyes.js.
import sys, os, re, numpy as np, subprocess, wave, json
WORK, OUT = sys.argv[1:3]; SR = 44100; rng = np.random.default_rng(17); TAU = 2 * np.pi
def band(n, lo, hi, tilt=0):      # ruido de banda, periodico: el final empalma con el principio
    f = np.fft.rfftfreq(n, 1 / SR); s = np.fft.rfft(rng.standard_normal(n)); g = 1 / (1 + (lo / np.maximum(f, 1)) ** 6) / (1 + (f / hi) ** 6); x = np.fft.irfft(s * g * np.maximum(f, 20) ** tilt, n); return x / x.std()
def save(name, x, rate): w = wave.open(f'{WORK}/{name}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32000).astype('<i2').tobytes()); w.close(); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{WORK}/{name}.wav', '-c:a', 'libmp3lame', '-ar', '32000', '-b:a', rate, f'{OUT}/{name}.mp3'], check=True)
def tail(secs, cut): m = int(secs * SR); ir = band(m, 200, cut) * np.exp(-np.arange(m) / SR * 5 / secs); return ir / np.sqrt((ir ** 2).sum())
def room(x, wet, secs=1.2, cut=2800): ir = tail(secs, cut); N = len(x) + len(ir); return np.concatenate([x, np.zeros(len(ir))]) + wet * np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)
def halo(x, wet, secs, cut): return x + wet * np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(tail(secs, cut), len(x)), len(x))      # lo mismo, pero en ronda: para bucles
T = lambda d: np.arange(int(d * SR)) / SR
def click(u, at, a, fq, k): v = np.maximum(u - at, 0); return np.where(u > at, np.sin(TAU * fq * v) * np.exp(-v * k) * a, 0)
def ring(u, at, f0, parts, a=1): v = np.maximum(u - at, 0); return np.where(u > at, sum(np.sin(TAU * f0 * r * v + r) * np.exp(-v * k) * w for r, k, w in parts) * a * np.clip(v / .0015, 0, 1), 0)
hz = lambda midi: 440 * 2 ** ((midi - 69) / 12)
def put(dst, at, x, a=1): dst[(int(at * SR) + np.arange(len(x))) % len(dst)] += a * x
# ---- viento del desierto: soplo grave y arena fina que pasa
u = T(12); n = len(u); gust = .55 + .45 * np.sin(TAU * u / 12 - 1) * np.sin(TAU * 2 * u / 12 + .5); wind = .50 * band(n, 70, 330, -.4) * gust + .055 * band(n, 2500, 7000, -.3) * gust ** 3
for f0, a, p in ((290, .15, 0), (415, .09, 2), (620, .035, 4)): wind += a * band(n, f0 * .94, f0 * 1.06) * (.5 + .5 * np.sin(TAU * 2 * u / 12 + p)) ** 2
# ---- grillos, para la noche
u = T(6); n = len(u); cri = np.zeros(n)
for f0, per, a, p in ((4150, .75, 1, 0), (4480, 1.0, .55, .31), (3860, 1.5, .35, .7)): q = np.mod(u + p, per); cri += a * np.sin(TAU * f0 * u) * (np.sin(np.pi * np.clip(q / .30, 0, 1)) > 0) * np.sin(np.pi * np.clip(q / .30, 0, 1)) ** .5 * np.clip(np.sin(TAU * 30 * q), 0, 1) ** 1.5
cri = halo(cri, .3, .6, 6000)
# ---- instrumentos: cuerda pulsada (Karplus-Strong), flauta de canna y cajita de musica
def string(midi, d, soft=.5):
    f = hz(midi); P = SR / f - .5; N = int(P); fr = P - N; m = int(d * SR); b = rng.uniform(-1, 1, N + 1); k = max(1, int(1 + 5 * soft)); b = np.convolve(np.concatenate([b, b]), np.ones(k) / k, 'same')[:N + 1]; b -= b.mean(); y = np.zeros(m + N + 2); y[:N + 1] = b; damp = .9965 ** (110 / f)
    for i in range(N + 1, m + N + 1, N - 1):      # de a un periodo por vez, que en numpy va rapido
        j = np.arange(i, min(i + N - 1, m + N + 1)); a0, a1, a2 = y[j - N], y[j - N - 1], y[j - N - 2] if N + 2 <= i else np.zeros(len(j)); y[j] = damp * ((1 - fr) * .5 * (a0 + a1) + fr * .5 * (a1 + a2))
    y = y[N + 1:N + 1 + m]; return y / (np.abs(y).max() + 1e-9) * np.clip((d - np.arange(m) / SR) / .15, 0, 1)
def reed(midi, d, slide=0):
    v = T(d + .12); f = hz(midi) * (1 - slide * np.exp(-v * 22)) * (1 + .006 * np.sin(TAU * 5.2 * v) * np.clip(v / .5, 0, 1)); ph = TAU * np.cumsum(f) / SR; e = np.clip(v / .07, 0, 1) * np.clip((d + .12 - v) / .14, 0, 1); return e * (np.sin(ph) + .22 * np.sin(2 * ph + .4) + .10 * np.sin(3 * ph) + .05 * band(len(v), hz(midi) * .8, hz(midi) * 3))
def drum(low): v = T(.5); return np.sin(TAU * (78 if low else 190) * v * (1 + .10 * np.exp(-v * 30))) * np.exp(-v * (11 if low else 26)) + .10 * band(len(v), 300, 2200) * np.exp(-v * (60 if low else 38))
# marcha de la caravana: melodia propia, en modo hiyaz sobre re. 8 compases de 4
BT = .60; mar = np.zeros(int(round(32 * BT * SR))); at = 0
for m_, b in [(62, 1.5), (63, .5), (66, 1), (67, 1), (69, 2), (67, .5), (66, .5), (67, 1), (66, 1), (63, 1), (66, .5), (63, .5), (62, 1), (62, 4)]: put(mar, at * BT, reed(m_, b * BT * .96, .03 if b >= 1 else 0), .15); at += b
for m_, b in [(69, 1.5), (70, .5), (72, 1), (70, 1), (69, 2), (67, 1), (66, 1), (67, .5), (66, .5), (63, 1), (62, 1), (60, 1), (62, 4)]: put(mar, at * BT, reed(m_, b * BT * .96, .03 if b >= 1 else 0), .15); at += b
for bar, (r, q) in enumerate([(50, 57), (50, 57), (51, 58), (50, 57), (55, 62), (50, 57), (48, 55), (50, 57)]):
    for k, (m_, a) in enumerate([(r, .34), (q, .17), (r + 12, .20), (q, .15), (r, .24), (q, .15), (r + 12, .20), (q, .14)]): put(mar, (bar * 4 + k * .5) * BT + rng.uniform(0, .008), string(m_, 1.5), a)
    for k, a, low in ((0, .26, 1), (1.5, .10, 0), (2, .18, 1), (3, .11, 0), (3.5, .06, 0)): put(mar, (bar * 4 + k) * BT, drum(low), a)
mar = halo(mar, .35, 1.6, 2600)
# nana del pesebre: Noche de paz (F. X. Gruber, 1818, dominio publico), en cajita y arpa
BT = .46; BOX = ((1, 2.6, 1), (2.0, 4.5, .25), (3.01, 8, .22), (5.4, 16, .12)); N1 = {'S': 67, 'L': 69, 'M': 64, 'D': 72, 'd': 60, 'T': 71, 'R': 74, 'F': 65, 'f': 77, 'e': 76}
tune = 'S1.5 L.5 S1 M3 S1.5 L.5 S1 M3 R2 R1 T3 D2 D1 S3 L2 L1 D1.5 T.5 L1 S1.5 L.5 S1 M3 L2 L1 D1.5 T.5 L1 S1.5 L.5 S1 M3 R2 R1 f1.5 R.5 T1 D3 e3 D1.5 S.5 M1 S1.5 F.5 R1 d6'.replace('F.5 R1', 'F.5 r1').split(); N1['r'] = 62
nana = np.zeros(int(round(sum(float(t[1:]) for t in tune) * BT * SR))); at = 0; v = T(2.6)
for t in tune: put(nana, at * BT + rng.uniform(0, .008), ring(v, 0, hz(N1[t[0]] + 12), BOX) * np.clip((2.6 - v) / .4, 0, 1), .26); at += float(t[1:])
C, G, F = (48, 55, 64), (43, 55, 59), (41, 53, 57)
for b, (x, y, z) in enumerate([C, C, C, C, G, G, C, C, F, F, C, C, F, F, C, C, G, G, C, C, C, G, C, C]): [put(nana, (b * 3 + k) * BT + rng.uniform(0, .01), string(q + 12 * (k == 0 and q < 43), 2.2, .9), a) for k, q, a in ((0, x, .26), (1, y, .15), (2, z, .13))]
nana = halo(nana, .45, 2.2, 3200)
def loops(parts):
    seq, cue, at = [], {}, 0
    for k, (x, pk) in parts.items(): x = x / np.abs(x).max() * pk; a, b = int(.20 * SR), int(.25 * SR); ext = np.concatenate([x[-a:], x, x[:b]]); cue[k] = [round(at + .20, 4), round(at + .20 + len(x) / SR, 4)]; seq += [ext, np.zeros(int(.05 * SR))]; at += (len(ext) + int(.05 * SR)) / SR
    return np.concatenate(seq), cue
# fogata: soplo grave y chasquidos
keep, rng = rng, np.random.default_rng(5); u = T(6); n = len(u); fire = .10 * band(n, 80, 420, -.3) * (1 + .3 * np.sin(TAU * 3 * u / 6)) + .012 * band(n, 1500, 6000)
for t in rng.uniform(0, 6, 70): m = int(rng.uniform(.002, .014) * SR); put(fire, t, rng.standard_normal(m) * np.exp(-np.arange(m) / m * 5), rng.uniform(.15, 1) ** 2.5 * .8)
rng = keep
bg, cues = loops(dict(viento=(wind, .7), grillos=(cri, .5), marcha=(mar, .8), nana=(nana, .8), fuego=(fire, .7))); save('fondo', bg, '32k')
# ---- sueltos
def cowbell(f0, at2): u = T(.9); P = ((1, 6, 1), (1.48, 9, .7), (2.13, 13, .45), (2.9, 20, .3), (4.1, 30, .15)); return room(ring(u, .004, f0, P) + ring(u, at2, f0 * 1.004, P, .45), .25, .7, 3500)
b1, b2, b3 = cowbell(620, .21), cowbell(735, .17), cowbell(880, .24)
u = T(.30); n = len(u); step = band(n, 350, 2600, -.4) * np.sin(np.pi * np.clip(u / .26, 0, 1)) ** 1.5 * np.exp(-u * 9) + click(u, .01, .9, 75, 26)      # pisada en la arena
u = T(1.5); n = len(u); q = u / 1.5; f = 92 + 46 * np.sin(np.pi * q ** .8) + 5 * band(n, 3, 14); ph = TAU * np.cumsum(f) / SR; src = sum(np.sin(h * ph + h * h) / h ** .5 for h in range(1, 26)) * (1 + .5 * band(n, 14, 40)) + .5 * band(n, 100, 1500); fq = np.fft.rfftfreq(2 * n, 1 / SR)
voice = lambda x, forms: np.fft.irfft(np.fft.rfft(x, 2 * len(x)) * sum(a * np.exp(-((np.fft.rfftfreq(2 * len(x), 1 / SR) - c) / w) ** 2) for c, w, a in forms), 2 * len(x))[:len(x)]
camel = room(voice(src, ((330, 130, 1), (760, 170, .7), (1700, 300, .22))) * np.sin(np.pi * q ** .7) ** .8, .3, .9, 2200)
def sheep(d, f0): u = T(d); n = len(u); q = u / d; f = f0 * (1.05 - .16 * q) * (1 + .035 * np.sin(TAU * 7.5 * u)); ph = TAU * np.cumsum(f) / SR; s = sum(np.sin(h * ph + h) / h ** .4 for h in range(1, 20)); return room(voice(s, ((720, 200, 1), (1500, 260, .8), (2700, 400, .35))) * (.62 + .38 * np.sin(TAU * 7.5 * u + 1)) * np.clip(u / .05, 0, 1) * np.clip((d - u) / .18, 0, 1), .25, .7, 3000)
s1, s2 = sheep(.85, 285), sheep(.62, 350)
u = T(2.2); star = sum(ring(u, .02 + k * .13 + rng.uniform(0, .03), f0, ((1, 3, 1), (2.76, 8, .25)), .5 + .5 * (k % 2)) for k, f0 in enumerate((2093, 2637, 3136, 2349, 3520, 4186))); star = room(star, .5, 1.6, 6000)
# sobre que se abre: el lacre que se quiebra, el papel que se despliega y un brillo
D = 3.0; u = T(D); n = len(u); door = click(u, .03, .9, 240, 70) + click(u, .032, .6, 1500, 150) + click(u, .075, .4, 900, 120) + .5 * band(n, 900, 6000) * np.exp(-np.maximum(u - .03, 0) * 45) * (u > .03); sp = np.interp(u, [0, .15, .4, 1.3, 2.1, 2.6, D], [0, .1, .7, 1, .5, .1, 0]); grain = np.zeros(n)
for t in rng.uniform(.18, 2.5, 420): a = rng.uniform(.2, 1) ** 3 * np.interp(t, u[::400], sp[::400]); i = int(t * SR); m = int(rng.uniform(.002, .012) * SR); grain[i:i + m] += a * rng.standard_normal(m) * np.exp(-np.arange(m) / m * 4)
G_ = np.fft.rfft(grain); fr_ = np.fft.rfftfreq(n, 1 / SR); grain = np.fft.irfft(G_ / (1 + (700 / np.maximum(fr_, 1)) ** 4) / (1 + (fr_ / 7000) ** 4), n); door += .8 * grain + sp * (.045 * band(n, 700, 5000, -.3) * (.6 + .4 * band(n, 6, 25)) + .06 * band(n, 90, 500, -.3))
for k, f0 in enumerate((1175, 1480, 1760, 2349, 2960, 3520)): door += ring(u, .95 + k * .13, f0, ((1, 3.2, 1), (2.76, 8, .3)), .13)
door = room(door, .35, 1.2, 3600)
# ronquido suave: entra el aire, tiembla, y sale en un soplo
keep, rng = rng, np.random.default_rng(6); u = T(2.3); n = len(u); f = 62 + 8 * np.sin(np.pi * np.clip(u / 1.0, 0, 1)); ph = TAU * np.cumsum(f) / SR; inn = np.sin(np.pi * np.clip(u / 1.05, 0, 1)) ** 1.3; out_ = np.sin(np.pi * np.clip((u - 1.2) / 1.0, 0, 1)) ** 1.5; snore = room(voice(sum(np.sin(h * ph + h * h) / h ** .6 for h in range(1, 18)) + .4 * band(n, 100, 1200), ((260, 110, 1), (620, 160, .45), (1300, 250, .10))) * inn + .05 * band(n, 500, 1900, -.4) * out_, .2, .6, 1800); rng = keep
parts = dict(cencerro1=(b1, .55), cencerro2=(b2, .55), cencerro3=(b3, .5), paso=(step, .6), camello=(camel, .7), oveja1=(s1, .6), oveja2=(s2, .55), brillo=(star, .5), puerta=(door, .85), ronquido=(snore, .6)); seq, at = [np.zeros(int(.2 * SR))], .2
for k, (x, pk) in parts.items(): f = int(.05 * SR); x = x / np.abs(x).max() * pk; x[-f:] *= np.linspace(1, 0, f); cues[k] = [round(at, 3), round(len(x) / SR + .03, 3)]; gap = np.zeros(int(.2 * SR)); seq += [x, gap]; at += (len(x) + len(gap)) / SR
save('sonidos', np.concatenate(seq), '48k'); js = f'{OUT}/reyes.js'; s = open(js, encoding='utf8').read(); s, k = re.subn(r'/\*cues\*/.*?/\*fin\*/', lambda _: '/*cues*/' + json.dumps(cues) + '/*fin*/', s); assert k == 1; open(js, 'w', encoding='utf8', newline='\n').write(s)
print(json.dumps(cues), {k: os.path.getsize(f'{OUT}/{k}.mp3') for k in ('fondo', 'sonidos')})
