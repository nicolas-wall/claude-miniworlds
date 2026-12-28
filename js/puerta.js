// La imagen impresa se abre como una puerta de dos hojas. El frente de cada hoja es una foto del propio papel, tomada de la camara en ese instante: hasta que se mueve, no se nota.
import * as THREE from 'three';
const ease = x => x < 0 ? 0 : x > 1 ? 1 : x * x * x * (x * (x * 6 - 15) + 10), OPEN = 122 * Math.PI / 180, AJAR = 5 * Math.PI / 180, T1 = .75, T2 = 2.3;

export class Door {
  constructor([w, h]) {
    this.group = new THREE.Group(); this.light = new THREE.Color(1, 1, 1); this.t = -1; this.k = 0; this.wait = 0; const W = w / 2, TH = .014;
    this.u = { map: { value: null }, H: { value: new THREE.Matrix3() }, light: { value: this.light }, size: { value: new THREE.Vector2(W, h) } };
    this.leaves = [-1, 1].map(s => {
      const g = new THREE.BoxGeometry(W, h, TH).translate(-s * W / 2, 0, -TH / 2), pivot = new THREE.Group(); pivot.position.x = s * W;
      const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, uniforms: { ...this.u, turn: { value: 0 }, s: { value: s } },
        vertexShader: 'uniform vec2 size; uniform float s; varying vec3 p, nn; void main() { p = position; nn = normal; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
        fragmentShader: `uniform sampler2D map; uniform mat3 H; uniform vec3 light; uniform vec2 size; uniform float s, turn; varying vec3 p, nn;
          float box(vec2 q, vec2 c, vec2 r) { vec2 d = abs(q - c) - r; return max(d.x, d.y); }
          float line(float d, float w) { float a = fwidth(d); return 1.0 - smoothstep(w - a, w + a, abs(d)); }
          void main() { vec3 c;
            if (nn.z > 0.5) { vec3 q = H * vec3(p.x + s * size.x, p.y, 1.0); c = texture2D(map, q.xy / q.z).rgb * mix(1.0, 0.72, sin(min(turn, 1.57))); }
            else if (nn.z < -0.5) {      // lado de adentro: papel claro con los paneles de una puerta grabados en tinta
              vec2 q = vec2(abs(p.x) / size.x, p.y / size.y + 0.5), e = vec2(1.0, size.y / size.x); vec2 z = q * e; float ink = 0.0, H1 = e.y;
              for (int i = 0; i < 2; i++) { vec2 cc = i == 0 ? vec2(0.5, H1 * 0.27) : vec2(0.5, H1 * 0.73), r = vec2(0.33, H1 * 0.195); float d = box(z, cc, r); ink = max(ink, line(d, 0.010)); ink = max(ink, line(d + 0.055, 0.004));
                float hatch = line(fract((z.x + z.y) * 15.0) - 0.5, 0.10); ink = max(ink, hatch * step(-0.05, d) * step(d, 0.0) * 0.8); }
              ink = max(ink, line(box(z, vec2(0.5, H1 * 0.5), vec2(0.47, H1 * 0.5 - 0.03)), 0.006)); vec2 k = z - vec2(0.905, H1 * 0.5); float kd = length(k); c = mix(vec3(0.93, 0.90, 0.83), vec3(0.10, 0.10, 0.11), ink);
              c = mix(c, vec3(0.86, 0.62, 0.24) * (0.75 + 0.6 * smoothstep(0.05, 0.0, length(k - vec2(-0.012, 0.016)))), 1.0 - smoothstep(0.040, 0.046, kd)); c = mix(c, vec3(0.08), line(kd - 0.045, 0.006));
              c *= mix(vec3(0.62), light, 0.75) * (0.70 + 0.30 * smoothstep(0.0, 0.9, q.x)); }
            else c = vec3(0.90, 0.87, 0.80) * mix(vec3(0.7), light, 0.6) * 0.9;
            gl_FragColor = vec4(c, 1.0); }` }));
      m.frustumCulled = false; m.renderOrder = 40; pivot.add(m); this.group.add(pivot); return { pivot, m, s };
    });
    // luz que se escapa por la rendija, y el resplandor cuando se abre
    this.glow = { a: { value: 0 }, w: { value: .02 }, burst: { value: 0 }, light: this.u.light, size: { value: new THREE.Vector2(w, h) } };
    const film = (order, frag) => { const g = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcColorFactor, uniforms: this.glow, vertexShader: 'varying vec2 p; void main() { p = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: 'uniform float a, w, burst; uniform vec2 size; uniform vec3 light; varying vec2 p; void main() { vec3 warm = mix(vec3(1.0, 0.86, 0.62), light, 0.35); float g; ' + frag + ' gl_FragColor = vec4(clamp(warm * g, 0.0, 1.0), 1.0); }' })); g.renderOrder = order; g.frustumCulled = false; this.group.add(g); return g; };
    this.glowMesh = film(45, ' float d = abs(p.x), v = 1.0 - pow(abs(p.y) / size.y * 2.0, 6.0); g = (exp(-d * d / (w * w * 0.06)) + 0.45 * exp(-d / w)) * a * v;'); this.burstMesh = film(35, 'g = burst;'); this.pose(0);      // el resplandor va detras de las hojas
  }
  /** Arranca la apertura. shot = { map, H }: foto del papel y como leerla. */
  open(shot) { this.u.map.value?.dispose?.(); this.u.map.value = shot.map; this.u.H.value.copy(shot.H); this.t = 0; }
  reset() { this.t = -1; this.k = 0; this.wait = 0; this.pose(0); }
  get closed() { return this.t < 0; }
  pose(a, b = a) { [a, b].forEach((x, i) => { const l = this.leaves[i]; l.pivot.rotation.y = l.s * x; l.m.material.uniforms.turn.value = x; l.m.visible = this.t >= 0; }); }
  /** loading: hay algo bajando, la rendija late. */
  update(dt, loading) {
    if (this.t < 0) { this.wait = loading ? this.wait + dt : 0; this.glow.a.value = loading ? Math.min(1, this.wait * 1.5) * (.55 + .30 * Math.sin(this.wait * 4)) : 0; this.glow.w.value = .022; this.glow.burst.value = 0; this.glowMesh.visible = loading; this.burstMesh.visible = false; return; }
    this.t += dt; const t = this.t, crack = ease(t / T1) * AJAR, side = d => { const x = (t - T1 - d) / T2; return crack + (OPEN - AJAR) * ease(x) + (x > .8 ? Math.sin((x - .8) * 9) * Math.exp(-(x - .8) * 5) * .05 : 0); };
    this.pose(side(0), side(.09)); this.k = ease((t - T1) / T2); const s = 1 - ease((t - T1 * .6) / 1.5); this.glow.a.value = s * Math.min(1, t * 3); this.glow.w.value = .022 + .07 * ease(t / 1.6); this.glow.burst.value = .95 * ease((t - .45) / .6) * (1 - ease((t - 1.0) / 1.5)); this.glowMesh.visible = s > .001; this.burstMesh.visible = this.glow.burst.value > .001;
  }
}
