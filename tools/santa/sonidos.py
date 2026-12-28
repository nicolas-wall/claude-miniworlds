# Sonidos del taller de Santa, sintetizados (sin grabaciones de terceros). Uso: sonidos.py <dir_trabajo> <dir_salida>
# fondo.mp3: bucles (motor, viento, cajita de musica). sonidos.mp3: sueltos. Anota los tramos en santa.js.
import sys, os, re, numpy as np, subprocess, wave, json
WORK, OUT = sys.argv[1:3]; SR = 44100; rng = np.random.default_rng(5); TAU = 2 * np.pi
def band(n, lo, hi, tilt=0):      # ruido de banda, periodico: el final empalma con el principio
    f = np.fft.rfftfreq(n, 1 / SR); s = np.fft.rfft(rng.standard_normal(n)); g = 1 / (1 + (lo / np.maximum(f, 1)) ** 6) / (1 + (f / hi) ** 6); x = np.fft.irfft(s * g * np.maximum(f, 20) ** tilt, n); return x / x.std()
def save(name, x, rate): w = wave.open(f'{WORK}/{name}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32000).astype('<i2').tobytes()); w.close(); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{WORK}/{name}.wav', '-c:a', 'libmp3lame', '-b:a', rate, f'{OUT}/{name}.mp3'], check=True)
def room(x, wet, secs=1.2, cut=2800): m = int(secs * SR); ir = band(m, 200, cut) * np.exp(-np.arange(m) / SR * 5 / secs); ir /= np.sqrt((ir ** 2).sum()); N = len(x) + m; y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N); return np.concatenate([x, np.zeros(m)]) + wet * y
T = lambda d: np.arange(int(d * SR)) / SR
def click(u, at, a, fq, k): v = np.maximum(u - at, 0); return np.where(u > at, np.sin(TAU * fq * v) * np.exp(-v * k) * a, 0)
def ring(u, at, f0, parts, a=1): v = np.maximum(u - at, 0); return np.where(u > at, sum(np.sin(TAU * f0 * r * v + r) * np.exp(-v * k) * w for r, k, w in parts) * a * np.clip(v / .0015, 0, 1), 0)
# ---- bucles
u = T(8); n = len(u); chug = .5 + .5 * np.sin(TAU * 2 * u) ** 3; motor = sum(np.sin(TAU * 48 * h * u + h * h) * a for h, a in ((1, 1), (2, .8), (3, .35), (4, .3), (5, .12), (8, .08))) * (.75 + .25 * chug) * .3 + .10 * band(n, 90, 500, -.4) * (.6 + .6 * chug) + .05 * band(n, 900, 3000, -.4) * (.3 + chug)
for k in range(32): motor += .10 * ring(u, k * .25 + .01, 310 + 70 * (k % 2), ((1, 60, 1), (2.7, 90, .5)))      # traqueteo parejo
u = T(12); n = len(u); gust = .55 + .45 * np.sin(TAU * u / 12 - 1) * np.sin(TAU * 3 * u / 12 + .5); f = np.fft.rfftfreq(n, 1 / SR); wind = .55 * band(n, 90, 420, -.4) * gust; whistle = band(n, 1, 3)
for f0, a, p in ((430, .16, 0), (610, .10, 2), (890, .05, 4)): wind += a * band(n, f0 * .93, f0 * 1.07) * (.5 + .5 * np.sin(TAU * 2 * u / 12 + p)) ** 2
# cajita de musica: Jingle Bells (J. Pierpont, 1857, dominio publico)
BT = .36; notes = {'G': 67, 'C': 72, 'D': 74, 'E': 76, 'F': 77, 'g': 79}; A = 'E1 E1 E2 E1 E1 E2 E1 g1 C1.5 D.5 E4 F1 F1 F1.5 F.5 F1 E1 E1 E.5 E.5'; tune = f'{A} E1 D1 D1 E1 D2 g2 {A} g1 g1 F1 D1 C4'.split(); L = int(round(sum(float(t[1:]) for t in tune) * BT * SR)); mus = np.zeros(L); BOX = ((1, 3.2, 1), (2.0, 5, .28), (3.01, 8, .30), (5.4, 16, .22), (8.9, 30, .10)); m = int(2.6 * SR); v = np.arange(m) / SR
def pluck(at, midi, a): idx = (int(at * SR) + np.arange(m)) % L; mus[idx] += ring(v, 0, 440 * 2 ** ((midi - 69) / 12), BOX, a) * np.clip((2.6 - v) / .3, 0, 1)
at = 0
for t in tune: pluck(at * BT + rng.uniform(-.006, .006), notes[t[0]] + 12, .30 * rng.uniform(.85, 1)); at += float(t[1:])
CH = [(48, 64, 67)] * 4 + [(53, 65, 69), (48, 64, 67), (50, 66, 69), (55, 65, 71)] + [(48, 64, 67)] * 4 + [(53, 65, 69), (48, 64, 67), (55, 65, 71), (48, 64, 67)]
for b, (x, y, z) in enumerate(CH): [pluck((b * 4 + k) * BT, q + 12, .10) for k, q in ((0, x), (1, y), (2, z), (3, y))]
bell = ((1, 9, 1), (1.47, 12, .8), (2.09, 15, .7), (2.56, 20, .5), (3.7, 28, .35))
def loops(parts):
    seq, cue, at = [], {}, 0
    for k, (x, pk) in parts.items(): x = x / np.abs(x).max() * pk; a, b = int(.20 * SR), int(.25 * SR); ext = np.concatenate([x[-a:], x, x[:b]]); cue[k] = [round(at + .20, 4), round(at + .20 + len(x) / SR, 4)]; seq += [ext, np.zeros(int(.05 * SR))]; at += (len(ext) + int(.05 * SR)) / SR
    return np.concatenate(seq), cue
