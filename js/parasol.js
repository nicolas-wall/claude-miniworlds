// Tapa en acordeon: el carton se pliega hacia los dos costados, como un parasol de auto. El frente es una foto del propio papel, igual que en la puerta.
import * as THREE from 'three';
import { Door } from './puerta.js';
const FOLDS = 4, SHUT = 84 * Math.PI / 180, DOOR = 122 * Math.PI / 180;

export class Shade extends Door {
  constructor(size) {
    super(size); const [w, h] = size, W = w / 2, V = [], S = [], I = []; for (const l of this.leaves) { this.group.remove(l.pivot); l.m.geometry.dispose(); l.m.material.dispose(); } this.leaves = [];
    // cada panel tiene sus propios vertices, para que el pliegue quede marcado
    for (const s of [-1, 1]) for (let i = 0; i < FOLDS; i++) { const o = V.length / 3; for (const [u, v] of [[0, -.5], [1, -.5], [1, .5], [0, .5]]) { V.push((i + u) / FOLDS, v * h, 0); S.push(s, i); } I.push(o, o + 1, o + 2, o, o + 2, o + 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.setAttribute('half2', new THREE.Float32BufferAttribute(S, 2)); g.setIndex(I);
    this.fold = { value: new THREE.Vector2() };
    this.sheet = new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, uniforms: { ...this.u, fold: this.fold },
      vertexShader: `attribute vec2 half2; uniform vec2 size, fold; varying vec2 paper, q; varying float lit, bend, sd; void main() { float a = half2.x < 0.0 ? fold.x : fold.y, u = position.x * size.x, pw = size.x / ${FOLDS}.0, odd = mod(half2.y, 2.0), e = position.x * ${FOLDS}.0 - half2.y;
        paper = vec2(half2.x * (size.x - u), position.y); q = vec2(e, position.y / size.y + 0.5); sd = half2.x; bend = sin(a); lit = (odd < 0.5 ? 1.0 : -1.0) * half2.x;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(half2.x * (size.x - u * cos(a)), position.y, pw * mix(e, 1.0 - e, odd) * sin(a), 1.0); }`,
      fragmentShader: `uniform sampler2D map; uniform mat3 H; uniform vec3 light; varying vec2 paper, q; varying float lit, bend, sd;
        void main() { vec3 p = H * vec3(paper, 1.0), c = texture2D(map, p.xy / p.z).rgb * (1.0 + bend * (lit > 0.0 ? -0.34 : -0.06)); bool front = gl_FrontFacing == (sd < 0.0);
          if (!front) { float r = sin(q.y * 190.0 + sin(q.x * 9.0) * 1.5) * 0.5 + 0.5; c = mix(vec3(0.52, 0.56, 0.60), vec3(0.93, 0.95, 0.97), 0.35 + 0.35 * r + 0.3 * sin(q.x * 3.0 + q.y * 5.0)) * mix(vec3(0.6), light, 0.8) * (lit > 0.0 ? 0.80 : 1.0); }      // reverso de aluminio
          float d = min(q.x, 1.0 - q.x); c *= 1.0 - 0.30 * bend * (1.0 - smoothstep(0.0, 0.05, d)); gl_FragColor = vec4(c, 1.0); }` }));
    this.sheet.frustumCulled = false; this.sheet.renderOrder = 40; this.group.add(this.sheet); this.pose(0);
  }
  pose(a, b = a) { if (!this.sheet) return super.pose(a, b); this.fold.value.set(a, b).multiplyScalar(SHUT / DOOR); this.sheet.visible = this.t >= 0; }
}
