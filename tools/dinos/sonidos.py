# Sonidos del parque, sintetizados (sin grabaciones de terceros). Uso: sonidos.py <dir_trabajo> <dir_salida>
# fondo.mp3: bucles (selva de dia y de noche). sonidos.mp3: sueltos. Anota los tramos en dinos.js.
import sys, os, re, numpy as np, subprocess, wave, json
WORK, OUT = sys.argv[1:3]; SR = 44100; rng = np.random.default_rng(23); TAU = 2 * np.pi
def band(n, lo, hi, tilt=0):      # ruido de banda, periodico: el final empalma con el principio
    f = np.fft.rfftfreq(n, 1 / SR); s = np.fft.rfft(rng.standard_normal(n)); g = 1 / (1 + (lo / np.maximum(f, 1)) ** 6) / (1 + (f / hi) ** 6); x = np.fft.irfft(s * g * np.maximum(f, 20) ** tilt, n); return x / x.std()
def slow(n, hz):      # variacion lenta entre 0 y 1, sin costura
    k = np.fft.rfftfreq(n, 1 / SR); s = np.fft.rfft(rng.standard_normal(n)) * (k < hz) * (k > 0); x = np.fft.irfft(s, n); return (x - x.min()) / (x.max() - x.min())
def save(name, x, rate): w = wave.open(f'{WORK}/{name}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32000).astype('<i2').tobytes()); w.close(); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{WORK}/{name}.wav', '-c:a', 'libmp3lame', '-ar', '32000', '-b:a', rate, f'{OUT}/{name}.mp3'], check=True)
def tail(secs, cut): m = int(secs * SR); ir = band(m, 120, cut) * np.exp(-np.arange(m) / SR * 5 / secs); return ir / np.sqrt((ir ** 2).sum())
def room(x, wet, secs=1.2, cut=2800): ir = tail(secs, cut); N = len(x) + len(ir); return np.concatenate([x, np.zeros(len(ir))]) + wet * np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)
def halo(x, wet, secs, cut): return x + wet * np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(tail(secs, cut), len(x)), len(x))      # lo mismo, en ronda: para bucles
T = lambda d: np.arange(int(d * SR)) / SR
def put(dst, at, x, a=1): dst[(int(at * SR) + np.arange(len(x))) % len(dst)] += a * x
def env(u, d, a, r): return np.clip(u / a, 0, 1) * np.clip((d - u) / r, 0, 1)
def form(x, F): f = np.fft.rfftfreq(2 * len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x, 2 * len(x)) * sum(a * np.exp(-((f - c) / w) ** 2) for c, w, a in F), 2 * len(x))[:len(x)]
def voz(d, tono, F, aspero=.4, aire=.3, arm=40, caida=.6):      # garganta: pulsos con temblor y aire, y la forma de la boca
    u = T(d); n = len(u); f = np.interp(u / d, *tono) * (1 + .03 * band(n, 4, 18)); ph = TAU * np.cumsum(f) / SR; s = sum(np.sin(h * ph + h * h) / h ** caida for h in range(1, arm)); s = s / s.std() * (1 + aspero * band(n, 18, 60)) + aire * band(n, 90, 2600, -.3); return form(s, F)
# ---- de dia: hojas, chicharras y pajaros
u = T(14); n = len(u); dia = .16 * band(n, 180, 1600, -.5) * (.4 + .6 * slow(n, .5)) + .035 * band(n, 2500, 7500, -.3) * slow(n, .6) ** 2
for f0, a in ((5200, .020), (6100, .014)): dia += a * band(n, f0 * .985, f0 * 1.015) * (.55 + .45 * np.sin(TAU * round(14 * 17) * u / 14)) * slow(n, .3)
def silbo(notas, d, v=.0):
    q = T(d); f = np.interp(q / d, *notas); return np.sin(TAU * np.cumsum(f * (1 + v * np.sin(TAU * 26 * q))) / SR) * np.sin(np.pi * q / d) ** .7