bg, cues = loops(dict(motor=(motor, .7), viento=(wind, .7), musica=(mus, .7))); save('fondo', bg, '56k')
# ---- sueltos
u = T(.7); press = room(click(u, .01, 1, 62, 16) + click(u, .01, .5, 140, 30) + .30 * ring(u, .012, 420, bell) + .25 * band(len(u), 200, 1500) * np.exp(-u * 26), .25, .7)
u = T(.7); steam = band(len(u), 1800, 9000, -.2) * np.clip(u / .03, 0, 1) * np.exp(-u * 5.5)
u = T(.35); stamp = room(click(u, .01, 1, 170, 34) + click(u, .01, .4, 900, 90) + .3 * band(len(u), 600, 3500) * np.exp(-u * 60), .2, .4)
u = T(.35); pop = room(np.sin(TAU * np.cumsum(260 + 900 * np.clip(u / .07, 0, 1) ** 1.5) / SR) * np.exp(-((u - .045) / .028) ** 2) + .25 * ring(u, .06, 2300, bell, .6), .2, .4)
def squeak(d, f0, f1, a): u = T(d); q = u / d; f = f0 + (f1 - f0) * np.sin(np.pi * q ** .7); ph = TAU * np.cumsum(f * (1 + .01 * np.sin(TAU * 38 * u))) / SR; return a * np.tanh(2.2 * (np.sin(ph) + .5 * np.sin(2 * ph + 1) + .35 * np.sin(3 * ph))) * np.sin(np.pi * q ** .6) ** .7 + .06 * band(len(u), 2000, 6000) * np.sin(np.pi * q)
duck = room(np.concatenate([squeak(.13, 700, 1250, .9), np.zeros(int(.035 * SR)), squeak(.17, 560, 940, .75)]), .22, .5, 3600)
u = T(4.2); n = len(u); q = u / 4.2; rev = 34 + 40 * np.clip(q * 1.8, 0, 1) - 10 * np.clip(q * 3 - 1.5, 0, 1); ph = TAU * np.cumsum(rev) / SR; eng = sum(np.sin(h * ph + h) / h ** .7 for h in range(1, 9)) * .22 * (1 + .12 * band(n, 10, 60)) + .06 * band(n, 200, 1500, -.3); eng *= np.clip(u / .25, 0, 1) * (1 - q) ** .8; jing = np.zeros(n)
for k in range(17): jing += sum(ring(u, .10 + k * .235 + rng.uniform(0, .02), f0 * rng.uniform(.985, 1.015), bell, .20 + .10 * (k % 2 == 0)) for f0 in (2350, 2900, 3420))
truck = room(eng * .55 + jing * np.clip((4.2 - u) / 1.6, 0, 1), .25, .8, 5000)
u = T(1.7); f = np.array([523, 659, 784]) ; gate = lambda a, b: np.clip((u - a) / .05, 0, 1) * np.clip((b - u) / .12, 0, 1); wh = (gate(.02, .45) + gate(.58, 1.65)) * (sum(np.sin(TAU * k * 1.0 * u * (1 + 0 * u) + .6 * np.sin(TAU * 5.5 * u) * .3) for k in f) / 3 + .10 * band(len(u), 900, 5000)); whistle = room(wh, .45, 1.6, 3000)
# puerta: traba, bisagra que cruje, aire que sale y golpecito al final; con un brillo de cascabeles al abrirse
D = 3.9; u = T(D); m = len(u); door = click(u, .02, .5, 310, 60) + click(u, .02, .35, 1750, 160) + click(u, .09, .3, 240, 70); speed = np.interp(u, [0, .1, .7, .85, 1.7, 2.7, 3.1, D], [0, .25, .12, .35, 1, .45, .05, 0]); rate = 26 + 95 * speed * (1 + .25 * band(m, 1, 6)); pulses = np.diff(np.floor(np.cumsum(np.maximum(rate, 5)) / SR), prepend=0) > 0; exc = pulses * (.6 + .4 * rng.random(m)) * np.clip(speed * 3, 0, 1)
fq = np.fft.rfftfreq(m * 2, 1 / SR); res = sum(a / (1 + 1j * qf * (fq / f - f / np.maximum(fq, 1))) for f, qf, a in ((420, 9, .8), (760, 14, 1), (1180, 16, .8), (1950, 18, .45), (2900, 16, .2))); creak = np.fft.irfft(np.fft.rfft(exc, m * 2) * res, m * 2)[:m]; creak /= np.abs(creak).max(); air = np.exp(-((u - 1.55) / .62) ** 2); door += .30 * creak + air * (.13 * band(m, 90, 700, -.3) + .035 * band(m, 900, 4200, -.3)) + click(u, 3.0, .35, 95, 22) + click(u, 3.0, .12, 420, 50)
for k, f0 in enumerate((1568, 1976, 2349, 2637, 3136, 3951)): door += ring(u, 1.25 + k * .11, f0, ((1, 3.5, 1), (2.76, 8, .3)), .10)
door = room(door, .35, 1.0, 3200)
parts = dict(prensa=(press, .8), vapor=(steam, .6), sello=(stamp, .7), casco=(pop, .6), pato=(duck, .6), camion=(truck, .75), silbato=(whistle, .6), puerta=(door, .85)); seq, at = [np.zeros(int(.2 * SR))], .2
for k, (x, pk) in parts.items(): f = int(.05 * SR); x = x / np.abs(x).max() * pk; x[-f:] *= np.linspace(1, 0, f); cues[k] = [round(at, 3), round(len(x) / SR + .03, 3)]; gap = np.zeros(int(.2 * SR)); seq += [x, gap]; at += (len(x) + len(gap)) / SR
save('sonidos', np.concatenate(seq), '56k'); js = f'{OUT}/santa.js'; s = open(js, encoding='utf8').read(); s = re.sub(r'/\*cues\*/.*?/\*fin\*/', lambda _: '/*cues*/' + json.dumps(cues) + '/*fin*/', s); open(js, 'w', encoding='utf8', newline='\n').write(s)
print(json.dumps(cues), {k: os.path.getsize(f'{OUT}/{k}.mp3') for k in ('fondo', 'sonidos')})
