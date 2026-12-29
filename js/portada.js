// La portada: una de las imagenes impresas golpea, se entreabre y alguien espia desde lo oscuro. No muestra ni nombra ningun mundo: lo que hay adentro se ve recien con la camara.
const wait = ms => new Promise(r => setTimeout(r, ms));
const EYES = [[[50, 40, 27]], [[33, 45, 19], [67, 45, 19]], [[40, 30, 11], [60, 30, 11], [36, 66, 14], [64, 66, 14]], [[50, 34, 20], [30, 56, 12], [70, 56, 12]]];      // [x %, y %, ancho %] de cada ojo: una mirada distinta por imagen, sin relacion con el mundo

/** worlds: los publicados. url(w, archivo). */
export function cover({ card, name, worlds, url }) {
  const imgs = card.querySelectorAll('img'), dark = card.querySelector('.hole'), calm = matchMedia('(prefers-reduced-motion: reduce)').matches, ask = name.textContent;
  let k = Math.floor(Math.random() * worlds.length), turn = 0, alive = true, touched = 0;
  const load = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(src); i.onerror = no; i.src = src; }), picture = w => load(url(w, 'tapa.webp')).catch(() => load(url(w, w.imageUrl))).catch(() => '');
  const look = (x, y) => { dark.style.setProperty('--x', x); dark.style.setProperty('--y', y); };
  const follow = e => { const r = dark.getBoundingClientRect(), x = e.clientX - r.left - r.width / 2, y = e.clientY - r.top - r.height * .45, d = Math.max(1, Math.hypot(x, y) / 90); touched = performance.now(); look(x / 90 / d, y / 90 / d); };
  async function play() {
    const mine = ++turn, stop = () => !alive || mine !== turn, src = await picture(worlds[k]); if (stop()) return;
    if (card.dataset.ready && !calm) { card.classList.add('out'); await wait(380); if (stop()) return; }
    imgs.forEach(i => { i.src = src; }); dark.replaceChildren(...EYES[k % EYES.length].map(([x, y, w]) => { const e = document.createElement('i'); e.style.cssText = `left:${x}%;top:${y}%;width:${w}%`; e.append(document.createElement('b')); return e; })); look(0, 0);
    card.dataset.ready = 1; card.classList.remove('out'); card.classList.add('in'); void card.offsetWidth; card.classList.remove('in'); if (calm) { card.classList.add('open'); return; }
    await wait(900); if (stop()) return; card.classList.add('knock'); await wait(900); card.classList.remove('knock'); if (stop()) return; await wait(350); if (stop()) return; card.classList.add('open');
    for (const [x, y] of [[0, 0], [-.9, .1], [.9, .1], [.2, .9], [0, 0]]) { await wait(1000); if (stop()) return; if (performance.now() - touched > 1500) look(x, y); }
    card.classList.remove('open'); await wait(800); if (!stop()) next();
  }
  const next = () => { k = (k + 1) % worlds.length; return play(); };
  card.onclick = async () => { const mine = ++turn; card.classList.remove('open', 'knock', 'out'); card.classList.add('slam'); name.textContent = '¡Sin espiar! Se mira con la cámara'; await wait(1500); card.classList.remove('slam'); if (!alive || mine !== turn) return; name.textContent = ask; if (calm) card.classList.add('open'); else next(); };
  const back = () => { if (alive && !document.hidden && !calm) { card.classList.remove('open', 'knock', 'slam'); name.textContent = ask; play(); } };
  addEventListener('pointermove', follow); addEventListener('pointerdown', follow); document.addEventListener('visibilitychange', back); play();
  return () => { alive = false; removeEventListener('pointermove', follow); removeEventListener('pointerdown', follow); document.removeEventListener('visibilitychange', back); };
}
