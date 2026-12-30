// Mundo "El parque": un claro en la selva, detras del cerco electrificado, por donde pasan distintos dinosaurios segun el dia y la hora, en manada los que andaban en grupo. De noche salen los nocturnos y los sigue un reflector.
// La escena esta en metros (x derecha, y arriba, -z hacia adentro) y se achica entera para entrar en la imagen.
import * as THREE from 'three';
const { Animal } = await import(new URL('andar.js' + new URL(import.meta.url).search, import.meta.url));

const OPEN = { w: 1 - 2 * 58 / 1600, h: 1.25 - 2 * 58 / 1600 }, S = .095, GROUND = -.45, DEPTH = -.80, CERCO = -8;
const rad = Math.PI / 180, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); }, lerp = (a, b, t) => a + (b - a) * t;
const inside = { stencilWrite: true, stencilRef: 1, stencilFuncMask: 1, stencilFunc: THREE.EqualStencilFunc, stencilFail: THREE.KeepStencilOp, stencilZFail: THREE.KeepStencilOp, stencilZPass: THREE.KeepStencilOp };

// v: metros por segundo. paso: largo del paso sobre el alto de la cadera. z: por donde anda. giro: radianes por segundo. frente, atras: de la cadera al hocico y a la cola. hace, busca: que hace de frente y mientras explora. rastro: cuanto baja la cabeza al seguir un rastro. hocico: cuanto mas bajan cuello y cabeza al olfatear. grito: cuanto suben al rugir. tallas: el grupo, con sus crias. sendas: por que z anda cada uno. ancho: medio cuerpo, para no encimarse. visitas: lo que puede pasar cada vez
const ESPECIES = {
  trex: { title: 'Tyrannosaurus rex', text: 'Doce metros y unas ocho toneladas. Tenía una de las mordidas más fuertes que existieron en tierra.', v: 1.9, paso: .92, junta: .62, boca: .62, recta: .35, levanta: .05, cuello: [0, .10, .28, .22, .10], centro: .02, tallas: [1], sendas: [.4], ancho: 1.7, visitas: ['acecha', 'ronda', 'carrera', 'busca'], giro: .40, frente: 7, atras: 10.4, rastro: .66, hocico: [.42, .30], grito: [.86, .74], hace: ['ruge'], busca: ['huele', 'escucha'], voz: 'rugido', peso: 1 },
  triceratops: { title: 'Triceratops', text: 'Ocho metros de largo y un cráneo de más de dos. Comía plantas bajas y convivió con el T. rex.', v: 1.25, paso: .62, apoyo: .68, alza: .10, cuello: [0, .03, .22, .10], tallas: [1, .92, .5], sendas: [-1.5, -4.6, 1.5], ancho: 1.4, visitas: ['cruzan', 'pastan', 'estampida', 'defrente'], giro: .42, frente: 4.2, atras: 4.2, rastro: .6, hocico: [.14, .24], hace: ['mira', 'sacude'], busca: ['come', 'huele'], voz: 'bufido', peso: .7 },
  stegosaurus: { title: 'Stegosaurus', text: 'Las placas del lomo le servían para lucirse y tal vez para regular la temperatura. Se defendía con las púas de la cola.', v: 1.05, paso: .60, apoyo: .68, alza: .10, tallas: [1, .9, .5], sendas: [-1.5, -4.6, 1.5], ancho: 1.0, visitas: ['pastan', 'cruzan', 'defrente', 'estampida'], giro: .38, frente: 3.9, atras: 3.9, rastro: .6, hace: ['mira', 'come'], busca: ['come', 'huele'], voz: 'bufido', peso: .6 },
  cuellolargo: { title: 'Paluxysaurus', text: 'Un gigante de cuello largo, de unos diecisiete metros. Alcanzaba las copas de los árboles casi sin moverse del lugar.', v: 1.45, paso: .58, apoyo: .70, alza: .09, tallas: [1, .78, .40], sendas: [-4.1, -.5, 2.5], ancho: 1.5, visitas: ['cruzan', 'pastan', 'encuentro'], giro: 0.26, frente: 8.5, atras: 9.2, rastro: .22, hace: ['mira', 'ramonea'], busca: ['ramonea', 'mira'], voz: 'canto', peso: 1 },
  pachy: { title: 'Pachycephalosaurus', text: 'El hueso de la cabeza tenía más de veinte centímetros de espesor. Se cree que lo usaban para pelear entre ellos.', v: 1.5, paso: 1.0, junta: .7, tallas: [1, .94, .8], sendas: [1.4, -.8, -3.2], ancho: .75, visitas: ['topan', 'corren', 'pastan', 'defrente', 'estampida'], giro: 1.0, frente: 2.4, atras: 2.4, rastro: .8, hocico: [.35, .25], hace: ['mira', 'sacude'], busca: ['huele', 'come'], voz: 'llamado', peso: .3 },
  troodon: { title: 'Troodon', text: 'Medía poco más de dos metros y tenía los ojos enormes, buenos para cazar con poca luz. Su cerebro era de los más grandes para su tamaño.', v: 1.5, paso: 1.15, junta: .6, boca: .25, escala: 1.35, tallas: [1, .9, .95, .82], sendas: [3, .5, -2, 1.8], ancho: .48, visitas: ['corren', 'defrente', 'pastan', 'encuentro'], giro: 1.7, frente: 1.3, atras: 1.3, rastro: .85, hocico: [.40, .30], grito: [.40, .50], hace: ['mira', 'llama'], busca: ['huele', 'escucha'], voz: 'chillido', peso: .1 },
  dilophosaurus: { title: 'Dilophosaurus', text: 'Más de seis metros de largo y dos crestas de hueso en la cabeza. En la realidad no escupía veneno.', v: 1.6, paso: 1.0, junta: .6, boca: .50, escala: 1.12, tallas: [1, .86], sendas: [1.6, -1.6], ancho: .85, visitas: ['corren', 'encuentro', 'defrente', 'pastan'], giro: .85, frente: 3.4, atras: 3.4, rastro: .8, hocico: [.42, .30], grito: [.40, .50], hace: ['llama', 'mira'], busca: ['huele', 'escucha'], voz: 'llamado', peso: .3 },
};
const SEMANA = [['cuellolargo', 'cuellolargo', 'troodon'], ['triceratops', 'triceratops', 'troodon'], ['stegosaurus', 'cuellolargo', 'dilophosaurus'], ['cuellolargo', 'triceratops', 'troodon'], ['pachy', 'pachy', 'dilophosaurus'], ['triceratops', 'cuellolargo', 'troodon'], ['stegosaurus', 'trex', 'dilophosaurus']];      // desde el domingo: [mañana, tarde, noche]
/** Quien anda por el claro. alt: altura del sol en grados. El T. rex sale todos los dias, al amanecer y al atardecer. */
export const quien = (date, alt) => alt > 14 ? SEMANA[date.getDay()][date.getHours() < 13 ? 0 : 1] : alt > -5 ? 'trex' : SEMANA[date.getDay()][2];

const LOOK = {      // [noche, atardecer, dia], en luz lineal
  sun: [[.16, .24, .46], [2.15, 1.16, .58], [2.55, 2.30, 1.90]], amb: [[.030, .048, .105], [.32, .34, .48], [.52, .62, .74]], suelo: [[.012, .016, .022], [.16, .11, .07], [.20, .19, .12]], card: [[.050, .078, .150], [.92, .70, .52], [1.12, 1.10, .96]],
  top: [[.004, .010, .040], [.12, .11, .27], [.09, .26, .66]], hor: [[.016, .032, .078], [.92, .36, .13], [.55, .70, .82]], light: [[.20, .27, .42], [1, .80, .64], [1, 1, 1]],
};
const OUTPUT = 'vec3 screen(vec3 c) { c = c * (2.51 * c + 0.03) / (c * (2.43 * c + 0.59) + 0.14); return pow(clamp(c, 0.0, 1.0), vec3(0.4545)); }';
const HAZE = 'uniform vec3 hor; uniform float haze; vec3 air(vec3 c, float z) { return mix(c, hor, haze * smoothstep(0.7, 3.4, -z)); }';
const height = (x, z) => .05 * Math.sin(x * .5 + 1) * Math.sin(z * .43) + .03 * Math.sin(x * 1.7 - z * 1.3) - .09 * Math.max(0, 1 - (z / 3) ** 2) - 1.75 * smooth(3.4, 8.8, z);

