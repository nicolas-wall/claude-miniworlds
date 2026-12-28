// Mundo "El taller de Santa", version Coca-Cola: en el Polo Norte se fabrican patitos con gorro navidenio. Unidades de imagen (ancho del target = 1), en el sistema del anchor de MindAR: x derecha, y arriba, -z hacia adentro del papel.
// La luz fija viene horneada en texturas (dia / tarde / noche). Lo que se mueve (patos, camion, Santa y los duendes) toma la luz de sondas horneadas a lo largo de su recorrido.
// De dia Santa vuela en el trineo. Antes de dormir baja a saludar, sale humo de la chimenea y los renos estan en el establo. De noche el taller cierra: todo frena y se apaga, no queda nadie y solo se oye el viento.
import * as THREE from 'three';

const OPEN = { w: 1 - 2 * 58 / 1600, h: 1.25 - 2 * 58 / 1600 }, HOR = -.64, DOME = 16, STATES = ['noche', 'tarde', 'dia'], EXPO = [3.5, 1, .85];
const PI = Math.PI, rad = PI / 180, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); }, lerp = (a, b, t) => a + (b - a) * t, mod = (a, b) => ((a % b) + b) % b;
const dir = (az, el) => new THREE.Vector3(Math.sin(az * rad) * Math.cos(el * rad), Math.sin(el * rad), -Math.cos(az * rad) * Math.cos(el * rad));
const M4 = THREE.Matrix4, V3 = THREE.Vector3;

// ───────── medidas, las mismas que en tools/santa/build.py (ahi z es arriba e y es hacia adentro: aca se pasan a x, z, -y)
const HK = .33, HX = -.09, S = HK / .46, RD = -.46, FRONT = .15, TOP = .80, Z1 = -.01, Z2 = -.36, STEP = .16, SC = [.30, .85], SR = .30;
const HALL = new M4().makeScale(HK, HK, HK).setPosition(HX, -.39 + .62 * HK, -(.62 - .15 * HK));      // de la escala del galpon a la del mundo
const h2w = (x, y, z) => new V3(x, z, -y).applyMatrix4(HALL);
/** recorrido de la linea: u = pasos desde el molde -> [x, y, z, rumbo] */
function path(u) {
  if (u <= 5) return [-.5 + STEP * u, 1.15, Z1, 0];
  if (u <= 7) { const t = (u - 5) / 2, a = PI / 2 - PI * t; return [SC[0] + SR * Math.cos(a), SC[1] + SR * Math.sin(a), lerp(Z1, Z2, smooth(0, 1, t) * .6 + t * .4), a - PI / 2]; }
  let d = (u - 7) * STEP; if (d <= .28) return [.30 - d, .55, Z2, -PI];
  d -= .28; const L = .16 * PI / 2; if (d <= L) { const a = PI / 2 + d / .16; return [.02 + .16 * Math.cos(a), .39 + .16 * Math.sin(a), Z2, a + PI / 2 - 2 * PI]; }
  return [-.14, .39 - (d - L), Z2, -PI / 2];
}
const RY = .36, STOP = HX - .14 * HK + .0385, TRIP = 1.6;      // la calle cruza de lado a lado: entran por la izquierda, cargan en STOP y salen por la derecha
const f1 = 1.15 + .01 - .135, REST = { mold: [-.5, 1.15, Z1 + .105], stamp: [-.02, 1.15, Z1 + .145], gear_a: [-.565, f1 - .024, -.28], gear_b: [-.565 + .1255, f1 - .024, -.255], wheel: [-.700, 1.03, .06], fan: [-.98 + .034, .72, .42] };
const ROBOT = [.29, .84], RZ = -.20, L1 = .21, L2 = .20, HATS = [-.03, .80, -.30], HAT = [.0165, .0785, .12], TIP = .0335;      // HAT: como va puesto; TIP: a que altura del gorro agarra la mano
const LAMPS = [[-.24, .55, .50], [.40, .55, .50], [.10, 1.45, .56]];
const CLOCK = [.70, TOP + .17, FRONT - .0395];
// vuelta del trineo: pasa por delante de la casa de izquierda a derecha y vuelve por el fondo
const LOOP = 30, loopAt = a => new V3(.05 + 1.0 * Math.sin(a), .550 + .11 * Math.sin(a) + .15 * (1 - Math.cos(a)), -(1.60 - .86 * Math.cos(a)));

// ritmo: cada paso sale un pato; cada 8 pasos van 6 patos y 2 huecos, y en los huecos se va el camion lleno y llega el vacio
const BEAT = 2.1, MOVE = .42, BATCH = 8, FULL = 6, LAST = 14, SWAP0 = 5.62;
const ease = f => smooth(0, MOVE, f), seat = i => mod(i + LAST, BATCH), has = i => seat(i) < FULL;

// Solo se dibuja a traves del portal (stencil = 1)
const inside = { stencilWrite: true, stencilRef: 1, stencilFunc: THREE.EqualStencilFunc, stencilFail: THREE.KeepStencilOp, stencilZFail: THREE.KeepStencilOp, stencilZPass: THREE.KeepStencilOp };
const LOOK = { light: [[.120, .170, .300], [1.00, .800, .640], [1.00, 1.00, 1.00]], haze: [[.060, .105, .220], [.950, .800, .720], [.800, .870, .940]] };      // [noche, tarde, dia]
const TONE = 'vec3 tone(vec3 x) { x = max(x, vec3(0.0)); return pow(clamp(x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0), vec3(0.4545)); }';
// Tramos de sonidos.mp3: [inicio, duracion] en segundos. Los escribe tools/santa/sonidos.py
const CUE = /*cues*/{"motor": [0.2, 8.2], "viento": [8.7, 20.7], "musica": [21.2, 44.24], "prensa": [0.2, 1.43], "vapor": [1.8, 0.73], "sello": [2.7, 0.78], "casco": [3.65, 0.78], "pato": [4.6, 0.865], "camion": [5.635, 5.03], "silbato": [10.835, 3.33], "puerta": [14.335, 4.93]}/*fin*/;

