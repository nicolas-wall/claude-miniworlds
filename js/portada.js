// La portada: una de las imagenes impresas se abre como puerta y muestra un vistazo del mundo que tiene adentro. Pasa de un mundo a otro; al tocarla, salta al siguiente.
const wait = ms => new Promise(r => setTimeout(r, ms)), LEN = 5, SWAY = .24;      // el video dura 5 s y su camara se hamaca .24 radianes: la tarjeta gira igual, por eso parece una ventana

/** worlds: los que tienen vistazo. url(w, archivo). night: si afuera es de noche. first: carpeta del mundo con el que arranca. */
export function cover({ card, name, worlds, url, night, first }) {
  const [frame, left, right] = card.querySelectorAll('img'), video = card.querySelector('video'), calm = matchMedia('(prefers-reduced-motion: reduce)').matches, light = calm || navigator.connection?.saveData;
  let k = Math.max(0, worlds.findIndex(w => w.folder === first + '/')), turn = 0, raf = 0, alive = true;
  const load = src => new Promise(ok => { const i = new Image(); i.onload = i.onerror = ok; i.src = src; });
  function sway() { const t = Math.min(LEN, video.currentTime); card.style.setProperty('--tilt', (video.paused ? 0 : -SWAY * Math.sin(2 * Math.PI * t / LEN)) + 'rad'); raf = requestAnimationFrame(sway); }
  async function play() {
    const mine = ++turn, w = worlds[k], clip = 'vistazo-' + (night() ? 'noche' : 'dia'), stop = () => !alive || mine !== turn, still = url(w, clip + '.webp');
    card.classList.remove('open'); await Promise.all([load(url(w, 'tapa.webp')), load(still), wait(card.dataset.ready ? 650 : 0)]); if (stop()) return;
    if (card.dataset.ready && !calm) { card.classList.add('out'); await wait(380); if (stop()) return; }
    for (const i of [frame, left, right]) i.src = url(w, 'tapa.webp'); name.textContent = w.title; video.pause(); video.removeAttribute('src'); video.poster = still; if (!light) video.src = url(w, clip + '.mp4'); video.load();
    card.dataset.ready = 1; card.classList.remove('out'); card.classList.add('in'); void card.offsetWidth; card.classList.remove('in'); if (calm) { card.classList.add('open'); return; }
    await wait(1300); if (!light) await Promise.race([wait(3000), new Promise(r => video.readyState > 3 ? r() : video.addEventListener('canplaythrough', r, { once: true }))]); if (stop()) return;
    card.classList.add('open'); video.play().catch(() => {});      // en modo ahorro el iPhone no deja: queda la foto
    await wait(LEN * 1000 - 500); if (stop()) return; next();
  }
  const next = () => { k = (k + 1) % worlds.length; return play(); };
  card.onclick = next; if (!calm) sway(); play(); document.addEventListener('visibilitychange', () => { if (alive && !document.hidden && !calm) play(); });
  return () => { alive = false; cancelAnimationFrame(raf); video.pause(); video.removeAttribute('src'); video.load(); };
}
