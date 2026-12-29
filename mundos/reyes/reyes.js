// Mundo "Los Reyes Magos": la caravana camina hacia la estrella. Cada dia cambia el paisaje y Belen esta mas cerca; con el sol fuerte acampan, y el 6 de enero al amanecer llegan al pesebre.
// Unidades de imagen (ancho del target = 1): x derecha, y arriba, -z hacia adentro. El desierto se calcula en el shader y corre por debajo de la caravana, que no se mueve de lugar.
import * as THREE from 'three';

const OPEN = { w: 1 - 2 * 58 / 1600, h: 1.25 - 2 * 58 / 1600 };
const rad = Math.PI / 180, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); }, lerp = (a, b, t) => a + (b - a) * t, mod = (a, n) => ((a % n) + n) % n;
// Se dibuja solo a traves del portal. El segundo bit del stencil lo usan las sombras, para no oscurecer dos veces el mismo punto.
const inside = { stencilWrite: true, stencilRef: 1, stencilFuncMask: 1, stencilFunc: THREE.EqualStencilFunc, stencilFail: THREE.KeepStencilOp, stencilZFail: THREE.KeepStencilOp, stencilZPass: THREE.KeepStencilOp };

const S = .208, GROUND = -.45, DEPTH = -.86, TURN = .10, LOOP = 8, SPEED = .100, STEP = Math.PI * SPEED / (2 * .30 * .86 * S);      // STEP: ritmo de las patas para que los pies no patinen

// Paisaje segun los dias que faltan. n: cantidad de cada cosa. amp: altura de las dunas. verde: pasto
const DAYS = [
  { amp: .10, verde: .30, n: {} },                                                             // 6 de enero: el pesebre
  { amp: .34, verde: .42, n: { palmera: 5, mata: 16, oveja: 5, roca: 2 } },                    // 5: a las puertas de Belen
  { amp: .42, verde: .36, n: { palmera: 3, mata: 18, roca: 5, oveja: 3 } },                    // 4
  { amp: .46, verde: .30, n: { oveja: 10, pastor: 2, mata: 16, palmera: 1 } },                 // 3: los pastores
  { amp: .60, verde: .10, n: { roca: 9, mata: 12, palmera: 2 } },                              // 2
  { amp: .80, verde: .04, n: { mata: 14, roca: 4 } },                                          // 1 de enero
  { amp: .55, verde: .12, n: { palmera: 11, mata: 14 }, agua: true },                          // 31: el oasis
  { amp: .60, verde: 0, n: { roca: 15, mata: 5 } },                                            // 30: las rocas
  { amp: .95, verde: 0, n: { roca: 3, palmera: 1, mata: 5 } },                                 // 29
  { amp: 1.10, verde: 0, n: { mata: 3 } },                                                     // 28 o antes: puras dunas
];
// Tramos de sonido: los anota tools/reyes/sonidos.py
const CUE = /*cues*/{"viento": [0.2, 12.2], "grillos": [12.7, 18.7], "marcha": [19.2, 38.4], "nana": [38.9, 72.02], "fuego": [72.52, 78.52], "cencerro1": [0.2, 1.63], "cencerro2": [2.0, 1.63], "cencerro3": [3.8, 1.63], "paso": [5.6, 0.33], "camello": [6.1, 2.43], "oveja1": [8.7, 1.58], "oveja2": [10.45, 1.35], "brillo": [11.97, 3.83], "puerta": [15.97, 4.23], "ronquido": [20.37, 2.93]}/*fin*/;

/** Cuando llegan: el 6 de enero a las 6 de la mañana. Del 6 al 12 ya estan en el pesebre. */
const arrival = d => { const y = d.getFullYear(), here = d.getMonth() === 0 && d.getDate() <= 12; return new Date(here ? y : y + 1, 0, 6, 6); };
/** Cuando salen: en Nochebuena a las 12, al nacer Jesus, que es cuando aparece la estrella. Antes de eso esperan acampados. */
const birth = d => new Date(arrival(d).getFullYear() - 1, 11, 25), waiting = d => d < birth(d);
/** Dias que faltan para que lleguen, con la hora como fraccion. */
export function daysLeft(d) { return clamp((arrival(d) - d) / 864e5, 0, 9.99); }

// La rutina, en horas del dia: de noche y con la fresca avanzan; de madrugada paran un rato y con el sol fuerte acampan. La ultima noche no paran.
const REST = [2, 5], CAMP = [11, 18], KM = 1500;
export function stage(d) {
  const h = d.getHours() + d.getMinutes() / 60, left = daysLeft(d); if (left === 0) return 'pesebre'; if (left <= .5) return 'final'; if (waiting(d)) return h >= 8 && h < 20 ? 'campamento' : 'parada';
  return h >= REST[0] && h < REST[1] ? 'parada' : h < CAMP[0] || h >= CAMP[1] ? 'marcha' : 'campamento';
}
const PLACE = ['', 'las puertas de Belén', 'los últimos cerros', 'los campos de los pastores', 'las lomas de piedra', 'las dunas bajas', 'el oasis', 'el paso de las rocas', 'las dunas altas', 'el gran desierto'];
const TOLD = [[11, 'Armaron las tiendas para escapar del calor. Hay que darles agua y comida a los camellos.'], [14, 'Es la hora de la siesta, a la sombra.'], [16, 'Melchor estudia el mapa de las estrellas mientras los demás preparan los camellos.']];
const told = h => TOLD.filter(t => h >= t[0]).pop() ?? TOLD[0], miles = n => String(n).replace(/(\d)(\d{3})$/, '$1.$2');
/** Bitacora del viaje: que estan haciendo, cuanto llevan recorrido (0 a 1) y cuanto falta para lo que sigue. */
export function journal(d) {
  const st = stage(d), end = arrival(d), step = 6e5, start = birth(d), wait = to => { const m = Math.max(1, Math.round((to - d) / 6e4)), h = Math.floor(m / 60); return [h && `${h} h`, m % 60 && `${m % 60} min`].filter(Boolean).join(' '); }, today = h => new Date(d.getFullYear(), d.getMonth(), d.getDate(), h);
  if (st === 'pesebre') return { title: 'Llegaron a Belén', text: 'Siguieron la estrella hasta el pesebre y entregaron sus regalos.', way: 1 };
  if (d < start) { const days = Math.ceil((start - d) / 864e5); return { title: 'Esperando la estrella', text: `Todavía no salieron: la estrella va a aparecer en Nochebuena, a las 12. ${days > 1 ? `Faltan ${days} días` : `Faltan ${wait(start)}`}.`, way: 0 }; }
  let done = 0, all = 0; for (let t = +start; t < +end; t += step) if (['marcha', 'final'].includes(stage(new Date(t)))) { all++; if (t < +d) done++; }
  const way = done / all, km = Math.round(KM * way), n = Math.min(9, Math.ceil(daysLeft(d)));
  if (st === 'final') return { title: 'La última noche', text: `La estrella brilla tan fuerte y están tan cerca que esta noche no duermen. Llegan en ${wait(end)}.`, way };
  if (st === 'parada') return { title: 'Parada corta', text: `Melchor revisa los cofres y los demás duermen un rato. Retoman la marcha en ${wait(today(REST[1]))}.`, way };
  if (st === 'campamento') return { title: 'Acampando', text: `${told(d.getHours())[1]} Salen en ${wait(today(CAMP[1]))}.`, way };
  const h = d.getHours(), how = h >= REST[1] && h < CAMP[0] ? 'con el rumbo que les marcó la estrella' : h >= CAMP[1] && h < 20 ? 'esperando que asome la estrella' : 'siguiendo la estrella';
  return { title: 'En marcha', text: `Van por ${PLACE[n]}, ${how}. Llevan ${miles(km)} de ${miles(KM)} km.`, way };
}

const LOOK = {      // [noche, atardecer, dia], en luz lineal
  sun: [[.115, .165, .340], [1.75, .78, .30], [1.75, 1.52, 1.18]], amb: [[.050, .078, .170], [.330, .270, .370], [.400, .490, .640]],
  top: [[.006, .012, .045], [.090, .110, .300], [.030, .190, .720]], hor: [[.030, .050, .130], [1.00, .420, .160], [.430, .680, .950]], light: [[.20, .27, .42], [1, .80, .64], [1, 1, 1]],
};

const TERRAIN = `uniform float amp, wide, rise, scroll; uniform vec3 pool;
  float ridge(float x) { return pow(max(1.04 - sqrt(sin(x) * sin(x) + 0.016), 0.0), 1.5); }
  float H(vec2 q) { float u = q.x, v = q.y, m = smoothstep(wide, wide + 1.1, v) + 0.06 * smoothstep(0.30, 1.0, -v);
    float h = 0.014 * sin(u * 0.9) + 0.008 * sin(u * 2.1 + 1.0);
    h += m * amp * (0.50 * ridge(u * 0.33 + v * 0.50 + 0.55 * sin(v * 0.8 + u * 0.21)) + 0.20 * ridge(u * 0.9 - v * 0.7 + 1.3 + 0.5 * sin(u * 0.4)) - 0.12) + rise * smoothstep(0.6, 8.0, v) - 0.19 * smoothstep(0.26, 0.90, -v);
    float d = length(vec2((mod(u - pool.x + ${(LOOP / 2).toFixed(1)}, ${LOOP.toFixed(1)}) - ${(LOOP / 2).toFixed(1)}) * 0.72, v - pool.y)); return mix(h, -0.045, pool.z * smoothstep(0.62, 0.36, d)); }`;
const OUTPUT = 'vec3 screen(vec3 c) { return pow(1.0 - exp(-c * 1.25), vec3(0.4545)); }';

