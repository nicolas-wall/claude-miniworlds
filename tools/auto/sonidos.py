# Sonidos del auto, sintetizados (sin grabaciones de terceros). Uso: sonidos.py <dir_trabajo>. Escribe agua.mp3 (dos bucles de 8 s: chorro y bajo el agua) y sonidos.mp3 (sueltos).
import sys, os, json, wave, subprocess, numpy as np
WORK = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mundos', 'auto'); SR = 44100; rng = np.random.default_rng(5); PI2 = 2 * np.pi
def band(n, lo, hi, tilt=0): f = np.fft.rfftfreq(n, 1 / SR); s = np.fft.rfft(rng.standard_normal(n)); x = np.fft.irfft(s / (1 + (lo / np.maximum(f, 1)) ** 6) / (1 + (f / hi) ** 6) * np.maximum(f, 20) ** tilt, n); return x / x.std()
def save(name, x, rate): w = wave.open(f'{WORK}/{name}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32000).astype('<i2').tobytes()); w.close(); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{WORK}/{name}.wav', '-b:a', rate, f'{OUT}/{name}.mp3'], check=True)
def bubble(f0, d, up=1.6): u = np.arange(int(d * SR)) / SR; f = f0 * (1 + (up - 1) * (u / d) ** 1.5); return np.sin(PI2 * np.cumsum(f) / SR) * np.exp(-u * 4.2 / d) * np.clip(u / .002, 0, 1)
def sprinkle(n, count, lo, hi, d0, d1, amp, wrap=True):
    x = np.zeros(n)
    for _ in range(count): b = bubble(np.exp(rng.uniform(np.log(lo), np.log(hi))), rng.uniform(d0, d1), rng.uniform(1.2, 2.2)) * amp * rng.uniform(.2, 1) ** 2; i = int(rng.integers(0, n if wrap else max(1, n - len(b)))); x[(i + np.arange(len(b))) % n] += b
    return x
n = 8 * SR; t = np.arange(n) / SR; norm = lambda x, p: x / np.abs(x).max() * p
jet = norm(.30 * band(n, 300, 5200, -.45) * (1 + .15 * band(n, 1, 6)) + .22 * band(n, 90, 500, -.3) + sprinkle(n, 900, 260, 1500, .03, .12, .9), .75)
under = norm(.55 * band(n, 35, 160, -.3) * (1 + .25 * np.sin(PI2 * t * 2 / 8)) + sprinkle(n, 70, 130, 620, .08, .28, 1.5), .75)
pad = lambda x: np.concatenate([x, x[:int(.4 * SR)]]); save('agua', np.concatenate([pad(jet), pad(under)]), '72k')
def env(m, a, r): u = np.arange(m) / SR; return np.clip(u / a, 0, 1) * np.clip((m / SR - u) / r, 0, 1)
def carton():      # cuatro pliegues de carton que se cierran, con el roce
    m = int(2.6 * SR); u = np.arange(m) / SR; x = .10 * band(m, 500, 5000, -.4) * np.exp(-((u - 1.5) / .55) ** 2) * (1 + .5 * band(m, 8, 40))
    for k, at in enumerate((.10, .95, 1.22, 1.46, 1.70, 1.93, 2.1)): v = np.maximum(u - at, 0); x += (u > at) * (np.exp(-v * 55) * band(m, 180, 1500, -.3) * .5 + np.sin(PI2 * 135 * v) * np.exp(-v * 38) * .5) * rng.uniform(.6, 1)
    return x
def desague():
    m = int(5.5 * SR); u = np.arange(m) / SR; x = .25 * band(m, 120, 900, -.3) * (1 + .5 * np.sin(PI2 * np.cumsum(3 + u * 1.6) / SR)) + sprinkle(m, 260, 90, 520, .06, .20, 1.3, False); g = np.cumsum(np.interp(u, [0, 4.2, 4.6, 5.3], [0, 0, 150, 420])) / SR; return x * env(m, .4, .9) + .5 * np.sin(PI2 * g) * np.sin(PI2 * 17 * u) * (u > 4.2) * env(m, .1, .2)
def pop(): b = bubble(210, .42, 2.6); return np.concatenate([b, np.zeros(int(.1 * SR))]) + .5 * np.concatenate([np.zeros(int(.1 * SR)), bubble(520, .42, 1.8)])
def timbre():      # tres notas de marimba: la marca
    x = np.zeros(int(1.7 * SR))
    for at, f in ((0, 523.25), (.13, 659.26), (.26, 1046.5)): u = np.arange(len(x) - int(at * SR)) / SR; x[int(at * SR):] += (np.sin(PI2 * f * u) * np.exp(-u * 4.5) + .35 * np.sin(PI2 * f * 3.93 * u) * np.exp(-u * 16)) * np.clip(u / .002, 0, 1)
    return x
def golpe(): m = int(1.2 * SR); u = np.arange(m) / SR; return .8 * band(m, 60, 2600, -.4) * np.exp(-u * 5) * np.clip(u / .01, 0, 1) + sprinkle(m, 40, 300, 1400, .03, .1, .8, False)
seq, cue, at = [np.zeros(int(.2 * SR))], {}, .2
for k, x, p in (('gota1', bubble(900, .13, 1.7), .5), ('gota2', bubble(1250, .10, 1.5), .5), ('carton', carton(), .8), ('golpe', golpe(), .8), ('pop', pop(), .7), ('marca', timbre(), .6), ('desague', desague(), .8)):
    x = norm(np.concatenate([x, np.zeros(400)]), p); cue[k] = [round(at, 3), round(len(x) / SR + .05, 3)]; seq += [x, np.zeros(int(.25 * SR))]; at += (len(x) + int(.25 * SR)) / SR
save('sonidos', np.concatenate(seq), '64k'); print(json.dumps(cue))
