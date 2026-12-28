// Sonido del mundo: sale del marcador (se corre de lado y se aleja con el), y se oye apagado hasta que la puerta se abre.
export class Sound {
  constructor() { const C = window.AudioContext || window.webkitAudioContext; this.on = true; this.level = 0; if (!C) return; const c = this.ctx = new C(); this.master = c.createGain(); this.master.gain.value = 0; this.world = c.createGain(); this.fx = c.createGain(); this.lp = c.createBiquadFilter(); this.lp.type = 'lowpass'; this.lp.frequency.value = 300; this.pan = c.createStereoPanner?.() ?? c.createGain(); this.world.connect(this.lp).connect(this.pan); this.fx.connect(this.pan); this.pan.connect(this.master).connect(c.destination);
    addEventListener('pointerdown', () => this.unlock()); document.addEventListener('visibilitychange', () => document.hidden ? c.suspend() : this.used && c.resume()); }
  /** Los navegadores solo dejan sonar despues de un toque: llamar desde el click. */
  unlock() { this.used = true; if (this.ctx && this.ctx.state !== 'running') this.ctx.resume().catch(() => {}); }
  async load(url) { if (!this.ctx) return null; const r = await fetch(url); if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`); const b = await r.arrayBuffer(); return new Promise((ok, no) => this.ctx.decodeAudioData(b, ok, no)); }
  /** Cada mundo suena por su canal, y se oye solo el que se esta mirando. */
  channel() { const m = {}; if (this.ctx) for (const k of ['world', 'fx']) { m[k] = this.ctx.createGain(); m[k].gain.value = 0; m[k].connect(this[k]); } m.loop = (...a) => this.loop(m, ...a); m.shot = (...a) => this.shot(m, ...a); (this.channels ??= []).push(m); return m; }
  focus(ch) { if (!this.ctx || this.current === ch) return; this.current = ch; for (const c of this.channels) for (const k of ['world', 'fx']) c[k].gain.setTargetAtTime(c === ch ? 1 : 0, this.ctx.currentTime, .05); }
  loop(ch, buffer, from, to) { const s = this.ctx.createBufferSource(), g = this.ctx.createGain(); s.buffer = buffer; s.loop = true; s.loopStart = from; s.loopEnd = to; g.gain.value = 0; s.connect(g).connect(ch.world); s.start(0, from); return v => g.gain.setTargetAtTime(v, this.ctx.currentTime, .6); }
  shot(ch, buffer, from, dur, { gain = 1, pan = 0, rate = 1, fx = false } = {}) { if (!this.ctx || this.ctx.state !== 'running') return; const c = this.ctx, s = c.createBufferSource(), g = c.createGain(); s.buffer = buffer; s.playbackRate.value = rate; g.gain.value = gain; let out = s.connect(g); if (c.createStereoPanner) { const p = c.createStereoPanner(); p.pan.value = pan; out = out.connect(p); } out.connect(fx ? ch.fx : ch.world); s.start(0, from, dur); }
  /** visible: el marcador esta a la vista; door: 0..1; eye: posicion del ojo en unidades del marcador. */
  update(visible, door, eye) {
    if (!this.ctx) return; const t = this.ctx.currentTime, d = Math.hypot(eye.x, eye.y, eye.z), near = Math.min(1.25, Math.max(.35, 2.2 / Math.max(d, .5))); this.level = visible && this.on ? near : 0;
    this.master.gain.setTargetAtTime(this.level, t, visible ? .25 : .5); this.world.gain.setTargetAtTime(.10 + .90 * door, t, .1); this.lp.frequency.setTargetAtTime(260 * Math.pow(70, door), t, .1); this.pan.pan?.setTargetAtTime(Math.max(-.6, Math.min(.6, -eye.x / Math.max(d, .5) * .8)), t, .15);
  }
}