export async function create({ gltf, model, texture, sound }) {
  const root = new THREE.Group(), land = new THREE.Group(); root.add(land); land.position.set(0, GROUND, DEPTH); land.scale.setScalar(S);
  const C = () => ({ value: new THREE.Color() }), F = (v = 0) => ({ value: v }), INV = { value: new THREE.Matrix4() }, RV = { value: new THREE.Matrix3() };
  const U = { hor: C(), top: C(), card: C(), haze: F(.4), lamps: F(), spotOn: F(), spot: { value: new THREE.Vector3() }, time: F(), night: F(), dusk: F(), pisa: { value: Array.from({ length: 8 }, () => new THREE.Vector3(0, 0, -1)) }, INV, RV };
  const put = (g, m, order, parent = land) => { const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = order; parent.add(o); return o; };

  // ───────── luces: sol o luna con sombra; las lamparas del cerco y el reflector van en el shader
  const sun = new THREE.DirectionalLight(0xffffff, 1), sky = new THREE.HemisphereLight(0xffffff, 0x444433, 1), aim = new THREE.Object3D(), at = new THREE.Vector3(); land.add(aim); root.add(sun, sky); sun.target = aim; sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024); sun.shadow.radius = 3; aim.position.set(0, 1, 0); sky.position.set(0, 1, 0);
  /** Recorta el material al portal y le suma las luces del parque, la bruma y el tono. */
  function dress(m, { wind = 0, frag = '', head = '', lampK = 1, extra = {} } = {}) {
    Object.assign(m, inside); m.onBeforeCompile = s => {
      Object.assign(s.uniforms, U, extra);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform mat4 INV; uniform float time; varying vec3 vR;' + (wind ? ' uniform vec3 pisa[8];' : ''))
        .replace('#include <begin_vertex>', `#include <begin_vertex>\n${wind ? `{ vec4 o = vec4(0.0, 0.0, 0.0, 1.0);\n#ifdef USE_INSTANCING\no = instanceMatrix * o;\n#endif\nfloat k = position.y * position.y * ${wind.toFixed(3)}; transformed.x += k * sin(time * 1.4 + o.x * 0.7); transformed.z += k * 0.6 * cos(time * 1.9 + o.x * 1.1 + o.z); }` : ''}`)
        .replace('#include <project_vertex>', wind ? `vec4 g = instanceMatrix * vec4(transformed, 1.0); float base = instanceMatrix[3].y;
          for (int i = 0; i < 8; i++) { vec2 d = g.xz - pisa[i].xy; float r = pisa[i].z, h = max(g.y - base, 0.0), k = r > 0.0 ? 1.0 - smoothstep(r * 0.6, r * 1.35, length(d)) : 0.0; g.y -= h * k * 0.8; g.xz += d / (length(d) + 0.05) * k * h * 0.5; }      // las plantas se aplastan y se abren al paso de los animales
          vR = (INV * modelMatrix * g).xyz; vec4 mvPosition = modelViewMatrix * g; gl_Position = projectionMatrix * mvPosition;` : '#include <project_vertex>\n{ vec4 g = vec4(transformed, 1.0);\n#ifdef USE_INSTANCING\ng = instanceMatrix * g;\n#endif\nvR = (INV * modelMatrix * g).xyz; }');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
          uniform mat3 RV; uniform float lamps, spotOn, time; uniform vec3 spot; varying vec3 vR; ${OUTPUT} ${HAZE} ${head}
          vec3 parque(vec3 n) { vec3 q = (vR - vec3(0.0, ${GROUND.toFixed(3)}, ${DEPTH.toFixed(3)})) / ${S.toFixed(4)}, l = vec3((floor(q.x / 6.0 + 0.5)) * 6.0, 4.2, ${(CERCO + .5).toFixed(2)}) - q; float d2 = dot(l, l); vec3 c = vec3(1.0, 0.56, 0.22) * lamps * 7.0 * max(dot(n, RV * normalize(l)), 0.0) / (3.0 + d2);
            vec3 e = vec3(-7.5, 7.5, 10.0), r = e - q, a = normalize(spot - e); float k = dot(-normalize(r), a); return c + vec3(0.86, 0.93, 1.0) * spotOn * 1.8 * smoothstep(0.925, 0.980, k) * (max(dot(n, RV * normalize(r)), 0.0) + 0.04); }`)
        .replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nif (vR.z > -0.004) discard;').replace('#include <map_fragment>', frag || '#include <map_fragment>')
        .replace('#include <opaque_fragment>', `outgoingLight += diffuseColor.rgb * parque(normal) * ${lampK.toFixed(2)};\n#include <opaque_fragment>`).replace('#include <tonemapping_fragment>', 'gl_FragColor = vec4(screen(air(gl_FragColor.rgb, vR.z)), 1.0);').replace('#include <colorspace_fragment>', '');
    }; m.customProgramCacheKey = () => wind + frag + head + lampK; return m;
  }

  // ───────── cielo
  put(new THREE.SphereGeometry(16, 40, 20), new THREE.ShaderMaterial({ ...inside, side: THREE.DoubleSide, depthWrite: false, depthTest: false, uniforms: U, vertexShader: 'varying vec3 p; void main() { p = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform vec3 top, hor; uniform float night, dusk, time; varying vec3 p; ${OUTPUT} float h1(vec2 q) { q = fract(q * vec2(0.1031, 0.1030)); q += dot(q, q.yx + 33.33); return fract((q.x + q.y) * q.x); } float ns(vec2 q) { vec2 i = floor(q), f = fract(q); f = f * f * (3.0 - 2.0 * f); return mix(mix(h1(i), h1(i + vec2(1.0, 0.0)), f.x), mix(h1(i + vec2(0.0, 1.0)), h1(i + 1.0), f.x), f.y); }
      void main() { vec3 d = normalize(p); float e = max(d.y, 0.0); vec2 a = vec2(degrees(atan(d.x, -d.z)), degrees(asin(clamp(d.y, -1.0, 1.0)))); vec3 c = mix(hor, top, pow(smoothstep(0.0, 0.60, e), 0.7)); vec2 q = vec2(a.x * 0.07 + time * 0.006, a.y * 0.17); float n = ns(q) * 0.5 + ns(q * 2.1 + 3.0) * 0.27 + ns(q * 4.4) * 0.15 + ns(q * 9.0) * 0.08;
        c = mix(c, mix(mix(vec3(0.92, 0.94, 0.96), vec3(1.0, 0.36, 0.16), dusk), vec3(0.03, 0.045, 0.085), night), smoothstep(0.42, 0.78, n) * 0.75); vec2 k = a * 1.1, i = floor(k), f = fract(k) - 0.5; float r = h1(i); c += night * step(0.82, r) * smoothstep(0.10, 0.0, length(f - (vec2(h1(i + 7.0), h1(i + 13.0)) - 0.5) * 0.7)) * (0.5 + 0.8 * h1(i + 3.0)) * smoothstep(0.6, 0.4, n) * (0.8 + 0.2 * sin(time * 2.0 + r * 40.0));
        gl_FragColor = vec4(screen(c), 1.0); }` }), 1, root);

  // ───────── la selva: tres capas horneadas, con la luz de las lamparas aparte
  const pics = Object.fromEntries(await Promise.all(['selva-a', 'selva-b', 'selva-c', 'luz-a', 'luz-b', 'luz-c', 'barro', 'hojarasca'].map(async n => { const t = await texture(n + '.webp'), card = /-/.test(n); t.wrapS = card ? THREE.MirroredRepeatWrapping : THREE.RepeatWrapping; t.wrapT = card ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; return [n, t]; })));
  for (const [n, z, alto, w, order, down] of [['c', -19, 18, 90, 2, .6], ['b', -13, 12, 66, 3, .5], ['a', -10, 5, 54, 5, .35]]) {
    const g = new THREE.PlaneGeometry(w, alto).translate(n === 'b' ? 3 : 0, alto / 2 - down, z), uv = g.attributes.uv, p = g.attributes.position; for (let i = 0; i < uv.count; i++) uv.setX(i, p.getX(i) / 40 + .5);
    put(g, new THREE.ShaderMaterial({ ...inside, side: THREE.DoubleSide, transparent: false, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, uniforms: { ...U, map: { value: pics['selva-' + n] }, luz: { value: pics['luz-' + n] } },
      vertexShader: 'uniform mat4 INV; varying vec2 v; varying vec3 vR; void main() { v = uv; vec4 g = modelMatrix * vec4(position, 1.0); vR = (INV * g).xyz; gl_Position = projectionMatrix * viewMatrix * g; }',
      fragmentShader: `uniform sampler2D map, luz; uniform vec3 card; uniform float lamps, time; varying vec2 v; varying vec3 vR; ${OUTPUT} ${HAZE} void main() { if (vR.z > -0.004) discard; vec2 q = v + vec2(sin(time * 0.9 + v.x * 60.0) + 0.6 * sin(time * 1.7 + v.x * 140.0), 0.0) * 0.00035 * v.y; vec4 t = texture2D(map, q); if (t.a < 0.01) discard; vec3 a = pow(t.rgb, vec3(2.2)); vec3 c = a * card + (a * 1.6 + 0.02) * vec3(1.0, 0.55, 0.20) * pow(texture2D(luz, q).r, 1.5) * 7.0 * lamps; gl_FragColor = vec4(screen(air(c, vR.z)), smoothstep(0.15, 0.85, t.a)); }` }), order);
  }

  // ───────── suelo: hojarasca, y barro en el sendero
  const gp = [], gi = [], NX = 90, NZ = 60; for (let j = 0; j <= NZ; j++) for (let i = 0; i <= NX; i++) { const x = lerp(-26, 26, i / NX), z = lerp(10, -12.5, j / NZ); gp.push(x, height(x, z), z); } for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { const a = j * (NX + 1) + i, b = a + NX + 1; gi.push(a, a + 1, b, a + 1, b + 1, b); }
  const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(gp, 3)); gg.setIndex(gi); gg.computeVertexNormals();
  put(gg, dress(new THREE.MeshLambertMaterial(), { extra: { barro: { value: pics.barro }, hoja: { value: pics.hojarasca } }, head: 'uniform sampler2D barro, hoja;', frag: `vec2 q = (vR.xz - vec2(0.0, ${DEPTH.toFixed(3)})) / ${S.toFixed(4)}; vec3 m1 = texture2D(barro, q / 3.7).rgb, m2 = texture2D(hoja, q / 3.1).rgb, m3 = texture2D(barro, q.yx / 9.3 + 0.3).rgb; float bar = smoothstep(0.35, 0.75, (3.3 + 0.5 * sin(q.x * 0.37 + 1.0) - abs(q.y - 0.3)) / 2.6 + (m3.r + texture2D(barro, q / 23.0).r - 0.75) * 1.8 + (dot(m2, vec3(0.6)) - 0.5) * 0.8); vec3 mm = pow(mix(m2, m1, bar), vec3(2.2)) * (0.45 + 0.9 * m3.g); diffuseColor.rgb = mm * mix(vec3(0.44, 0.42, 0.34), vec3(0.46, 0.50, 0.47), bar);` }), 4).receiveShadow = true;

  // ───────── plantas, piedras y el tronco caido
  let seed = 5; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, U2 = (a, b) => a + (b - a) * rnd(), pieces = {}; gltf.scene.updateMatrixWorld(true);
  gltf.scene.traverse(o => { if (!o.isMesh) return; let n = o; while (n && !/^(helecho|hoja|pasto|ancha|piedra|tronco)/.test(n.name)) n = n.parent; const k = n?.name.match(/^[a-z]+\d?/)[0]; if (k) (pieces[k] ??= []).push([o.geometry.clone().applyMatrix4(o.matrixWorld), o.material]); });
  const herbs = [], mats = new Map(), m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), eu = new THREE.Euler(), one = new THREE.Vector3();
  const leaf = m => { if (!mats.has(m)) { const solid = !m.alphaTest && !m.transparent, n = new THREE.MeshLambertMaterial({ map: m.map, side: solid ? THREE.FrontSide : THREE.DoubleSide, alphaTest: solid ? 0 : .42 }); if (n.map) n.map.anisotropy = 4; mats.set(m, dress(n, { wind: solid ? 0 : .05, lampK: .8 })); } return mats.get(m); };
  function sow(names, spots) {
    spots = spots.map(([x, z, k, ...r]) => [x, z, z > 2.5 && k < 1.2 ? k * lerp(.45, 1, smooth(2.5, 6, Math.abs(x))) : k, ...r]);      // adelante y al medio, bajas: que no tapen al animal
    const L = names.map(() => []); spots.map(s => [rnd(), s]).sort((a, b) => a[0] - b[0]).forEach(([, s]) => L[Math.floor(rnd() * names.length)].push(s));
    names.forEach((n, k) => { for (const [g, m] of L[k].length ? pieces[n] || [] : []) { const o = new THREE.InstancedMesh(g, leaf(m), L[k].length); o.frustumCulled = false; o.renderOrder = 6; o.receiveShadow = true; L[k].forEach(([x, z, h, y = 0], i) => { m4.compose(at.set(x, height(x, z) + y, z), q4.setFromEuler(eu.set(Math.sin(i * 7.1) * .1, i * 2.4, Math.cos(i * 5.3) * .1)), one.setScalar(h)); o.setMatrixAt(i, m4); }); o.full = o.count; if (/^(helecho|hoja|pasto)/.test(n)) herbs.push(o); land.add(o); } });
  }
  const strip = (n, a, b, h0, h1, w = 11) => Array.from({ length: n }, () => [U2(-w, w), U2(a, b), U2(h0, h1)]);
  sow(['helecho0', 'helecho1'], [...strip(34, -7.6, -4.4, .5, 1.0), ...strip(46, 3.7, 8.2, .45, .95, 7)]); sow(['hoja0', 'hoja1'], [...strip(26, -7.4, -4.3, .4, .9), ...strip(40, 3.9, 8.2, .35, .75, 7)]); sow(['pasto0', 'pasto1'], [...strip(330, 2.6, 8.3, .22, .55, 7), ...strip(100, -7.4, -3.0, .18, .45)]);
  sow(['ancha'], [[-5.6, 6.9, 1.9], [5.7, 6.7, 1.7], [-6.9, 6.4, 2.4], [7.0, 6.3, 2.1], [-9.5, -8.8, 2.8], [9.4, -8.8, 3.0], [4.9, -8.7, 2.0]]); sow(['piedra0', 'piedra1'], [[-4.3, 7.4, .5, -.1], [4.1, 7.5, .42, -.08], [-7.4, -7.2, .5, -.1], [-6.2, -7.35, .35, -.06], [3.6, -7.3, .38, -.08], [.9, -7.35, .32, -.06], [-3.1, 7.8, .28, -.05]]); sow(['tronco'], [[7.2, -7.25, .8, -.1]]);

  // ───────── el cerco electrificado
  const steel = dress(new THREE.MeshStandardMaterial({ color: 0x8d9396, roughness: .42, metalness: .35 }), { lampK: 1.3 }), stone = dress(new THREE.MeshLambertMaterial({ color: 0x7d7972 })), black = dress(new THREE.MeshLambertMaterial({ color: 0x15161a })), glass = new THREE.ShaderMaterial({ ...inside, uniforms: U, vertexShader: 'void main() { gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'uniform float lamps; void main() { gl_FragColor = vec4(mix(vec3(0.62, 0.58, 0.50), vec3(1.0, 0.93, 0.74), clamp(lamps * 1.5, 0.0, 1.0)), 1.0); }' });
  const join = L => { const P = [], N = [], I = []; for (const g of L) { const o = P.length / 3; for (const x of g.attributes.position.array) P.push(x); for (const x of g.attributes.normal.array) N.push(x); for (const i of g.index.array) I.push(i + o); } const r = new THREE.BufferGeometry(); r.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); r.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); r.setIndex(I); return r; }, box = (w, h, d, x, y, z) => new THREE.BoxGeometry(w, h, d).translate(x, y, z), B = { p: [], k: [], c: [], l: [] }, vec = (x, y, z) => new THREE.Vector3(x, y, z);
  for (let x = -24; x <= 24; x += 6) { B.p.push(box(.34, 4.9, .42, x, 2.2, CERCO)); B.k.push(box(.44, .16, .52, x, 4.72, CERCO)); B.l.push(box(.18, .30, .16, x, 4.42, CERCO + .27)); for (let k = 0; k < 9; k++) { const y = .45 + k * .44, z = CERCO + .34; B.k.push(box(.12, .10, .12, x, y, CERCO + .27)); if (x < 24) B.c.push(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(vec(x, y, z), vec(x + 3, y - .18, z), vec(x + 6, y, z)), 6, .017, 4)); } }
  for (const [k, m] of [['p', stone], ['k', black], ['c', steel], ['l', glass]]) put(join(B[k]), m, 7);
  const cv = document.createElement('canvas'); cv.width = 384; cv.height = 256; const g2 = cv.getContext('2d'); g2.fillStyle = '#e0a21a'; g2.fillRect(0, 0, 384, 256); g2.strokeStyle = g2.fillStyle = '#14120e'; g2.lineWidth = 9; g2.strokeRect(12, 12, 360, 232); g2.textAlign = 'center'; g2.font = '900 66px Arial'; g2.fillText('PELIGRO', 192, 92); g2.font = '700 25px Arial'; g2.fillText('CERCO ELECTRIFICADO', 192, 140); g2.font = '900 40px Arial'; g2.fillText('10.000 VOLTIOS', 192, 200);
  const ct = new THREE.CanvasTexture(cv); ct.colorSpace = THREE.SRGBColorSpace; ct.anisotropy = 4; put(new THREE.PlaneGeometry(1.5, 1).translate(3, 2.3, CERCO + .42), dress(new THREE.MeshLambertMaterial({ map: ct })), 8);
  const gl = new THREE.InstancedBufferGeometry().copy(new THREE.PlaneGeometry(1, 1)), lampAt = []; for (let x = -24; x <= 24; x += 6) lampAt.push(x, 4.42, CERCO + .5); gl.setAttribute('o', new THREE.InstancedBufferAttribute(new Float32Array(lampAt), 3)); gl.instanceCount = lampAt.length / 3;
  put(gl, new THREE.ShaderMaterial({ ...inside, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, uniforms: U, vertexShader: 'attribute vec3 o; varying vec2 v; void main() { v = position.xy; vec4 m = modelViewMatrix * vec4(o, 1.0); m.xy += position.xy * 3.4 * length(modelViewMatrix[0].xyz); gl_Position = projectionMatrix * m; }', fragmentShader: 'uniform float lamps; varying vec2 v; void main() { float d = length(v) * 2.0; gl_FragColor = vec4(vec3(1.0, 0.62, 0.30) * lamps * (exp(-d * 9.0) * 0.9 + exp(-d * 3.4) * 0.22) * smoothstep(1.0, 0.4, d), 1.0); }' }), 12);

  // ───────── mascara del portal y canto del papel
  const mask = new THREE.Mesh(new THREE.PlaneGeometry(OPEN.w, OPEN.h), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, depthTest: false, stencilWrite: true, stencilRef: 1, stencilFunc: THREE.AlwaysStencilFunc, stencilZPass: THREE.ReplaceStencilOp })); mask.renderOrder = 0; mask.frustumCulled = false; const tmp = new THREE.Matrix4();
  mask.onBeforeRender = (r, s, cam) => { INV.value.copy(root.matrixWorld).invert(); RV.value.setFromMatrix4(tmp.multiplyMatrices(cam.matrixWorldInverse, root.matrixWorld)).multiplyScalar(1 / Math.cbrt(Math.abs(tmp.determinant()))); }; root.add(mask);
  const W = OPEN.w / 2, HH = OPEN.h / 2, E = -.045, rim = new THREE.BufferGeometry(), P = [], Q = [], paper = { value: new THREE.Color(1, 1, 1) };
  for (const [a, b, s] of [[[-W, -HH], [-W, HH], .55], [[W, HH], [W, -HH], .95], [[-W, HH], [W, HH], .40], [[W, -HH], [-W, -HH], 1]]) { P.push(...a, 0, ...b, 0, ...b, E, ...a, 0, ...b, E, ...a, E); Q.push(s, 1, s, 1, s, 0, s, 1, s, 0, s, 0); }
  rim.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); rim.setAttribute('t', new THREE.Float32BufferAttribute(Q, 2));
  put(rim, new THREE.ShaderMaterial({ ...inside, side: THREE.DoubleSide, uniforms: { light: paper }, vertexShader: 'attribute vec2 t; varying vec2 v; void main() { v = t; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'uniform vec3 light; varying vec2 v; void main() { gl_FragColor = vec4(vec3(0.93, 0.90, 0.84) * mix(vec3(0.75), light, 0.6) * v.x * mix(0.35, 1.0, v.y), 1.0); }' }), 14, root);

  // ───────── los dinosaurios: se baja solo el que toca
  const got = {}; let who = '', herd = [], play = null, first = true;
  const fetchDino = n => got[n] ??= model(n + '.glb').then(g => { let k; g.scene.traverse(o => { if (o.isSkinnedMesh) k = o; }); const m = k.material; for (const t of [m.map, m.normalMap]) if (t) t.anisotropy = 4; k.geometry.computeBoundingBox(); const b = k.geometry.boundingBox; return { mesh: k, len: b.max.z - b.min.z, mat: dress(new THREE.MeshStandardMaterial({ map: m.map, normalMap: m.normalMap, normalScale: new THREE.Vector2(1.15, 1.15), roughness: .66, side: THREE.DoubleSide }), { lampK: 1.1 }) }; }).catch(e => { delete got[n]; throw e; });
  let bag = [], before = '', used = [], rest = 0; const TICK = 1 / 30;
  function cast(n, { mesh, mat, len }) {
    for (const h of herd) land.remove(h.g); who = n; bag = []; const e = ESPECIES[n];
    herd = e.tallas.map((talla, i) => {      // cada uno con su tamano y un tono de piel apenas distinto
      const skin = i ? dress(mat.clone(), { lampK: 1.1 }) : mat; if (i) skin.color.setRGB(...[[1, .93, .84], [.86, .90, .92], [1.05, 1, .92]][(i - 1) % 3]);
      const a = new Animal(mesh, skin, e), g = new THREE.Group(), size = (e.escala || 1) * talla; a.mesh.renderOrder = 9; g.add(a.mesh); land.add(g); g.scale.setScalar(size); return { a, g, i, size, talla, len: len * size, x: 0, z: 0, dir: 0, v: 0, w: 0, scan: 0, next: 0, plan: [], n: 0 };
    }); enter();
  }
  // El azar de cada visita sale de una semilla: con la misma semilla los animales hacen siempre lo mismo. Las de ENSAYO ya se probaron cuadro por cuadro contra la malla de cada animal y no se tocan entre ellos ni con las piedras (tools/dinos/ensayo.mjs).
  // Si se cambia algo del movimiento, los tamanos o los objetos del claro, hay que ensayar de nuevo. [al abrir la puerta, despues, de a dos en telefonos lentos]
  const ENSAYO = /*ensayo*/{trex:{acecha:[[3,8,11,13,17,18,19,24,26,27],[3,8,11,13,17,18,19,24,26,27]],ronda:[[1,2,3,4,5,6,7,8,9,10],[1,2,3,4,5,6,7,8,9,10]],carrera:[[1,2,3,4,5,6,7,8,9,10],[1,2,3,4,5,6,7,8,9,10]],busca:[[3,8,11,17,18,19,24,27,30],[3,8,13,17,19,24,26,29]]},triceratops:{cruzan:[[1,2,3,4,7,8,9,10],[1,2,3,4,7,8,9,10],[1,2,3,4,5,6,8,9,10]],pastan:[[5,7,8,9,10],[4,5,6,7,8,9,10],[1,2,3,4,5,6,7,8,9,10]],estampida:[[5,7,8,9],[2,4,5,6,7,8,9],[1,2,3,4,5,8,9,10]],defrente:[[1,2,3,4,5,6,7,8,9,10],[1,2,3,4,5,6,7,8,9],[1,2,3,4,5,7,9,10]]},stegosaurus:{pastan:[[1,3,4,5,6,7,8,30,31,32],[1,2,3,4,5,6,7,8,30,31],[1,2,3,4,5,6,7,8,30,31]],cruzan:[[1,2,3,4,5,6,7,8,30,31],[1,2,3,4,5,6,7,8,30,31],[1,2,3,4,5,6,7,8,30,31]],defrente:[[1,2,3,4,5,6,8,31,32,33],[1,2,4,5,6,8,31,32,33],[4,5,6,7,9,31,33,34]],estampida:[[2,3,4,5,6,7,8,9,31,34],[2,3,4,5,7,8,9,30,31,32],[1,2,3,4,5,6,7,8,30,31]]},cuellolargo:{cruzan:[[2,3,4,5,6,7,8,9,10,11],[2,3,4,5,6,7,8,9,10,11],[1,2,3,4,5,6,7,8,9,10]],pastan:[[1,3,4,5,6,7,8,9,10,11],[1,3,6,7,8,9,10,12,13,14],[1,2,3,4,5,7,8,9,10,11]],encuentro:[[1,2,3,4,5,6,7,8,9,10],[1,2,3,4,5,6,7,8,9,10],[1,2,3,4,5,7,8,9,10,12]]},pachy:{corren:[[2,3,4,5,6,7,8,9,10],[1,2,3,4,5,6,7,8,9,10],[1,2,3,4,5,6,7,8,9,10]],topan:[[2,3,4,6,7,9,10,11],[2,4,5,6,7,8,9,10],[1,2,3,4,5,6,7,8,9,10]],pastan:[[2,3,6,7,8,9,10,11,12],[1,2,3,4,5,7,8,9,10,11],[1,2,3,4,5,6,8,9,10,12]],defrente:[[1,3,4,5,7,8,9,10,11,12],[1,2,4,5,7,8,9,10,11,12],[1,2,3,4,5,6,7,8,9,10]],estampida:[[1,2,3,4,5,6,7,8,9,10],[1,4,5,6,7,8,9,10,11],[1,2,3,4,5,6,7,8,9,10]]},troodon:{corren:[[1,2,3,4,5,6,7,8,9,10],[1,2,3,4,5,6,7,8,9,10],[1,2,3,4,5,6,7,8,9,10]],defrente:[[1,2,3,4,5,6,7,8,9,10],[1,2,3,4,5,6,7,8,9,10],[1,2,3,4,5,6,7,8,9,10]],pastan:[[4,5,7,8,9,10,11,12,16,17],[1,2,3,5,7,8,9,10,11,12],[1,2,3,4,5,6,7,8,9,10]],encuentro:[[1,2,3,4,5,6,7,8,9,10],[1,2,3,4,5,6,7,8,9,10],[1,2,3,4,5,6,7,8,9,10]]},dilophosaurus:{corren:[[7,8,10,14,15,18,21,22,24,25],[6,7,8,10,14,15,18,21,22,24]],encuentro:[[1,2,3,4,5,6,7,8,9,10],[1,2,3,4,5,6,7,8,9,10]],defrente:[[1,2,3,4,5,6,7,8,9,10],[1,2,3,4,5,6,7,8,9,10]],pastan:[[1,2,3,4,5,6,7,8,9,10],[1,2,3,4,5,6,7,8,9,10]]}}/*fin ensayo*/;
  let R = Math.random; const seeded = a => () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const pick = L => L[Math.floor(R() * L.length)], rnd2 = (a, b) => a + (b - a) * R(), wrap = a => a - Math.PI * 2 * Math.round(a / (Math.PI * 2));
  // ───────── las visitas: cada vez pasa algo distinto, y cada animal tiene su propio plan
  // pasos: va (llega y para), pasa (sigue de largo), sale, aparece, espera, hasta (hace algo hasta la hora), alerta, rumbo, cara, y lo que hace quieto (mira, come, huele, ruge...)
  const edge = z => .245 * (28.4 - z), side = () => R() < .5 ? -1 : 1, mix2 = L => L.map(x => [R(), x]).sort((a, b) => a[0] - b[0]).map(x => x[1]);
  /** Pone a h afuera del cuadro, del lado s, mirando hacia adentro. La primera vez ya viene asomando. */
  function start(h, s, z, lag = 0) { h.x = s * (edge(z) + ESPECIES[who].frente * h.size + .8 + lag - (first ? Math.min(3.6, 1.6 + h.len * .3) : 0)); h.z = z; h.dir = -s * Math.PI / 2; }
  const stay = e => pick([...e.busca, 'mira']), T = (a = 3, b = 5) => rnd2(a, b);
  const VISITAS = {
    // pasan de largo, cada uno a su ritmo; alguno se detiene un momento y la cria corre para alcanzarlos
    cruzan(L, e, d) { const lazy = pick(L); L.forEach((h, k) => { const s = -d, z = e.sendas[k] + rnd2(-.4, .4); start(h, s, z, k * rnd2(.35, .6) * Math.min(L[0].len, 9)); h.plan = [['pasa', s * rnd2(-1, 3), z + rnd2(-.5, .5), 1], ...(h === lazy ? [[stay(e), T(3, 4.5), 1]] : []), ...(h.talla < .6 ? [['pasa', d * rnd2(1, 2.5), z, 2.1]] : []), ['sale', d, z + rnd2(-.6, .6), h === lazy ? 1.25 : 1]]; }); },
    // vienen de lados opuestos, se cruzan, se paran cerca y se llaman
    encuentro(L, e, d) { L.forEach((h, k) => { const s = k % 2 ? d : -d, z = e.sendas[k], far = h.len > 9 ? 1 : rnd2(1, 2.4); start(h, s, z, k * .8); h.plan = [['va', s * far, z, 1], [k ? 'mira' : pick(e.hace), T(3, 4.5), 1], ...(k % 2 ? [[pick(e.busca), T(2, 4), 1]] : []), ['sale', -s, z + rnd2(-.5, .5), k % 2 ? 1 : 1.2]]; }); },
    // desparramados por el claro: comen, dan unos pasos, comen de nuevo
    pastan(L, e) { const xs = mix2(L.length > 3 ? [-3.8, -1.2, 1.6, 4] : L.length > 2 ? [-3.4, .4, 3.6] : [-2.6, 2.4]); L.forEach((h, k) => {
      const s = xs[k] > 1 ? 1 : xs[k] < -1 ? -1 : side(), z = e.sendas[k], x = xs[k] * (h.len > 9 ? .5 : 1), to = -s, big = h.len > 5, wild = L[0].len > 9 ? .25 : 1; if (first) { h.x = x; h.z = z; h.dir = to * Math.PI / 2 + rnd2(-.4, .4) * wild; } else start(h, s, z, k * 1.5);
      h.plan = [...(first ? [] : [['va', x, z, 1]]), [pick(e.busca), T(3, 7), 1], ['va', x + to * rnd2(1.6, 3), z + rnd2(-.7, .7) * wild, big ? .8 : 1, big ? 0 : e.rastro], [k ? stay(e) : pick(e.hace), T(3, 5), 1], ...(R() < .5 ? [['va', x + to * rnd2(3.4, 4.4), z + rnd2(-.7, .7) * wild, .8], [pick(e.busca), T(3, 5), 1]] : []), ['sale', big || R() < .7 ? to : -to, z, h.talla < .6 ? 1.5 : 1]]; }); },
    // comen tranquilos, se oye un rugido lejos, levantan la cabeza y salen corriendo
    estampida(L, e) { VISITAS.pastan(L, e); const a = side(), t0 = first ? 6 : 13; play.alarm = [t0, a]; L.forEach((h, k) => { const stop = h.plan.findIndex(p => p[0] !== 'va'); h.plan = [...h.plan.slice(0, stop), ['hasta', t0 + k * .25 + rnd2(.1, .5), pick(e.busca)], ['alerta', rnd2(.9, 1.6), a], ...(h.len < 5 ? [['pasa', rnd2(-1, 1), Math.min(3, h.z + 2), 2.2]] : []), ['sale', -a, clamp(e.sendas[k] + .6, -5, 2.6), rnd2(2.3, 2.8)]]; }); },
    // salen del fondo y caminan derecho hacia el que mira; llegan hasta el borde y se abren
    defrente(L, e, d) { L.forEach((h, k) => {
      const s = k % 2 ? d : -d, m = L.length, back = Math.max(-5.2, -7 + e.atras * h.size * .75), zf = Math.min(3.4, 5.4 - e.frente * h.size) - k * (h.len > 5 ? 1.8 : .9), xo = [0, 1, 1, .1][k] * s * (h.len > 5 ? 3.4 : 1.9) + rnd2(-.3, .3), out = xo > .8 ? 1 : xo < -.8 ? -1 : m > 1 ? d : side(); start(h, s, back, [0, .6, 1.35, 1.9][k] * L[0].len);
      h.plan = [['pasa', xo + s * 2.2, back, 1], ['va', xo, zf, 1], [k ? stay(e) : pick(e.hace), k > 2 ? 9 + m : k ? T(3, 4) : 4 + m * (h.len > 5 ? 2.6 : 1.2)], ['pasa', out * 3.6, zf - .8, 1], ['sale', out, zf - rnd2(1, 2), k ? 1.2 : 1]]; }); },
    // a la carrera, uno atras del otro, dando la vuelta por el claro; frenan, escuchan y se van
    corren(L, e, d) { if (L.length > 3) L.pop().g.visible = false; const s = -d, far = rnd2(3, 4.2), near = L[0].len < 5, z0 = near ? rnd2(-1.4, -.2) : rnd2(-3.6, -2.2), turn = R() < .5; L.forEach((h, k) => {
      const j = () => rnd2(-.5, .5), q = rnd2(2.3, 2.8); start(h, s, z0, 0); h.x += s * k * L[0].len * 1.35; const zk = near && L.length > 3 ? (1.5 - k) * .8 : 0;
      h.plan = [['pasa', s * 1.5 + j(), (turn ? (near ? 3.2 : 2.4) : z0) + zk, q], ['pasa', -s * far + j(), .6 + j() + zk, q], ['pasa', -s * 1.2 + j(), (turn ? (near ? -1 : -3.4) : near ? 3.2 : 2.2) + zk, q * .9], ['va', [1.8, -.6, 3.4, -2.6][k] * s, e.sendas[k], 1.3], [k ? pick(e.busca) : pick(e.hace), T(3, 5), k % 2], ...(k % 2 ? [['va', rnd2(-1.5, 1.5), e.sendas[k] - .8, 1, e.rastro], ['escucha', T(2, 3)]] : []), ['sale', k === 1 ? -s : s, e.sendas[k], pick([1, 2.2, 2.6])]]; }); },
    // dos se topan de cabeza; el que pierde sale corriendo
    topan(L, e, d) { const lose = pick([0, 1]); L.forEach((h, k) => {
      const s = k ? -1 : 1; if (k > 1) { start(h, d, -3.4, 2); h.plan = [['va', d * 1.6, -3.2, 1], ['mira', 7, 1], ['come', 4, 1], ['sale', -d, -3, 1]]; return; }
      start(h, s, 1.3, 0); h.plan = [['va', s * 3.1 * h.size, 1.3, 1.5], ['rumbo', -s * Math.PI / 2], ['topa', 6, s * 3.05 * h.size], ...(k === lose ? [['pasa', s * 4, .2, 2.4], ['sale', s, -.6, 2.6]] : [['pasa', -s * 1.2, 1.2, 2], ['cara', .3], ['sacude', 4], ['sale', -s, .6, 1]])]; }); },
    // T. rex: viene agazapado por el fondo, te ve, embiste y ruge en la cara
    acecha([h], e, d) { const s = -d; start(h, s, -2.6); h.plan = [['va', s * 3.4, -2.6, .75, .5], ['mira', 2.4, 1], ['va', rnd2(-.8, .8), 1, 2.4], ['ruge', 5.6], ['mira', T(1.5, 3)], ['sale', side(), .2, 1]]; },
    // cruza por adelante y ruge de costado, sin parar a posar
    ronda([h], e, d) { const s = -d; start(h, s, .8); h.plan = [['va', s * rnd2(0, 2), .8, 1], ['escucha', T(1.6, 2.4)], ['ruge', 5.6], ['sale', -s, -.4, 1.2]]; },
    // pasa corriendo detras de algo y vuelve despacio, oliendo
    carrera([h], e, d) { const s = -d; start(h, s, -1.6); h.plan = [['sale', d, -.6, 2.6], ['espera', 1.4], ['aparece', d, .4], ['va', d * 1.4, .4, 1, e.rastro], ['huele', T(3, 4), 1], ['ruge', 5.6], ['sale', s, -.8, 1]]; },
    // recorre el claro con el hocico en el suelo
    busca([h], e, d) { const s = -d; start(h, s, -.6); h.plan = [['va', s * 1.8, .2, 1, e.rastro], ['escucha', T(2.4, 3.4), 1], ['va', d * 1.6, -1.8, 1, e.rastro], ['cara', d * .6], ['ruge', 5.6], ['mira', T(2, 3)], ['sale', side(), .2, 1]]; },
  };
  function enter(test) {
    const e = ESPECIES[who], N = herd.length, any = L => L[Math.floor(Math.random() * L.length)]; if (!bag.length) { R = Math.random; bag = mix2(e.visitas); if (bag[0] === before && bag.length > 1) bag.push(bag.shift()); }
    const what = before = test?.what ?? bag.shift(), few = test ? test.few : slow && N > 2; if (test) first = test.first; if (few) first = false;
    const L0 = ENSAYO[who]?.[what]?.[few ? 2 : first ? 0 : 1] || [], fresh = L0.filter(x => !used.includes(x)), seed = test?.seed ?? any(fresh.length ? fresh : L0.length ? L0 : [Math.floor(Math.random() * 1e6)]); used = [seed, ...used].slice(0, 12); R = seeded(seed);
    const n = N < 3 ? N : few ? 2 : R() < .2 ? N - 1 : N, L = n < N ? mix2(herd).slice(0, n) : [...herd]; L.sort((a, b) => a.i - b.i); play = { what, t: 0, gone: 0, seed }; rest = 0;
    for (const h of herd) { h.v = h.w = h.n = h.t = h.next = h.scan = h.lean = 0; h.said = h.up = false; h.sn = rnd2(1.6, 2.8); h.plan = []; h.pace = rnd2(.9, 1.1) * Math.sqrt(h.talla); h.g.visible = L.includes(h); h.x = 60; h.z = 0; }
    VISITAS[what](L, e, side()); for (const h of L) if (h.plan[0][0] !== 'hasta') h.v = e.v * h.pace * Math.min(2, h.plan[0][3] > 1 ? h.plan[0][3] : 1) * (/va|pasa|sale/.test(h.plan[0][0]) ? 1 : 0); first = false; for (const h of herd) h.old = [h.x, h.z, h.dir];
  }
  /** Hasta donde puede girar sin meter la cola en el cerco ni la cabeza en el papel. */
  function limit(dir, h, e) { const f = e.frente * h.size, b = e.atras * h.size, c = clamp(Math.cos(dir), -Math.min(1, (h.z + 7.2) / f, (7 - h.z) / b), Math.min(1, (h.z + 7.2) / b, (7 - h.z) / f)); return Math.sign(Math.sin(dir) || 1) * Math.acos(clamp(c, -1, 1)); }
  /** Lo que se corre h para no encimarse con los demas: cuerpos como capsulas, del hocico a la cola. */
  function dodge(h, e) {
    let px = 0, pz = 0, brake = 1; const sx = Math.sin(h.dir), sz = Math.cos(h.dir);
    for (const o of herd) if (o !== h && o.g.visible) {
      const r = e.ancho * (h.size + o.size) * 1.1, ox = Math.sin(o.dir), oz = Math.cos(o.dir); if (Math.hypot(h.x - o.x, h.z - o.z) > (e.frente + e.atras) * (h.size + o.size) * .6 + r) continue;
      for (const u of [.8, .35, 0]) for (const w of [.85, .45, 0, -.4, -.75]) { const f = u * (e.frente * h.size + h.v * .5), ax = h.x + sx * f - o.x - ox * (w > 0 ? w * e.frente : w * e.atras) * o.size, az = h.z + sz * f - o.z - oz * (w > 0 ? w * e.frente : w * e.atras) * o.size, q = Math.hypot(ax, az) || .01, k = clamp((r * 1.4 - q) / r); if (!k) continue; px += ax / q * k; pz += az / q * k; if (-(ax * sx + az * sz) / q > .4) brake = Math.min(brake, 1 - .9 * k); }
    } const late = clamp((h.t - 9 - h.len) / 5), k = 1 - late; return [(px - pz * .45) * k, (pz + px * .45) * k, lerp(brake, 1, clamp((h.t - 5) / 4))];      // todos esquivan para el mismo lado, y nadie espera para siempre
  }
  /** Un paso de la visita. El movimiento no depende del telefono ni de donde esta el que mira: de eso solo depende la cabeza. */
  function tick(eye) {
    const dt = TICK, p = play, t = p.t, e = ESPECIES[who], ex = eye.x / S, ey = (eye.y - GROUND) / S, ez = (eye.z - DEPTH) / S; p.t += dt; if (p.alarm && p.t > p.alarm[0]) { if (audible) say('rugido', .30, p.alarm[1], .86); p.alarm = null; }
    if (herd.every(h => h.n >= h.plan.length)) { p.gone += dt; if (p.gone > .3) return enter(); }
    for (const h of herd) {
      if (!h.g.visible) continue; h.old = [h.x, h.z, h.dir]; const front = Math.atan2(-h.x, 28.4 - h.z), a = h.a, st = h.plan[h.n] || ['afuera'], view = Math.atan2(ex - h.x, ez - h.z), next = () => { h.n++; h.t = 0; h.said = false; }; let [what, A, B, Q = 1, trail] = st; h.t += dt; let want = 0, spin = 0, look = 0, nod = 0, low = 0, open = .06 + .05 * Math.sin(t * .9 + h.i), tilt = 0, lunge = 0, rise = 0, shake = 0; const V = e.v * h.pace, going = what === 'va' || what === 'pasa' || what === 'sale', fast = going && Q > 1.7;
      if (what === 'hasta') { if (p.t > A) next(); what = B; A = A - p.t + h.t; B = 1; }
      const steer = to => { const err = wrap(limit(to, h, e) - h.dir), g = e.giro * (fast ? 1.5 : 1); spin = clamp(err * 1.8, -g, g); return Math.abs(err); };
      // cada tanto cambia el punto que le llama la atencion
      if ((h.next -= dt) < 0) { h.next = rnd2(1.1, 3.2) * (h.len > 6 ? 1.3 : .8); h.scan = R() < .35 ? clamp(wrap(view - h.dir), -1.2, 1.2) : rnd2(-.65, .65); h.lean = rnd2(-.28, .28); }
      if (going) {
        const out = what === 'sale', goal = out ? A * (edge(h.z) + e.atras * h.size + 4) : A; let dx = goal - h.x, dz = B - h.z; const far = Math.hypot(dx, dz), [px, pz, brake] = dodge(h, e); dx = dx / (far || 1) + px * .9; dz = dz / (far || 1) + pz * .9; { const k = Math.max(V, h.v) * (h.len < 5 ? .6 : .35) * dt; h.x += clamp(px, -1, 1) * k; h.z += clamp(pz, -1, 1) * k; }
        const err = steer(Math.atan2(dx, dz)), near = what === 'pasa' ? (fast ? 1.7 : 1.2) : h.len > 6 ? .7 : .35; want = V * Q * lerp(1, h.len > 9 ? .4 : .5, clamp(err / 1.2)) * brake; if (what === 'va') want = Math.min(want, V * (.25 + far * .45));
        look = h.scan * (fast ? .25 : .7);
        if (trail) {      // sigue un rastro: hocico al suelo de lado a lado; de golpe frena, levanta la cabeza y escucha
          if ((h.sn -= dt) < 0) { h.up = !h.up; h.sn = h.up ? rnd2(1.1, 2) : rnd2(2.4, 4.2); h.scan = R() < .35 ? clamp(wrap(view - h.dir), -.9, .9) : pick([-1, 1]) * rnd2(.35, .8); h.next = 9; if (!h.up) sniff(e, h.x); }
          if (h.up) { want = 0; nod = .22; tilt = (h.lean || 0) * (h.len < 7 ? 1 : .35); open = .02; } else { const w = h.len > 6 ? 1.25 : 2.1; want *= .72; low = trail * (.9 + .1 * Math.sin(h.t * w * 2)); look = .46 * Math.sin(h.t * w + h.i * 2) * (.7 + .3 * Math.sin(h.t * .7)); shake = .012 * Math.sin(t * 21) * Math.max(0, Math.sin(t * 2.9)); }
        }
        if (out ? h.x * A > edge(h.z) + e.atras * h.size + .6 : far < near || h.t > (trail ? 24 : 18) || far < (what === 'pasa' ? 3.4 : 2.2) && err > 1.6) next();
      } else if (what === 'cara' || what === 'rumbo') { const err = steer(what === 'cara' ? front + A : A); if (what === 'cara') look = clamp(wrap(view - h.dir), -1.1, 1.1) * .8; if (err < .12 || h.t > 12) next(); }
      else if (what === 'espera') { if (h.t > A) next(); } else if (what === 'aparece') { start(h, A, B); next(); }
      else if (what === 'alerta') { look = clamp(wrap(B * 1.45 - h.dir), -1.2, 1.2); nod = .30; open = .02; if (h.t > A) next(); }
      else if (what !== 'afuera') {
        // quieto, haciendo lo suyo; si el que mira se corre, lo sigue con la cabeza y despues con el cuerpo
        const u = h.t, on = smooth(0, .9, u) * smooth(A, A - .9, u), eyes = wrap(view - h.dir), face = Math.abs(eyes) > 2.2 ? h.scan : clamp(eyes, -1.2, 1.2), hp = a.axis.at(-1).p, up = clamp(Math.atan2(ey - hp.y * h.size, Math.hypot(ex - h.x, ez - h.z) - hp.z * h.size), -.4, .5);
        if (what === 'come') { const c = u % 3.4, bite = smooth(0, .6, c) * smooth(2.5, 1.7, c); low = on * lerp(.45, 1, bite); look = h.scan * .5 + .10 * Math.sin(u * 1.3); shake = on * .05 * smooth(1.2, 1.45, c) * smooth(1.9, 1.6, c) * Math.sin(u * 16); open += .13 * on * (.5 + .5 * Math.sin(u * 7)) * (1 - bite * .4); }      // muerde, arranca y mastica
        else if (what === 'huele') { const k = Math.floor(u / .95); low = on * ((e.rastro || .9) + .06 * Math.sin(u * 2.3)); look = [-.5, -.15, .35, .6, .1][k % 5] * (h.i % 2 ? -1 : 1); shake = on * .014 * Math.sin(t * 21) * Math.max(0, Math.sin(u * 6.6)); if (Math.floor((u - dt) / .95) !== k && k % 2 === 1) sniff(e, h.x); }      // olfatea de a puntos, como un perro
        else if (what === 'escucha') { look = u < A * .5 ? h.scan || .4 : face; nod = .24 * on; tilt = (h.lean || .2) * on * (h.len < 7 ? 1 : .45); open = .02; if (!B && Math.abs(wrap(front - h.dir)) > 1.6) steer(front); }
        else if (what === 'ramonea') { nod = on * (.22 + .10 * Math.sin(u * 1.1) + .5 * (h.lean || 0)); look = h.scan; shake = on * .03 * Math.sin(u * 13) * Math.max(0, Math.sin(u * 1.7) - .6); open += .12 * on * (.5 + .5 * Math.sin(u * 5)); }
        else if (what === 'topa') { const c = p.t % 2, hit = smooth(.7, 1, c) * smooth(1.6, 1.05, c); steer(B > 0 ? -Math.PI / 2 : Math.PI / 2); h.x += clamp(B - h.x, -dt * .5, dt * .5); h.z += clamp(1.3 - h.z, -dt * .5, dt * .5); low = on * .34; lunge = on * (hit * .62 - smooth(.1, .6, c) * smooth(1, .7, c) * .25) * h.a.height; if (c > 1 && c - dt <= 1 && !h.i) thump(h.x - 2, e, 2.2); }
        else { look = face; nod = up * .7 * on; tilt = (h.lean || 0) * on * (h.len < 7 ? 1 : .4); if (what !== 'ruge' && !B && Math.abs(wrap(front - h.dir)) > .75) steer(front); }
        if (what === 'sacude') { look += .32 * Math.sin(u * 8.5) * smooth(.8, 1.3, u) * smooth(3, 2.2, u); tilt += .18 * Math.sin(u * 8.5 + 1) * smooth(.8, 1.3, u) * smooth(3, 2.2, u); }
        if (what === 'ruge') {      // toma aire agachandose, tira el cuello para arriba y ruge; despues baja la cabeza de a poco
          const air = smooth(.5, 1.05, u) * smooth(1.35, 1.1, u), r = smooth(1.12, 1.5, u) * smooth(4.7, 3.6, u); low = air * .42; open = lerp(.03 + air * .16, 1, r); rise = r; tilt = 0; nod = 0;
          look = face * .35 * (1 - r) + r * .30 * Math.sin((u - 1.4) * 1.9); shake = r * (.016 * Math.sin(u * 47) + .010 * Math.sin(u * 71)); lunge = (r * .10 - air * .07) * a.height;
        }
        if (what === 'llama') { const q = u - .9, r = smooth(0, .5, q) * smooth(3.1, 2.3, q); open = Math.max(open, r * (.92 + .08 * Math.sin(q * 31))); rise = r; shake = .02 * Math.sin(q * 27) * r; look = look * (1 - .25 * r) + .14 * Math.sin(q * 2.6) * r; tilt *= 1 - r; lunge = r * .10 * a.height; }
        if (!h.said && u > .7) { h.said = true; if (what === 'ruge' || what === 'llama' || !h.i && what !== 'huele' && what !== 'escucha') speak(e, what); } if (u > A) next();
      }
      h.v += clamp(want - h.v, -dt * V * (h.v > V * 1.4 ? 2 : .9), dt * V * (fast ? 1.9 : .7)); h.w += clamp(spin - h.w, -dt * e.giro * 2.4, dt * e.giro * 2.4); h.dir = wrap(h.dir + h.w * dt); h.x += Math.sin(h.dir) * h.v * dt; h.z += Math.cos(h.dir) * h.v * dt; { const c = Math.cos(h.dir) * h.size, nose = c * e.frente, tail = -c * e.atras; h.z = clamp(h.z, Math.max(-7.3 - Math.min(nose, tail), -6.4 + e.ancho * h.size), 7.4 - Math.max(nose, tail)); }
      h.to = { look, nod, low, tilt, rise, open: clamp(open), shake, lunge };
    }
  }
  function walk(dt, t, eye) {
    if (!dt) return; const e = ESPECIES[who]; for (rest += dt; rest >= TICK; ) { rest -= TICK; tick(eye); } const f = rest / TICK; let q = 0; for (const c of U.pisa.value) c.z = -1;
    for (const h of herd) {
      if (!h.g.visible || !h.to) continue; const a = h.a, [ox, oz, od] = h.old, x = lerp(ox, h.x, f), z = lerp(oz, h.z, f), dir = od + wrap(h.dir - od) * f, to = h.to;
      h.g.position.set(x, height(x, z), z); h.g.rotation.y = dir; const W = h.len > 6 ? 4.6 : 9, vel = h.vel ??= {}, ease = (k, to, r = 1) => { const w = W * r, n = 2, s = dt / n; for (let i = 0; i < n; i++) { vel[k] = (vel[k] || 0) + (w * w * (to - a[k]) - 1.7 * w * (vel[k] || 0)) * s; a[k] += vel[k] * s; } };      // resorte: la cabeza arranca, llega y se clava, no flota
      ease('look', to.look); ease('nod', to.nod); ease('low', to.low, .8); ease('tilt', to.tilt); ease('rise', to.rise, 1.7); ease('open', to.open, 2.2); a.shake = to.shake; a.lunge += (to.lunge - a.lunge) * Math.min(1, dt * 14); ease('turn', clamp(h.w / e.giro, -1, 1) * .30, .6);
      if (a.step(dt, t, h.v / h.size, h.w) && Math.abs(h.x) < 9) thump(h.x, e, h.talla / Math.sqrt(herd.length) * (1 + .5 * a.gallop));
      for (const u of [.42, -.12]) if (q < 8) { const l = u * (u > 0 ? e.frente : e.atras) * h.size; U.pisa.value[q++].set(x + Math.sin(dir) * l, z + Math.cos(dir) * l, e.ancho * h.size * 1.15); }
    }
    let sx = 0, sy = 0, sz = 0, sw = 0; for (const h of herd) if (h.g.visible) { const near = Math.exp(-((h.x / 3.2) ** 2)) * h.size + 1e-4; sx += near * (h.x + Math.sin(h.dir) * h.len * .16); sy += near * h.len; sz += near * h.z; sw += near; }
    if (sw > .02) U.spot.value.lerp(at.set(clamp(sx / sw, -7, 7), Math.min(2.6, sy / sw * .16), sz / sw), 1 - Math.exp(-dt * 2.6));      // el reflector busca al grupo que esta al medio
  }

  // ───────── sonido
  let bits = null, tracks = null, audible = false; const any = (a, b) => a + (b - a) * Math.random(), CUE = /*cues*/{"dia": [0.2, 14.2], "noche": [14.7, 26.7], "paso": [0.2, 1.23], "rugido": [1.6, 6.33], "grunido": [8.1, 3.53], "olfateo": [11.8, 1.85], "bufido": [13.82, 2.61], "canto": [16.6, 6.03], "llamado": [22.8, 3.08], "chillido": [26.05, 2.01], "puerta": [28.23, 4.23]}/*fin*/, say = (k, gain, pan = 0, rate = 1) => bits && CUE[k] && sound.shot(bits, ...CUE[k], { gain, pan, rate });
  const heard = !sound || !CUE.dia ? Promise.resolve() : Promise.all([sound.load('fondo.mp3'), sound.load('sonidos.mp3')]).then(([m, s]) => { if (!m) return; tracks = { dia: sound.loop(m, ...CUE.dia), noche: sound.loop(m, ...CUE.noche) }; bits = s; mix(); }).catch(e => console.error('sonido', e));
  let hush = 1; const mix = () => { if (tracks) { tracks.dia(.16 * hush * (1 - U.night.value)); tracks.noche(.16 * hush * U.night.value); } }, sniff = (e, x) => audible && e.voz !== 'canto' && say('olfateo', lerp(.35, .6, e.peso), clamp(x / 9, -1, 1), lerp(1.7, .85, e.peso) * any(.94, 1.06)), thump = (x, e, k = 1) => audible && say('paso', k * e.peso * any(.55, .8), x / 9, lerp(1.7, .85, e.peso) * any(.93, 1.07)), speak = (e, act) => { if (!audible) return; if (act === 'ruge') { hush = .25; mix(); setTimeout(() => { hush = 1; mix(); }, 3600); } say(e.voz === 'rugido' && act !== 'ruge' ? 'grunido' : e.voz, { ruge: 1, llama: .9, sacude: .7, mira: .55 }[act] ?? .3, 0, act === 'ruge' ? any(.97, 1.03) : any(.95, 1.05)); };

  // ───────── hora y dia
  let asked = 0; const col = (u, k, w) => u.setRGB(...[0, 1, 2].map(i => LOOK[k][0][i] * w[0] + LOOK[k][1][i] * w[1] + LOOK[k][2][i] * w[2]), THREE.LinearSRGBColorSpace);
  async function setSun(alt, date = new Date()) {
    const mine = ++asked, n = quien(date, alt); if (n !== who) { const d = await fetchDino(n); if (mine !== asked) return; if (n !== who) cast(n, d); }
    const d = smooth(4, 24, alt), nt = 1 - smooth(-9, 0, alt), w = [nt, (1 - d) * (1 - nt), d * (1 - nt)]; for (const k of ['top', 'hor', 'card']) col(U[k].value, k, w); col(sun.color, 'sun', w); sun.intensity = Math.PI * .62; col(sky.color, 'amb', w); col(sky.groundColor, 'suelo', w); sky.intensity = Math.PI * .72; paper.value.setRGB(...[0, 1, 2].map(i => LOOK.light[0][i] * w[0] + LOOK.light[1][i] * w[1] + LOOK.light[2][i] * w[2]));
    U.night.value = nt; U.dusk.value = w[1]; U.lamps.value = smooth(9, -4, alt); U.spotOn.value = smooth(-3, -8, alt); U.haze.value = lerp(.13, .20, w[1]);
    const el = lerp(lerp(20, 50, smooth(0, 45, alt)), 46, nt) * rad, az = lerp(lerp(-62, -36, d), 38, nt) * rad; sun.position.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)).multiplyScalar(2.2).add(at.set(0, GROUND, DEPTH)); mix();
  }

  let last = null, size = 0, slow = false, odd = false; const sc = new THREE.Vector3();
  function update(t, eye, door = 1) {
    const dt = last === null ? 0 : clamp(t - last, 0, .1); last = t; U.time.value = t; if (slow) sun.shadow.needsUpdate = (odd = !odd); audible = door > .3; if (play) walk(dt, t, eye);
    // la camara de la sombra tiene que crecer con la imagen
    const k = root.getWorldScale(sc).x; if (!size || Math.abs(k / size - 1) > .01) { size = k; const c = sun.shadow.camera; c.left = -1.15 * k; c.right = 1.15 * k; c.top = k; c.bottom = -.75 * k; c.near = .5 * k; c.far = 4.5 * k; c.updateProjectionMatrix(); sun.shadow.normalBias = .0035 * k; sun.shadow.bias = -.0012; }
  }
  const log = () => who ? { title: ESPECIES[who].title, text: ESPECIES[who].text } : null;
  return { root, setSun, update, heard, light: paper.value, log, opening() { first = true; if (herd.length) enter(); say('puerta', .9); }, lite(on) { slow = on; sun.shadow.autoUpdate = !on; for (const o of herbs) o.count = on ? Math.ceil(o.full / 2) : o.full; } };
}