// Normales suaves aunque la malla este cortada por cambios de tela: suma las de los vertices que caen en el mismo punto.
function weld(g) {
  g.computeVertexNormals(); g.computeBoundingBox(); const p = g.attributes.position.array, n = g.attributes.normal, a = n.array, N = n.count, b = g.boundingBox, k = 32767 / Math.max(b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z);
  let size = 1024; while (size < N * 2) size *= 2; const table = new Int32Array(size).fill(-1), q = new Int32Array(N * 3), id = new Int32Array(N);      // id: el primer vertice que cayo en ese punto
  for (let i = 0; i < N; i++) {
    const x = q[i * 3] = Math.round((p[i * 3] - b.min.x) * k), y = q[i * 3 + 1] = Math.round((p[i * 3 + 1] - b.min.y) * k), z = q[i * 3 + 2] = Math.round((p[i * 3 + 2] - b.min.z) * k);
    let h = (Math.imul(x, 73856093) ^ Math.imul(y, 19349663) ^ Math.imul(z, 83492791)) & size - 1, j; while ((j = table[h]) >= 0 && (q[j * 3] !== x || q[j * 3 + 1] !== y || q[j * 3 + 2] !== z)) h = h + 1 & size - 1;
    if (j < 0) table[h] = j = i; id[i] = j; if (j !== i) for (let c = 0; c < 3; c++) a[j * 3 + c] += a[i * 3 + c];
  }
  for (let i = 0; i < N; i++) if (id[i] !== i) for (let c = 0; c < 3; c++) a[i * 3 + c] = a[id[i] * 3 + c]; n.normalized = false; g.normalizeNormals();
}
let rested = 0; const rest = async () => { if (performance.now() - rested > 14) { await new Promise(r => setTimeout(r)); rested = performance.now(); } };      // suelta el hilo para que la camara no se trabe

// Los materiales de formas.py, en el mismo orden. Cada uno cambia el color (a), el relieve (h, en unidades del objeto) y el brillo.
// El ruido sale de una textura: calculado en el shader, preparar los materiales llevaba mas de medio minuto en algunas placas.
const NOISE = `uniform sampler2D grain; float ns(vec2 p) { vec2 i = floor(p), f = p - i; f = f * f * (3.0 - 2.0 * f); vec4 t = texelFetch(grain, ivec2(mod(i, 256.0)), 0); return mix(mix(t.x, t.y, f.x), mix(t.z, t.w, f.x), f.y); }
  float n3(vec3 p) { float i = floor(p.z), f = p.z - i; f = f * f * (3.0 - 2.0 * f); return mix(ns(p.xy + i * vec2(37.0, 17.0)), ns(p.xy + (i + 1.0) * vec2(37.0, 17.0)), f); }`;
function grainTexture() {      // cada punto guarda tambien sus vecinos: una sola lectura, y la mezcla se hace en el shader (la de la placa deja escalones)
  const N = 256, a = new Uint8Array(N * N), d = new Uint8Array(N * N * 4), at = (x, y) => a[(y % N) * N + x % N]; let q = 7; for (let i = 0; i < a.length; i++) { q = (q * 16807) % 2147483647; a[i] = q >> 12 & 255; }
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) d.set([at(x, y), at(x + 1, y), at(x, y + 1), at(x + 1, y + 1)], (y * N + x) * 4);
  const t = new THREE.DataTexture(d, N, N); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t;
}
const CLOTHES = `
${NOISE}
  float seen(vec2 f) { return 1.0 - smoothstep(0.30, 0.75, max(f.x, f.y)); }
  float W = 0.001; float under(float d, float e) { return 1.0 - smoothstep(e - W, e + W, d); }      // W: ancho de un pixel en las unidades del dibujo; las derivadas van todas afuera de los if
  struct Mat { vec3 a; float h, spec, gloss, sheen, metal, hair, skin; };
  Mat dress(int id, float k, vec3 a, vec2 u, vec3 o) {
    Mat m = Mat(a, 0.0, 0.04, 14.0, 0.0, 0.0, 0.0, 0.0); vec2 fu = fwidth(u); vec3 fo = fwidth(o); float fine = max(fo.x, max(fo.y, fo.z));
    if (id == 0) { m.a *= 0.92 + 0.16 * n3(o * 34.0); m.spec = 0.05 + 0.30 * k; m.gloss = 22.0; }
    else if (id == 1) { m.a *= 0.95 + 0.10 * n3(o * 46.0); m.skin = 1.0; m.spec = 0.16; m.gloss = 20.0; }
    else if (id == 2) { m.metal = 1.0 - k; m.h = 0.0022 * n3(o * 70.0) * seen(vec2(fine * 70.0)); m.a *= 0.86 + 0.28 * n3(o * 30.0); m.spec = 1.6 * (1.0 - 0.6 * k); m.gloss = 46.0; }
    else if (id == 3) { float s1 = ns(vec2(u.x * 210.0, u.y * 9.0)), s2 = ns(vec2(u.x * 520.0 + 9.0, u.y * 16.0)), f1 = seen(vec2(fu.x * 210.0, fu.y * 9.0)), f2 = seen(vec2(fu.x * 520.0, 0.0)); m.h = 0.0042 * s1 * f1 + 0.0016 * s2 * f2; m.a *= 1.0 + 0.85 * (s1 - 0.5) * f1 + 0.5 * (s2 - 0.5) * f2; m.hair = 1.0; m.spec = 0.30; m.gloss = 34.0; }
    else if (id == 4) { // terciopelo con dibujo adamascado
      W = 0.001 + 0.8 * (fu.x / 0.125 + fu.y / 0.150); vec2 q = u / vec2(0.125, 0.150); q.x += 0.5 * mod(floor(q.y), 2.0); q = (fract(q) - 0.5) * vec2(1.0, 1.2); float r = length(q), t = atan(q.x, q.y), petal = r - 0.27 - 0.10 * cos(t * 4.0) - 0.035 * cos(t * 8.0), leaf = abs(petal) - 0.028, heart = r - 0.085 - 0.03 * cos(t * 6.0), g = max(under(leaf, 0.0), max(under(heart, 0.0), under(abs(r - 0.155), 0.014))) * seen(fu * 14.0);
      float pile = ns(u * vec2(170.0, 60.0)); m.a *= 0.90 + 0.20 * ns(u * 13.0) + 0.16 * (pile - 0.5) * seen(fu * 170.0); m.a = mix(m.a, m.a * 1.55 + vec3(0.10, 0.055, 0.010), g * 0.62 * k); m.h = 0.0016 * g * k + 0.0009 * pile; m.sheen = 0.95; m.spec = 0.05 + 0.22 * g * k; m.gloss = 26.0; }
    else if (id == 5) { // lino y lana hilada: urdimbre y trama
      float f = seen(fu * 95.0), x = ns(vec2(u.x * 95.0, u.y * 7.0)), y = ns(vec2(u.x * 7.0, u.y * 95.0)), c = sin(u.x * 390.0) * sin(u.y * 390.0) * seen(fu * 124.0); m.a *= 0.90 + 0.20 * ns(u * 9.0) + f * 0.34 * (x + y - 1.0) + 0.16 * c; m.h = 0.0020 * (x + y) * f + 0.0013 * c; m.sheen = 0.28; m.spec = 0.03; }
    else if (id == 6) { // galon bordado en hilo de oro
      W = 0.001 + 0.8 * (fu.x + fu.y) / 0.050; vec2 q = fract(u / 0.050) - 0.5; float d = abs(q.x) + abs(q.y), e = max(under(abs(d - 0.40), 0.075), under(d, 0.15)), dots = under(length(abs(q) - 0.5), 0.11), g = mix(0.55, max(e, dots), seen(fu * 26.0)), th = sin((u.x + u.y) * 760.0) * seen(fu * 240.0); m.a = mix(a * vec3(0.42, 0.26, 0.22), a * 1.18, g) * (1.0 + 0.16 * th); m.h = 0.0045 * g + 0.0008 * th; m.metal = 0.42 * g; m.spec = 0.25 + 0.75 * g; m.gloss = 26.0; }
    else if (id == 7) { // pelaje corto, peinado hacia abajo y atras
      vec3 q = vec3(o.x + o.y * 0.35, o.y, o.z); float s1 = n3(q * vec3(62.0, 15.0, 62.0)), s2 = n3(q * vec3(150.0, 32.0, 150.0) + 5.0), cl = n3(o * 8.0), f1 = seen(vec2(fine * 62.0)), f2 = seen(vec2(fine * 150.0)); m.h = 0.0075 * s1 * f1 + 0.0024 * s2 * f2; m.a *= 0.86 + 0.28 * cl + 0.48 * (s1 - 0.5) * f1 + 0.34 * (s2 - 0.5) * f2; m.sheen = 0.34; m.spec = 0.05; }
    else if (id == 8) { float s1 = n3(o * 44.0), s2 = n3(o * 105.0), f1 = seen(vec2(fine * 44.0)), f2 = seen(vec2(fine * 105.0)), c = abs(s1 - 0.5) * 2.0; m.h = (0.010 * (1.0 - c) * f1 + 0.0035 * s2 * f2); m.a *= 0.92 + 0.26 * (0.5 - c) * f1 + 0.20 * (s2 - 0.5) * f2; m.sheen = 0.40; m.spec = 0.02; }
    else if (id == 9) { // madera: veta y grietas
      float w = ns(vec2(u.x * 9.0, u.y * 1.6)), g = ns(vec2(u.x * 62.0 + w * 9.0, u.y * 3.2)), t = ns(vec2(u.x * 150.0, u.y * 6.0)), f = seen(vec2(fu.x * 62.0, 0.0)), cr = smoothstep(0.74, 0.84, ns(vec2(u.x * 36.0 + 3.0, u.y * 1.9))) * f; m.a *= 0.80 + 0.36 * w + 0.55 * (g - 0.5) * f + 0.25 * (t - 0.5) * seen(vec2(fu.x * 150.0, 0.0)); m.a *= 1.0 - 0.62 * cr; m.h = 0.008 * g * f - 0.016 * cr; m.spec = 0.07; }
    else if (id == 10) { m.spec = 1.5; m.gloss = 95.0; }
    else if (id == 11) { float g = ns(vec2(u.x * 120.0, u.y * 5.0)), t = ns(vec2(u.x * 46.0, u.y * 2.5)), f = seen(vec2(fu.x * 120.0, 0.0)); m.a *= 0.80 + 0.45 * t + 0.65 * (g - 0.5) * f; m.h = 0.012 * (t + g * f); m.spec = 0.12; m.gloss = 24.0; }
    else if (id == 12) { // kilim: bandas de rombos, zigzag y rayas
      W = 0.001 + 0.8 * (fu.x + fu.y) / 0.092; vec3 b = k < 0.3 ? vec3(0.045, 0.10, 0.27) : k < 0.7 ? vec3(0.46, 0.065, 0.030) : vec3(0.56, 0.235, 0.030), gd = vec3(0.70, 0.40, 0.075), cr = vec3(0.80, 0.70, 0.52); float v = u.y / 0.092, i = mod(floor(v), 3.0), y = fract(v), x = abs(fract(u.x / 0.092) - 0.5), d = x + abs(y - 0.5), z = abs(fract((y + x * 1.0) * 2.0) - 0.5); vec3 c;
      if (i < 0.5) { c = mix(b, gd, under(d, 0.46)); c = mix(c, a, under(d, 0.36)); c = mix(c, cr, under(d, 0.21)); c = mix(c, b, under(d, 0.10)); } else if (i < 1.5) { c = mix(a, cr, under(z, 0.13)); c = mix(c, gd, under(0.5 - z, 0.09)); } else { c = mix(b, gd, under(abs(y - 0.5), 0.30)); c = mix(c, a, under(abs(y - 0.5), 0.20)); c = mix(c, cr, under(length(vec2(x, y - 0.5)), 0.095)); }
      c = mix(c, b * 0.6, under(min(y, 1.0 - y), 0.045)); float t = ns(vec2(u.x * 260.0, u.y * 60.0)), f = seen(fu * vec2(260.0, 60.0)); m.a = mix(a, c * clamp(dot(a, vec3(1.0)) * 4.0, 0.35, 1.0), 0.94) * (0.88 + 0.24 * ns(u * 11.0) + 0.45 * (t - 0.5) * f); m.h = 0.004 * t * f; m.sheen = 0.22; m.spec = 0.03; }
    else if (id == 13) { m.a *= 0.85 + 0.30 * n3(o * 26.0); m.spec = 0.22; m.gloss = 18.0; }
    else if (id == 14) { float g = n3(o * 9.0), t = n3(o * 40.0), f = seen(vec2(fine * 40.0)); vec2 q = vec2(o.x + o.z, o.y) / vec2(0.115, 0.055), wq = vec2(fo.x + fo.z, fo.y) / vec2(0.115, 0.055); W = 0.001 + 0.7 * max(wq.x, wq.y); q.x += 0.5 * mod(floor(q.y), 2.0); vec2 e = abs(fract(q) - 0.5); float br = max(under(0.5 - e.x, 0.05), under(0.5 - e.y, 0.09)) * smoothstep(0.52, 0.66, g) * seen(wq); m.a *= 0.80 + 0.40 * g + 0.22 * (t - 0.5) * f - 0.30 * br; m.h = 0.012 * t * f - 0.012 * br; }
    else { float g = n3(o * vec3(5.0, 26.0, 5.0)), t = n3(o * 30.0), q = n3(o * 90.0), cr = smoothstep(0.045, 0.0, abs(n3(o * 6.0 + 4.0) - 0.5)); m.a *= 0.72 + 0.34 * g + 0.40 * (t - 0.5) + 0.30 * (q - 0.5) * seen(vec2(fine * 90.0)) + 0.1; m.a *= 1.0 - 0.45 * cr; m.h = 0.030 * t + 0.010 * q * seen(vec2(fine * 90.0)) + 0.020 * g - 0.03 * cr; }
    return m; }`;

