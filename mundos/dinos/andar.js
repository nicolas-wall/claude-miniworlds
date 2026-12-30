// Hace caminar a un dinosaurio: las patas se calculan en cada cuadro para que el pie apoyado no patine, y el cuello, la cabeza y la cola acompanan.
// Todo en metros, en el espacio del animal: x hacia su izquierda, y arriba, z adelante. Los huesos salen del .glb (tools/dinos/dinos.py).
import * as THREE from 'three';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, ease = t => t * t * (3 - 2 * t);
const X = V(1), Y = V(0, 1), Z = V(0, 0, 1), a1 = V(), a2 = V(), a3 = V(), q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion();

export class Animal {
  /** source: la malla con esqueleto del .glb. how: como camina la especie (paso, apoyo, alza, junta, cuello...). */
  constructor(source, material, how) {
    this.how = how; const names = source.skeleton.bones.map(b => b.name), rest = source.skeleton.boneInverses.map(m => V().setFromMatrixPosition(m.clone().invert())), at = n => names.indexOf(n);
    this.bones = names.map(() => new THREE.Bone()); this.mesh = new THREE.SkinnedMesh(source.geometry, material); this.mesh.add(...this.bones); this.mesh.frustumCulled = false; this.mesh.castShadow = this.mesh.receiveShadow = true;
    this.mesh.bind(new THREE.Skeleton(this.bones, rest.map(p => new THREE.Matrix4().makeTranslation(-p.x, -p.y, -p.z))), new THREE.Matrix4());
    // cadenas: cada hueso con su largo y hacia donde apunta en la pose original
    const seg = (n, b) => ({ i: at(n), a: rest[at(n)], b }), chain = (pre, end) => { const L = names.filter(n => new RegExp(`^${pre}\\d$`).test(n)).sort(); return L.map((n, i) => seg(n, rest[at(L[i + 1] ?? end ?? n + '_fin')])); };
    const neck = chain('cuello', 'cabeza'), tail = chain('cola'), chest = rest[at('pecho')], skull = rest[at('cabeza')]; this.nNeck = neck.length;
    this.axis = [seg('cuerpo', chest), seg('pecho', neck[0]?.a ?? skull), ...neck, seg('cabeza', rest[at('cabeza_fin')])]; this.tail = [seg('cadera', tail[0].a), ...tail]; this.jaw = at('mandibula') < 0 ? null : seg('mandibula', rest[at('mandibula_fin')]);
    for (const s of [...this.axis, ...this.tail]) { s.rest = s.b.clone().sub(s.a); s.len = s.rest.length(); s.dir = s.rest.clone().divideScalar(s.len); s.pitch = Math.atan2(s.dir.y, Math.hypot(s.dir.x, s.dir.z)); s.p = V(); s.q = new THREE.Quaternion(); }
    if (this.jaw) { const h = this.axis.at(-1); this.jaw.off = this.jaw.a.clone().sub(h.a); this.jaw.hinge = V().crossVectors(h.dir, Y).normalize(); this.jaw.p = V(); }
    this.arms = ['L', 'R'].map(l => chain('brazo' + l)).filter(c => c.length).map(c => { c.off = c[0].a.clone().sub(chest); c.forEach(s => { s.rest = s.b.clone().sub(s.a); }); return c; });
    this.legs = names.filter(n => /^pata..0$/.test(n)).map(n => {
      const c = chain(n.slice(0, 6)), front = n[4] === 'F', left = n[5] === 'L', from = this.axis[front ? 1 : 0], P = [...c.map(s => s.a), c.at(-1).b], bird = c.length === 4, foot = P[bird ? 3 : 2], l = c.map(s => s.b.distanceTo(s.a));
      return { c, l, bird, front, left, from, hip: P[0].clone().sub(from.a), foot, dirs: c.map(s => s.b.clone().sub(s.a).normalize()), toe: Math.asin(clamp((P.at(-1).y - foot.y) / l.at(-1), -1, 1)) };
    });
    // los modelos vienen a mitad de un paso: se empareja cada par de patas
    for (const f of [true, false]) {
      const L = this.legs.filter(l => l.front === f), mean = g => L.reduce((s, l) => s + g(l), 0) / L.length; if (!L.length) continue;
      const z = mean(l => l.foot.z), hz = mean(l => l.hip.z), x = mean(l => Math.abs(l.foot.x - l.from.a.x)), hx = mean(l => Math.abs(l.hip.x)), hy = mean(l => l.hip.y);
      for (const l of L) { const s = l.left ? 1 : -1; l.z0 = z; l.x0 = x * s * (how.junta ?? 1); l.hip.set(hx * s, hy, hz); }
    }
    this.height = Math.max(...this.legs.map(l => l.from.a.y + l.hip.y)); this.root = this.axis[0].a.clone(); this.phase = 0; this.beat = 0; this.look = this.nod = this.open = this.low = this.go = this.turn = this.tilt = this.lunge = this.rise = this.shake = 0; this.seed = Math.random() * 9;
  }
  put(i, p, q) { this.bones[i].position.copy(p); this.bones[i].quaternion.copy(q); }
  /** v: metros por segundo (0 = quieto). spin: giro en radianes por segundo. Devuelve true cuando un pie toca el suelo. */
  step(dt, t, v, spin = 0) {
    // el paso se acorta al frenar y la cadencia no cambia: asi el pie apoyado siempre retrocede justo a la velocidad v
    // al correr (g) el pie apoya menos tiempo, las patas van en diagonal y el cuerpo rebota y se estira
    const H = this.how, g = this.gallop = ease(clamp((v / H.v - 1.25) / 1.1)), D = (H.apoyo ?? .62) * (1 - .36 * g), full = H.paso * this.height, run = Math.max(1, v / H.v), hold = full / (H.v * run), T = t + this.seed, pace = clamp(v / H.v), go = this.go = Math.max(pace, clamp(Math.abs(spin) / (H.giro * .5)) * .75); if (go > .02) this.phase += dt * D / hold;
    const w = this.phase * 2 * PI, rest = 1 - go, bird = this.legs[0].bird, was = this.beat, N = this.axis.length; this.beat = Math.floor(this.phase * (bird ? 2 : 4) + .5);
    // cuerpo: sube y baja con cada paso, y se hamaca hacia la pata que apoya
    const bob = Math.cos(w * 2) * go, sway = Math.sin(w) * go, base = V((sway * .018 + rest * .022 * Math.sin(T * .47)) * this.height, this.root.y - this.height * (.012 * go * (1 + bob) + .035 * go * (H.baja ?? 1)) + Math.sin(T * 1.25) * .004 * this.height - g * (.03 * Math.cos(w * 2 - 2 * PI * D) + (bird ? .05 : .01)) * this.height - this.low * (bird ? .09 : 0) * this.height, this.root.z + this.lunge), roll = new THREE.Quaternion().setFromAxisAngle(Z, -sway * (bird ? .045 : .03));
    let p = base.clone();
    this.axis.forEach((s, k) => {
      const n = k - 2, f = n < 0 ? 0 : 1 / (this.nNeck + 1), last = k === N - 1, yaw = -sway * (k === 0 ? .05 : -.03) + f * (this.look + .10 * Math.sin(T * .43) * (1 - go * .5)) + this.turn * (k < 2 ? .3 : .5 * f); let pitch = s.pitch + (H.cuello?.[k] ?? 0);
      if (n >= 0) pitch += this.rise * (last ? H.grito?.[1] ?? .55 : (H.grito?.[0] ?? .6) * (.7 + .3 * k / N)) + this.shake * (last ? 1 : .4) - (last ? H.hocico?.[1] ?? 0 : H.hocico?.[0] ?? 0) * this.low + f * (this.nod - (bird ? .30 : .12) * g - (last ? .1 : 1.5) * this.low + .05 * Math.sin(w * 2 + .9 - k * .3) * go + .035 * Math.sin(T * .8 - k * .5)); else pitch += .010 * bob - g * (bird ? .10 : .03 * Math.sin(w * 2)) - (bird ? .26 : .05) * this.low + (bird ? .13 : .03) * this.rise;
      a1.set(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)); s.q.setFromUnitVectors(s.dir, a1); if (k < 2) s.q.premultiply(roll); if (last) s.q.premultiply(q2.setFromAxisAngle(a1, this.tilt)); s.p.copy(p); this.put(s.i, s.p, s.q); p.addScaledVector(a1, s.len);
    });
    // cola: una onda que baja desde la cadera
    p = base.clone(); const nt = this.tail.length;
    this.tail.forEach((s, k) => {
      const u = k / (nt - 1), yaw = -(.05 * sway + u * ((.10 + .10 * go) * Math.sin(w - u * 2.2 + .6) * go + .16 * Math.sin(T * .55 - u * 1.7) * (H.cola ?? 1) * (1 - .6 * g) + this.turn * .8)), pitch = clamp(s.pitch * (H.recta ?? .6), -.45, .4) + u * .05 * Math.sin(w * 2 - u * 2) * go + (H.levanta ?? 0) * u + g * .12 * (1 - u) + (bird ? .20 : 0) * this.low * (1 - u) - (bird ? .16 : 0) * this.rise * (1 - u * .5);
      a1.set(-Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch)); s.q.setFromUnitVectors(s.dir, a1); s.p.copy(p); this.put(s.i, s.p, s.q); p.addScaledVector(a1, s.len);
    });
    if (this.jaw) { const h = this.axis[N - 1], j = this.jaw; q1.copy(h.q).multiply(q2.setFromAxisAngle(j.hinge, (H.boca ?? 0) * (1 - this.open))); j.p.copy(j.off).applyQuaternion(h.q).add(h.p); this.put(j.i, j.p, q1); }
    const chest = this.axis[1];
    for (const c of this.arms) { const q = c.off.clone().applyQuaternion(chest.q).add(chest.p); c.forEach((s, k) => { q1.copy(chest.q).multiply(q2.setFromAxisAngle(X, .10 * Math.sin(w * 2 + k) * go + .05 * Math.sin(T * .9 + k * 2))); this.put(s.i, q, q1); q.add(a2.copy(s.rest).applyQuaternion(q1)); }); }
    for (const L of this.legs) this.leg(L, v, spin, hold, D, go);
    return go > .1 && this.beat !== was;
  }
  leg(L, v, spin, hold, D, go) {
    const H = this.how, g = this.gallop, off = L.bird ? (L.left ? 0 : .5) : { HL: 0, FL: .25 + .22 * g, HR: .5, FR: .75 + .22 * g }[(L.front ? 'F' : 'H') + (L.left ? 'L' : 'R')], u = ((this.phase + off) % 1 + 1) % 1, [l1, l2, l3] = L.l, lt = L.l.at(-1), stance = u < D, k = stance ? u / D : (u - D) / (1 - D);
    const hip = L.hip.clone().applyQuaternion(L.from.q); hip.x = L.hip.x; hip.add(L.from.p);
    // el pie: apoyado va derecho hacia atras; en el aire vuelve por arriba
    const s = stance ? .5 - k : -.5 + ease(k), up = stance ? 0 : Math.sin(PI * Math.pow(k, .8)) * this.height * (H.alza ?? .13) * (1 + .7 * g) * go, roll = (stance ? Math.pow(clamp((k - .62) / .38), 1.5) : 1 - k) * go;
    // el cuerpo avanza y gira sobre el pie: visto desde el cuerpo, el pie recorre el arco al reves
    const tm = -s * hold, th = spin * tm, fx = L.x0, fz = L.z0 + (H.centro ?? 0) * this.height + (1 - go) * this.height * (L.left === L.front ? -.09 : .09) - v * tm, F = V(fx * Math.cos(th) - fz * Math.sin(th), L.foot.y + up + roll * lt * .32, fx * Math.sin(th) + fz * Math.cos(th)), toe = L.toe - (stance ? roll * .75 : (Math.sin(PI * clamp(k * 1.15)) * .75 + (1 - k) * .75) * go); let ankle = F;
    if (L.bird) { const mid = H.pie ?? .5, a0 = mid + .22 * go, a9 = mid - .85 * go, a = stance ? lerp(a0, a9, Math.pow(k, 1.35)) : lerp(a9, a0, ease(k)) - Math.sin(PI * k) * .35 * go; ankle = V(F.x, F.y + l3 * Math.cos(a), F.z - l3 * Math.sin(a)); }
    // rodilla: dos huesos entre la cadera y el tobillo
    const d = ankle.clone().sub(hip); let n = d.length(); d.divideScalar(n); const m = clamp(n, Math.abs(l1 - l2) * 1.05, (l1 + l2) * .994); if (m !== n) { const fix = a3.copy(d).multiplyScalar(m - n).clone(); n = m; ankle.add(fix); if (L.bird) F.add(a3.copy(F).sub(ankle).setLength(l3).add(ankle).sub(F)); }
    const bend = V(0, 0, L.front ? -1 : 1); bend.addScaledVector(d, -bend.dot(d)).normalize(); const c = (l1 * l1 + n * n - l2 * l2) / (2 * l1 * n), knee = hip.clone().addScaledVector(d, l1 * c).addScaledVector(bend, l1 * Math.sqrt(Math.max(0, 1 - c * c)));
    const P = L.bird ? [hip, knee, ankle, F] : [hip, knee, ankle], side = (L.left ? 1 : -1) * .16; P.push(V(side * Math.cos(toe), Math.sin(toe), Math.cos(toe) * .987).add(P.at(-1)));
    L.c.forEach((s, i) => { a3.copy(P[i + 1]).sub(P[i]).normalize(); q1.setFromUnitVectors(L.dirs[i], a3); this.put(s.i, P[i], q1); });
  }
}