for t in (1.1, 4.4, 9.2, 12.3): [put(dia, t + k * .19, silbo(([0, .3, 1], [2300, 3100, 2500]), .15), .12) for k in range(3)]
for t in (2.9, 7.6): put(dia, t, silbo(([0, .5, 1], [1250, 1720, 1380]), .55, .012), .13); put(dia, t + .7, silbo(([0, 1], [1500, 1150]), .4, .012), .10)
for t in (6.0, 10.9): [put(dia, t + k * .085, silbo(([0, 1], [3900, 3300]), .06), .07) for k in range(9)]
for t in (3.7, 8.6): [put(dia, t + k * .24, form(silbo(([0, .4, 1], [420, 560, 430]), .2), ((500, 200, 1),)), .16) for k in range(5)]      # algo grande y lejano que ulula
dia = halo(dia, .45, 1.8, 4200)
# ---- de noche: grillos, ranas y el zumbido del cerco
u = T(12); n = len(u); noc = .07 * band(n, 120, 900, -.5) * (.4 + .6 * slow(n, .4))
for f0, per, a, p in ((4150, .75, .10, 0), (4480, 1.0, .06, .31), (3860, 1.5, .045, .7)): q = np.mod(u + p, per); e = np.sin(np.pi * np.clip(q / .30, 0, 1)); noc += a * np.sin(TAU * f0 * u) * e ** .5 * np.clip(np.sin(TAU * 30 * q), 0, 1) ** 1.5
def rana(f0, d, r): q = T(d); return form(np.sign(np.sin(TAU * f0 * q)) * (.5 + .5 * np.sin(TAU * r * q)), ((f0 * 3, f0, 1), (f0 * 7, f0 * 1.5, .5))) * env(q, d, .03, .08)
for t in np.arange(0, 12, 1.5): put(noc, t + .1 * rng.random(), rana(155, .32, 34), .10); (rng.random() < .6) and put(noc, t + .7 + .1 * rng.random(), rana(235, .20, 48), .06)
for h, a in ((1, .05), (2, .07), (3, .025), (5, .018), (8, .010)): noc += a * np.sin(TAU * 50 * h * u + h) * (.85 + .15 * np.sin(TAU * 3 * u / 12))
for t in (3.3, 8.1): q = T(.10); put(noc, t, band(len(q), 1800, 8000) * np.exp(-q * 45) * (rng.random(len(q)) > .6), .05)      # chispazo
noc = halo(noc, .3, 1.3, 5000)
def loops(parts):
    seq, cue, at = [], {}, 0
    for k, (x, pk) in parts.items(): x = x / np.abs(x).max() * pk; a, b = int(.20 * SR), int(.25 * SR); ext = np.concatenate([x[-a:], x, x[:b]]); cue[k] = [round(at + .20, 4), round(at + .20 + len(x) / SR, 4)]; seq += [ext, np.zeros(int(.05 * SR))]; at += (len(ext) + int(.05 * SR)) / SR
    return np.concatenate(seq), cue
