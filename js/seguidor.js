// Lee el cuadro de video y sigue el marcador. Corre en un hilo aparte (este mismo archivo, cargado como Worker) o, si el navegador no puede, en la pagina.
import { Tracker, canvas } from './rastreo.js';

export class Follower {
  /** pics: [[targetIndex, imagen], ...] */
  constructor(pics) { this.trackers = new Map(pics.map(([i, img]) => [i, new Tracker(img)])); this.active = -1; this.locked = false; }
  /** src: video, VideoFrame o ImageBitmap de vw x vh. s: escala de trabajo. hint: { i, H } de MindAR. Devuelve { i, H, locked }. */
  step(src, vw, vh, s, hint) {
    const w = Math.round(vw * s), h = Math.round(vh * s);
    if (w !== this.w || h !== this.h) { this.w = w; this.h = h; [this.cv, this.cx] = canvas(w, h); this.gray = new Uint8Array(w * h); this.trackers.forEach(t => t.reset()); this.locked = false; }
    let i = this.active; if (!this.locked) { if (hint) i = this.active = hint.i; else if (!this.trackers.get(i)?.last) return { i, H: null, locked: false }; } const T = this.trackers.get(i);
    // con el marcador ya agarrado alcanza con leer su zona: es menos de la mitad del cuadro
    const z = this.locked && T.area() || [-w, -h, w, h], x0 = Math.max(0, Math.floor(z[0] + w / 2)), y0 = Math.max(0, Math.floor(z[1] + h / 2)); let W = Math.min(w, Math.ceil(z[2] + w / 2)) - x0, Z = Math.min(h, Math.ceil(z[3] + h / 2)) - y0; if (W < 32 || Z < 32) { this.locked = false; T.reset(); return { i, H: null, locked: false }; }
    this.cx.drawImage(src, x0 / s, y0 / s, W / s, Z / s, 0, 0, W, Z); const d = new Uint32Array(this.cx.getImageData(0, 0, W, Z).data.buffer), g = this.gray; for (let k = 0, n = W * Z; k < n; k++) { const p = d[k]; g[k] = ((p & 255) * 77 + (p >> 8 & 255) * 150 + (p >> 16 & 255) * 29) >> 8; }
    T.frame(g, W, Z, w / 2 - x0, h / 2 - y0); const H = T.track(this.locked ? null : hint?.H); this.locked = !!H; return { i, H, locked: this.locked };
  }
}

if (typeof WorkerGlobalScope !== 'undefined' && self instanceof WorkerGlobalScope) {
  let f; self.onmessage = ({ data: m }) => {
    try { if (m.pics) { f = new Follower(m.pics); self.postMessage({ ready: true }); return; } const t = performance.now(), r = f.step(m.frame, m.vw, m.vh, m.s, m.hint); m.frame.close(); self.postMessage({ ...r, ms: performance.now() - t }); }
    catch (e) { m.frame?.close?.(); self.postMessage({ error: String(e?.message || e) }); }
  };
}
