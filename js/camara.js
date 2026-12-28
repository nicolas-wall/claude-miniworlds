// Camara de realidad aumentada: MindAR encuentra la imagen, rastreo.js la sigue, y el mundo se dibuja sobre el MISMO cuadro de video que se midio.
import * as THREE from 'three';
import { Focal, Smooth, quad, at3, eyeFrom } from './rastreo.js';
import { Follower } from './seguidor.js';

const MAX = 640, HOLD = 260, wait = ms => new Promise(r => setTimeout(r, ms));

export class ARCamera {
  /** targets: Map(targetIndex -> imagen del marcador). onFound(i) y onLost(i) avisan cuando aparece o se pierde. */
  constructor({ MindARThree, container, bundle, targets, onFound, onLost }) {
    Object.assign(this, { container, onFound, onLost, active: -1, lastOk: 0, stats: { track: 0, ms: 0, locked: 0, frames: 0 } });
    this.targets = targets; this.shape = new Map([...targets].map(([i, m]) => { const h = m.height / m.width / 2; return [i, [[-.5, h], [.5, h], [.5, -h], [-.5, -h]]]; })); this.mind = new MindARThree({ container, imageTargetSrc: bundle, uiScanning: 'no', uiLoading: 'no', uiError: 'no' });
    this.renderer = this.mind.renderer; this.scene = new THREE.Scene(); this.camera = new THREE.PerspectiveCamera(); this.stage = new THREE.Group(); this.stage.visible = false; this.scene.add(this.stage);
    this.corners = new Smooth(5, 2); this.eye = new Smooth(2.5, 14, 2);      // poco filtro a proposito: la medicion ya es estable, y suavizar de mas hace que el fondo se arrastre
  }
  async start() {
    // MindAR se traga el motivo cuando la camara falla: lo guardo para poder explicarlo
    const md = navigator.mediaDevices, gum = md.getUserMedia.bind(md); let why = null; md.getUserMedia = c => gum(c).catch(e => { why = e; throw e; });
    const m = this.mind, resize = m.resize.bind(m); let fixed = false;
    m.resize = () => { if (m.controller && !fixed) { fixed = true; this.adapt(m.controller); } resize(); };      // MindAR llama a resize justo despues de crear el detector
    try { await m.start(); } catch (e) { throw why || e || new Error('La cámara no respondió.'); } finally { md.getUserMedia = gum; }
    const v = this.video = m.video; await this.hire(); this.front = this.newTex(); this.back = this.newTex(); this.cover = { value: new THREE.Vector2(1, 1) };
    const bg = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { map: this.map = { value: this.front }, cover: this.cover }, vertexShader: 'uniform vec2 cover; varying vec2 u; void main() { u = 0.5 + position.xy * 0.5 * cover; gl_Position = vec4(position.xy, 0.0, 1.0); }', fragmentShader: 'uniform sampler2D map; varying vec2 u; void main() { gl_FragColor = vec4(texture2D(map, u).rgb, 1.0); }' })); bg.frustumCulled = false; bg.renderOrder = -10; this.scene.add(bg);
    this.fresh = true; if (v.requestVideoFrameCallback) { const f = () => { this.fresh = true; v.requestVideoFrameCallback(f); }; v.requestVideoFrameCallback(f); } else this.poll = -1;
  }
  adapt(c) {
    // lente tipica de telefono (unos 64 grados en el lado largo); MindAR supone 45 y por eso no le cierra la perspectiva
    const f = Math.max(c.inputWidth, c.inputHeight) * .8, K = c.projectionTransform; K[0][0] = K[1][1] = f; c.projectionMatrix = c._glProjectionMatrix({ projectionTransform: K, width: c.inputWidth, height: c.inputHeight, near: 10, far: 1e5 });
    const track = c._trackAndUpdate.bind(c);
    c._trackAndUpdate = async (input, last, i) => {
      if (this.locked && i === this.active) { for (let k = 0; k < 4 && this.locked; k++) await wait(45); return this.locked ? last : null; }      // ya lo sigue el rastreo fino: MindAR descansa y libera la placa
      const m = await track(input, last, i); if (m && this.shape.has(i)) this.hint = { i, t: performance.now(), H: this.fromMind(m, i, c) }; return m;
    };
  }
  /** Matriz de MindAR -> homografia en pixeles centrados del cuadro reducido. */
  fromMind(m, i, c) {
    const [w, h] = c.markerDimensions[i], f = c.projectionTransform[0][0], v = this.mind.video, rot = v.videoWidth === c.inputHeight && v.videoHeight === c.inputWidth && c.inputWidth !== c.inputHeight, s = this.scaleOf(v);
    const p = (x, y) => { const X = (x + .5) * w, Y = h / 2 - y * w, z = m[2][0] * X + m[2][1] * Y + m[2][3], a = f * (m[0][0] * X + m[0][1] * Y + m[0][3]) / z, b = f * (m[1][0] * X + m[1][1] * Y + m[1][3]) / z; return (rot ? [b, -a] : [a, b]).map(q => q * s); }, C = this.shape.get(i); return quad(C, C.map(q => p(...q)));
  }
  scaleOf(v) { return Math.min(1, MAX / Math.max(v.videoWidth, v.videoHeight)); }

  newTex() { return Object.assign(new THREE.Texture(this.video), { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false }); }
  /** Prepara el hilo de seguimiento. Si algo falla, el seguimiento corre en la pagina. */
  async hire() {
    try {
      if (typeof OffscreenCanvas === 'undefined' || new URLSearchParams(location.search).has('sinhilo')) throw new Error('sin OffscreenCanvas'); const w = new Worker(new URL('./seguidor.js', import.meta.url), { type: 'module' }), pics = await Promise.all([...this.targets].map(async ([i, img]) => [i, await createImageBitmap(img)]));
      await new Promise((ok, no) => { w.onmessage = e => e.data.ready ? ok() : no(new Error(e.data.error)); w.onerror = e => no(new Error(e.message || 'no cargo el hilo')); setTimeout(() => no(new Error('el hilo no respondio')), 8000); w.postMessage({ pics }, pics.map(p => p[1])); });
      w.onmessage = e => { if (this.worker !== w) return; if (e.data.error) return this.fire(e.data.error); this.result = e.data; }; w.onerror = e => this.fire(e.message); this.worker = w;
    } catch (e) { this.fire(e.message); }
  }
  fire(why) { console.warn('Seguimiento en la pagina:', why); this.worker?.terminate(); this.worker = null; this.busy = null; this.result = null; this.follower = new Follower([...this.targets]); }

  /** Una vez por cuadro de pantalla. Devuelve true si el marcador esta a la vista. */
  update(now) {
    const v = this.video; if (this.poll !== undefined && v.currentTime !== this.poll) { this.poll = v.currentTime; this.fresh = true; }
    if (this.result) { const r = this.result; this.result = null; this.apply(r); } if (this.busy && now - this.busy.t > 1500) this.fire('dejo de responder');
    if (this.fresh && !this.busy && v.videoWidth && v.readyState > 1) { this.fresh = false; this.submit(now); }
    const cw = this.container.clientWidth, ch = this.container.clientHeight, k = Math.max(cw / v.videoWidth, ch / v.videoHeight); this.cover.value.set(cw / (v.videoWidth * k), ch / (v.videoHeight * k)); const vis = this.active >= 0; if (vis) this.project(cw, ch, k); return vis;
  }
  /** Toma el cuadro actual: una copia para mostrar y otra para medir. Se muestra recien cuando vuelve su medicion, asi nunca se desfasan. */
  submit(now) {
    const v = this.video, vw = v.videoWidth, vh = v.videoHeight, s = this.scaleOf(v), w = Math.round(vw * s), h = Math.round(vh * s); if (w !== this.w || h !== this.h) { Object.assign(this, { w, h, s }); this.focal = new Focal(Math.max(w, h) * .8); this.corners.reset(); this.eye.reset(); }
    this.back.needsUpdate = true; this.renderer.initTexture(this.back); const hint = this.hint && now - this.hint.t < 200 ? { i: this.hint.i, H: this.hint.H } : null; this.busy = { t: now, hint: hint && now - this.hint.t < 90 ? hint : null };
    if (!this.worker) { const t = performance.now(), r = this.follower.step(v, vw, vh, s, hint); return this.apply({ ...r, ms: performance.now() - t }); }
    const send = f => this.worker ? this.worker.postMessage({ frame: f, vw, vh, s, hint }, [f]) : f.close(), slow = () => createImageBitmap(v).then(send).catch(e => this.fire(e.message));
    if (typeof VideoFrame === 'undefined' || this.noVF) slow(); else { let f; try { f = new VideoFrame(v); if (f.displayWidth !== vw || f.displayHeight !== vh) throw 0; } catch { f?.close?.(); this.noVF = true; return void slow(); } send(f); }
  }
  apply({ i, H, locked, ms }) {
    const { t: now, hint } = this.busy; this.busy = null; [this.front, this.back] = [this.back, this.taken === this.front ? this.newTex() : this.front]; this.map.value = this.front; const dt = Math.min(.2, Math.max(.008, (now - (this.tf || now - 33)) / 1000)); this.tf = now;
    this.locked = locked; const st = this.stats; st.frames++; if (locked) st.locked++; if (H) st.ms += (ms - st.ms) * .05; const good = !!H; if (good) this.lastFine = now; if (!H && hint && now - (this.lastFine || 0) > 600 && (this.active < 0 || hint.i === this.active)) { i = hint.i; H = hint.H; }      // si el rastreo fino no puede (mucho desenfoque), alcanza con lo de MindAR
    if (H) {
      const C = this.shape.get(i); if (this.active !== i) { this.seen = this.seen?.i === i ? { i, n: this.seen.n + 1 } : { i, n: 1 }; if (this.seen.n < 3) return; if (this.active >= 0) this.onLost?.(this.active); this.active = i; this.seen = null; this.corners.reset(); this.eye.reset(); this.onFound?.(i); }
      this.lastOk = now; if (good) this.focal.add(H); const c = this.corners.push(C.flatMap(q => at3(H, ...q)), dt); this.Hs = quad(C, [0, 2, 4, 6].map(k => [c[k], c[k + 1]])) || H; this.e = this.eye.push(eyeFrom(H, this.focal.value), dt);
    } else if (this.active >= 0 && now - this.lastOk > HOLD) { const l = this.active; this.active = -1; this.corners.reset(); this.eye.reset(); this.onLost?.(l); }
  }
  /** Camara exacta: mira desde el ojo suavizado y hace que el plano del papel caiga justo sobre el marcador en el video. */
  project(cw, ch, k) {
    const H = this.Hs, [ex, ey, ez] = this.e, d = Math.hypot(ex, ey, ez), q = d / ez, a = k / this.s * 2 / cw * q, b = -k / this.s * 2 / ch * q, n = .06, f = 60, al = (f + n) / (f - n), be = -2 * f * n / (f - n);
    const row = (h0, h1, h2, s) => [h0 * ez * s, h1 * ez * s, -(h0 * ex + h1 * ey + h2) * s, h2 * ez * s], X = row(H[0], H[1], H[2], a), Y = row(H[3], H[4], H[5], b), W = row(H[6], H[7], H[8], q), cam = this.camera;
    cam.position.set(ex, ey, ez); cam.up.set(0, 1, 0); cam.lookAt(0, 0, 0); cam.updateMatrixWorld(true); cam.projectionMatrix.set(...X, ...Y, W[0] * al, W[1] * al, W[2] * al, W[3] * al + be, ...W).multiply(cam.matrixWorld); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
  }
  /** Foto del papel en este momento, para las hojas de la puerta: textura + homografia a coordenadas de textura. */
  snapshot() {
    const map = this.taken = this.front;      // el cuadro que se esta mostrando pasa a ser de la puerta
    const H = this.Hs, w = this.w, h = this.h; return { map, H: new THREE.Matrix3().set(H[0] / w + H[6] / 2, H[1] / w + H[7] / 2, H[2] / w + H[8] / 2, -H[3] / h + H[6] / 2, -H[4] / h + H[7] / 2, -H[5] / h + H[8] / 2, H[6], H[7], H[8]) };
  }
}
