// El monstruo del lago Ness: asoma lejos, en el horizonte, nada un rato y se vuelve a hundir. Una vez de cada lado del faro.
import * as THREE from 'three';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); }, lerp = (a, b, t) => a + (b - a) * t;
/** Cuerpo de tubo a lo largo de pts, con el radio de cada punto. s = posicion a lo largo, para la panza y las manchas. */
function tube(pts, radii, seg = 60, ring = 18) {
  const c = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p))), P = [], T = [], I = [], side = new THREE.Vector3(0, 0, 1), up = new THREE.Vector3(), q = new THREE.Vector3(), d = new THREE.Vector3();
  for (let i = 0; i <= seg; i++) { const u = i / seg, k = u * (radii.length - 1), j = Math.min(radii.length - 2, Math.floor(k)), f = k - j, r = lerp(radii[j], radii[j + 1], f * f * (3 - 2 * f)); c.getPoint(u, q); c.getTangent(u, d); up.crossVectors(side, d).normalize(); for (let a = 0; a < ring; a++) { const w = a / ring * Math.PI * 2, A = Math.cos(w) * r, B = Math.sin(w) * r * .86; P.push(q.x + up.x * A, q.y + up.y * A, q.z + B); T.push(Math.cos(w), u); } }
  for (let i = 0; i < seg; i++) for (let a = 0; a < ring; a++) { const b = (a + 1) % ring, m = i * ring; I.push(m + a, m + b, m + ring + a, m + b, m + ring + b, m + ring + a); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('t', new THREE.Float32BufferAttribute(T, 2)); g.setIndex(I); g.computeVertexNormals(); return g;
}
const SIZE = .21, CYCLE = 52;      // alto del cuello sobre el agua, y cada cuanto se repite
const SHOWS = [{ at: 7, last: 15, from: [-1.42, -6.6], to: [-.80, -6.9] }, { at: 33, last: 15, from: [3.95, -6.6], to: [2.95, -6.3] }];
export function createNessie({ SEA, U, inside, root, mirror }) {
  const neck = tube([[-.20, -.75, 0], [-.10, -.30, 0], [.02, .10, 0], [.05, .45, 0], [.00, .74, 0], [.07, .93, 0], [.21, .955, 0], [.34, .90, 0], [.44, .865, 0]], [.20, .165, .115, .082, .070, .080, .092, .066, .030]);
  const hump = (w, h, r) => tube([[-w, -.45, 0], [-w * .62, h * .35, 0], [0, h, 0], [w * .62, h * .35, 0], [w, -.45, 0]], [r * .7, r, r * 1.12, r, r * .7], 36), parts = [[neck, 0, 1], [hump(.30, .20, .135), -.52, .8], [hump(.25, .13, .110), -1.02, .55], [hump(.19, .07, .078), -1.44, .3]];
  const mat = flip => new THREE.ShaderMaterial({ ...inside, side: THREE.DoubleSide, uniforms: { light: U.light, haze: U.haze, night: U.night, time: U.time }, defines: flip ? { FLIP: 1 } : {},
    vertexShader: `attribute vec2 t; uniform float time; varying vec3 n, w; varying vec2 v; void main() { v = t; n = normalize(mat3(modelMatrix) * normal); w = (modelMatrix * vec4(position, 1.0)).xyz; vec4 p = modelViewMatrix * vec4(position, 1.0);
      gl_Position = projectionMatrix * p; }`,
    fragmentShader: `uniform vec3 light, haze; uniform float night, time; varying vec3 n, w; varying vec2 v; uniform float unused;
      void main() { if (hide > 0.0) discard; vec3 q = normalize(n); if (!gl_FrontFacing) q = -q; float spot = sin(v.y * 61.0 + sin(v.x * 5.0) * 2.0) * sin(v.x * 7.0 + v.y * 23.0); vec3 c = mix(vec3(0.115, 0.190, 0.165), vec3(0.30, 0.36, 0.27), smoothstep(-0.2, -0.9, v.x)) * (1.0 + 0.22 * spot);
        float l = 0.62 + 0.42 * q.y + 0.18 * dot(q, vec3(-0.6, 0.2, 0.75)); gl_FragColor = vec4(mix(c * light * l * 1.25, haze, 0.36), 1.0); }` });
  // lo que queda bajo el agua no se dibuja: la altura se mide en el sistema del mundo, no en el de la camara
  const local = { value: new THREE.Matrix4() }, mats = [0, 1].map(f => { const m = mat(f); m.uniforms.local = local; return m; });
  for (const m of mats) { m.vertexShader = m.vertexShader.replace('varying vec2 v;', 'varying vec2 v; varying float hide; uniform mat4 own;').replace('v = t;', `v = t; hide = ${SEA.toFixed(3)} - (own * vec4(position, 1.0)).y;`); m.fragmentShader = m.fragmentShader.replace('uniform float unused;', 'varying float hide;'); }
  const groups = [root, mirror].map((parent, f) => { const g = new THREE.Group(); parent.add(g); g.userData.parts = parts.map(([geo]) => { const m = mats[f].clone(); m.uniforms = { ...mats[f].uniforms, light: U.light, haze: U.haze, night: U.night, time: U.time, own: { value: new THREE.Matrix4() } }; const o = new THREE.Mesh(geo, m); o.frustumCulled = false; o.renderOrder = f ? 2 : 4; g.add(o); return o; }); return g; });
  const eye = new THREE.Mesh(new THREE.SphereGeometry(.017, 10, 8), new THREE.ShaderMaterial({ ...inside, uniforms: { night: U.night }, vertexShader: 'void main() { gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'uniform float night; void main() { gl_FragColor = vec4(mix(vec3(0.03), vec3(0.95, 0.85, 0.45), night), 1.0); }' })); eye.renderOrder = 4; eye.position.set(.235, .985, .070); groups[0].userData.parts[0].add(eye);
  // espuma donde el cuerpo corta el agua
  const wake = new THREE.Mesh(new THREE.PlaneGeometry(3.4, .9).rotateX(-Math.PI / 2).translate(-.75, 0, 0), new THREE.ShaderMaterial({ ...inside, transparent: true, depthWrite: false, uniforms: { on: { value: 0 }, time: U.time, foam: U.foam }, vertexShader: 'varying vec2 v; void main() { v = position.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform float on, time; uniform vec3 foam; varying vec2 v; float r(float x, float w) { vec2 q = vec2((v.x - x) / w, v.y / 0.17); float d = length(q); return smoothstep(0.55, 0.9, d) * smoothstep(1.5, 0.95, d); } void main() { float a = max(max(r(-0.08, 0.26), r(-0.52, 0.36)), max(r(-1.02, 0.30), r(-1.44, 0.22))); a *= 0.55 + 0.45 * sin(v.x * 31.0 + v.y * 40.0 + time * 3.0); gl_FragColor = vec4(foam, clamp(a, 0.0, 1.0) * 0.6 * on); }' })); wake.frustumCulled = false; wake.renderOrder = 11; root.add(wake);
  const m = new THREE.Matrix4(), e = new THREE.Euler();
  return function update(t) {
    const c = t % CYCLE, s = SHOWS.find(s => c > s.at && c < s.at + s.last); for (const g of groups) g.visible = !!s; wake.visible = !!s; if (!s) return;
    const a = c - s.at, k = a / s.last, x = lerp(s.from[0], s.to[0], k), z = lerp(s.from[1], s.to[1], k), dx = s.to[0] - s.from[0], dir = Math.atan2(-(s.to[1] - s.from[1]), dx);
    wake.position.set(x, SEA + .002, z); wake.rotation.y = dir; wake.scale.setScalar(SIZE); wake.material.uniforms.on.value = smooth(1, 3, a) * smooth(s.last - .6, s.last - 2.4, a);
    for (const g of groups) { g.position.set(x, SEA, z); g.rotation.y = dir; g.scale.setScalar(SIZE); g.updateMatrix(); }
    // primero asoma la cabeza, despues los lomos; se hunde en el mismo orden
    parts.forEach(([, off], i) => { const up = smooth(i * .7, 2.8 + i * .7, a) * smooth(s.last - 2.2 + i * .7, s.last - 4.4 + i * .7, a), y = lerp(i ? -.50 : -1.15, 0, up) + (i ? .035 * Math.sin(t * 1.7 - i * 1.1) : .02 * Math.sin(t * 1.3));
      for (const g of groups) { const o = g.userData.parts[i]; o.position.set(off, y, 0); o.rotation.set(0, i ? 0 : .22 * Math.sin(t * .8), i ? 0 : .05 * Math.sin(t * 1.1)); o.updateMatrix(); o.material.uniforms.own.value.multiplyMatrices(g.matrix, o.matrix); } });
  };
}
