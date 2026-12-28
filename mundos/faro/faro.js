// Mundo "El faro". Todo esta en unidades de imagen (ancho del target = 1), en el sistema del anchor de MindAR:
// x derecha, y arriba, -z hacia adentro del papel. La luz viene horneada en texturas (dia / tarde / noche) y se mezcla segun la hora.
import * as THREE from 'three';

const SEA = -0.64, DOME = 16, LAMP = new THREE.Vector3(0.285, 0.470, -1.50);
const OPEN = { w: 1 - 2 * 58 / 1600, h: 1.25 - 2 * 58 / 1600 };      // hueco del portal: deja a la vista el marco impreso
const STATES = ['noche', 'tarde', 'dia'];
const rad = Math.PI / 180, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); }, lerp = (a, b, t) => a + (b - a) * t;
const dir = (az, el) => new THREE.Vector3(Math.sin(az * rad) * Math.cos(el * rad), Math.sin(el * rad), -Math.cos(az * rad) * Math.cos(el * rad));

// Solo se dibuja a traves del portal (stencil = 1)
const inside = { stencilWrite: true, stencilRef: 1, stencilFunc: THREE.EqualStencilFunc, stencilFail: THREE.KeepStencilOp, stencilZFail: THREE.KeepStencilOp, stencilZPass: THREE.KeepStencilOp };

// Color de cada momento [noche, tarde, dia], en valores de pantalla
const LOOK = {
  deep:  [[.018, .050, .100], [.085, .150, .185], [.020, .215, .290]],
  foam:  [[.300, .400, .560], [1.00, .840, .720], [.960, .990, 1.00]],
  light: [[.200, .270, .420], [1.00, .800, .640], [1.00, 1.00, 1.00]],
  haze:  [[.130, .190, .310], [.960, .740, .600], [.800, .870, .920]],
};

// Tramos de sonidos.mp3: [inicio, duracion] en segundos
const CUE = { gaviota: [[.2, 3.91], [4.31, 2.93], [7.44, 2.42]], sirena: [10.06, 5.85], campana: [16.11, 5.25], puerta: [21.56, 4.95] };

