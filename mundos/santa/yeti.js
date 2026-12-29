// El Yeti: anda por la nieve del fondo, blanco sobre blanco, y casi siempre lo tapan los pinos o la casa. Cada tanto se da cuenta de que lo miran, se queda quieto y espia.
import * as THREE from 'three';
const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); }, lerp = (a, b, t) => a + (b - a) * t;
const hash = (x, y, z) => { const v = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return v - Math.floor(v); };
function noise(x, y, z) { const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), f = [x - X, y - Y, z - Z].map(t => t * t * (3 - 2 * t)); let v = 0; for (let i = 0; i < 8; i++) { const a = i & 1, b = i >> 1 & 1, c = i >> 2; v += hash(X + a, Y + b, Z + c) * (a ? f[0] : 1 - f[0]) * (b ? f[1] : 1 - f[1]) * (c ? f[2] : 1 - f[2]); } return v; }

const FUR = [.95, .97, 1.0], SHADE = [.62, .70, .82], SKIN = [.34, .44, .58], DARK = [.10, .13, .19];
/** Junta bolas deformadas en una sola malla. b: [centro, radios, color, pelo] */
function lump(list) {
  const P = [], N = [], C = [], I = [];
  for (const [c, r, col, fur = 0, tilt = 0] of list) {
    const g = new THREE.SphereGeometry(1, 40, 28), p = g.attributes.position, o = P.length / 3;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i), px = c[0] + x * r[0], py = c[1] + y * r[1], pz = c[2] + z * r[2];
      // mechones: finos a lo ancho y largos a lo alto, que caen
      const n = fur ? noise(px * 34 + 5, py * 9 + c[1], pz * 34) * .65 + noise(px * 70, py * 20, pz * 70 + 9) * .35 : .5, k = 1 + fur * (n - .45) * 2.2, s = clamp((n - .25) * 2);
      p.setXYZ(i, c[0] + x * r[0] * k, c[1] + y * r[1] * (1 + fur * (n - .5)) - fur * n * .05, c[2] + z * r[2] * k); for (let q = 0; q < 3; q++) C.push(fur ? lerp(SHADE[q], col[q], s) : col[q]);
    }
    if (tilt) g.translate(-c[0], -c[1], -c[2]).rotateZ(tilt).translate(...c); g.computeVertexNormals(); P.push(...p.array); N.push(...g.attributes.normal.array); for (const i of g.index.array) I.push(i + o);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); return g;
}