bg, cues = loops(dict(dia=(dia, .8), noche=(noc, .8))); save('fondo', bg, '40k')
# ---- sueltos
u = T(.7); n = len(u); paso = np.sin(TAU * (48 * u + 1.6 * (1 - np.exp(-u * 30)))) * np.exp(-u * 9) + .6 * np.sin(TAU * 92 * u) * np.exp(-u * 16) + .40 * band(n, 160, 1100, -.4) * np.exp(-u * 16) + .07 * band(n, 900, 4000) * np.exp(-np.abs(u - .05) * 30); paso = room(paso, .2, .5, 700)
D = 3.4; u = T(D); n = len(u); e = np.interp(u / D, [0, .05, .16, .55, .8, 1], [0, .45, 1, .9, .4, 0])
rug = voz(D, ([0, .15, .5, 1], [58, 96, 82, 44]), ((190, 130, 1), (520, 200, .8), (1150, 330, .45), (2300, 600, .16)), .6, .9, 60, .45); alto = voz(D, ([0, .18, .45, 1], [210, 390, 330, 150]), ((700, 300, 1), (1500, 420, .7), (2700, 600, .3)), .7, .5, 24, .5) * np.interp(u / D, [0, .08, .25, .6, 1], [0, .6, 1, .35, 0])
viejo = np.tanh(1.6 * (rug / rug.std() * .45 + alto / alto.std() * .20) * e) + .30 * np.sin(TAU * np.cumsum(np.interp(u / D, [0, 1], [46, 31])) / SR) * e
# rugido: toma aire (.5 s) y suelta. El parlante de un telefono no reproduce nada por debajo de unos 400 Hz, asi que el cuerpo va entre 500 y 3000 y el grave queda para quien use auriculares
D = 4.3; u = T(D); n = len(u); A = .50; q = (u - A) / (D - A); e = np.interp(q, [0, .035, .10, .45, .62, .82, 1], [0, .75, 1, .95, .7, .25, 0]) * (q > 0)
f = np.interp(q, [0, .10, .45, .75, 1], [62, 118, 104, 78, 46]) * (1 + .05 * band(n, 3, 14)); ph = TAU * np.cumsum(f) / SR; golpe = np.clip(np.sin(ph), 0, 1) ** 2      # las cuerdas que baten
ronco = form(sum(np.sin(h * ph + h * h * .7) / h ** .25 for h in range(1, 42)) * (1 + .45 * band(n, 14, 40)), ((330, 190, .8), (720, 260, 1), (1350, 380, .85), (2500, 700, .45)))
fg = np.interp(q, [0, .08, .30, .55, .8, 1], [260, 560, 500, 430, 280, 170]) * (1 + .035 * band(n, 5, 30)); pg = TAU * np.cumsum(fg) / SR; grito = form(sum(np.sin(h * pg + .8 * np.sin(ph / 2) * h ** .5) / h ** .5 for h in range(1, 12)) * (1 + .45 * band(n, 22, 60)), ((820, 330, 1), (1650, 480, .9), (2900, 700, .5))) * np.interp(q, [0, .08, .3, .55, .75, 1], [0, .8, 1, .75, .25, 0])
raspa = band(n, 500, 2400, -.6) * (.25 + golpe); hondo = np.sin(ph / 2) + .6 * np.sin(ph); no = lambda x: x / x.std()
rug = np.tanh(2.6 * (no(ronco) * .60 + no(grito) * .62 + no(raspa) * .15 + no(hondo) * .14) * e) * (e > 0); aire = band(n, 350, 2400, -.4) * np.clip(u / .4, 0, 1) ** 2 * np.clip((A + .03 - u) / .10, 0, 1) * .10; G = np.fft.rfftfreq(n, 1 / SR); rug = np.fft.irfft(np.fft.rfft(rug) / (1 + (G / 2900) ** 3), n); rug = room(rug / np.abs(rug).max() + aire, .22, 2.0, 3200)
def oido(x): X_ = np.fft.rfft(x); g = np.fft.rfftfreq(len(x), 1 / SR); return np.sqrt((np.fft.irfft(X_ * ((g > 450) & (g < 6000)), len(x)) ** 2)[int(.6 * SR):int(2.6 * SR)].mean()) / np.abs(x).max()
print('rugido en el parlante de un telefono: antes %.3f, ahora %.3f' % (oido(room(viejo, .55, 2.2, 1800)), oido(rug)))
def suave(x, d, a, r): return x * env(T(d), d, a, r)
b1 = suave(voz(.85, ([0, .3, 1], [88, 74, 52]), ((210, 120, 1), (560, 190, .6), (1200, 300, .2)), .5, 1.6), .85, .06, .5); b2 = suave(voz(.55, ([0, 1], [70, 50]), ((210, 120, 1), (480, 170, .5)), .5, 2.2), .55, .05, .35); buf = room(np.concatenate([b1, np.zeros(int(.18 * SR)), b2 * .7]), .3, 1, 1600)
def ronquido(d, f0): q = T(d); m = len(q); p = TAU * np.cumsum(np.interp(q / d, [0, .4, 1], [f0, f0 * 1.25, f0 * .8]) * (1 + .06 * band(m, 3, 16))) / SR; pulso = np.clip(np.sin(p), 0, 1) ** 5; return no(form(pulso * (1 + .3 * band(m, 300, 2500)), ((280, 170, 1), (640, 240, 1), (1300, 400, .6)))) * env(q, d, .25, .6)
gru = room(np.tanh(.6 * ronquido(2.3, 27)), .3, 1.2, 2200)      # gorgoteo grave de garganta, como un cocodrilo
olf = room(np.concatenate([np.concatenate([band(int(d * SR), lo, hi, -.3) * env(T(d), d, .04, .07) * a, np.zeros(int(g * SR))]) for d, lo, hi, a, g in ((.17, 700, 3200, .8, .07), (.15, 800, 3600, 1, .07), (.16, 750, 3400, .9, .16), (.42, 350, 1700, .7, .02))]), .15, .6, 3000)
can = room(suave(voz(3.2, ([0, .25, .7, 1], [62, 104, 92, 58]), ((150, 80, 1), (330, 110, .7), (690, 160, .25)), .08, .15, 22, .8), 3.2, .5, 1.2), .8, 2.8, 1200)
lla = room(np.concatenate([suave(voz(d, ([0, .3, 1], [f, f * 1.7, f * 1.15]), ((620, 220, 1), (1350, 330, .7), (2500, 500, .25)), .25, .3, 26, .6), d, .04, .2) for d, f in ((.42, 210), (.38, 230), (.75, 215))]), .5, 1.5, 3000)
chi = room(np.concatenate([np.concatenate([suave(voz(d, ([0, .25, 1], [f, f * 1.5, f * .9]), ((1500, 500, 1), (2900, 700, .7)), .5, .35, 14, .5), d, .015, .06), np.zeros(int(g * SR))]) for d, f, g in ((.13, 620, .05), (.11, 680, .05), (.12, 640, .12), (.28, 560, .02))]), .4, 1.1, 4500)
# puerta del parque: cerrojo, motor y golpe al terminar
D = 3.0; u = T(D); n = len(u); m = np.interp(u, [0, .35, .6, 2.1, 2.3, D], [0, 0, 1, 1, 0, 0]); puerta = sum(.16 / h * np.sin(TAU * np.cumsum(np.interp(u, [.35, .9, 2.0, 2.3], [38, 74, 74, 45])) / SR * h + h) for h in range(1, 9)) * m + .07 * band(n, 300, 2400, -.3) * m * (.6 + .4 * np.sin(TAU * 13 * u))
for t, a, f0 in ((.04, .9, 190), (.20, .7, 260), (2.3, 1, 88)): v = np.maximum(u - t, 0); puerta += (u > t) * a * (np.sin(TAU * f0 * v) * np.exp(-v * 24) + .35 * np.sin(TAU * f0 * 5.3 * v) * np.exp(-v * 38) + .25 * band(n, 900, 5000) * np.exp(-v * 70))
puerta = room(puerta, .4, 1.2, 2600)
parts = dict(paso=(paso, .8), rugido=(rug, .98), grunido=(gru, .8), olfateo=(olf, .7), bufido=(buf, .8), canto=(can, .8), llamado=(lla, .75), chillido=(chi, .65), puerta=(puerta, .85)); seq, at = [np.zeros(int(.2 * SR))], .2
for k, (x, pk) in parts.items(): f = int(.05 * SR); x = x / np.abs(x).max() * pk; x[-f:] *= np.linspace(1, 0, f); cues[k] = [round(at, 3), round(len(x) / SR + .03, 3)]; gap = np.zeros(int(.2 * SR)); seq += [x, gap]; at += (len(x) + len(gap)) / SR
save('sonidos', np.concatenate(seq), '72k'); js = f'{OUT}/dinos.js'; s = open(js, encoding='utf8').read(); s, k = re.subn(r'/\*cues\*/.*?/\*fin\*/', lambda _: '/*cues*/' + json.dumps(cues) + '/*fin*/', s); assert k == 1; open(js, 'w', encoding='utf8', newline='\n').write(s)
print(json.dumps(cues), {k: os.path.getsize(f'{OUT}/{k}.mp3') for k in ('fondo', 'sonidos')})