export async function create({ gltf, model, sound }) {
  const root = new THREE.Group(), geo = {}, land = new THREE.Group(); land.position.set(0, GROUND, DEPTH); land.rotation.y = TURN; root.add(land);
  async function unpack(gltf) { gltf.scene.updateMatrixWorld(true); const meshes = []; gltf.scene.traverse(o => { if (o.isMesh) meshes.push(o); }); for (const o of meshes) { await rest(); const g = o.geometry; g.applyMatrix4(o.matrixWorld); if (g.attributes.uv1) { g.setAttribute('mt', g.attributes.uv1); g.deleteAttribute('uv1'); } weld(g); geo[o.name] = g; } }
  await unpack(gltf);

  // los tres camellos comparten la malla: cambian el pelaje, la manta y las borlas
  const HERD = [null, { coat: [.84, .76, .70], a: [.030, .180, .100], b: [.46, .06, .03], k: .5 }, { coat: [1.18, 1.37, 1.64], a: [.095, .040, .26], b: [.50, .20, .02], k: .9 }];
  async function dye(name, to) { geo[to + 0] = geo[name]; for (const i of [1, 2]) {
    await rest();
    const { coat, a, b, k } = HERD[i], g = geo[to + i] = geo[name].clone(), c = g.attributes.color, m = g.attributes.mt, A = a.map(v => v ** .4545), B = b.map(v => v ** .4545), Z = coat.map(v => v ** .4545);
    for (let j = 0; j < c.count; j++) {
      const id = Math.round(m.getX(j) * 16), r = c.getX(j), y = c.getY(j), z = c.getZ(j); if (id === 7) c.setXYZ(j, Math.min(1, r * Z[0]), Math.min(1, y * Z[1]), Math.min(1, z * Z[2]));
      else if (id === 12 || id === 3 || id === 0) { const t = z > r * 1.15 ? [B, z / .30 ** .4545] : y < r * .45 ? [A, r / .40 ** .4545] : null; if (t) c.setXYZ(j, ...t[0].map(v => Math.min(1, v * t[1]))); if (id === 12) m.setY(j, m.getY(j) < .35 ? k : (k + .5) % 1); }
    }
  } }
  await dye('camello', 'camello');

  const C = () => ({ value: new THREE.Color() }), V = (...a) => ({ value: new THREE.Vector3(...a) }), F = (v = 0) => ({ value: v });
  const U = { grain: { value: grainTexture() }, time: F(), scroll: F(), amp: F(1), wide: F(.30), rise: F(.62), pool: V(0, 1.05, 0), green: F(), L: V(0, 1, 0), sun: C(), amb: C(), top: C(), hor: C(), night: F(), dusk: F(), shade: F(.5), lamp: V(), lampOn: F(), starDir: V(0, 1, 0), tracks: F(1), glow: F(), starOn: F(1), flame: F() };
  const put = (g, m, order, parent = root) => { const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = order; parent.add(o); return o; };

  const INV = { value: new THREE.Matrix4() };
  // ───────── solidos: color por vertice, luz de la hora, farol y bruma
  const GAIT = `attribute float dummy; vec2 rot(vec2 q, float a) { float c = cos(a), s = sin(a); return vec2(q.x * c - q.y * s, q.x * s + q.y * c); }
    void gait(inout vec3 p, inout vec3 n) { float front = step(0.0, p.x), leg = smoothstep(0.78, 0.56, p.y) * step(0.03, abs(p.z)), f = phase + step(0.0, p.z) * 3.1416 - front * 0.9, k = max(cos(f), 0.0) * go;
      vec2 hip = vec2(mix(-0.35, 0.30, front), 0.86), knee = vec2(mix(-0.40, 0.31, front), 0.45); float a = -k * mix(0.62, 0.85, front) * smoothstep(0.52, 0.38, p.y) * leg, b = sin(f) * 0.30 * leg * go;
      p.xy = knee + rot(p.xy - knee, a); p.xy = hip + rot(p.xy - hip, b); n.xy = rot(n.xy, a + b);
      float up = smoothstep(0.56, 0.86, p.y), nk = smoothstep(0.42, 0.85, p.x); p.y += up * 0.014 * sin(phase * 2.0) * go; p.z += up * (p.y - 0.6) * 0.050 * sin(phase) * go; p.xy = vec2(0.45, 0.9) + rot(p.xy - vec2(0.45, 0.9), nk * (0.045 * sin(phase * 2.0 + 0.8) * go + 0.05 * sin(time * 0.7 + phase0))); }`.replace('attribute float dummy; ', '');
  const solid = ({ walk = null, haze = 1, wind = 0, size = .21 } = {}) => new THREE.ShaderMaterial({
    ...inside, side: THREE.DoubleSide, defines: walk ? { WALK: 1 } : {}, uniforms: { ...U, ...(walk || {}), hz: { value: haze }, wind: { value: wind }, size: { value: size }, INV },
    vertexShader: `attribute vec3 color; attribute vec2 mt; uniform float time, wind; uniform mat4 INV; varying vec3 c, n, w, ob, vw; varying vec2 tu, km;
      #ifdef WALK
      uniform float phase, phase0, go; ${GAIT}
      #endif
      void main() { vec3 p = position, q = normal; c = color; ob = position; tu = uv; km = mt;
      #ifdef WALK
        gait(p, q);
      #endif
        mat4 m = modelMatrix;
      #ifdef USE_INSTANCING
        m = modelMatrix * instanceMatrix;
      #endif
        float k = p.y * p.y * wind; p.x += sin(time * 1.3 + m[3].x * 3.0 + p.y) * k; p.z += cos(time * 1.7 + p.x * 3.0) * k * 0.6;
        vec4 g = m * vec4(p, 1.0); w = (INV * g).xyz; vw = (INV * vec4(cameraPosition, 1.0)).xyz - w; n = mat3(INV) * (mat3(m) * q); gl_Position = projectionMatrix * viewMatrix * g; }`,
    fragmentShader: `uniform vec3 L, sun, amb, hor, top, lamp; uniform float lampOn, hz, night, size; varying vec3 c, n, w, ob, vw; varying vec2 tu, km; ${OUTPUT} ${CLOTHES}
      void main() { if (w.z > -0.004) discard; vec3 q = normalize(n), v = normalize(vw); if (!gl_FrontFacing) q = -q; Mat m = dress(int(km.x * 16.0 + 0.5), km.y, pow(c, vec3(2.2)), tu, ob);
        // relieve de la tela, el pelo o la veta
        vec3 px = dFdx(w), py = dFdy(w), r1 = cross(py, q), r2 = cross(q, px); float det = dot(px, r1), ht = m.h * size; vec3 gr = sign(det) * (dFdx(ht) * r1 + dFdy(ht) * r2); float gl = length(gr), lim = abs(det) * 1.1; if (gl > lim) gr *= lim / gl; q = normalize(abs(det) * q - gr);
        float d = dot(q, L), nv = max(dot(q, v), 0.0), lit = mix(max(d, 0.0), clamp(d * 0.75 + 0.25, 0.0, 1.0), 0.6 * m.hair + 0.45 * m.skin); vec3 hv = normalize(L + v);
        vec3 l = sun * (lit * 0.95 + 0.11 * smoothstep(-0.6, 0.6, d)) + amb * (0.66 + 0.40 * q.y) + sun * vec3(0.32, 0.20, 0.10) * max(-q.y, 0.0) * 0.6; l += m.skin * sun * vec3(0.20, 0.045, 0.020) * smoothstep(-0.35, 0.15, d) * smoothstep(0.55, 0.10, d);
        float sp; if (m.hair > 0.5) { vec2 ux = dFdx(tu), uy = dFdy(tu); vec3 T = py * ux.x - px * uy.x; float th = dot(T, hv) / max(length(T), 1e-7); sp = pow(max(1.0 - th * th, 0.0), m.gloss) * smoothstep(-0.2, 0.5, d); } else sp = pow(max(dot(q, hv), 0.0), m.gloss) * step(0.0, d);
        vec3 col = m.a * l * (1.0 - 0.55 * m.metal); col += sun * sp * m.spec * mix(vec3(0.55), m.a * 2.2 + 0.08, max(m.metal, m.hair * 0.75));
        col += m.sheen * (m.a * 1.5 + 0.02) * pow(1.0 - nv, 2.5) * (amb * 1.1 + sun * (0.25 + 0.55 * max(d, 0.0)));
        if (m.metal > 0.0) { vec3 R = reflect(-v, q); vec3 env = mix(vec3(0.50, 0.31, 0.15) * (sun * 0.62 + amb), mix(hor, top, smoothstep(0.1, 0.9, R.y)) * 1.15, smoothstep(-0.12, 0.16, R.y)); col += m.metal * m.a * env * 1.25; }
        vec3 r = lamp - w; float e = dot(r, r), ld = max(dot(q, r / sqrt(e)), 0.0); col += m.a * vec3(1.0, 0.50, 0.16) * lampOn * (0.30 + 0.70 * ld) / (1.0 + e * 26.0) * (1.0 + 1.5 * m.metal * ld);
        gl_FragColor = vec4(screen(mix(col, hor, hz * 0.50 * smoothstep(1.6, 9.0, -w.z))), 1.0); }` });
  // la matriz de root cambia con el papel: la luz se calcula en el sistema del papel
  const LOCAL = { value: root.matrixWorld }, mats = []; const make = o => { const m = solid(o); m.uniforms.LOCAL = LOCAL; mats.push(m); return m; };
  const plain = make(), town = make({ haze: .80 }), leafy = make({ wind: .010 }), grassy = make({ wind: .12 });

  // ───────── sombras: la misma malla aplastada sobre la arena, en la direccion del sol
  const shadow = (walk = null) => new THREE.ShaderMaterial({ ...inside, stencilFuncMask: 255, stencilWriteMask: 2, stencilZPass: THREE.InvertStencilOp, transparent: true, depthWrite: false, side: THREE.DoubleSide, defines: walk ? { WALK: 1 } : {}, uniforms: { ...U, ...(walk || {}), LOCAL, LAND: { value: land.matrix } },
    vertexShader: `uniform mat4 LOCAL, LAND; uniform vec3 L; uniform float time; varying vec3 w; varying float up; ${TERRAIN}
      #ifdef WALK
      uniform float phase, phase0, go; ${GAIT}
      #endif
      void main() { vec3 p = position, q = normal;
      #ifdef WALK
        gait(p, q);
      #endif
        mat4 m = modelMatrix;
      #ifdef USE_INSTANCING
        m = modelMatrix * instanceMatrix;
      #endif
        mat4 toLand = inverse(LOCAL * LAND); vec3 g = (toLand * m * vec4(p, 1.0)).xyz, d = inverse(mat3(LAND)) * L; vec3 o = (toLand * m * vec4(0.0, 0.0, 0.0, 1.0)).xyz; float h = max(g.y - o.y, 0.0); vec2 s = d.xz / max(d.y, 0.30); g.xz -= s * h; g.y = H(vec2(g.x + scroll, -g.z)) + 0.0035; up = h;
        vec4 k = LAND * vec4(g, 1.0); w = k.xyz; gl_Position = projectionMatrix * viewMatrix * LOCAL * k; }`,
    fragmentShader: 'uniform vec3 amb, sun; uniform float shade; varying vec3 w; varying float up; void main() { if (w.z > -0.004) discard; gl_FragColor = vec4(amb * 0.10, shade * smoothstep(0.9, 0.1, up)); }' });
  const still = shadow();

  // ───────── arena
  const NU = 230, NV = 150, HALF = 6.2, cell = 2 * HALF / NU, gp = [], gi = [];
  for (let j = 0; j <= NV; j++) { const v = lerp(-1.3, 9.2, Math.pow(j / NV, 1.55)); for (let i = 0; i <= NU; i++) gp.push(-HALF + i * cell, 0, -v); }
  for (let j = 0; j < NV; j++) for (let i = 0; i < NU; i++) { const a = j * (NU + 1) + i, b = a + NU + 1; gi.push(a, a + 1, b, a + 1, b + 1, b); }
  const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(gp, 3)); gg.setIndex(gi);
  const sand = put(gg, new THREE.ShaderMaterial({ ...inside, side: THREE.DoubleSide, uniforms: { ...U, LOCAL },
    vertexShader: `uniform mat4 LOCAL; varying vec3 w, n; varying vec2 q; varying float hh; ${TERRAIN} void main() { vec3 p = position; q = vec2(p.x + modelMatrix[3].w * 0.0 + scroll - mod(scroll, ${cell.toFixed(5)}), -p.z); hh = H(q); float e = 0.02; vec3 a = normalize(vec3(hh - H(q + vec2(e, 0.0)), e, H(q + vec2(0.0, e)) - hh)); p.x -= mod(scroll, ${cell.toFixed(5)}); p.y = hh;
      vec4 g = modelMatrix * vec4(p, 1.0); mat4 il = inverse(LOCAL); w = (il * g).xyz; n = mat3(il) * mat3(modelMatrix) * a; gl_Position = projectionMatrix * viewMatrix * g; }`,
    fragmentShader: `uniform vec3 L, sun, amb, hor, lamp, pool; uniform float lampOn, green, time, scroll, tracks, night; varying vec3 w, n; varying vec2 q; varying float hh; ${OUTPUT}
      float h1(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
      ${NOISE}
      void main() { if (w.z > -0.004) discard; float far = -w.z, near = smoothstep(4.0, 0.8, far); vec3 m = normalize(n); float big = ns(q * 1.3), mid = ns(q * 6.0), fine = ns(q * 90.0);
        // ondas que deja el viento
        float r = q.x * 46.0 + q.y * 17.0 + 5.0 * ns(q * 2.6) + 2.2 * mid, wave = cos(r) * near * smoothstep(0.25, 0.65, ns(q * 1.7 + 9.0)); m = normalize(m + vec3(-0.20, 0.0, 0.07) * wave);
        vec3 a = mix(vec3(0.560, 0.300, 0.120), vec3(0.690, 0.420, 0.195), big * 0.7 + mid * 0.3) * (0.93 + 0.14 * fine * near);
        float g = green * smoothstep(0.42, 0.70, ns(q * 1.9 + 3.0) * 0.6 + ns(q * 8.0) * 0.4) * smoothstep(0.10, 0.45, abs(q.y)) * 1.7; a = mix(a, vec3(0.175, 0.205, 0.060) * (0.7 + 0.6 * ns(q * 60.0)), clamp(g, 0.0, 0.85));
        // huellas de la caravana
        float x = q.x - scroll + mod(scroll, ${cell.toFixed(5)}), id = floor(q.x / 0.052); vec2 k = vec2(mod(q.x, 0.052) - 0.026, q.y - (mod(id, 2.0) * 2.0 - 1.0) * 0.024 - 0.006 * h1(vec2(id, 1.0))); float foot = smoothstep(0.0150, 0.0085, length(k * vec2(0.95, 1.0))) * step(x, 0.36) * tracks * smoothstep(3.0, 1.0, far); m = normalize(m + vec3(k.x, 0.0, -k.y) * 60.0 * foot); a *= 1.0 - 0.34 * foot;
        // arena humeda junto al agua
        vec2 o = vec2((mod(q.x - pool.x + ${(LOOP / 2).toFixed(1)}, ${LOOP.toFixed(1)}) - ${(LOOP / 2).toFixed(1)}) * 0.72, q.y - pool.y); float wet = pool.z * smoothstep(0.72, 0.42, length(o) + 0.10 * (mid - 0.5)); a = mix(a, mix(vec3(0.20, 0.23, 0.07), vec3(0.24, 0.15, 0.08), smoothstep(0.62, 0.50, length(o))), wet * 0.85);
        float d = dot(m, L); vec3 l = sun * (max(d, 0.0) * 0.95 + 0.03) + amb * (0.65 + 0.35 * m.y); vec3 t = lamp - w; float e = dot(t, t); l += vec3(1.0, 0.50, 0.16) * lampOn * max(dot(m, t / sqrt(e)), 0.0) * 1.2 / (1.0 + e * 20.0);
        l += sun * 5.0 * step(0.992, h1(floor(q * 420.0))) * near * max(d, 0.0) * 0.35;
        float drift = smoothstep(0.55, 0.9, ns(vec2(q.x * 0.9 - time * 0.55, q.y * 7.0))) * 0.10 * smoothstep(0.35, 1.0, q.y);      // arena que vuela a ras del suelo
        gl_FragColor = vec4(screen(mix(a * l, hor * 0.92, clamp(0.46 * smoothstep(1.6, 9.5, far) + drift, 0.0, 1.0))), 1.0); }` }), 3, land);

  // ───────── agua del oasis
  const pond = put(new THREE.CircleGeometry(.62, 48).rotateX(-Math.PI / 2).scale(1, 1, .72), new THREE.ShaderMaterial({ ...inside, uniforms: { ...U, LOCAL }, vertexShader: 'uniform mat4 LOCAL; varying vec3 w; varying vec2 v; void main() { v = position.xz; vec4 g = modelMatrix * vec4(position, 1.0); w = (inverse(LOCAL) * g).xyz; gl_Position = projectionMatrix * viewMatrix * g; }',
    fragmentShader: `uniform vec3 top, hor, sun; uniform float time, night; varying vec3 w; varying vec2 v; ${OUTPUT} void main() { if (w.z > -0.004) discard; float r = sin(v.y * 90.0 + sin(v.x * 14.0 + time * 0.8) * 2.0 + time * 1.4) * 0.5 + sin(v.y * 47.0 - v.x * 19.0 - time * 1.1) * 0.5; vec3 c = mix(top * 0.6 + vec3(0.0, 0.05, 0.03), hor * 0.6, 0.45 + 0.13 * r) * vec3(0.62, 0.84, 0.62); c += sun * 0.30 * smoothstep(0.90, 1.0, r) * smoothstep(0.55, 0.1, abs(v.x + 0.1)); gl_FragColor = vec4(screen(c), 1.0); }` }), 4, land);

  // ───────── cielo
  put(new THREE.SphereGeometry(16, 48, 24), new THREE.ShaderMaterial({ ...inside, side: THREE.DoubleSide, depthWrite: false, depthTest: false, uniforms: U, vertexShader: 'varying vec3 p; void main() { p = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform vec3 top, hor, L, sun, starDir; uniform float night, dusk, time, glow; varying vec3 p; ${OUTPUT}
      float h1(vec2 q) { q = fract(q * vec2(0.1031, 0.1030)); q += dot(q, q.yx + 33.33); return fract((q.x + q.y) * q.x); }
      ${NOISE}
      float fb(vec2 q) { return ns(q) * 0.5 + ns(q * 2.1 + 3.0) * 0.27 + ns(q * 4.3 + 7.0) * 0.15 + ns(q * 8.7) * 0.08; }
      vec2 field(vec2 q, float d) { vec2 i = floor(q), f = fract(q) - 0.5; float r = h1(i); vec2 o = (vec2(h1(i + 7.0), h1(i + 13.0)) - 0.5) * 0.7; float s = smoothstep(0.10, 0.0, length(f - o)) * step(d, r); return vec2(s * (0.4 + 0.6 * h1(i + 3.0)) * (0.75 + 0.25 * sin(time * (1.0 + 3.0 * r) + r * 40.0)), r); }
      void main() { vec3 d = normalize(p); float e = max(d.y, 0.0); vec2 a = vec2(degrees(atan(d.x, -d.z)), degrees(asin(clamp(d.y, -1.0, 1.0)))); vec3 c = mix(hor, top, pow(smoothstep(-0.02, 0.62, e), 0.62));
        c = mix(c, mix(vec3(0.62, 0.19, 0.24), vec3(0.95, 0.38, 0.22), exp(-e * 9.0)), dusk * 0.55 * exp(-e * 3.4));
        float cl = smoothstep(0.52, 0.86, fb(vec2(a.x * 0.055 + time * 0.004, a.y * 0.26 + a.x * 0.02))) * smoothstep(3.0, 12.0, a.y); c = mix(c, mix(vec3(0.95), vec3(1.0, 0.42, 0.30), dusk) * (1.0 - night), cl * 0.42 * (1.0 - night));
        float band = exp(-pow((a.x * 0.62 + a.y - 20.0) / 9.0, 2.0)); c += night * vec3(0.045, 0.055, 0.115) * band * (0.35 + 1.1 * fb(a * 0.22));
        vec2 s1 = field(a * 0.85, 0.80), s2 = field(a * 2.1 + 40.0, 0.86 - 0.18 * band); float above = smoothstep(1.0, 7.0, a.y); c += night * above * (s1.x * 1.5 * mix(vec3(1.0, 0.86, 0.70), vec3(0.75, 0.86, 1.0), fract(s1.y * 17.0)) + s2.x * 0.45);
        float g = degrees(acos(clamp(dot(d, starDir), -1.0, 1.0))); c += vec3(1.0, 0.72, 0.36) * glow * (exp(-g * 0.42) * 0.34 + exp(-g * 0.11) * 0.10);
        gl_FragColor = vec4(screen(c), 1.0); }` }), 1);

  // ───────── estrella de Belen: ocho puntas, la de abajo mas larga, y la cola
  const board = (w, h, order, frag, extra = {}, depth = true) => put(new THREE.PlaneGeometry(w, h), new THREE.ShaderMaterial({ ...inside, transparent: true, depthWrite: false, depthTest: depth, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcColorFactor, uniforms: { ...U, ...extra },
    vertexShader: `varying vec2 v; void main() { v = position.xy; vec4 m = modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0); float s = length(modelViewMatrix[0].xyz); vec2 up = normalize((viewMatrix * vec4(modelMatrix[1].xyz, 0.0)).xy); m.xy += (position.x * vec2(up.y, -up.x) + position.y * up) * s; gl_Position = projectionMatrix * m; }`, fragmentShader: frag }), order);
  const star = board(4, 4, 2, `uniform float time, night, starOn; varying vec2 v; float ray(vec2 q, float w, float l) { return exp(-abs(q.x) / (w * max(1.0 - abs(q.y) / l, 0.02))) * smoothstep(l, 0.0, abs(q.y)); }
    void main() { vec2 q = v; float d = length(q), tw = 1.0 + 0.06 * sin(time * 2.3) + 0.04 * sin(time * 5.1); vec2 k = mat2(0.7071, 0.7071, -0.7071, 0.7071) * q; float a = exp(-d * d * 55.0) * 1.6 + exp(-d * 5.0) * 0.45; a += ray(q, 0.030, q.y < 0.0 ? 1.65 : 0.95) + ray(q.yx, 0.028, 0.85) + 0.65 * ray(k, 0.020, 0.46) + 0.65 * ray(k.yx, 0.020, 0.46);
      vec2 t = mat2(0.80, -0.60, 0.60, 0.80) * q; float len = clamp(t.x / 1.9, 0.0, 1.0); a += step(0.0, t.x) * exp(-pow(t.y / (0.035 + 0.17 * len), 2.0)) * pow(1.0 - len, 1.6) * 0.42 * (0.85 + 0.15 * sin(t.x * 22.0 - time * 3.0)); a *= starOn * tw * mix(0.80, 1.0, night) * smoothstep(2.0, 1.5, d); vec3 c = mix(vec3(1.0, 0.66, 0.26), vec3(1.0, 0.97, 0.86), smoothstep(0.25, 1.1, a)); gl_FragColor = vec4(c * min(a, 1.0), 1.0); }`, {}, false);
  const beam = board(1, 1, 12, 'uniform float night, time; varying vec2 v; void main() { float y = 0.5 - v.y, a = exp(-pow(v.x / (0.030 + 0.30 * y), 2.0)) * smoothstep(0.0, 0.12, y) * smoothstep(1.0, 0.55, y) * 0.34 * mix(0.22, 1.0, night); gl_FragColor = vec4(vec3(1.0, 0.80, 0.46) * a, 1.0); }');
  const halo = board(.5, .5, 13, 'uniform float lampOn, time; varying vec2 v; void main() { float d = length(v) * 4.0; float a = (exp(-d * d * 60.0) + 0.42 * exp(-d * 5.0) * smoothstep(1.0, 0.5, d)) * min(lampOn, 1.0); gl_FragColor = vec4(vec3(1.0, 0.62, 0.26) * a, 1.0); }');

  // ───────── Belen a lo lejos
  const belen = new THREE.Group(); root.add(belen); put(geo.pueblo, town, 4, belen); put(geo.ventanas, new THREE.ShaderMaterial({ ...inside, side: THREE.DoubleSide, uniforms: U, vertexShader: 'varying float k; void main() { k = fract(sin(floor(position.x * 9.0) * 12.9 + floor(position.y * 7.0) * 78.2) * 437.5); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'uniform float night, time; varying float k; void main() { gl_FragColor = vec4(mix(vec3(0.20, 0.12, 0.08), vec3(1.0, 0.70, 0.30) * (0.88 + 0.12 * sin(time * 3.0 + k * 40.0)), smoothstep(0.15, 0.75, night)), 1.0); }' }), 5, belen);

  const crowned = (name, to) => { const h = new THREE.Group(); h.rotation.order = 'ZYX'; put(geo[name + '_cabeza'], plain, 6, h); put(geo[name + '_cabeza'], still, 5, h); to.add(h); return h; };
  // ───────── la caravana
  const caravan = new THREE.Group(); land.add(caravan); const gold = make(), rider = ['melchor', 'gaspar', 'baltasar'].map((name, i) => {
    const walk = { phase: F(i * 2.1), phase0: F(i * 2.1), go: F(1) }, g = new THREE.Group(), body = put(geo['camello' + i], make({ walk }), 6, g), shade = put(geo['camello' + i], shadow(walk), 5, g), seat = new THREE.Group(); g.add(seat); put(geo[name + '_monta'], plain, 6, seat); put(geo[name + '_monta'], still, 5, seat); const head = crowned(name, seat); head.position.set(.020, .575, 0); caravan.add(g); g.scale.setScalar(S);
    return { g, seat, head, walk, x: [.335, -.050, -.420][i], z: [.060, -.055, .040][i], i }; });
  // riendas y farol
  const tin = new THREE.CylinderGeometry(.030, .036, .075, 8), tc = new Float32Array(tin.attributes.position.count * 3).map((_, i) => [.75, .55, .22][i % 3]); tin.setAttribute('color', new THREE.BufferAttribute(tc, 3)); const lantern = put(tin, gold, 6, rider[0].g);

  // ───────── Artaban, el cuarto rey: salio tarde y los sigue de lejos sin que lo vean. Usa el camello y el jinete de los otros con otros colores
  const recolor = (name, f) => { const a = geo[name], g = new THREE.BufferGeometry(), c = a.attributes.color.clone(), m = a.attributes.mt; for (const [k, v] of Object.entries(a.attributes)) g.setAttribute(k, v); g.setAttribute('color', c); g.setIndex(a.index); for (let j = 0; j < c.count; j++) { const q = f(Math.round(m.getX(j) * 16), c.getX(j), c.getY(j), c.getZ(j)); if (q) c.setXYZ(j, ...q.map(v => Math.min(1, v))); } return g; };
  const ember = (id, r, g, b) => id === 11 ? [r * .42, g * .46, b * .60] : g > r * 1.15 && g > b ? [g * 1.62, g * .86, g * .30] : null;
  const late = new THREE.Group(), lateWalk = { phase: F(), phase0: F(1.3), go: F(1) }, lateSeat = new THREE.Group(), lateHead = new THREE.Group(), lateGlow = F(); lateHead.rotation.order = 'ZYX'; land.add(late); late.add(lateSeat); lateSeat.add(lateHead); lateHead.position.set(.020, .575, 0);
  await rest(); put(recolor('camello', (id, r, g, b) => id === 7 ? [r * .80, g * .70, b * .62] : null), make({ walk: lateWalk }), 6, late); put(geo.camello, shadow({ ...lateWalk, shade: F(.16) }), 5, late); put(recolor('gaspar_monta', ember), plain, 6, lateSeat); put(recolor('gaspar_cabeza', ember), plain, 6, lateHead);
  const lateLamp = board(.24, .24, 13, 'uniform float glim, time; varying vec2 v; void main() { float d = length(v) * 8.3; float a = (exp(-d * d * 70.0) + 0.40 * exp(-d * 5.0) * smoothstep(1.0, 0.5, d)) * glim * (0.9 + 0.1 * sin(time * 8.3)); gl_FragColor = vec4(vec3(1.0, 0.62, 0.26) * a, 1.0); }', { glim: lateGlow });
  const TURNS = 48; let early = false, lateFrom = null, lateV = 0, lateAt = -9; const edge = v => .175 * (3.26 + v);      // hasta donde se ve de frente, a esa distancia
  function follow(s, u) {
    let x, v, dist, go = 1, look = .35 * Math.sin(s * .45);
    if (day === 0) {      // llega ultimo: sale de Belen, se acerca, frena un momento y sigue hasta quedar detras del establo. Al rato, de nuevo
      lateFrom ??= s; const c = mod(s - lateFrom, 80), a = clamp(c / 34), b = clamp((c - 43) / 20), z = b ? lerp(-4.6, -3.0, b) : lerp(-6.9, -4.6, a); x = b ? lerp(-1.16, -.22, b) : -1.18 + .02 * a;
      go = b ? smooth(43, 44, c) : smooth(34, 33, c); dist = 2.3 * a + 1.86 * b; late.visible = b < 1; late.position.set(x, lateGround(x, z), z); late.rotation.set(0, lerp(-1.45, -.95, smooth(26, 34, c)), 0); look *= .4 + .6 * go;
    } else {      // cada tanto asoma por el filo de la duna mas lejana y vuelve a bajar del otro lado, cada vez en otro lugar
      lateFrom = null; const n = Math.floor(s / TURNS), c = s - n * TURNS, r = mod(Math.sin(n * 12.9 + day * 7.7 + 2) * 437.5, 1), out = smooth(9, 12, c) * smooth(24, 21, c), wide = edge(7);
      late.visible = out > 0 && !early; dist = s * SPEED * .8; x = -wide + .22 + (c - 9) * (resting() ? .08 : .045) + r * (resting() ? 1.6 : .75) * wide * .7;
      if (out) {
        let best = -9; const far = lerp(6.6, 8.2, (day - 1) / 8); for (let q = 5; q <= far; q += .1) { const h = (height(x + u, q) + GROUND) / (q + 3.26); if (h > best) { best = h; v = q; } }
        v += .06; if (s > lateAt && s - lateAt < 1) v = lateV + (v - lateV) * Math.min(1, (s - lateAt) * .8); lateV = v; lateAt = s;
        late.position.set(x, height(x + u, v) - .36 * (1 - out), -v); late.rotation.set(0, 0, Math.atan2(height(x + u + .1, v) - height(x + u - .1, v), .2) * .7 + .10 * (1 - out) * (c < 16 ? 1 : -1));
      }
    }
    lateLamp.visible = late.visible;
    const f = lateWalk.phase.value = dist / SPEED * STEP / .66; lateWalk.go.value = go; lateSeat.position.set(-.085 + .012 * Math.sin(f * 2 + .5) * go, 1.330 + .014 * Math.sin(f * 2) * go, .034 * Math.sin(f) * go); lateSeat.rotation.set(-.045 * Math.sin(f) * go, 0, .035 * Math.sin(f * 2 + .9) * go); lateHead.rotation.set(0, -.45 + look, 0);
    lateGlow.value = U.night.value * (day ? .75 : .35); wp.set(.42, .66, .24).applyEuler(late.rotation).multiplyScalar(late.scale.x).add(late.position); lateLamp.position.copy(day ? wp.applyAxisAngle(up, TURN).add(land.position) : wp);
  }
  const lateGround = (x, z) => { wp.set(x, 0, z).sub(land.position).applyAxisAngle(up, -TURN); return GROUND + height(wp.x + 3.2, -wp.z); };

  // ───────── cosas del camino
  const KINDS = { palmera: [['palmera0', 'palmera1'], leafy], roca: [['roca0', 'roca1', 'roca2'], plain], mata: [['mata'], grassy], oveja: [['oveja'], plain], pastor: [['pastor'], plain] }, items = [], herd = {};
  for (const [k, [names, m]] of Object.entries(KINDS)) for (const n of names) { const mk = (mat, o) => { const q = new THREE.InstancedMesh(geo[n], mat, 24); q.frustumCulled = false; q.renderOrder = o; q.count = 0; land.add(q); return q; }; herd[n] = [mk(m, 6), mk(still, 5)]; }
  let seed = 1; const rnd = (a = 0, b = 1) => { seed = (seed * 16807) % 2147483647; return a + (b - a) * seed / 2147483647; };
  function scatter(day) {
    items.length = 0; seed = 97 + day * 131; const D = DAYS[day]; if (!D) return; const add = (kind, u, v, s, r) => { const names = KINDS[kind][0]; items.push({ n: names[Math.floor(rnd() * names.length)], kind, u, v, s, r }); };
    for (const [kind, n] of Object.entries(D.n)) for (let i = 0; i < n; i++) {
      const u = (i + rnd(.1, .9)) / n * LOOP, front = kind === 'mata' && i % 3 === 0;
      if (kind === 'palmera') { if (D.agua) { const a = i / n * 6.283 + rnd(-.2, .2), k = rnd(1.0, 1.35); add(kind, U.pool.value.x + Math.cos(a) * .80 * k, Math.max(.52, U.pool.value.y + Math.sin(a) * .58 * k), rnd(.20, .28), rnd(0, 6)); } else add(kind, u, rnd(.75, 2.6), rnd(.20, .28), rnd(0, 6)); }
      else if (kind === 'roca') add(kind, u, day === 7 ? rnd(.75, 3.2) : rnd(.9, 3.4), day === 7 ? rnd(.30, .85) : rnd(.16, .34), rnd(0, 6));
      else if (kind === 'mata') add(kind, u, front ? rnd(-.42, -.26) : rnd(.32, 2.2), rnd(.22, .42), rnd(0, 6));
      else if (kind === 'oveja') { const c = Math.floor(i / 5) * LOOP / 2 + 1.0; add(kind, c + rnd(-.45, .45), rnd(.42, 1.25), rnd(.155, .185), rnd(-.9, .9) + (rnd() < .5 ? Math.PI : 0)); }
      else add(kind, i * LOOP / 2 + 1.55, .52, .185, Math.PI + .5);
    }
  }
  const ridge = x => Math.pow(Math.max(1.04 - Math.sqrt(Math.sin(x) ** 2 + .016), 0), 1.5), step3 = (a, b, x) => smooth(a, b, x);
  function height(u, v) {      // la misma cuenta que TERRAIN
    const amp = U.amp.value, w = U.wide.value, P = U.pool.value, m = step3(w, w + 1.1, v) + .06 * step3(.30, 1, -v); let h = .014 * Math.sin(u * .9) + .008 * Math.sin(u * 2.1 + 1);
    h += m * amp * (.50 * ridge(u * .33 + v * .50 + .55 * Math.sin(v * .8 + u * .21)) + .20 * ridge(u * .9 - v * .7 + 1.3 + .5 * Math.sin(u * .4)) - .12) + U.rise.value * step3(.6, 8, v) - .19 * step3(.26, .90, -v);
    const d = Math.hypot((mod(u - P.x + LOOP / 2, LOOP) - LOOP / 2) * .72, v - P.y); return lerp(h, -.045, P.z * (1 - step3(.36, .62, d)));
  }

  // ───────── el pesebre: [modelo, x, z, giro, escala]
  const K = .215, BIG = 1.16, crib = new THREE.Group(), SZ = -1.52, SX = .02; root.add(crib); let cast = []; const angel = new THREE.Group();
  function buildCrib() { cast = [['establo', SX, SZ, 0, K * 1.12], ['nino', SX - .005, SZ + .02, -.25, K], ['maria', SX - .135, SZ - .015, -.42, K], ['jose', SX + .150, SZ - .035, Math.PI + .48, K], ['buey', SX - .225, SZ - .165, -.55, K * .84], ['burro', SX + .235, SZ - .160, Math.PI + .60, K * .84],
    ['melchor_adora', SX - .285, SZ + .300, .30, K], ['gaspar_adora', SX - .465, SZ + .150, .12, K], ['baltasar_adora', SX + .300, SZ + .290, Math.PI - .34, K], ['pastor', SX + .500, SZ + .090, Math.PI - .05, K * .96], ['oveja', SX + .400, SZ + .400, Math.PI - .5, K * .84], ['oveja', SX + .535, SZ + .285, Math.PI + .3, K * .80], ['oveja', SX - .020, SZ + .470, .9, K * .70],
    ['camello0', SX - .500, SZ - .330, .18, K], ['camello1', SX - .700, SZ - .080, -.10, K], ['camello2', SX + .640, SZ - .380, Math.PI - .25, K], ['palmera0', SX - .620, SZ - .70, 1, K * 1.35], ['palmera1', SX + .560, SZ - .62, 2, K * 1.4], ['palmera0', SX + .86, SZ - .95, 4, K * 1.2], ['roca2', SX - .88, SZ - .5, 1, .22], ['mata', SX - .43, SZ + .52, 0, .30], ['mata', SX + .19, SZ + .56, 2, .26], ['mata', SX - .62, SZ + .40, 4, .30]].map(([n, x, z, r, s], i) => {
    const g = new THREE.Group(), walk = n.startsWith('camello') && { phase: F(0), phase0: F(i * 1.7), go: F(0) }; g.position.set(SX + (x - SX) * BIG, 0, SZ + (z - SZ) * BIG); g.rotation.y = r; g.scale.setScalar(s * BIG); put(geo[n], walk ? make({ walk }) : n.startsWith('palmera') ? leafy : n === 'mata' ? grassy : plain, 6, g); put(geo[n], walk ? shadow(walk) : still, 5, g); crib.add(g); const head = n.endsWith('_adora') && crowned(n.split('_')[0], g); if (head) { head.position.set(.127, .930, 0); head.rotation.z = -.10; } return { n, g, i, head }; });
    put(geo.angel, plain, 6, angel); crib.add(angel); angel.scale.setScalar(K * 1.02); }

  // ───────── el campamento, sobre la arena y con las mismas medidas que la caravana. on: en que momentos se ve cada cosa
  const camp = new THREE.Group(), FIRE = {}; land.add(camp); let tents = []; const SIESTA = ['campamento14'], AWAKE = ['campamento11', 'campamento16'], DAYTIME = [...AWAKE, ...SIESTA], NIGHT = ['parada'], PI = Math.PI;
  const flames = board(.17, .24, 12, `uniform float time, flame; varying vec2 v; ${NOISE} void main() { vec2 q = vec2(v.x / 0.085, (v.y + 0.12) / 0.24); float w = ns(vec2(q.x * 2.2 + 7.0, q.y * 3.0 - time * 2.6)) + 0.5 * ns(vec2(q.x * 5.0, q.y * 6.0 - time * 4.4)); float h = flame * (0.55 + 0.45 * w); float body = smoothstep(0.55, 0.15, abs(q.x + 0.22 * (w - 0.75) * q.y) + q.y * 0.42 / max(h, 0.05) - 0.10 * w) * step(0.01, flame) * smoothstep(0.0, 0.10, q.y); vec3 c = mix(vec3(1.0, 0.24, 0.03), vec3(1.0, 0.86, 0.42), smoothstep(0.35, 1.0, body * (1.15 - q.y))); gl_FragColor = vec4(c * body, 1.0); }`);
  const zeds = [0, 1, 2].map(i => board(.16, .20, 13, `uniform float time, k; varying vec2 v; void main() { float a = 0.0; for (int i = 0; i < 3; i++) { float t = fract(time * 0.17 + float(i) / 3.0 + k), z = 0.0065 + 0.0085 * t; vec2 q = (v - vec2(-0.03 + 0.07 * t + 0.010 * sin(t * 9.0), -0.085 + 0.16 * t)) / z; float bar = step(abs(abs(q.y) - 0.85), 0.20) * step(abs(q.x), 0.85), dia = step(abs(q.x - q.y * 0.80), 0.27) * step(abs(q.y), 0.95); a = max(a, max(bar, dia) * smoothstep(0.0, 0.2, t) * smoothstep(1.0, 0.65, t)); } gl_FragColor = vec4(vec3(1.0, 0.97, 0.88) * a * 0.95, 1.0); }`, { k: F(i * .37) }));
  function buildCamp() {
    tents = [['tienda', 0, -.56, 0, .205, DAYTIME], ['tienda_verde', -.68, -.86, .2, .19, DAYTIME], ['tienda_azul', .70, -.88, -.2, .19, DAYTIME, true],
      ['camello_echado0', -.50, .00, .12, S, DAYTIME], ['camello_echado1', .54, -.02, PI - .10, S, DAYTIME], ['camello_echado2', .86, -.42, PI - .35, S, DAYTIME], ['pasto', -.245, .03, .3, S, DAYTIME], ['balde', .235, .165, 0, S, DAYTIME],
      ['fogata', -.02, .17, 0, S * .9, DAYTIME], ['melchor_lee', -.215, -.215, -.55, S, AWAKE], ['mapa', -.215, -.215, -.55, S, AWAKE], ['gaspar_da', .225, .015, 0, S, AWAKE], ['baltasar_agua', .26, .30, 0, S, AWAKE], ['baltasar_duerme', .02, -.52, 0, S, SIESTA], ['melchor_duerme', -.115, -.31, 0, S, SIESTA], ['gaspar_duerme', .235, -.33, PI, S, SIESTA], ['regalos', .20, -.25, -1.4, S * .8, AWAKE],
      ['fogata', .00, .02, 0, S * 1.05, NIGHT], ['gaspar_duerme', -.33, .00, .10, S, NIGHT], ['baltasar_duerme', .35, -.02, PI - .10, S, NIGHT], ['melchor_lee', -.10, -.28, -.18, S, NIGHT], ['regalos', .035, -.255, -.18, S, NIGHT], ['camello_echado0', -.52, -.50, .20, S, NIGHT], ['camello_echado1', .52, -.52, PI - .20, S, NIGHT], ['camello_echado2', .02, -.78, .35, S, NIGHT], ['pasto', -.26, -.46, 1, S, NIGHT], ['balde', .27, -.40, 0, S, NIGHT],
    ].map(([n, x, z, ry, k, on, dry], i) => {
      const g = new THREE.Group(), [who, how] = n.split('_'); g.position.set(x, 0, z); g.rotation.y = ry; g.scale.setScalar(k); put(geo[n], plain, 6, g); put(geo[n], still, 5, g); camp.add(g); let head = null, inner = g.children[0];
      if (['lee', 'da', 'agua', 'duerme'].includes(how)) { head = crowned(who, g); if (how === 'lee') head.position.set(.127, .930, 0); else if (how !== 'duerme') head.position.set(.030, 1.375, 0); else { head.position.set(-.42, .235, 0); head.rotation.set(0, ry > 1 ? .45 : -.45, .95); put(geo[who + '_parpados'], plain, 6, head); } }
      if (n === 'mapa') for (const o of g.children) { o.position.set(.345, .505, 0); o.rotation.z = .42; }
      return { n, g, i, on, dry, head, how, inner, who }; });
  }
  // van y vienen entre los dos camellos: [x, z, hacia donde miran al llegar], segundos parados y segundos de caminata
  const ROUTE = { da: { at: [[.225, .015, 0], [-.150, .035, PI]], stay: 7, go: 5.5, from: 0 }, agua: { at: [[.300, .300, .35], [-.250, .270, PI - .7]], stay: 5, go: 7.5, from: 7 } };
  function stroll(o, t) {
    const { at, stay, go, from } = ROUTE[o.how], c = mod(t + from, 2 * (stay + go)), leg = c < stay + go ? 0 : 1, q = c - leg * (stay + go), a = at[leg], b = at[1 - leg], k = clamp((q - stay) / go), dir = Math.atan2(a[1] - b[1], b[0] - a[0]), turn = (x, y, w) => x + (mod(y - x + PI, 2 * PI) - PI) * w, walking = smooth(0, .06, k) * smooth(1, .94, k), f = t * 7.2;
    o.g.position.x = lerp(a[0], b[0], k); o.g.position.z = lerp(a[1], b[1], k); o.g.rotation.y = turn(turn(a[2], dir, smooth(stay - .7, stay + .3, q)), b[2], smooth(stay + go - .5, stay + go, q));
    o.step = .0055 * Math.abs(Math.sin(f)) * walking; o.g.rotation.x = .045 * Math.sin(f) * walking; o.g.rotation.z = -.05 * walking + (1 - walking) * (-.05 + .05 * Math.sin(t * 1.3)); o.head.rotation.set(0, .22 * Math.sin(t * .5) * (1 - .5 * walking), -.10 * (1 - walking));
    if (bits && walking > .5 && o.beat !== Math.floor(f / PI)) say('paso', any(.05, .09), o.g.position.x, any(1.05, 1.25)); o.beat = Math.floor(f / PI);
  }
  // cada momento del viaje se baja solo cuando hace falta
  const PACKS = { pesebre: buildCrib, campamento: async () => { await dye('camello_echado', 'camello_echado'); const b = geo.tienda_azul = geo.tienda_verde.clone(), c = b.attributes.color; for (let j = 0; j < c.count; j++) { const x = c.getX(j), y = c.getY(j), z = c.getZ(j); if (y > x * 1.25 && y > z) c.setXYZ(j, x * 1.25, y * .62, Math.min(1, y * 1.18)); } buildCamp(); } }, got = {};
  const fetchPack = k => got[k] ??= model(k + '.glb').then(unpack).then(PACKS[k]).then(() => { got[k].ready = true; if (dim) lite(true); }).catch(e => { delete got[k]; throw e; });
  let dim = false; const lite = on => { dim = on; root.traverse(o => { if (o.material?.stencilWriteMask === 2) o.layers.set(on ? 31 : 0); }); };

  // ───────── mascara del portal y canto del papel
  const mask = new THREE.Mesh(new THREE.PlaneGeometry(OPEN.w, OPEN.h), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, depthTest: false, stencilWrite: true, stencilRef: 1, stencilFunc: THREE.AlwaysStencilFunc, stencilZPass: THREE.ReplaceStencilOp })); mask.renderOrder = 0; mask.onBeforeRender = () => INV.value.copy(root.matrixWorld).invert(); root.add(mask);
  const W = OPEN.w / 2, HH = OPEN.h / 2, E = -.045, rim = new THREE.BufferGeometry(), P = [], Q = [], paper = { value: new THREE.Color(1, 1, 1) };
  for (const [a, b, s] of [[[-W, -HH], [-W, HH], .55], [[W, HH], [W, -HH], .95], [[-W, HH], [W, HH], .40], [[W, -HH], [-W, -HH], 1]]) { P.push(...a, 0, ...b, 0, ...b, E, ...a, 0, ...b, E, ...a, E); Q.push(s, 1, s, 1, s, 0, s, 1, s, 0, s, 0); }
  rim.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); rim.setAttribute('t', new THREE.Float32BufferAttribute(Q, 2));
  put(rim, new THREE.ShaderMaterial({ ...inside, side: THREE.DoubleSide, uniforms: { light: paper }, vertexShader: 'attribute vec2 t; varying vec2 v; void main() { v = t; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'uniform vec3 light; varying vec2 v; void main() { gl_FragColor = vec4(vec3(0.93, 0.90, 0.84) * mix(vec3(0.75), light, 0.6) * v.x * mix(0.35, 1.0, v.y), 1.0); }' }), 14);

  // ───────── dia y hora
  let day = -1, scene = '', moment = '', asked = 0; const starAt = new THREE.Vector3(), col = (u, k, w) => u.value.setRGB(...[0, 1, 2].map(i => LOOK[k][0][i] * w[0] + LOOK[k][1][i] * w[1] + LOOK[k][2][i] * w[2]), THREE.LinearSRGBColorSpace);
  function setDay(d) {
    const left = daysLeft(d), n = Math.min(9, Math.ceil(left)), k = 1 - Math.min(left, 9) / 9, home = n === 0, st = stage(d), now = st === 'campamento' ? st + told(d.getHours())[0] : st;
    if (n + now !== scene) { scene = n + now; moment = now; day = n; const D = DAYS[n], still_ = resting(); camp.visible = still_; for (const o of tents) o.g.visible = o.on.includes(now) && !(o.dry && D.agua); flames.visible = still_; zeds.forEach(z => { z.visible = false; }); U.amp.value = D.amp; U.green.value = D.verde; U.pool.value.set(1.0, 1.05, D.agua ? 1 : 0); U.wide.value = home ? 1.7 : still_ ? 1.15 : .30; U.rise.value = home ? .50 : .62; U.tracks.value = home || still_ ? 0 : 1; scatter(n); caravan.visible = !home && !still_; (home ? crib : land).add(late); late.scale.setScalar(S * .66); crib.visible = beam.visible = home; pond.visible = !!D.agua; for (const q of Object.values(herd)) for (const o of q) o.visible = !home; }
    // la estrella y Belen crecen a medida que se acercan
    if (home) { starAt.set(SX, 1.0, SZ - .75); star.scale.setScalar(.30); beam.position.set(SX, .30, SZ - .30); beam.scale.set(1.05, 1.36, 1); belen.position.set(-1.15, GROUND + .42, -7.2); belen.scale.setScalar(.34); }
    else { starAt.set(1.25, lerp(2.05, 2.25, k), -9.5); star.scale.setScalar(lerp(.78, 1.35, k)); belen.scale.setScalar(.075 + .37 * Math.pow(k, 1.7)); belen.position.set(lerp(1.10, .62, k), GROUND + lerp(.60, .52, k), lerp(-8.6, -6.6, k)); }
    star.position.copy(starAt); U.starDir.value.copy(starAt).normalize();
  }
  const resting = () => moment.startsWith('campamento') || moment === 'parada';
  async function setSun(alt, date = new Date()) {
    const mine = ++asked, st = stage(date), pack = st === 'pesebre' ? st : st === 'campamento' || st === 'parada' ? 'campamento' : null;
    if (pack && !got[pack]?.ready) { await fetchPack(pack); if (mine !== asked) return; }      // mientras baja se sigue viendo lo anterior
    setDay(date); const d = smooth(3, 22, alt), n = 1 - smooth(-9, 1, alt), w = [n, (1 - d) * (1 - n), d * (1 - n)]; for (const k of ['sun', 'amb', 'top', 'hor']) col(U[k], k, w); paper.value.setRGB(...[0, 1, 2].map(i => LOOK.light[0][i] * w[0] + LOOK.light[1][i] * w[1] + LOOK.light[2][i] * w[2])); U.night.value = n; U.dusk.value = w[1]; early = waiting(date); U.starOn.value = early ? 0 : day === 0 ? 1 : Math.max(n, 1 - smooth(2, 16, alt)); U.glow.value = lerp(.28, 1, n) * U.starOn.value;      // con el sol alto la estrella no se ve
    // de dia el sol viene de adelante y arriba; al atardecer, bajo y de costado; de noche alumbra la estrella
    const el = lerp(lerp(13, 52, smooth(0, 45, alt)), 48, n) * rad, az = lerp(lerp(-72, -38, d), 34, n) * rad; U.L.value.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)).normalize(); U.shade.value = lerp(lerp(.50, .56, d), .40, n); mix();
  }

  const m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), at = new THREE.Vector3(), sc = new THREE.Vector3(), wp = new THREE.Vector3(); let t0 = null;
  // ───────── sonido: viento, cencerros al paso y una melodia de caravana; de noche, grillos; en el pesebre, Noche de paz en cajita de musica
  let bits = null, tracks = null; const any = (a, b) => a + (b - a) * Math.random(), next = { camel: 9, sheep: 5, star: 6, snore: 3 };
  function mix() { if (!tracks) return; const n = U.night.value, home = day === 0; tracks.viento(home ? .10 : lerp(.24, .40, U.amp.value) * lerp(1, .7, n)); tracks.grillos(n * (home ? .06 : .09)); tracks.marcha(home ? 0 : resting() ? .10 : .30); tracks.fuego(moment === 'parada' ? .34 : resting() && moment !== 'campamento14' ? .12 : 0); tracks.nana(home ? .34 : 0); }
  const heard = !sound ? Promise.resolve() : Promise.all([sound.load('fondo.mp3'), sound.load('sonidos.mp3')]).then(([m, s]) => { if (!m) return; tracks = Object.fromEntries(['viento', 'grillos', 'marcha', 'nana', 'fuego'].map(k => [k, sound.loop(m, ...CUE[k])])); bits = s; mix(); }).catch(e => console.error('sonido', e));
  const say = (k, gain, pan = 0, rate = 1) => sound.shot(bits, ...CUE[k], { gain, pan, rate });
  function noises(t) {
    if (t > next.camel) { next.camel = t + any(16, 34); say('camello', any(.12, .20), any(-.5, .5), any(.88, 1.06)); }
    if (t > next.sheep) { next.sheep = t + any(6, 15); if (day === 0 || DAYS[day].n.oveja) say(Math.random() < .5 ? 'oveja1' : 'oveja2', any(.08, .16), any(-.6, .7), any(.92, 1.08)); }
    if ((moment === 'parada' || moment === 'campamento14') && t > next.snore) { next.snore = t + any(3.4, 4.6); say('ronquido', any(.10, .17), any(-.3, .3), any(.85, 1.15)); }
    if (t > next.star) { next.star = t + any(11, 22); if (U.night.value > .4 && !early) say('brillo', any(.07, .12), day ? .4 : 0); }
  }
  function update(t, eye, door = 1) {
    t0 ??= t; const s = t - t0; U.time.value = t; if (bits && door > .3) noises(t); const flick = 1 + .08 * Math.sin(t * 9.1) + .05 * Math.sin(t * 15.7); land.updateMatrix();
    if (day === 0) {
      U.scroll.value = 3.2; follow(s, 3.2); const y = (x, z) => { wp.set(x, 0, z).sub(land.position).applyAxisAngle(up, -TURN); return GROUND + height(wp.x + 3.2, -wp.z); };
      for (const { n, g, i, head } of cast) { if (head) head.rotation.y = (n[0] === 'b' ? .5 : -.5) + .10 * Math.sin(t * .5 + i); g.position.y = y(g.position.x, g.position.z); if (n.includes('_adora') || n === 'maria' || n === 'jose') g.rotation.z = .018 * Math.sin(t * .9 + i); if (n === 'oveja') g.rotation.z = .03 * Math.max(0, Math.sin(t * 1.3 + i * 2)); }
      angel.position.set(SX + .015 * Math.sin(t * .6), y(SX, SZ) + .80 + .012 * Math.sin(t * 1.4), SZ + .16); angel.rotation.y = -Math.PI / 2 + .25 * Math.sin(t * .5);
      U.lamp.value.set(SX, GROUND + .22, SZ + .10); U.lampOn.value = lerp(.55, 2.6, U.night.value) * flick; halo.position.set(SX, GROUND + .115, SZ + .03); halo.scale.setScalar(.85); return;
    }
    const calm = resting(), u = U.scroll.value = calm ? (DAYS[day].agua ? U.pool.value.x - .98 : 2) : s * SPEED; follow(s, u);
    if (calm) {
      let z = 0; const night = moment === 'parada'; for (const o of tents) {
        if (!o.g.visible) continue; if (ROUTE[o.how]) stroll(o, t); const p = o.g.position, h = height(p.x + u, -p.z); p.y = h; const br = Math.sin(t * 1.5 + o.i);
        if (o.how === 'duerme') { o.inner.scale.y = 1 + .035 * br; if (zeds[z]) { const q = zeds[z++]; q.visible = true; wp.set(-.42, .62, 0).applyMatrix4(o.g.matrixWorld); q.position.copy(root.worldToLocal(wp)); } }
        else if (o.how === 'lee') { o.head.rotation.set(0, .16 * Math.sin(t * .6), -.34 + .05 * Math.sin(t * .9)); o.g.rotation.z = .012 * br; } else if (o.n === 'mapa') o.g.rotation.z = .012 * Math.sin(t * 1.5 + o.i - 1);
        else if (ROUTE[o.how]) p.y += o.step; else if (o.n.startsWith('camello')) { o.inner.scale.y = 1 + .010 * Math.sin(t * 1.1 + o.i * 2); o.g.rotation.z = .006 * Math.sin(t * .8 + o.i); }
        else if (o.n === 'fogata') { wp.set(0, .75, 0).applyMatrix4(o.g.matrixWorld); flames.position.copy(root.worldToLocal(wp)); }
      }
      while (z < 3) zeds[z++].visible = false; const f = U.flame.value = night ? 1 : moment === 'campamento14' ? 0 : .55; flames.position.y -= .036; U.lamp.value.copy(flames.position); U.lamp.value.z += .03; U.lampOn.value = f * lerp(.15, 2.6, U.night.value) * flick; halo.position.copy(flames.position); halo.scale.setScalar(night ? 1.1 : .5);
    } else for (const r of rider) {
      const h = height(r.x + u, -r.z), f = s * STEP + r.i * 2.1, beat = Math.floor(f / Math.PI); if (bits && door > .3 && r.beat !== beat) { say('paso', any(.10, .16), r.x * .9, any(.85, 1.15)); say('cencerro' + (r.i % 3 + 1), any(.05, .13), r.x * .9, any(.985, 1.015)); } r.beat = beat; r.walk.phase.value = f; r.g.position.set(r.x, h, r.z); r.g.rotation.z = Math.atan2(height(r.x + u + .1, -r.z) - height(r.x + u - .1, -r.z), .2) * .7;
      r.seat.position.set(-.085 + .012 * Math.sin(f * 2 + .5), 1.330 + .014 * Math.sin(f * 2), .034 * Math.sin(f)); r.head.rotation.y = -.80 + .22 * Math.sin(t * .37 + r.i * 2.2); r.head.rotation.z = .02 * Math.sin(f * 2); r.seat.rotation.set(-.045 * Math.sin(f), 0, .035 * Math.sin(f * 2 + .9));
    }
    if (!calm) { lantern.position.set(.40, .64 + .01 * Math.sin(s * STEP * 2), .24); lantern.updateWorldMatrix(true, false); wp.setFromMatrixPosition(lantern.matrixWorld); root.worldToLocal(wp); U.lamp.value.copy(wp); U.lampOn.value = U.night.value * 1.7 * flick; halo.position.copy(wp); halo.scale.setScalar(.62); }
    pond.position.set(mod(U.pool.value.x - u + LOOP / 2, LOOP) - LOOP / 2, -.026, -U.pool.value.y);
    const count = {}; for (const i of items) {
      const x = mod(i.u - u + LOOP / 2, LOOP) - LOOP / 2; if (calm && Math.abs(x) < 1.15 && i.v < 1.3 && !(i.v < -.24)) continue; const k = count[i.n] = (count[i.n] || 0) + 1, graze = i.kind === 'oveja' ? .12 * Math.max(0, Math.sin(t * .7 + i.u * 9)) : 0; at.set(x, height(x + u, i.v), -i.v); q4.setFromEuler(new THREE.Euler(0, i.r, -graze * .5)); m4.compose(at, q4, sc.setScalar(i.s)); for (const o of herd[i.n]) o.setMatrixAt(k - 1, m4);
    }
    for (const [n, q] of Object.entries(herd)) for (const o of q) { o.count = count[n] || 0; o.instanceMatrix.needsUpdate = true; }
  }
  return { root, setSun, update, heard, light: paper.value, log: journal, opening() { if (bits) sound.shot(bits, ...CUE.puerta, { gain: .9, fx: true }); }, lite };
}