// Paseos, en [x, hacia adentro]: claro de la izquierda, ladera de atras y claro de la derecha. Empiezan y terminan donde algo lo tapa. halt: donde se queda espiando
const WALKS = [{ way: [[-2.7, 2.35], [-1.9, 2.25], [-1.2, 2.35], [-.3, 2.45]], halt: -1.70 }, { way: [[-.6, 5.9], [.3, 6.0], [1.0, 5.95], [2.1, 5.9]], halt: .82 }, { way: [[.4, 2.45], [1.2, 2.3], [1.8, 2.15], [2.7, 2.15]], halt: 1.74 }];
const TALL = .165, PACE = .075, REST = 6, GAP = 5;
/** ground: malla del terreno lejano. U: luz de la hora. */
export function createYeti({ ground, U, inside, root }) {
  // altura de la nieve a lo largo de cada paseo: promedio de los puntos del terreno que quedan cerca
  const n = 48, g = ground.attributes.position, walks = WALKS.map(({ way, halt }) => { const c = new THREE.CatmullRomCurve3(way.map(([x, y]) => new THREE.Vector3(x, 0, -y))), at = c.getSpacedPoints(n), long = c.getLength(), k = at.reduce((b, p, i) => Math.abs(p.x - halt) < Math.abs(at[b].x - halt) ? i : b, 0); return { at, long, halt: k / n * long, last: long / PACE + REST, H: new Float32Array(n + 1), W: new Float32Array(n + 1) }; });
  for (let i = 0; i < g.count; i++) { const x = g.getX(i), z = g.getZ(i); if (Math.abs(x) > 2.9 || z > -1.9 || z < -7.2) continue; for (const { at, H, W } of walks) for (let j = 0; j <= n; j++) { const d = (x - at[j].x) ** 2 + (z - at[j].z) ** 2; if (d < .03) { const w = 1 / (d + .0004) ** 2; H[j] += w * g.getY(i); W[j] += w; } } }
  for (const { at, H, W } of walks) for (let j = 0; j <= n; j++) at[j].y = W[j] ? H[j] / W[j] : j ? at[j - 1].y : -.4;
  const spot = (w, d, v) => { const q = clamp(d / w.long) * n, i = Math.min(n - 1, Math.floor(q)); return v.lerpVectors(w.at[i], w.at[i + 1], q - i); }, here = new THREE.Vector3(), next = new THREE.Vector3();

  const mat = new THREE.ShaderMaterial({ ...inside, uniforms: { light: U.light, haze: U.haze, dark: U.dark }, vertexShader: 'attribute vec3 color; varying vec3 c, n; void main() { c = color; n = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform vec3 light, haze; uniform float dark; varying vec3 c, n; void main() { vec3 q = normalize(n); float l = 0.70 + 0.20 * q.y + 0.16 * dot(q, vec3(-0.62, 0.35, 0.70)); gl_FragColor = vec4(mix(c * light * l * mix(vec3(1.0), vec3(2.7, 2.6, 2.2), dark), haze, 0.16 * (1.0 - 0.6 * dark)), 1.0); }' });
  const part = (list, at, parent) => { const o = new THREE.Group(), m = new THREE.Mesh(lump(list), mat); m.frustumCulled = false; m.renderOrder = 4; o.position.set(...at); o.add(m); parent.add(o); return o; };
  const body = new THREE.Group(), sway = new THREE.Group(); body.add(sway); root.add(body);
  part([[[0, .50, 0], [.185, .235, .150], FUR, .16], [[0, .66, .005], [.215, .150, .155], FUR, .18]], [0, 0, 0], sway);
  const head = part([[[0, .075, 0], [.105, .130, .100], FUR, .16], [[0, .060, .075], [.070, .078, .040], SKIN], [[0, .098, .100], [.070, .020, .026], FUR, .10], [[0, .035, .108], [.040, .024, .020], DARK], [[0, .066, .117], [.018, .013, .012], DARK]], [0, .765, .045], sway);
  const arms = [-1, 1].map(s => part([[[s * .035, -.13, 0], [.066, .185, .070], FUR, .20, s * .14], [[s * .062, -.33, .012], [.056, .125, .060], FUR, .20], [[s * .066, -.445, .020], [.040, .052, .036], SKIN]], [s * .185, .715, 0], sway));
  const legs = [-1, 1].map(s => part([[[0, -.10, 0], [.094, .200, .098], FUR, .20], [[0, -.275, .035], [.068, .036, .104], SKIN]], [s * .092, .300, 0], body));
  const eyes = new THREE.ShaderMaterial({ ...inside, uniforms: { dark: U.dark }, vertexShader: 'void main() { gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'uniform float dark; void main() { gl_FragColor = vec4(mix(vec3(0.05, 0.06, 0.09), vec3(1.0, 0.86, 0.42), dark), 1.0); }' });
  for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(.0135, 10, 8), eyes); e.position.set(s * .030, .078, .112); e.renderOrder = 4; head.add(e); }

  const gait = { dir: 1.5 }, turn = (a, b, k) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * k;
  let since = -1, k = 1, back = 0; const turns = [0, 0, 0];
  return function update(t, eye) {
    // al terminar un paseo elige el proximo segun desde donde lo miran: de frente solo se ve la ladera, y cada claro solo desde el costado contrario
    if (t < since || t - since > walks[k].last + GAP) { const side = eye.x / Math.max(.01, eye.z), first = since < 0; since = t; k = first || k !== 1 || Math.abs(side) < .22 ? 1 : side > 0 ? 0 : 2; back = (turns[k]++) % 2; }
    const tall = TALL * (k === 1 ? 1.3 : 1), s = Math.min(t - since, walks[k].last), w = walks[k], stop = back ? w.long - w.halt : w.halt, a = s - stop / PACE, still = smooth(0, .7, a) * smooth(REST, REST - .9, a), d = Math.min(w.long, PACE * (s - clamp(a, 0, REST))), road = q => back ? w.long - q : q;
    spot(w, road(d), here); spot(w, road(Math.min(w.long, d + .05)), next); if (d < w.long - .06) gait.dir = Math.atan2(next.x - here.x, next.z - here.z);
    const { x, y, z } = here, step = d / (tall * .19), go = 1 - still, sw = Math.sin(step) * go, ahead = gait.dir, look = Math.atan2(eye.x - x, eye.z - z);
    const face = turn(ahead, look, still * .45); body.scale.setScalar(tall); body.position.set(x, y - tall * .055 + tall * .018 * Math.abs(Math.cos(step)) * go, z); body.rotation.y = face;
    legs[0].rotation.x = sw * .62; legs[1].rotation.x = -sw * .62; arms[0].rotation.x = -sw * .60 - .06; arms[1].rotation.x = sw * .60 - .06; for (const [i, a] of arms.entries()) a.rotation.z = (i ? 1 : -1) * .10;
    sway.rotation.set(.11 * go + .02, 0, Math.sin(step) * .055 * go); sway.position.y = still * -.012 * (1 + Math.sin(t * 2.2));
    head.rotation.set(-.08 * go, Math.atan2(Math.sin(look - face), Math.cos(look - face)) * still, still * .16 * Math.sin(t * 1.1));
  };
}