export async function create({ gltf, texture, sound }) {
  const root = new THREE.Group(), geo = {}; let luz;
  gltf.scene.updateMatrixWorld(true);
  gltf.scene.traverse(o => { if (o.userData.luz) luz = JSON.parse(o.userData.luz); if (o.isMesh) { const n = o.name.replace(/[._]\d+$/, ''); geo[n] = o.geometry; if (!REST[n] && !/^(r_|duck|hat|truck|twheel|santa|elf|reno|rodolfo|sleigh|car_rotor)/.test(n)) o.geometry.applyMatrix4(o.matrixWorld); } });

  const cache = {}, loadState = s => cache[s] ??= Promise.all(['terreno', 'edificio', 'entorno', 'cielo'].map(k => texture(`${k}_${s}.${k === 'cielo' ? 'jpg' : 'webp'}`))).then(([A, B, C, sky]) => { for (const t of [A, B, C]) { t.flipY = false; t.anisotropy = 4; } return { A, B, C, sky }; });
  const [palette, sprig] = await Promise.all([texture('paleta.png'), texture('rama.webp')]); sprig.flipY = false; sprig.anisotropy = 4; palette.flipY = false; palette.generateMipmaps = false; palette.minFilter = palette.magFilter = THREE.NearestFilter;

  const U = { time: { value: 0 }, xmas: { value: 0 }, k: { value: 0 }, vA: { value: new V3(0, 1, 0) }, out: { value: 0 }, power: { value: 0 }, lamps: { value: 0 }, dark: { value: 0 }, balls: { value: 0 }, sunDir: { value: dir(-10, 5) }, sunCol: { value: new THREE.Color() }, sunOn: { value: 1 }, moonDir: { value: dir(-10, 9) }, moonOn: { value: 0 }, light: { value: new THREE.Color() }, haze: { value: new THREE.Color() } };
  const pair = () => ({ a: { value: null }, b: { value: null } }), mapsA = pair(), mapsB = pair(), mapsC = pair(), mapsS = pair();
  const put = (g, m, order, parent = root) => { const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = order; parent.add(o); return o; };

  // ───────── lo que sale del papel: aparece recien con la puerta abierta, y crece desde el papel
  const OUT = 'if (uOut < 0.001) discard;';

  // ───────── solidos con luz horneada
  const solid = (maps, { out = 0, haze = 0, leaves = 0 } = {}) => new THREE.ShaderMaterial({
    ...(out ? {} : inside), side: THREE.DoubleSide, defines: { ...(leaves && { LEAVES: 1 }), ...(out && { OUT: 1 }) },
    // las agujas se suavizan con el antialias; el alfa del lienzo no se toca, porque atras esta la camara
    ...(leaves && !out && { alphaToCoverage: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.ZeroFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor }),
    uniforms: { mapA: maps.a, mapB: maps.b, k: U.k, vA: U.vA, time: U.time, pal: { value: palette }, sprig: { value: sprig }, haze: U.haze, hz: { value: haze }, uOut: U.out },
    vertexShader: `uniform float time, uOut; uniform vec3 vA; varying vec2 vUv; varying vec4 vC; varying float vD;
      #ifdef LEAVES
      uniform sampler2D pal;
      #ifndef USE_UV1
      attribute vec2 uv1;
      #endif
      vec3 lit(float y) { vec3 q = texture2D(pal, vec2(uv1.x, y)).rgb; return q * q * 2.0; }
      #endif
      void main() { vec3 p = position; vUv = uv;
      #ifdef LEAVES
        vC = vec4(lit(0.1667) * vA.x + lit(0.5) * vA.y + lit(0.8333) * vA.z, step(uv1.y, 0.5));
        float w = smoothstep(-0.44, -0.10, p.y); p.x += sin(time * 1.7 + p.x * 9.0 + p.y * 14.0) * 0.0022 * w; p.z += cos(time * 1.3 + p.x * 11.0) * 0.0014 * w;
      #endif
      #ifdef OUT
        p.z *= uOut;
      #endif
        vec4 q = modelMatrix * vec4(p, 1.0); vD = -p.z; gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0); }`,
    fragmentShader: `uniform sampler2D mapA, mapB, sprig; uniform float k, hz, uOut; uniform vec3 haze; varying vec2 vUv; varying vec4 vC; varying float vD; ${TONE}
      void main() { float al = 1.0;
      #ifdef OUT
        ${OUT}
      #endif
      #ifdef LEAVES
        vec4 t = texture2D(sprig, vUv); vec2 dx = dFdx(vUv) * 1024.0, dy = dFdy(vUv) * 1024.0; float a = t.a * (1.0 + 0.25 * max(0.0, 0.5 * log2(max(dot(dx, dx), dot(dy, dy))))), solid = step(0.5, vC.a);
        #ifdef OUT
        if (a < 0.45 && solid < 0.5) discard;
        #else
        al = mix(clamp((a - 0.45) / max(fwidth(a), 0.001) + 0.5, 0.0, 1.0), 1.0, solid); if (al < 0.02) discard;
        #endif
        vec3 c = tone(vC.rgb * mix(pow(t.rgb, vec3(2.2)), vec3(1.0), solid));
      #else
        vec3 c = mix(texture2D(mapA, vUv).rgb, texture2D(mapB, vUv).rgb, k);
      #endif
        gl_FragColor = vec4(mix(c, haze, hz * smoothstep(1.6, 8.0, vD)), al); }`,
  });
  const mA = solid(mapsA, { haze: .42 }), mB = solid(mapsB), mC = solid(mapsC, { haze: .35 }), mV = solid(mapsS, { leaves: 1, haze: .35 });
  for (const k of ['near', 'far', 'cut']) put(geo[k], mA, 4); put(geo.static, mB, 3); for (const k of ['shell', 'site']) put(geo[k], mC, 3); put(geo.veg, mV, 5);
  const { createYeti } = await import(new URL('yeti.js' + new URL(import.meta.url).search, import.meta.url)), yeti = createYeti({ ground: geo.far, U, inside, root });
  const outside = [put(geo.slab, solid(mapsA, { out: 1 }), 4), put(geo.deco_out, solid(mapsC, { out: 1 }), 5), put(geo.veg_out, solid(mapsS, { out: 1, leaves: 1 }), 5)];

  // ───────── cielo, con el sol y la luna dibujados en el mismo shader
  put(new THREE.SphereGeometry(DOME, 64, 24, 0, PI * 2, 0, PI / 2 + .06).translate(0, HOR, 0), new THREE.ShaderMaterial({
    ...inside, side: THREE.DoubleSide, depthWrite: false, depthTest: false, uniforms: { mapA: mapsS.a, mapB: mapsS.b, k: U.k, sunDir: U.sunDir, sunCol: U.sunCol, sunOn: U.sunOn, moonDir: U.moonDir, moonOn: U.moonOn, dark: U.dark, time: U.time },
    vertexShader: 'varying vec3 vP; void main() { vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform sampler2D mapA, mapB; uniform float k, sunOn, moonOn, dark, time; uniform vec3 sunDir, moonDir, sunCol; varying vec3 vP;
      float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
      float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
      void main() { vec3 d = normalize(vP - vec3(0.0, ${HOR.toFixed(3)}, 0.0)); float az = degrees(atan(d.x, -d.z)), el = degrees(asin(clamp(d.y, -1.0, 1.0)));
        vec2 uv = vec2((az + 100.0) / 200.0, (el + 4.0) / 64.0); vec3 c = mix(texture2D(mapA, uv).rgb, texture2D(mapB, uv).rgb, k) * mix(1.0, 0.42, dark);
        if (dark > 0.0) { vec2 g = vec2(az, el) / 2.3, id = floor(g); float q = h(id + 3.7); vec2 at = 0.2 + 0.6 * vec2(h(id + 11.0), h(id + 23.0)); float st = length((fract(g) - at) * 2.3) / (0.10 + 0.17 * h(id + 5.0) * h(id + 5.0)); c += vec3(0.85, 0.92, 1.0) * step(0.60, q) * exp(-st * st) * (0.70 + 0.30 * sin(time * (0.8 + 2.0 * q) + q * 60.0)) * dark; }
        float s = degrees(acos(clamp(dot(d, sunDir), -1.0, 1.0))); c += sunCol * (exp(-s * 0.55) * 0.55 + exp(-s * 0.13) * 0.16) * sunOn; c = min(c, vec3(1.0)); c = max(c, mix(sunCol, vec3(1.0, 1.0, 0.92), 0.80) * smoothstep(1.25, 1.05, s) * sunOn);
        float m = degrees(acos(clamp(dot(d, moonDir), -1.0, 1.0))); vec2 q = vec2(az - degrees(atan(moonDir.x, -moonDir.z)), el - degrees(asin(moonDir.y)));
        c += vec3(0.42, 0.55, 0.80) * (exp(-m * 0.60) * 0.38 + exp(-m * 0.14) * 0.08) * moonOn;
        float mar = smoothstep(0.42, 0.66, n(q * 1.7 + 4.0) * 0.7 + n(q * 4.1) * 0.3); c = mix(c, vec3(0.98, 0.97, 0.90) * (1.0 - 0.20 * mar - 0.10 * m * m), smoothstep(1.12, 1.0, m) * moonOn);
        gl_FragColor = vec4(c, 1.0); }` }), 1);

  // ───────── maquinas con luz horneada que se mueven
  const hall = new THREE.Group(); hall.applyMatrix4(HALL); root.add(hall); const mv = {};
  for (const n of Object.keys(REST)) { const [x, y, z] = REST[n]; mv[n] = put(geo[n], mB, 3, hall); mv[n].position.set(x, z, -y); }
  const arm = { yaw: new THREE.Group(), a: new THREE.Group(), b: new THREE.Group(), hand: new THREE.Group() }; arm.yaw.position.set(ROBOT[0], RZ, -ROBOT[1]); hall.add(arm.yaw); arm.yaw.add(arm.a, arm.b, arm.hand); put(geo.r_yaw, mB, 3, arm.yaw); put(geo.r_arm, mB, 3, arm.a); put(geo.r_fore, mB, 3, arm.b); put(geo.r_hand, mB, 3, arm.hand);
  /** lleva la punta de la mano a (x, y, z), en la escala del galpon */
  function reach(x, y, z) {
    const dx = x - ROBOT[0], dy = y - ROBOT[1], r = Math.hypot(dx, dy), h = z + .050 - RZ, d = Math.min(Math.hypot(r, h), L1 + L2 - .001), a = Math.atan2(h, r) + Math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)), ex = L1 * Math.cos(a), ey = L1 * Math.sin(a), b = Math.atan2(h - ey, r - ex);
    arm.yaw.rotation.y = Math.atan2(dy, dx); arm.a.rotation.z = a; arm.b.position.set(ex, ey, 0); arm.b.rotation.z = b; arm.hand.position.set(ex + L2 * Math.cos(b), ey + L2 * Math.sin(b), 0);
  }

  // ───────── lo que lleva luz de sondas: patos, cascos y camiones. Cada sonda es luz ~ a + b.n, por canal
  const probe = { line: null, road: null, folk: null }, blend = new Float32Array(12);
  const setProbes = w => { const n = luz.pu.length, mix = STATES.map((s, i) => [luz[s], w[i] * EXPO[i]]), out = luz.dia.map((_, j) => { const v = new Float32Array(12); for (const [L, q] of mix) if (q) for (let r = 0; r < 4; r++) for (let c = 0; c < 3; c++) v[c * 4 + r] += L[j][r][c] * q; return v; }); probe.line = out.slice(0, n); probe.road = out.slice(n, n + luz.nr); probe.folk = out.slice(n + luz.nr); };
  const mixProbe = (list, x) => { const n = list.length, i = clamp(Math.floor(x), 0, n - 2), a = list[i], b = list[i + 1], f = clamp(x - i); for (let k = 0; k < 12; k++) blend[k] = a[k] + (b[k] - a[k]) * f; return blend; };
  const lineLight = u => { const p = luz.pu; let i = 0; while (i < p.length - 2 && u > p[i + 1]) i++; return mixProbe(probe.line, i + clamp((u - p[i]) / (p[i + 1] - p[i]))); }, roadLight = x => mixProbe(probe.road, (x + 1) / 2 * (luz.nr - 1));
  /** warp: deformacion propia del modelo (galope); free: tambien se dibuja fuera del papel */
  const swarm = (g, max, color, order, { warp = '', free = false } = {}) => {
    const ig = new THREE.InstancedBufferGeometry().copy(g); const at = n => { const a = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4).setUsage(THREE.DynamicDrawUsage); ig.setAttribute(n, a); return a; }, A = ['m0', 'm1', 'm2', 'lr', 'lg', 'lb', 'ex'].map(at); ig.instanceCount = 0;
    const mesh = put(ig, new THREE.ShaderMaterial({ ...(free ? {} : inside), uniforms: { time: U.time },
      vertexShader: `uniform float time; attribute vec4 m0, m1, m2, lr, lg, lb, ex; ${/color|tinte/.test(color) ? 'attribute vec3 color;' : ''} varying vec3 vC, vN, vL; varying vec4 R, G, B; void main() { vec4 p = vec4(position, 1.0); ${warp} vec3 w = vec3(dot(m0, p), dot(m1, p), dot(m2, p)); vN = normalize(vec3(dot(m0.xyz, normal), dot(m1.xyz, normal), dot(m2.xyz, normal))); ${color} R = lr; G = lg; B = lb; vec4 q = modelViewMatrix * vec4(w, 1.0); vL = normalize((inverse(modelViewMatrix) * vec4(0.0, 0.0, 0.0, 1.0)).xyz - w); gl_Position = projectionMatrix * q; }`,
      fragmentShader: `varying vec3 vC, vN, vL; varying vec4 R, G, B; ${TONE}
        void main() { vec3 n = normalize(vN); if (!gl_FrontFacing) n = -n; vec4 h = vec4(1.0, n); vec3 e = max(vec3(dot(R, h), dot(G, h), dot(B, h)), vec3(0.0)); vec4 up = vec4(1.0, reflect(-normalize(vL), n)); vec3 r = max(vec3(dot(R, up), dot(G, up), dot(B, up)), vec3(0.0)); float f = 0.035 + 0.30 * pow(1.0 - max(dot(n, normalize(vL)), 0.0), 4.0);
          gl_FragColor = vec4(tone(vC * e + r * f), 1.0); }` }), order); let n = 0;
    return { mesh, begin() { n = 0; }, add(m, L, e0 = 0, e1 = 0) { if (n >= max) return; const e = m.elements, o = n * 4; for (let r = 0; r < 3; r++) { const a = A[r].array; a[o] = e[r]; a[o + 1] = e[4 + r]; a[o + 2] = e[8 + r]; a[o + 3] = e[12 + r]; const l = A[3 + r].array; for (let k = 0; k < 4; k++) l[o + k] = L[r * 4 + k]; } A[6].array[o] = e0; A[6].array[o + 1] = e1; n++; }, end() { ig.instanceCount = n; for (const a of A) a.needsUpdate = true; } };
  };
  const flat = g => { const q = g.index ? g.toNonIndexed() : g; q.computeVertexNormals(); return q; };
  geo.duck.computeVertexNormals(); geo.hat.computeVertexNormals(); const beltG = belts();
  const ducks = swarm(geo.duck, 36, 'vec3 plain = vec3(0.88, 0.50, 0.014), full = mix(mix(plain, vec3(0.86, 0.15, 0.005), smoothstep(0.35, 0.65, color.g)), vec3(0.008), smoothstep(0.35, 0.65, color.b)); vC = mix(plain, full, ex.x);', 6);
  const hats = swarm(geo.hat, 36, 'vC = color;', 6);
  const TINT = 'vC = color;', kind = (k, n, o) => { geo[k].computeVertexNormals(); return swarm(geo[k], n, TINT, 6, o); };
  const folk = [['santa', 1], ['elf', 4]].map(([k, n]) => [kind(k, n), kind(k + '_arm', n)]), RUN = 'float leg = smoothstep(0.52, 0.10, p.y), ph = ex.x + step(0.0, p.x) * 2.4 + step(0.0, p.z) * 0.7; p.x += sin(ph) * 0.13 * leg; p.y += max(0.0, cos(ph)) * 0.06 * leg;';
  const rider = [kind('santa_sentado', 1), kind('santa_sentado_arm', 1)], deer = kind('reno', 5, { warp: RUN }), lead = kind('rodolfo', 1, { warp: RUN }), rest = kind('reno_quieto', 3), sky = kind('sleigh', 1), parked = swarm(geo.sleigh, 1, TINT, 6, { free: true });
  // calesita: los seis caballos suben y bajan, uno si y otro no
  const wheelR = .135, rotor = kind('car_rotor', 1, { warp: `float cr = length(p.xz) / ${wheelR}; if (cr > 0.34 && cr < 0.90 && p.y > 0.033 && p.y < 0.185) p.y += 0.0085 * sin(time * 2.0 + 3.14159 * floor((atan(-p.z, p.x) - 0.3) / 1.0472 + 0.5));` });
  const spin = new THREE.Group(); spin.position.set(...luz.cal); root.add(spin); const toM = a => new M4().fromArray(a), HOMEM = toM(luz.trineo), HERD = luz.renos.map(toM), SEAT = toM(luz.asiento), ARM = Object.fromEntries(Object.entries(luz.hombro).map(([k, [y, z]]) => [k, [0, z, -y]]));
  // recorrido del trineo, por largo de cuerda para que los renos vayan siempre a la misma distancia
  const ringP = Array.from({ length: 241 }, (_, i) => loopAt(i / 240 * 2 * PI)), ringL = [0]; for (let i = 1; i <= 240; i++) ringL.push(ringL[i - 1] + ringP[i].distanceTo(ringP[i - 1])); const RL = ringL[240];
  const along = (d, v) => { d = mod(d, RL); let a = 0, b = 240; while (b - a > 1) { const c = (a + b) >> 1; if (ringL[c] <= d) a = c; else b = c; } return v.lerpVectors(ringP[a], ringP[b], (d - ringL[a]) / (ringL[b] - ringL[a])); };
  const e0 = new V3(), e1 = new V3(), ex = new V3(), ey = new V3(), ez = new V3(), UP = new V3(0, 1, 0);
  /** matriz de algo que va por el recorrido: side = corrimiento al costado, k = escala, lean = inclinacion en la curva */
  const ride = (d, side, k, bob, m) => { along(d - .02, e0); along(d + .02, e1); ex.subVectors(e1, e0).normalize(); ez.crossVectors(ex, UP).normalize(); ey.crossVectors(ez, ex).applyAxisAngle(ex, .16); ez.crossVectors(ex, ey); along(d, e0).addScaledVector(ez, side); e0.y += bob; return m.makeBasis(ex, ey, ez).scale(e1.set(k, k, k)).setPosition(e0); };
  // riendas: dos cintas finitas del trineo a cada reno
  const reinG = new THREE.BufferGeometry(), reinP = new THREE.Float32BufferAttribute(new Float32Array(48), 3).setUsage(THREE.DynamicDrawUsage); reinG.setAttribute('position', reinP); reinG.setIndex([0, 1].flatMap(s => [0, 1, 2].flatMap(i => { const o = s * 8 + i * 2; return [o, o + 1, o + 2, o + 1, o + 3, o + 2]; })));
  const reins = put(reinG, new THREE.MeshBasicMaterial({ ...inside, side: THREE.DoubleSide, color: 0xb8842c }), 6);
  const trucks = swarm(flat(geo.truck), 2, 'vC = color;', 6), wheels = swarm(flat(geo.twheel), 8, 'vC = color;', 6);

  // cinta: goma con marcas que avanzan junto con los patos
  function belts() {
    const P = [], T = [], I = []; for (const [a, b, n] of [[-.5, 4.999, 30], [7, 14.05, 66]]) { const o = P.length / 3; for (let i = 0; i <= n; i++) { const u = lerp(a, b, i / n), [x, y, z, r] = path(u); for (const s of [-1, 1]) { P.push(x - Math.sin(r) * s * .056, z + .0006, -(y + Math.cos(r) * s * .056)); T.push(u, s); } if (i < n) I.push(o + i * 2, o + i * 2 + 1, o + i * 2 + 2, o + i * 2 + 1, o + i * 2 + 3, o + i * 2 + 2); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('t', new THREE.Float32BufferAttribute(T, 2)); g.setAttribute('lum', new THREE.Float32BufferAttribute(new Float32Array(P.length), 3)); g.setIndex(I); return g;
  }
  const beltU = { value: 0 }; put(beltG, new THREE.ShaderMaterial({ ...inside, side: THREE.DoubleSide, uniforms: { off: beltU }, vertexShader: 'attribute vec2 t; attribute vec3 lum; varying vec2 v; varying vec3 l; void main() { v = t; l = lum; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform float off; varying vec2 v; varying vec3 l; ${TONE} void main() { float q = abs(fract((v.x - off) * 4.0) - 0.5), w = clamp(fwidth(v.x) * 4.0, 0.0, 0.5), m = smoothstep(0.10 + w, 0.10, q) * (1.0 - w * 1.6); float e = smoothstep(1.0, 0.82, abs(v.y)); gl_FragColor = vec4(tone(l * mix(0.030, 0.105, m) * (0.55 + 0.45 * e)), 1.0); }` }), 4, hall);
  const lightBelts = () => { const t = beltG.attributes.t, l = beltG.attributes.lum; for (let i = 0; i < t.count; i++) { const L = lineLight(t.getX(i)); l.setXYZ(i, L[0] + L[2], L[4] + L[6], L[8] + L[10]); } l.needsUpdate = true; };

  // sombras de contacto
  const shade = max => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, -1, 1, 0, -1, -1, 0, 1, 1, 0, 1], 3)); g.setIndex([0, 2, 1, 1, 2, 3]); const a = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4), b = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); g.setAttribute('at', a); g.setAttribute('q', b); let n = 0;
    const mesh = put(g, new THREE.ShaderMaterial({ ...inside, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, vertexShader: 'attribute vec4 at, q; varying vec2 v; varying float k; void main() { v = position.xz; float c = cos(at.w), s = sin(at.w); vec2 p = position.xz * q.xy; k = q.z; gl_Position = projectionMatrix * modelViewMatrix * vec4(at.xyz + vec3(c * p.x + s * p.y, 0.0, -s * p.x + c * p.y), 1.0); }', fragmentShader: 'varying vec2 v; varying float k; void main() { vec2 d = v * v; gl_FragColor = vec4(0.0, 0.0, 0.0, k * smoothstep(1.0, 0.15, d.x * d.x + d.y * d.y)); }' }), 5.5);
    return { mesh, begin() { n = 0; }, add(x, y, z, r, sx, sy, k) { if (n >= max) return; a.setXYZW(n, x, y, z, r); b.setXYZW(n++, sx, sy, k, 0); }, end() { g.instanceCount = n; a.needsUpdate = b.needsUpdate = true; } }; };
  const spots = shade(26), under = shade(2);

  // ───────── bolitas de plastico que caen detras de la mirilla del molde
  const eyeAt = [-.5 - .055, f1 - .0048, .325], glass = put(new THREE.CircleGeometry(.0445, 28), new THREE.ShaderMaterial({ ...inside, uniforms: { t: U.balls, light: { value: new THREE.Color() }, on: U.power }, vertexShader: 'varying vec2 v; void main() { v = position.xy / 0.0445; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform float t, on; uniform vec3 light; varying vec2 v; ${TONE} float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
      void main() { vec3 c = vec3(0.035, 0.022, 0.012) + vec3(0.30, 0.09, 0.01) * on * smoothstep(1.3, -0.8, v.y); for (int i = 0; i < 2; i++) { float s = i == 0 ? 3.2 : 2.3; vec2 p = v * s; float col = floor(p.x + 9.0); p.y += t * (2.2 + h(vec2(col, float(i))) * 1.6) + h(vec2(col, 3.0 + float(i))) * 9.0; vec2 id = floor(p), f = fract(p) - 0.5; float k = step(0.35, h(id + float(i) * 7.0)); float d = length(f - vec2((h(id + 1.7) - 0.5) * 0.4, 0.0)); c = mix(c, vec3(0.95, 0.52, 0.02) * (0.55 + 0.9 * smoothstep(0.35, 0.0, length(f + vec2(0.1, -0.12)))), k * smoothstep(0.32, 0.26, d)); }
        c *= 1.0 - 0.6 * smoothstep(0.7, 1.0, length(v)); gl_FragColor = vec4(tone(c * light + vec3(0.05) * light * smoothstep(0.10, 0.0, abs(v.x * 0.7 + v.y * 0.7 - 0.45)) * step(length(v), 0.85)), 1.0); }` }), 4, hall); glass.position.set(eyeAt[0], eyeAt[2], -eyeAt[1]);

  // ───────── agujas del reloj de la fachada: hora real (o la elegida)
  const handM = new THREE.MeshBasicMaterial({ ...inside, color: 0x0a0a0c }), hands = [[.0105, .056], [.0070, .082]].map(([w, l]) => { const h = put(new THREE.PlaneGeometry(w, l).translate(0, l * .40, 0), handM, 4, hall); h.position.set(CLOCK[0], CLOCK[1] - .02, -CLOCK[2]); return h; });

  // ───────── humo, vapor y halos de las lamparas
  const sprites = (list, frag, extra, vert = '', parent = root) => {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, -1, 1, 0, 1, 1, 0], 3)); g.setIndex([0, 1, 2, 1, 3, 2]); g.instanceCount = list.length; g.setAttribute('at', new THREE.InstancedBufferAttribute(new Float32Array(list.flatMap(l => l.at)), 3)); g.setAttribute('q', new THREE.InstancedBufferAttribute(new Float32Array(list.flatMap(l => l.q)), 4));
    return put(g, new THREE.ShaderMaterial({ ...inside, transparent: true, depthWrite: false, ...extra, uniforms: { ...U, ...extra?.uniforms },
      vertexShader: `attribute vec3 at; attribute vec4 q; uniform float time, puff, power, xmas, smoke; varying vec2 vU; varying vec4 vQ; varying float vL; void main() { vU = position.xy; vQ = q; vec3 p = at; float s = q.x, pull = 0.0; vL = 0.0; ${vert} vec4 m = modelViewMatrix * vec4(p, 1.0); m.xyz -= normalize(m.xyz) * pull * length(modelViewMatrix[0].xyz); m.xy += position.xy * s * length(modelViewMatrix[0].xyz); gl_Position = projectionMatrix * m; }`, fragmentShader: frag }), 15, parent);
  };
  const smoke = { value: 0 }, puff = { value: 0 };
  const smokeP = Array.from({ length: 34 }, (_, i) => ({ at: [luz.humo[0], luz.humo[1] - .004, luz.humo[2]], q: [.011, i / 34, (i * .618) % 1, 0] }));
  const chimneys = sprites(smokeP, `uniform vec3 light; uniform float smoke, time; varying vec2 vU; varying vec4 vQ; varying float vL; float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); } float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
    void main() { vec2 p = vU * 1.7 + vQ.z * 37.0 + vec2(0.0, -time * 0.10); float f = n(p) * 0.55 + n(p * 2.3) * 0.30 + n(p * 4.9) * 0.15, e = clamp(1.0 - length(vU) + (f - 0.52) * 1.5 * smoothstep(1.0, 0.7, length(vU)), 0.0, 1.0); float a = e * e * smoothstep(0.0, 0.05, vL) * pow(1.0 - vL, 1.25) * 0.72 * smoke; if (a < 0.004) discard; gl_FragColor = vec4(light * mix(0.62, 0.92, smoothstep(-0.7, 0.8, vU.y + (f - 0.5) * 1.4)), a); }`, { uniforms: { smoke } },
    'vL = fract(q.y + time * 0.042); p += vec3(0.27 * pow(vL, 1.6) + 0.016 * vL * sin(vL * 9.0 + q.z * 6.0 + time * 0.3), 0.40 * vL, 0.0); s += 0.066 * pow(vL, 0.8);');
  sprites(Array.from({ length: 9 }, (_, i) => ({ at: h2w(-.5 + (i % 3 - 1) * .05, 1.07, Z1 + .03).toArray(), q: [.0072, i / 9, (i * .618) % 1, (i % 3 - 1)] })), 'uniform vec3 light; varying vec2 vU; varying vec4 vQ; varying float vL; void main() { float a = exp(-dot(vU, vU) * 3.0) * smoothstep(0.0, 0.12, vL) * pow(1.0 - vL, 1.5) * 0.42; if (a < 0.004) discard; gl_FragColor = vec4(light * 0.93, a); }', { uniforms: { puff } }, 'vL = clamp(puff * (1.0 + 0.35 * q.z) - 0.10 * q.z, 0.0, 1.0); p += vec3(q.w * 0.039 * vL, 0.039 * vL * vL, 0.032 * vL); s += vL * 0.019;');
  sprites([...LAMPS.map(([x, y, z]) => ({ at: h2w(x, y, z - .01).toArray(), q: [.068, .85, .74, .40] })), ...luz.postes.map(at => ({ at, q: [.055, .80, .72, .40] })), { at: luz.farol, q: [.045, .80, .72, .40] }], 'uniform float lamps; varying vec2 vU; varying vec4 vQ; void main() { float d = length(vU); float a = (exp(-d * d * 26.0) * 0.9 + pow(max(1.0 - d, 0.0), 3.0) * 0.38) * lamps * vQ.y; gl_FragColor = vec4(vec3(1.0, vQ.z, vQ.w) * a, 0.0); }', { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor });

  // lucecitas de navidad: cada una titila a su ritmo
  const GLOW = 'uniform float xmas; varying vec2 vU; varying vec4 vQ; varying float vL; void main() { float d = length(vU); vec3 c = vQ.y < 0.5 ? vec3(1.0, 0.16, 0.10) : vQ.y < 1.5 ? vec3(0.20, 1.0, 0.30) : vQ.y < 2.5 ? vec3(1.0, 0.68, 0.18) : vQ.y < 3.5 ? vec3(0.25, 0.50, 1.0) : vec3(1.0, 0.80, 0.42); float a = xmas * vL; gl_FragColor = vec4(c * pow(max(1.0 - d, 0.0), 2.2) * a + vec3(0.7) * exp(-d * d * 40.0) * a, 0.0); }', ADD = { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor };
  const BLINK = 'vL = q.y > 4.5 ? 0.55 + 0.45 * sin(time * 3.0 + q.z * 6.2832) : q.y > 3.5 ? 0.85 + 0.15 * sin(time * 2.0) : 0.35 + 0.65 * smoothstep(-0.3, 0.5, sin(time * (1.6 + q.z) + q.z * 40.0 + q.w * 3.14)); pull = 0.012;', SIZE = [.0130, .0130, .0130, .0130, .070, .0115];
  sprites(luz.xmas.map(([x, y, z, c], i) => ({ at: [x, y, z], q: [SIZE[c], c, c === 5 ? (i % 11) / 11 : (i * .618) % 1, i % 2] })), GLOW, ADD, BLINK);
  sprites(luz.focos.map((at, i) => ({ at, q: [.0125, 5, (i % 8) / 8, 0] })), GLOW, ADD, BLINK, spin);

  // brillo de la botella: refleja el cielo y dos ventanales de luz
  const prof = [[0, .100], [.012, .114], [.035, .119], [.10, .117], [.16, .119], [.23, .133], [.31, .152], [.39, .166], [.46, .170], [.54, .169], [.60, .159], [.665, .136], [.73, .109], [.79, .089], [.845, .080], [.875, .080], [.90, .092], [.935, .087]], gloss = new THREE.LatheGeometry(new THREE.CatmullRomCurve3(prof.map(([h, w]) => new V3(w * .4 + .0008, h * .4, 0))).getPoints(56).map(p => new THREE.Vector2(p.x, p.y)), 48).translate(...luz.botella);
  put(gloss, new THREE.ShaderMaterial({ ...inside, transparent: true, depthWrite: false, ...ADD, uniforms: { haze: U.haze, light: U.light }, vertexShader: 'varying vec3 n, v; void main() { n = normal; v = (inverse(modelViewMatrix) * vec4(0.0, 0.0, 0.0, 1.0)).xyz - position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform vec3 haze, light; varying vec3 n, v; void main() { vec3 N = normalize(n), V = normalize(v), r = reflect(-V, N); float f = 0.05 + 0.75 * pow(1.0 - max(dot(N, V), 0.0), 3.5), az = atan(r.x, r.z); float w = smoothstep(0.16, 0.10, abs(az + 0.95)) * smoothstep(0.75, 0.45, abs(r.y - 0.10)) * 0.42 + smoothstep(0.10, 0.05, abs(az - 1.15)) * smoothstep(0.7, 0.4, abs(r.y)) * 0.20;
      gl_FragColor = vec4(haze * f * smoothstep(-0.6, 0.4, r.y) * 0.55 + light * w, 0.0); }` }), 7);
  // nieve: cae adelante del taller y a lo lejos, nunca adentro
  const rnd = i => { const v = Math.sin(i * 127.1) * 43758.5453; return v - Math.floor(v); }, snow = sprites(Array.from({ length: 230 }, (_, i) => { const far = i > 150; return { at: [(rnd(i) - .5) * (far ? 4.4 : 1.7), rnd(i + 500), far ? -1.8 - rnd(i + 900) * 2 : -.03 - rnd(i + 900) * .50], q: [(far ? .0085 : .0034) * (.7 + .7 * rnd(i + 300)), far ? 2.4 : 1.5, rnd(i + 700), .028 + .03 * rnd(i + 200)] }; }), 'uniform vec3 light; varying vec2 vU; varying vec4 vQ; void main() { float a = smoothstep(1.0, 0.25, length(vU)) * 0.88; gl_FragColor = vec4(mix(light, vec3(1.0), 0.35), a); }', {},
    'float fall = fract(p.y - time * q.w / q.y * 1.6); p.y = -0.46 + fall * q.y; p.x += 0.030 * sin(time * 0.7 + q.z * 40.0) + 0.012 * sin(time * 1.9 + q.z * 90.0);');

  // ───────── mascara del portal y canto del papel
  const mask = new THREE.Mesh(new THREE.PlaneGeometry(OPEN.w, OPEN.h), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, depthTest: false, stencilWrite: true, stencilRef: 1, stencilFunc: THREE.AlwaysStencilFunc, stencilZPass: THREE.ReplaceStencilOp })); mask.renderOrder = 0; root.add(mask);
  const W = OPEN.w / 2, H = OPEN.h / 2, D = -.045, rim = new THREE.BufferGeometry(), P = [], T = [];
  for (const [a, b, s] of [[[-W, -H], [-W, H], .55], [[W, H], [W, -H], .95], [[-W, H], [W, H], .40]]) { P.push(...a, 0, ...b, 0, ...b, D, ...a, 0, ...b, D, ...a, D); T.push(s, 1, s, 1, s, 0, s, 1, s, 0, s, 0); }
  rim.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); rim.setAttribute('t', new THREE.Float32BufferAttribute(T, 2));
  put(rim, new THREE.ShaderMaterial({ ...inside, side: THREE.DoubleSide, uniforms: { light: U.light }, vertexShader: 'attribute vec2 t; varying vec2 v; void main() { v = t; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'uniform vec3 light; varying vec2 v; void main() { gl_FragColor = vec4(vec3(0.93, 0.90, 0.84) * mix(vec3(0.75), light, 0.6) * v.x * mix(0.35, 1.0, v.y), 1.0); }' }), 6);

  // ───────── hora
  let want = 0, open = null, up = false, air = null, clock = null, glow = 0, twinkle = 0;
  /** alt = altura del sol en grados (negativa de noche); when = la hora que marca el reloj. Devuelve una promesa que termina cuando la luz ya esta puesta. */
  async function setSun(alt, when = new Date()) {
    clock = when.getHours() * 60 + when.getMinutes(); const id = ++want, [lo, hi, k] = alt >= 4 ? ['tarde', 'dia', smooth(4, 20, alt)] : ['noche', 'tarde', smooth(-10, 0, alt)];
    const need = k <= .004 ? [lo, lo] : k >= .996 ? [hi, hi] : [lo, hi], [a, b] = await Promise.all(need.map(loadState)); if (id !== want) return;
    mapsA.a.value = a.A; mapsA.b.value = b.A; mapsB.a.value = a.B; mapsB.b.value = b.B; mapsC.a.value = a.C; mapsC.b.value = b.C; mapsS.a.value = a.sky; mapsS.b.value = b.sky; U.k.value = k;
    const w = [0, 0, 0]; w[STATES.indexOf(lo)] += 1 - k; w[STATES.indexOf(hi)] += k; for (const q of ['light', 'haze']) U[q].value.setRGB(...[0, 1, 2].map(i => LOOK[q][0][i] * w[0] + LOOK[q][1][i] * w[1] + LOOK[q][2][i] * w[2])); U.vA.value.set(w[2], w[1], w[0]); U.dark.value = w[0];
    setProbes(w); lightBelts(); const L = lineLight(0); glass.material.uniforms.light.value.setRGB(L[0] * 1.6, L[4] * 1.6, L[8] * 1.6); handM.color.setRGB(.04, .04, .045); glow = w[1] + .22 * w[2]; twinkle = w[1] + .55 * w[2] + .8 * w[0];
    const el = alt > 0 ? 14.5 * (1 - Math.exp(-alt * .62 / 14.5)) : Math.max(alt * .62, -4); U.sunDir.value.copy(dir(-10.2, el)); U.sunOn.value = smooth(-5, -.5, alt); U.sunCol.value.setRGB(1, lerp(.50, .93, smooth(0, 24, alt)), lerp(.16, .78, smooth(0, 30, alt)));
    U.moonDir.value.copy(dir(-10.2, lerp(4, 15.5, smooth(-5, -28, alt)))); U.moonOn.value = smooth(-5, -12, alt);
    const was = open; open = alt > -4; up = alt > 11; if (was === null) { U.power.value = open ? 1 : 0; air = up ? 1 : 0; } else if (was !== open && bits) sound.shot(bits, ...CUE.silbato, { gain: .28, pan: -.3 });      // silbato de entrada y de salida
  }

  // ───────── sonido: motor y golpes mientras trabaja; de noche solo viento
  let bits = null, motor = null, wind = null, music = null; const done = {};
  const heard = !sound ? Promise.resolve() : Promise.all([sound.load('fondo.mp3'), sound.load('sonidos.mp3')]).then(([m, s]) => { if (m) { motor = sound.loop(m, ...CUE.motor); wind = sound.loop(m, ...CUE.viento); music = sound.loop(m, ...CUE.musica); bits = s; } }).catch(e => console.error('sonido', e));
  const once = (name, step, f, at, play) => { if (f >= at && f < at + .3 && done[name] !== step) { done[name] = step; if (bits && U.power.value > .5) play(); } };

  // ───────── un cuadro
  let T0 = 5 * BATCH + 3.9, TT = T0, last = null; const m1 = new M4(), m2 = new M4(), hatOn = new M4().makeRotationZ(HAT[2]).setPosition(HAT[0], HAT[1], 0), q3 = new V3(), rot = new M4();
  const place = (x, y, z, r) => m1.makeRotationY(r).setPosition(x, z, -y);
  const slot = j => [-.0385 + (j % 3 - 1) * .040, (Math.floor(j / 3) - .5) * .044, .040], turn = (i, j) => Math.sin(i * 12.9 + j * 4.1) * .5;
  function update(t, eye, door = 1) {
    const dt = last === null ? 0 : Math.min(.1, t - last); last = t; U.time.value = t; yeti(t, eye); U.out.value = door > .97 ? Math.min(1, U.out.value + dt * 1.6 * (1.15 - U.out.value)) : 0; for (const o of outside) o.visible = U.out.value > .001;
    // corriente: al cerrar, todo frena de a poco
    U.power.value = clamp(U.power.value + (open ? dt / 1.6 : -dt / 2.6)); const pw = smooth(0, 1, U.power.value); smoke.value += (pw * (up ? 0 : 1) - smoke.value) * Math.min(1, dt * .45 + (dt ? 0 : 1)); chimneys.visible = smoke.value > .01; air = clamp((air ?? 0) + (up ? dt : -dt) / 1.8); const flying = smooth(.5, 1, air), home = 1 - smooth(0, .5, air); for (const g of [...rider, deer, lead, rest, sky, parked, rotor]) g.begin();
    // si justo se estaban cambiando los camiones, terminan de estacionar aunque la linea ya este parada
    const inSwap = mod(T0, BATCH) > SWAP0; T0 += dt / BEAT * pw; TT = !open && inSwap ? Math.max(T0, Math.min(Math.ceil(T0 / BATCH - 1e-6) * BATCH - .001, TT + dt / BEAT)) : Math.max(T0, mod(TT, BATCH) > SWAP0 && TT - T0 < BATCH ? TT : T0);
    const n = Math.floor(T0), f = T0 - n, s = ease(f); beltU.value = n + s; U.balls.value += dt * pw; U.lamps.value = glow * pw; U.xmas.value = twinkle * pw;
    // molde y sello
    const press = has(n + 1) ? smooth(MOVE + .06, MOVE + .20, f) * (1 - smooth(.84, .97, f)) : 0, st = has(n - 3) ? smooth(MOVE + .05, MOVE + .15, f) * (1 - smooth(MOVE + .22, MOVE + .36, f)) : 0;
    mv.mold.position.y = REST.mold[2] - .103 * press; mv.stamp.position.y = REST.stamp[2] - .050 * st; puff.value = f > .84 && has(n + 1) ? (f - .84) / .16 * .25 : has(n) && f < .5 ? .25 + f * 1.5 : 1;
    const g = (T0 - .06 * Math.sin(T0 * 2 * PI)) * 1.5; mv.gear_a.rotation.z = -g; mv.gear_b.rotation.z = g * 22 / 13 + .12; mv.wheel.rotation.z = -T0 * .9; mv.fan.rotation.x = U.balls.value * 9;
    // brazo: agarra un casco de la pila y se lo pone al pato de la estacion 8
    const work = has(n - 8), [dx, dy, , dr] = path(8), hx = dx + HAT[0] * Math.cos(dr), hy = dy + HAT[0] * Math.sin(dr), pick = HATS[2] + .032 + TIP, drop = Z2 + HAT[1] + TIP, go = work ? smooth(.12, .56, f) * (1 - smooth(.74, 1, f)) : 0, dip = 1 - Math.min(1, Math.abs(go - .5) * 2), down = work ? smooth(.58, .68, f) * (1 - smooth(.72, .80, f)) : 0, low = work ? smooth(.0, .06, f) * (1 - smooth(.07, .14, f)) : 0;
    const ax = lerp(HATS[0], hx, go), ay = lerp(HATS[1], hy, go), az = lerp(pick, drop, go) + .075 * smooth(0, 1, dip) + .030 * (go > .5 ? 1 - down : 1 - low); reach(ax, ay, az); const held = work && f > .065 && f < .70;

    ducks.begin(); hats.begin(); trucks.begin(); wheels.begin(); spots.begin(); under.begin();
    const duck = (m, L, painted, hat) => { m2.multiplyMatrices(HALL, m); ducks.add(m2, L, painted); if (hat) { m2.multiply(hatOn); hats.add(m2, L); } };
    // camiones: mientras uno lleno acelera hacia la derecha, el vacio llega frenando por la izquierda
    const c = Math.floor(TT / BATCH), sw = clamp((mod(TT, BATCH) - SWAP0) / (BATCH - SWAP0)), out = clamp(sw / .8), inn = clamp((sw - .2) / .8), cars = [{ x: STOP + TRIP * out * out, load: true }, { x: STOP - TRIP * (1 - inn) * (1 - inn), load: false }];
    if (sw <= 0) cars.pop(); else if (sw >= .999) cars.shift();
    for (const k of cars) {
      const L = roadLight(k.x), sway = k.x === STOP ? 0 : Math.sin(k.x * 90) * .0007; k.m = new M4().makeTranslation(k.x, RD + sway, -RY); trucks.add(k.m, L); under.add(k.x, RD + .0016, -RY, 0, .128, .072, .55);
      for (const wx of [-.066, .074]) for (const sy of [-1, 1]) { const roll = -k.x / .0155; rot.makeRotationZ(sy > 0 ? -roll : roll); if (sy > 0) rot.premultiply(m1.makeRotationY(PI)); rot.setPosition(wx, .0155, -sy * .046); m2.multiplyMatrices(k.m, rot); wheels.add(m2, L); }
      if (k.load) for (let q = 0; q < FULL; q++) {
        const age = T0 - (c * BATCH + q); if (sw <= 0 && age < .5) continue; const lift = sw <= 0 && age < .72 ? Math.sin((age - .5) / .22 * PI) * .006 : 0, [lx, ly, lz] = slot(q);
        m1.makeRotationY(turn(q, 1)).scale(q3.set(HK, HK, HK)).setPosition(lx, lz + lift, -ly); m2.multiplyMatrices(k.m, m1); ducks.add(m2, L, 1); m2.multiply(hatOn); hats.add(m2, L);
      }
    }
    // Santa y los duendes: saludan y trabajan; cuando el taller cierra se van a dormir. Santa baja del trineo recien al atardecer
    const here = smooth(.05, .45, U.power.value); for (const g of folk) for (const h of g) h.begin();
    luz.gente.forEach(([x, y, z, r], i) => {
      const santa = i === 0, sz = here * (santa ? home : 1); if (sz < .01) return; const [body, hand] = folk[santa ? 0 : 1], busy = !santa && i !== 3, hop = busy ? 0 : Math.abs(Math.sin(t * (santa ? 2.1 : 3.4) + i)) * (santa ? .0016 : .0060), wave = busy ? 2.25 + .45 * Math.sin(t * 4.6 + i * 2) : (Math.sin(t * .55 + i * 2.2) > -.25 ? .38 + .30 * Math.sin(t * 7) : 1.2 + .06 * Math.sin(t * 2)), L = probe.folk[i];
      m1.makeRotationY(r + .10 * Math.sin(t * (busy ? 1.9 : 1.1) + i * 1.7)).multiply(rot.makeRotationX(.035 * Math.sin(t * 2.1 + i))).scale(q3.set(sz, sz, sz)).setPosition(x, z + hop, -y); body.add(m1, L);
      m2.makeRotationX(wave).setPosition(...ARM[santa ? 'santa' : 'elf']); m2.premultiply(m1); hand.add(m2, L); spots.add(x, z + .0015, -y, 0, (santa ? .052 : .034) * sz, (santa ? .044 : .028) * sz, .50);
    });
    for (const g of folk) for (const h of g) h.end();
    // trineo volando: adelante va Rodolfo; Santa saluda
    reins.visible = flying > .01;
    if (flying > .01) {
      const L = probe.folk[10], d0 = t / LOOP * RL + RL * .93, K = .155 * flying, bob = .004 * Math.sin(t * 1.9); ride(d0, 0, K, bob, m1); sky.add(m1, L); const SM = m1.clone(); m2.multiplyMatrices(m1, SEAT); rider[0].add(m2, L); m1.makeRotationX(.35 + .30 * Math.sin(t * 6)).setPosition(...ARM.santa); rider[1].add(m2.multiply(m1), L);
      const rein = (s, i) => { const o = (s * 8 + i * 2) * 3, a = reinP.array; for (let j = 0; j < 2; j++) { a[o + j * 3] = q3.x; a[o + j * 3 + 1] = q3.y + j * .0022; a[o + j * 3 + 2] = q3.z; } };
      for (let s = 0; s < 2; s++) { const sg = s ? 1 : -1; q3.set(.5, .5, sg * .12).applyMatrix4(SM); rein(s, 0); for (let i = 0; i < 3; i++) { ride(d0 + (.140 + i * .108 + (s ? 0 : .030)) * flying, sg * .034 * flying, .092 * flying, .0045 * Math.sin(t * 5.2 + i * 1.7 + s), m2); (i === 2 && s ? lead : deer).add(m2, L, t * 7.5 + i * 1.9 + s * 1.1); q3.set(.10, .66, -sg * .22).applyMatrix4(m2); rein(s, i + 1); } }
      reinP.needsUpdate = true;
    }
    // y estacionado, con los renos en el establo
    if (home > .01) { if (U.out.value > .001) { m2.makeScale(1, 1, U.out.value).multiply(HOMEM).scale(q3.set(home, home, home)); parked.add(m2, probe.folk[5]); } HERD.forEach((m, i) => { m2.copy(m).scale(q3.set(home, home * (1 + .008 * Math.sin(t * 1.6 + i * 2)), home)).multiply(rot.makeRotationY(.06 * Math.sin(t * .5 + i * 2.1))); rest.add(m2, probe.folk[6 + i]); }); }
    // calesita
    const turnC = U.balls.value * .42; spin.rotation.y = turnC; m1.makeRotationY(turnC).setPosition(spin.position); rotor.add(m1, probe.folk[9]);
    for (const g of [...rider, deer, lead, rest, sky, parked, rotor]) g.end();
    // patos en la linea. i = numero de pato; nace bajo el molde en el paso i
    for (let i = n - LAST - 1; i <= n + 1; i++) {
      if (!has(i)) continue; const a = T0 - i, step = Math.floor(a);
      if (a < 0) { if (a > -(1 - MOVE - .20)) { place(-.5, 1.15, Z1, 0); duck(m1, lineLight(0), 0, false); } continue; }
      if (a >= LAST + 1) continue;
      let u; if (step < 5) u = step < 1 ? s : step + s; else if (a < 7) u = 5 + 2 * Math.pow(clamp((a - 5) / (1 + MOVE)), 1.35); else u = step + s; if (step >= 4 && a < 5) u = 4 + s;
      if (u > LAST) {      // salta de la cinta a la caja del camion
        const g0 = clamp(f / .5), A = path(14.05), B = cars[0], q = seat(i), [lx, ly, lz] = slot(q); if (f >= .5) continue; q3.set(lx, lz, -ly).applyMatrix4(B.m); const S = h2w(A[0], A[1], A[2]), y = S.y + .045 * g0 - (.045 + S.y - q3.y) * g0 * g0;
        m2.makeRotationY(lerp(A[3], turn(q, 1), g0)).multiply(rot.makeRotationZ(-Math.sin(g0 * PI) * .5)).scale(new V3(HK, HK, HK)).setPosition(lerp(S.x, q3.x, g0), y, lerp(S.z, q3.z, g0)); const L = lineLight(14); ducks.add(m2, L, 1); m2.multiply(hatOn); hats.add(m2, L); continue;
      }
      const [x, y, z, r] = path(u), painted = a > 3 + MOVE + .17 ? 1 : 0, wob = f < MOVE && step !== 5 && step !== 6 ? Math.sin(f / MOVE * PI * 3) * .035 * pw : 0; place(x, y, z, r); m1.multiply(rot.makeRotationZ(wob - (u > 5 && u < 7 ? .20 : 0))); duck(m1, lineLight(u), painted, a >= 8.70);
      q3.copy(h2w(x, y, z + .0022)); if (u < 5 || u > 7) spots.add(q3.x, q3.y, q3.z, r, .050 * HK, .040 * HK, .55);
    }
    // pila de cascos y el que lleva la mano
    for (let i = 0; i < 5; i++) { if (i === 4 && work && f > .065 && f < .95) continue; m2.multiplyMatrices(HALL, m1.makeTranslation(HATS[0], HATS[2] - .008 + i * .0100, -HATS[1])); hats.add(m2, lineLight(8)); }
    if (held) { m2.multiplyMatrices(HALL, m1.makeRotationY(dr * go).setPosition(ax, az - TIP, -ay)); hats.add(m2, lineLight(8)); }
    for (const o of [ducks, hats, trucks, wheels, spots, under]) o.end();

    if (clock !== null) { hands[0].rotation.z = -clock / 720 * 2 * PI; hands[1].rotation.z = -clock / 60 * 2 * PI; }
    if (motor) {
      motor(.34 * pw); music(.30 * pw); wind(.16 + .34 * (1 - pw));
      once('molde', n, f, MOVE + .16, () => has(n + 1) && sound.shot(bits, ...CUE.prensa, { gain: .50, pan: -.35 })); once('vapor', n, f, .86, () => has(n + 1) && sound.shot(bits, ...CUE.vapor, { gain: .20, pan: -.35 }));
      once('sello', n, f, MOVE + .13, () => has(n - 3) && sound.shot(bits, ...CUE.sello, { gain: .34 })); once('casco', n, f, .68, () => has(n - 8) && sound.shot(bits, ...CUE.casco, { gain: .30, pan: .1 }));
      once('pato', n, f, .44, () => has(n - LAST) && sound.shot(bits, ...CUE.pato, { gain: .34, rate: .94 + .05 * seat(n - LAST) })); if (sw > .01 && sw < .5 && done.camion !== c) { done.camion = c; sound.shot(bits, ...CUE.camion, { gain: .34, pan: .2 }); }
    }
  }
  return { root, setSun, update, heard, light: U.light.value, opening() { U.out.value = 0; if (bits) sound.shot(bits, ...CUE.puerta, { gain: .9, fx: true }); }, lite(on) { for (const o of [snow, spots.mesh, under.mesh]) o.visible = !on; } };
}