export async function create({ gltf, texture, sound }) {
  const root = new THREE.Group(), geo = {};
  gltf.scene.updateMatrixWorld(true);
  gltf.scene.traverse(o => { if (o.isMesh) { const n = o.name.replace(/[._]\d+$/, ''); geo[n] = o.geometry; if (n !== 'boat') o.geometry.applyMatrix4(o.matrixWorld); else geo.boatAt = o.matrixWorld.clone(); } });

  // ───────── texturas por estado, bajo demanda
  const cache = {};
  const loadState = s => cache[s] ??= Promise.all(['terreno', 'objetos', 'cielo'].map(k => texture(`${k}_${s}.jpg`))).then(([A, B, sky]) => {
    for (const t of [A, B]) { t.flipY = false; t.anisotropy = 4; }
    sky.wrapS = sky.wrapT = THREE.ClampToEdgeWrapping; return { A, B, sky };
  });
  const [shore, palette] = await Promise.all([texture('costa.png'), texture('paleta.png')]); shore.flipY = palette.flipY = false; palette.generateMipmaps = false; palette.minFilter = palette.magFilter = THREE.NearestFilter;

  const U = {
    time: { value: 0 }, k: { value: 0 }, vA: { value: new THREE.Vector3(0, 1, 0) }, eye: { value: new THREE.Vector3(0, 0, 2.3) },
    sunDir: { value: dir(-8.5, 5) }, sunCol: { value: new THREE.Color() }, sunOn: { value: 1 }, moonDir: { value: dir(-10, 9) }, moonOn: { value: 0 }, night: { value: 0 }, flash: { value: 0 }, out: { value: 1 }, beam: { value: new THREE.Vector2(1, 0) },
    deep: { value: new THREE.Color() }, foam: { value: new THREE.Color() }, light: { value: new THREE.Color() }, haze: { value: new THREE.Color() },
  };
  const mapsA = { a: { value: null }, b: { value: null } }, mapsB = { a: { value: null }, b: { value: null } }, maps0 = { a: { value: null }, b: { value: null } };

  // ───────── solidos con luz horneada
  const solid = (maps, { mirror = 0, haze = 0, colors = false, local = { value: new THREE.Matrix4() } } = {}) => new THREE.ShaderMaterial({
    ...inside, side: colors ? THREE.DoubleSide : THREE.FrontSide, defines: { ...(colors && { COLORS: 1 }), ...(mirror && { MIRROR: 1 }) },
    uniforms: { mapA: maps.a, mapB: maps.b, k: U.k, vA: U.vA, time: U.time, local, pal: { value: palette }, haze: U.haze, hz: { value: haze } },
    vertexShader: `uniform mat4 local; uniform float time; uniform vec3 vA; varying vec2 vUv; varying vec3 vC; varying float vY;
      #ifdef COLORS
      uniform sampler2D pal;
      #endif
      void main() { vec4 p = local * vec4(position, 1.0); vY = p.y;
      #ifdef COLORS
        vC = texture2D(pal, vec2(uv.x, 0.1667)).rgb * vA.x + texture2D(pal, vec2(uv.x, 0.5)).rgb * vA.y + texture2D(pal, vec2(uv.x, 0.8333)).rgb * vA.z;
        float w = smoothstep(-0.6, 0.0, p.y); p.x += sin(time * 1.9 + p.x * 9.0 + p.y * 14.0) * 0.0022 * w; p.z += cos(time * 1.4 + p.x * 11.0) * 0.0014 * w;
      #else
        vUv = uv;
      #endif
      #ifdef MIRROR
        float d = p.y - (${SEA.toFixed(3)}); p.x += (sin(d * 95.0 - time * 2.1) + sin(d * 41.0 + time * 1.3 + p.z * 6.0)) * 0.0045 * smoothstep(0.0, 0.10, d);
      #endif
        gl_Position = projectionMatrix * modelViewMatrix * p; }`,
    fragmentShader: `uniform sampler2D mapA, mapB; uniform float k, hz; uniform vec3 haze; varying vec2 vUv; varying vec3 vC; varying float vY;
      void main() {
      #ifdef MIRROR
        if (vY < ${SEA.toFixed(3)}) discard;
      #endif
      #ifdef COLORS
        vec3 c = vC;
      #else
        vec3 c = mix(texture2D(mapA, vUv).rgb, texture2D(mapB, vUv).rgb, k);
      #endif
        gl_FragColor = vec4(mix(c, haze, hz), 1.0); }`,
  });
  const put = (g, m, order, parent = root) => { const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = order; parent.add(o); return o; };
  const boatLocal = { value: geo.boatAt.clone() };
    put(geo.terrain, solid(mapsA), 4); put(geo.coast, solid(mapsA, { haze: .42 }), 4); put(geo.props, solid(mapsB), 4); put(geo.boat, solid(mapsB, { local: boatLocal }), 4); put(geo.veg, solid(maps0, { colors: true }), 4);

  // reflejo: la misma escena dada vuelta bajo el nivel del mar
  const mirror = new THREE.Group(); mirror.scale.y = -1; mirror.position.y = 2 * SEA; root.add(mirror);
  put(geo.terrain, solid(mapsA, { mirror: 1 }), 2, mirror); put(geo.coast, solid(mapsA, { mirror: 1, haze: .42 }), 2, mirror); put(geo.props, solid(mapsB, { mirror: 1 }), 2, mirror); put(geo.boat, solid(mapsB, { mirror: 1, local: boatLocal }), 2, mirror);

  const { createNessie } = await import(new URL('nessie.js' + new URL(import.meta.url).search, import.meta.url)), nessie = createNessie({ SEA, U, inside, root, mirror });

  // ───────── cielo, con el sol y la luna dibujados en el mismo shader
  const domeGeo = new THREE.SphereGeometry(DOME, 64, 24, 0, Math.PI * 2, 0, Math.PI / 2 + .02).translate(0, SEA, 0);
  const skyMat = disc => new THREE.ShaderMaterial({
    ...inside, side: THREE.DoubleSide, depthWrite: false, depthTest: false, uniforms: { mapA: maps0.a, mapB: maps0.b, k: U.k, sunDir: U.sunDir, sunCol: U.sunCol, sunOn: U.sunOn, moonDir: U.moonDir, moonOn: U.moonOn, disc: { value: disc } },
    vertexShader: 'varying vec3 vP; void main() { vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform sampler2D mapA, mapB; uniform float k, sunOn, moonOn, disc; uniform vec3 sunDir, moonDir, sunCol; varying vec3 vP;
      float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
      float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
      void main() { vec3 d = normalize(vP - vec3(0.0, ${SEA.toFixed(3)}, 0.0)); float az = degrees(atan(d.x, -d.z)), el = degrees(asin(clamp(d.y, -1.0, 1.0)));
        vec2 uv = vec2((az + 100.0) / 200.0, (el + 5.2) / 64.0); vec3 c = mix(texture2D(mapA, uv).rgb, texture2D(mapB, uv).rgb, k);
        float s = degrees(acos(clamp(dot(d, sunDir), -1.0, 1.0))); c += sunCol * (exp(-s * 0.55) * 0.55 + exp(-s * 0.13) * 0.20) * sunOn; c = min(c, vec3(1.0)); c = max(c, mix(sunCol, vec3(1.0, 1.0, 0.92), 0.80) * smoothstep(1.25, 1.05, s) * sunOn * disc);
        float m = degrees(acos(clamp(dot(d, moonDir), -1.0, 1.0))); vec2 q = vec2(az - degrees(atan(moonDir.x, -moonDir.z)), el - degrees(asin(moonDir.y)));
        c += vec3(0.42, 0.55, 0.80) * (exp(-m * 0.55) * 0.55 + exp(-m * 0.11) * 0.20) * moonOn;
        float mar = smoothstep(0.42, 0.66, n(q * 1.7 + 4.0) * 0.7 + n(q * 4.1) * 0.3); c = mix(c, vec3(0.98, 0.97, 0.90) * (1.0 - 0.20 * mar - 0.10 * m * m), smoothstep(1.12, 1.0, m) * moonOn * disc);
        gl_FragColor = vec4(c, 1.0); }`,
  });
  put(domeGeo, skyMat(1), 1); put(domeGeo, skyMat(0), 1, mirror);

  // ───────── mar
  const N = 256, nd = new Uint8Array(N * N * 4), waves = Array.from({ length: 26 }, (_, i) => { const f = 2 + i * .8, a = (i * 2.399) % (Math.PI * 2); return [Math.round(Math.cos(a) * f), Math.round(Math.sin(a) * f), 1 / Math.pow(f, .85), i * 1.7]; });
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let gx = 0, gy = 0; for (const [a, b, w, p] of waves) { const c = Math.cos((a * x + b * y) / N * Math.PI * 2 + p) * w; gx += a * c; gy += b * c; } nd.set([clamp(127 + gx * 11, 0, 255), clamp(127 + gy * 11, 0, 255), 0, 255], (y * N + x) * 4); }
  const ripples = new THREE.DataTexture(nd, N, N); ripples.wrapS = ripples.wrapT = THREE.RepeatWrapping; ripples.magFilter = THREE.LinearFilter; ripples.minFilter = THREE.LinearMipmapLinearFilter; ripples.generateMipmaps = true; ripples.anisotropy = 4; ripples.needsUpdate = true;
  const sea = new THREE.ShaderMaterial({
    ...inside, transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { ...U, rip: { value: ripples }, shore: { value: shore }, lamp: { value: LAMP } },
    vertexShader: 'varying vec3 vP; void main() { vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform sampler2D rip, shore; uniform float time, night, sunOn, moonOn, flash; uniform vec3 eye, deep, foam, haze, sunDir, moonDir, sunCol, lamp; uniform vec2 beam; varying vec3 vP;
      vec2 g(vec2 p) { return texture2D(rip, p).rg - 0.498; }
      float spark(vec3 n, vec3 V, vec3 L, float e) { return pow(max(dot(n, normalize(V + L)), 0.0), e); }
      void main() { vec2 p = vP.xz; vec3 V = eye - vP; float dist = length(V); V /= dist;
        vec2 r = g(p * 0.55 + vec2(time * 0.012, time * 0.007)) + 0.8 * g(p * vec2(1.35, 1.7) + vec2(-time * 0.019, time * 0.014)) + 0.6 * g(p * 3.9 + vec2(time * 0.03, -time * 0.024));
        float far = smoothstep(2.0, 14.0, dist); vec3 n = normalize(vec3(r.x * 0.34, 1.0, r.y * 0.34)), ns = normalize(vec3(r.x * 0.42, 1.0, r.y * 0.60));
        float F = 0.05 + 0.95 * pow(1.0 - clamp(dot(n, V), 0.0, 1.0), 4.0); F = clamp(F * 0.94 + (r.x + r.y) * 0.16 * (1.0 - far), 0.05, 0.92);
        vec3 c = deep * (1.0 + (r.x - r.y) * 0.9); float a = 1.0 - F;
        // espuma: borde que respira y olas que llegan
        vec2 s = vec2((p.x + 1.2) / 2.4, (0.1 - p.y) / 2.4); float inb = step(0.0, s.x) * step(s.x, 1.0) * step(0.0, s.y) * step(s.y, 1.0), d = mix(1.0, texture2D(shore, s).r, inb);
        float br = 0.5 + 0.5 * sin(time * 0.7 + p.x * 7.0), q = r.x * 1.3 + r.y; float f = smoothstep(0.30 + 0.12 * br, 0.05, d + q * 0.45) * (0.72 + 0.5 * r.y);
        f += smoothstep(0.80, 0.98, sin(d * 21.0 + time * 0.95 + q * 5.0)) * smoothstep(0.95, 0.25, d) * 0.42 * step(d, 0.99) * smoothstep(-0.10, 0.25, q); f = clamp(f, 0.0, 0.92);
        // brillos: sol, luna y farol
        vec3 add = sunCol * (spark(ns, V, sunDir, 420.0) * 1.5 + spark(ns, V, sunDir, 60.0) * 0.20) * sunOn + vec3(0.70, 0.82, 1.0) * (spark(ns, V, moonDir, 420.0) * 0.95 + spark(ns, V, moonDir, 60.0) * 0.13) * moonOn;
        vec3 L = lamp - vP; float ld = length(L); vec2 lp = normalize(p - lamp.xz); float sweep = pow(abs(dot(lp, beam)), 90.0);
        add += vec3(1.0, 0.74, 0.38) * night * (spark(ns, V, L / ld, 260.0) * (0.55 + flash) + sweep * 0.20 * smoothstep(5.0, 0.4, length(p - lamp.xz)) * (0.7 + r.x * 1.6));
        c = mix(c, foam, f); a = max(a, f); c = mix(c, haze, far * 0.55 * a); float l = clamp(max(add.r, max(add.g, add.b)), 0.0, 1.0);
        gl_FragColor = vec4(c * a + add, a); }`,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
  });
  put(new THREE.CircleGeometry(DOME, 64).rotateX(-Math.PI / 2).translate(0, SEA, 0), sea, 10);

  // ───────── haz del faro: adentro va con stencil; lo que cruza el papel se dibuja sin el, y sale de la imagen
  const beam = new THREE.Group(); beam.position.copy(LAMP); root.add(beam);
  const coneGeo = new THREE.ConeGeometry(.30, 3.4, 40, 1, true).translate(0, -1.7, 0).rotateZ(Math.PI / 2);
  for (const out of [0, 1]) for (const s of [1, -1]) {
    const m = new THREE.ShaderMaterial({
      ...(out ? {} : inside), transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor, defines: out ? { OUT: 1, LAMPXY: `vec2(${LAMP.x.toFixed(3)}, ${LAMP.y.toFixed(3)})`, LAMPZ: (-LAMP.z).toFixed(3), OPENW: (OPEN.w / 2).toFixed(4), OPENH: (OPEN.h / 2).toFixed(4) } : {},
      uniforms: { on: U.night, door: U.out, rot: { value: new THREE.Matrix4() } },
      vertexShader: 'varying float vX; varying vec3 vN, vV; varying float vZ; varying vec3 vR; uniform mat4 rot; void main() { vX = abs(position.x) / 3.4; vR = (rot * vec4(position, 1.0)).xyz; vZ = vR.z; vec4 q = modelViewMatrix * vec4(position, 1.0); vN = normalMatrix * normal; vV = -q.xyz; gl_Position = projectionMatrix * q; }',
      fragmentShader: `uniform float on, door; varying float vX, vZ; varying vec3 vN, vV, vR;
        void main() { float open = 1.0; float z = vZ + (${LAMP.z.toFixed(3)});
        #ifdef OUT
          if (z < 0.0) discard; vec2 q = abs(LAMPXY + vR.xy * (LAMPZ / vR.z)); open = door * smoothstep(OPENW, OPENW - 0.05, q.x) * smoothstep(OPENH, OPENH - 0.05, q.y);      // solo lo que sale por el hueco
        #else
          if (z > 0.0) discard;
        #endif
          float e = pow(abs(dot(normalize(vN), normalize(vV))), 2.2), a = e * pow(1.0 - vX, 1.7) * smoothstep(0.0, 0.012, vX) * 0.60 * on * open; gl_FragColor = vec4(vec3(1.0, 0.84, 0.54) * a, a * 0.6); }`,
    });
    const c = put(coneGeo, m, 20, beam); c.rotation.y = s > 0 ? 0 : Math.PI; c.userData.beam = m.uniforms.rot;
  }

  // ───────── particulas y halos, siempre de frente a la camara
  const sprites = (list, frag, extra, vert = '') => {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, -1, 1, 0, 1, 1, 0], 3)); g.setIndex([0, 1, 2, 1, 3, 2]); g.instanceCount = list.length;
    g.setAttribute('at', new THREE.InstancedBufferAttribute(new Float32Array(list.flatMap(l => l.at)), 3)); g.setAttribute('q', new THREE.InstancedBufferAttribute(new Float32Array(list.flatMap(l => l.q)), 4));
    return put(g, new THREE.ShaderMaterial({ ...inside, transparent: true, depthWrite: false, uniforms: { ...U }, ...extra,
      vertexShader: `attribute vec3 at; attribute vec4 q; uniform float time, flash; varying vec2 vU; varying vec4 vQ; varying float vL; void main() { vU = position.xy; vQ = q; vec3 p = at; float s = q.x; vL = 0.0; ${vert} vec4 m = modelViewMatrix * vec4(p, 1.0); m.xy += position.xy * s * length(modelViewMatrix[0].xyz); gl_Position = projectionMatrix * m; }`, fragmentShader: frag }), 15);
  };
  const smokeAt = [-.218, -.066, -1.379];
  sprites(Array.from({ length: 18 }, (_, i) => ({ at: smokeAt, q: [.006, i / 18, (i * .618) % 1, 0] })), `uniform vec3 light; varying vec2 vU; varying vec4 vQ; varying float vL; void main() { float d = dot(vU, vU); float a = exp(-d * 3.2) * smoothstep(0.0, 0.10, vL) * pow(1.0 - vL, 1.4) * 0.20; if (a < 0.003) discard; gl_FragColor = vec4(light * 0.90, a); }`, {},
    'vL = fract(q.y + time * 0.055); p += vec3(0.16 * vL * vL + 0.012 * sin(vL * 9.0 + q.z * 6.0), 0.19 * vL, -0.02 * vL); s += vL * 0.034;');
  const add = { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor };
  sprites([{ at: LAMP.toArray(), q: [.13, 1, .80, .46] }, { at: LAMP.toArray(), q: [.42, .55, .68, .30] }, { at: [-.269, SEA + .158, -.687], q: [.055, .9, .62, .22] }, { at: [-.186, SEA + .098, -.655], q: [.030, .6, .62, .30] },
    ...[[-.218, -.240, -1.292], [-.097, -.240, -1.273], [-.044, -.240, -1.264]].map(at => ({ at, q: [.052, .62, .56, .18] })), ...[[.266, .007, -1.43], [.302, .119, -1.435], [.272, .231, -1.44], [.295, .343, -1.445]].map(at => ({ at, q: [.026, .60, .58, .20] }))].map((h, i) => (h.q = [h.q[0] * (i < 2 ? 1 : -1), h.q[1], h.q[2], h.q[3]], h)),
    'uniform float night, flash; varying vec2 vU; varying vec4 vQ; void main() { float d = length(vU); float lens = step(0.0, vQ.x); float a = (exp(-d * d * 22.0) * 0.9 + pow(max(1.0 - d, 0.0), 3.0) * 0.40) * night * mix(1.0, 0.45 + 1.3 * flash, lens); gl_FragColor = vec4(vec3(1.0, vQ.z, vQ.w) * a * vQ.y, 0.0); }', { ...add, depthTest: false }, 's = abs(q.x);');

  // ───────── bandera
  const fg = new THREE.PlaneGeometry(.078, .046, 16, 4).translate(.039, 0, 0), fp = fg.attributes.position; for (let i = 0; i < fp.count; i++) fp.setY(i, fp.getY(i) * (1 - .82 * fp.getX(i) / .078));
  const flag = put(fg, new THREE.ShaderMaterial({ ...inside, side: THREE.DoubleSide, uniforms: { time: U.time, light: U.light }, vertexShader: 'uniform float time; varying float s; void main() { vec3 p = position; float a = p.x / 0.078; float w = a * 7.0 - time * 5.2; p.z += sin(w) * 0.0085 * a; p.y += cos(w * 0.8) * 0.003 * a - 0.010 * a * a; s = cos(w) * a; gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0); }', fragmentShader: 'uniform vec3 light; varying float s; void main() { gl_FragColor = vec4(vec3(0.80, 0.13, 0.09) * light * (0.86 + 0.26 * s), 1.0); }' }), 5);
  flag.position.set(.036, -.122, -1.255); flag.rotation.y = .25;

  // ───────── gaviotas: algunas cruzan el papel y vuelan afuera
  for (const k of ['gull_body', 'gull_wing']) geo[k].computeVertexNormals();
  const gullMat = o => new THREE.ShaderMaterial({ ...o, side: THREE.DoubleSide, uniforms: { light: U.light }, vertexShader: 'attribute vec3 color; varying vec3 c; varying vec3 n; void main() { c = color; n = mat3(modelMatrix) * normal; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'uniform vec3 light; varying vec3 c, n; void main() { float l = 0.74 + 0.26 * normalize(n).y; gl_FragColor = vec4(pow(c, vec3(0.4545)) * light * l, 1.0); }' });
  const gIn = gullMat(inside), gOut = gullMat({});
  const gulls = [{ c: [-.02, .20, -.42], r: [.30, .66], s: .42, p: 0, k: .95 }, { c: [.05, .33, -.30], r: [.26, .62], s: -.36, p: 2.2, k: .85 }, { c: [.25, .52, -1.5], r: [.42, .40], s: .33, p: 1, k: 1.3 }, { c: [.20, .36, -1.5], r: [.55, .55], s: -.27, p: 4, k: 1.3 }, { c: [-.45, .30, -2.4], r: [.7, .5], s: .22, p: 5.2, k: 1.5 }].map(g => {
    const o = new THREE.Group(), parts = [put(geo.gull_body, gIn, 6, o), put(geo.gull_wing, gIn, 6, o), put(geo.gull_wing, gIn, 6, o)]; parts[2].scale.z = -1; root.add(o); return { ...g, o, parts };
  });

  // ───────── mascara del portal y canto del papel
  const mask = new THREE.Mesh(new THREE.PlaneGeometry(OPEN.w, OPEN.h), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, depthTest: false, stencilWrite: true, stencilRef: 1, stencilFunc: THREE.AlwaysStencilFunc, stencilZPass: THREE.ReplaceStencilOp })); mask.renderOrder = 0; root.add(mask);
  const W = OPEN.w / 2, H = OPEN.h / 2, D = -.045, rim = new THREE.BufferGeometry(), P = [], T = [];
  for (const [a, b, s] of [[[-W, -H], [-W, H], .55], [[W, H], [W, -H], .95], [[-W, H], [W, H], .40], [[W, -H], [-W, -H], 1]]) { P.push(...a, 0, ...b, 0, ...b, D, ...a, 0, ...b, D, ...a, D); T.push(s, 1, s, 1, s, 0, s, 1, s, 0, s, 0); }
  rim.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); rim.setAttribute('t', new THREE.Float32BufferAttribute(T, 2));
  put(rim, new THREE.ShaderMaterial({ ...inside, side: THREE.DoubleSide, uniforms: { light: U.light }, vertexShader: 'attribute vec2 t; varying vec2 v; void main() { v = t; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'uniform vec3 light; varying vec2 v; void main() { gl_FragColor = vec4(vec3(0.93, 0.90, 0.84) * mix(vec3(0.75), light, 0.6) * v.x * mix(0.35, 1.0, v.y), 1.0); }' }), 6);

  // ───────── hora
  let want = 0;
  const setLook = w => { for (const k of ['deep', 'foam', 'light', 'haze']) U[k].value.setRGB(...[0, 1, 2].map(i => LOOK[k][0][i] * w[0] + LOOK[k][1][i] * w[1] + LOOK[k][2][i] * w[2])); };
  /** alt = altura del sol en grados (negativa de noche). Devuelve una promesa que termina cuando la luz ya esta puesta. */
  async function setSun(alt) {
    const id = ++want, [lo, hi, k] = alt >= 4 ? ['tarde', 'dia', smooth(4, 20, alt)] : ['noche', 'tarde', smooth(-10, 0, alt)];
    // si la mezcla es total, no hace falta bajar el otro juego de texturas
    const need = k <= .004 ? [lo, lo] : k >= .996 ? [hi, hi] : [lo, hi], [a, b] = await Promise.all(need.map(loadState)); if (id !== want) return;
    mapsA.a.value = a.A; mapsA.b.value = b.A; mapsB.a.value = a.B; mapsB.b.value = b.B; maps0.a.value = a.sky; maps0.b.value = b.sky; U.k.value = k;
    const w = [0, 0, 0]; w[STATES.indexOf(lo)] += 1 - k; w[STATES.indexOf(hi)] += k; setLook(w); U.vA.value.set(w[2], w[1], w[0]);
    const el = alt > 0 ? 8.2 * (1 - Math.exp(-alt * .62 / 8.2)) : Math.max(alt * .62, -4);      // sube cada vez menos, para que el disco no se salga del cuadro al mediodia
    U.sunDir.value.copy(dir(-6, el)); U.sunOn.value = smooth(-5, -.5, alt); U.sunCol.value.setRGB(1, lerp(.50, .93, smooth(0, 24, alt)), lerp(.16, .78, smooth(0, 30, alt)));
    U.moonDir.value.copy(dir(-6, lerp(1.5, 8.2, smooth(-5, -28, alt)))); U.moonOn.value = smooth(-5, -12, alt); U.night.value = smooth(3, -7, alt);
  }

  const m4 = new THREE.Matrix4(), e = new THREE.Euler(), base = geo.boatAt.clone(), toEye = new THREE.Vector2();
  // ───────── sonido: mar siempre; gaviotas de dia; sirena de niebla y campana de boya de noche
  let surf = null, bits = null, next = { gull: 0, horn: 0, bell: 0 };
  const heard = !sound ? Promise.resolve() : Promise.all([sound.load('mar.mp3'), sound.load('sonidos.mp3')]).then(([m, s]) => { if (m) { surf = sound.loop(m, .15, 26.15); bits = s; } }).catch(e => console.error('sonido', e));
  const rnd = (a, b) => a + Math.random() * (b - a);
  function listen(t) {
    if (!surf) return; const n = U.night.value; surf(lerp(.95, .70, n)); if (!next.horn) next = { gull: t + rnd(2, 5), horn: t + rnd(6, 9), bell: t + rnd(3, 6) };
    if (t > next.gull) { next.gull = t + rnd(5, 13); if (n < .5) sound.shot(bits, ...CUE.gaviota[Math.random() * 3 | 0], { gain: rnd(.16, .34), pan: rnd(-.7, .7), rate: rnd(.94, 1.08) }); }
    if (t > next.horn) { next.horn = t + rnd(24, 34); if (n > .6) sound.shot(bits, ...CUE.sirena, { gain: .30, pan: .25 }); }
    if (t > next.bell) { next.bell = t + rnd(9, 17); if (n > .3) sound.shot(bits, ...CUE.campana, { gain: rnd(.10, .18), pan: -.5, rate: rnd(.98, 1.01) }); }
  }
  /** door: cuanto se abrio la puerta (0..1); lo que sale del papel espera a que este abierta. */
  function update(t, eye, door = 1) {
    listen(t); U.out.value = smooth(.7, 1, door);
    U.time.value = t; U.eye.value.copy(eye); nessie(t);
    // el barco se hamaca con el mar
    m4.makeRotationFromEuler(e.set(Math.sin(t * 1.05) * .050, 0, Math.sin(t * .82 + 1) * .026)); m4.setPosition(0, Math.sin(t * .95) * .0045, 0); boatLocal.value.multiplyMatrices(base, m4);
    const a = t * .62; beam.rotation.y = a; beam.visible = U.night.value > .01; U.beam.value.set(Math.cos(a), -Math.sin(a)); toEye.set(eye.x - LAMP.x, eye.z - LAMP.z).normalize(); U.flash.value = Math.pow(Math.abs(toEye.dot(U.beam.value)), 60);
    if (beam.visible) for (const c of beam.children) c.userData.beam.value.makeRotationY(a + c.rotation.y);
    for (const g of gulls) {
      g.o.visible = U.night.value < .9; if (!g.o.visible) continue; const q = g.p + t * g.s, x = g.c[0] + Math.cos(q) * g.r[0], z = g.c[2] + Math.sin(q) * g.r[1], y = g.c[1] + Math.sin(q * 2 + g.p) * .035;
      const sg = Math.sign(g.s), vx = -Math.sin(q) * g.r[0] * sg, vz = Math.cos(q) * g.r[1] * sg; g.o.position.set(x, y, z); g.o.rotation.set(0, Math.atan2(-vz, vx), 0); g.o.rotateX(sg * .38); g.o.scale.setScalar(g.k);
      const glide = smooth(-.2, .5, Math.sin(t * .55 + g.p * 3)), f = Math.sin(t * 9.5 + g.p * 5) * lerp(.62, .07, glide) + .12; g.parts[1].rotation.x = f; g.parts[2].rotation.x = -f;
      const m = z > 0 && door > .97 ? gOut : gIn; for (const p of g.parts) p.material = m;
    }
  }
  return { root, setSun, update, heard, light: U.light.value, opening() { if (bits) sound.shot(bits, ...CUE.puerta, { gain: .9, fx: true }); }, lite(on) { mirror.children.forEach((c, i) => c.visible = !on || c.geometry === domeGeo); } };
}
