# Arte del parasol "Acá adentro está todo bien": cartón de 1300 x 600 mm. Los primeros 1000 x 600 son la imagen que sigue la cámara (y donde se abre el auto); la columna de la derecha lleva marca y QR y queda siempre a la vista.
# Tambien saca la tela de los asientos y los carteles que usa la escena. Uso: arte.py <dir_trabajo>. Necesita Chrome y conexion (tipografia de Google Fonts).
# LA MARCA ES FICTICIA: para un cliente real se cambian MARCA, RUBRO, los textos y los colores de aca abajo.
import sys, os, math, random, subprocess, pathlib, base64
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.abspath(sys.argv[1]); MUNDOS = os.path.abspath(os.path.join(HERE, '..', '..', 'mundos')); DST = os.path.join(MUNDOS, 'auto'); os.makedirs(DST, exist_ok=True); os.makedirs(WORK, exist_ok=True)
MARCA, RUBRO = 'Boya', 'Seguros de auto'
NAVY, CORAL, SUN, CREAM, AQUA = '#0C2238', '#FF4F2E', '#FFC021', '#FFF3DC', '#19B5B0'
CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
FONT = '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wdth,wght@12..96,75..100,400..800&display=block" rel="stylesheet">'
CSS = "*{margin:0}svg{display:block}text{font-family:'Bricolage Grotesque';font-weight:800;font-stretch:75%}"

def chrome(html, out, w, h, scale=1, alpha=False):
    src = os.path.join(WORK, pathlib.Path(out).stem + '.html'); open(src, 'w', encoding='utf-8').write(html); url = pathlib.Path(src).as_uri(); base = [CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--virtual-time-budget=9000', f'--user-data-dir={WORK}/perfil']
    kind = [f'--print-to-pdf={out}', '--no-pdf-header-footer'] if out.endswith('.pdf') else [f'--screenshot={out}', f'--window-size={w},{h}', f'--force-device-scale-factor={scale}'] + (['--default-background-color=00000000'] if alpha else [])
    subprocess.run(base + kind + [url], check=True, capture_output=True); print(out, os.path.getsize(out))
page = lambda body, extra='': f'<!DOCTYPE html><meta charset="utf-8">{FONT}<style>{CSS}{extra}</style>{body}'

# ── tela de asiento de colectivo: figuras sueltas, ninguna igual a otra. Es lo que mas agarra el rastreador
def tela(rng, w, h, n, wrap=False, big=1.):
    pts = []; out = []; tries = 0
    while len(pts) < n and tries < 60000:
        tries += 1; x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.choice((13, 17, 22, 28)) * big
        dist = lambda a, b, c: math.hypot(min(abs(a - x), w - abs(a - x)) if wrap else a - x, min(abs(b - y), h - abs(b - y)) if wrap else b - y) > (c + r) * .93
        if all(dist(*p) for p in pts): pts.append((x, y, r))
    for i, (x, y, r) in enumerate(pts):
        c = rng.choice((CREAM, CREAM, CORAL, SUN, AQUA)); a = rng.uniform(0, 360); s = r / 20; k = rng.randrange(7); t = 5.5
        g = {0: f'<path d="M-19 0q5-14 10 0t10 0 10 0 8-4" fill="none" stroke="{c}" stroke-width="{t}" stroke-linecap="round"/>', 1: f'<path d="M-15 11L0-16 16 12z" fill="{c}"/>', 2: f'<circle r="11" fill="none" stroke="{c}" stroke-width="{t}"/>', 3: f'<path d="M-16-8H14M-10 1H18M-16 10H6" stroke="{c}" stroke-width="{t}"/>',
             4: f'<path d="M-14 0H14M0-14V14" stroke="{c}" stroke-width="{t + 1}"/>', 5: f'<path d="M-15 6A15 15 0 0 1 15 6z" fill="{c}"/>', 6: f'<path d="M-17 9L-8-9 1 9 10-9 18 7" fill="none" stroke="{c}" stroke-width="{t}" stroke-linejoin="round"/>'}[k]
        for dx in ((-w, 0, w) if wrap else (0,)):
            for dy in ((-h, 0, h) if wrap else (0,)):
                if not wrap or (-40 * big < x + dx < w + 40 * big and -40 * big < y + dy < h + 40 * big): out.append(f'<g transform="translate({x + dx:.1f} {y + dy:.1f}) rotate({a:.0f}) scale({s:.2f})">{g}</g>')
    return ''.join(out)

def pato(x, y, k, flip=1): return f'''<g transform="translate({x} {y}) scale({k * flip} {k})" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round"><path d="M-52-14C-70-30-66-40-56-38-40-34-30-30-14-32-30-50-26-84 4-86 32-87 44-62 34-42 54-30 54 0 26 8H-26C-50 6-58-4-52-14z" fill="{SUN}"/><path d="M32-66c14-6 26-4 30 2-6 8-18 12-30 8z" fill="{CORAL}"/><circle cx="14" cy="-64" r="5" fill="{NAVY}" stroke="none"/><path d="M-32-14c12 10 32 8 38-8" fill="none"/></g>'''
def pino(x, y, k, rot): return f'''<g transform="translate({x} {y}) rotate({rot}) scale({k})" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round"><path d="M0-96V0" fill="none" stroke-width="4"/><path d="M0-6L30 34H18L44 72H28L56 114H12V136H-12V114H-56L-28 72H-44L-18 34H-30z" fill="{AQUA}"/><circle cy="10" r="5" fill="{CREAM}"/><path d="M-22 96H22M-14 60H16" stroke="{CREAM}" stroke-width="6"/></g>'''
def logo(x, y, k, ink=NAVY, bg=CREAM):      # salvavidas con la B
    seg = ''.join(f'<path d="M0-62A62 62 0 0 1 {62 * math.sin(math.radians(42)):.2f} {-62 * math.cos(math.radians(42)):.2f}" transform="rotate({a - 21})" fill="none" stroke="{CORAL}" stroke-width="34"/>' for a in (45, 135, 225, 315))
    return f'<g transform="translate({x} {y}) scale({k})"><circle r="62" fill="none" stroke="{ink}" stroke-width="44"/><circle r="62" fill="none" stroke="#fff" stroke-width="34"/>{seg}</g>'

def asiento(cx, top, w, seed, tilt):
    r = random.Random(seed); h = 640 - top; L, R = cx - w / 2, cx + w / 2; hw = w * .27; clip = f'as{seed}'
    back = f'M{L + 34} {top + 118}Q{L + 40} {top + 82} {L + 84} {top + 80}H{R - 84}Q{R - 40} {top + 82} {R - 34} {top + 118}Q{R - 6} {top + 230} {R + 4} 660H{L - 4}Q{L + 6} {top + 230} {L + 34} {top + 118}z'
    head = f'M{cx - hw} {top + 14}Q{cx - hw + 4} {top - 22} {cx - hw + 42} {top - 24}H{cx + hw - 42}Q{cx + hw - 4} {top - 22} {cx + hw} {top + 14}L{cx + hw + 7} {top + 46}Q{cx + hw + 4} {top + 66} {cx + hw - 20} {top + 66}H{cx - hw + 20}Q{cx - hw - 4} {top + 66} {cx - hw - 7} {top + 46}z'
    return f'''<g transform="rotate({tilt} {cx} 600)"><clipPath id="{clip}"><path d="{back}"/><path d="{head}"/></clipPath><path d="M{cx - 40} {top + 50}V{top + 96}M{cx + 40} {top + 50}V{top + 96}" stroke="{NAVY}" stroke-width="22"/><path d="M{cx - 40} {top + 60}V{top + 90}M{cx + 40} {top + 60}V{top + 90}" stroke="{CREAM}" stroke-width="9"/>
      <path d="{back}" fill="{NAVY}" stroke="{NAVY}" stroke-width="16"/><path d="{head}" fill="{NAVY}" stroke="{NAVY}" stroke-width="16"/><g clip-path="url(#{clip})"><g transform="translate({L - 10} {top - 30})">{tela(r, w + 20, h + 40, 150)}</g>
      <path d="M{L - 10} {top + 60}H{L + 62}Q{L + 40} {top + 260} {L + 58} 660H{L - 20}zM{R + 10} {top + 60}H{R - 62}Q{R - 40} {top + 260} {R - 58} 660H{R + 20}z" fill="{CORAL}" stroke="{NAVY}" stroke-width="9"/></g></g>'''

def ilustracion():
    r = random.Random(8); rays = ''; a = -8
    while a < 190:      # rayos de sol de anchos distintos, desde una esquina
        w = r.uniform(3, 9); p = lambda d: (1090 + 1700 * math.cos(math.radians(180 - d + 28)), -120 + 1700 * math.sin(math.radians(180 - d + 28))); (x0, y0), (x1, y1) = p(a), p(a + w); rays += f'<path d="M1090-120L{x0:.0f} {y0:.0f} {x1:.0f} {y1:.0f}z"/>'; a += w + r.uniform(4, 11)
    wheel = f'''<g transform="translate(772 468) rotate(-9)"><ellipse rx="132" ry="118" fill="none" stroke="{NAVY}" stroke-width="42"/><ellipse rx="132" ry="118" fill="none" stroke="{CREAM}" stroke-width="22"/><g stroke="{NAVY}" stroke-width="7">{''.join(f'<path d="M0-108V-129" transform="rotate({q}) scale(1.03 1)"/>' for q in (-64, -52, -40, 38, 50, 62, 74))}</g><path d="M-126 6Q-60-20-46-30H46Q60-20 126 6L120 34Q60 24 44 44L30 112H-30L-44 44Q-60 24-120 34z" fill="{SUN}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round"/><circle r="27" cy="8" fill="{NAVY}"/><circle r="15" cy="8" fill="none" stroke="{CREAM}" stroke-width="6"/></g>'''
    cup = f'<g transform="translate(486 508) rotate(3)" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"><path d="M-34-62H34L25 34H-25z" fill="{CREAM}"/><path d="M-31-28H31L28 8H-28z" fill="{CORAL}"/><path d="M-40-76H40V-60H-40z" fill="{AQUA}"/><path d="M-10-94q-14-14 0-26t0-26M14-94q-14-14 0-26" fill="none" stroke-linecap="round"/></g>'
    dash = f'''<path d="M-10 556Q250 510 480 530T1010 540V610H-10z" fill="{AQUA}" stroke="{NAVY}" stroke-width="12"/><path d="M40 566Q90 556 150 551L154 566Q96 571 44 581zM196 547Q240 542 296 540L298 555Q246 557 200 562z" fill="{NAVY}"/><g stroke="{CREAM}" stroke-width="4" stroke-dasharray="13 9" fill="none"><path d="M-10 592Q250 556 480 574T1010 584"/></g><path d="M560 556h86l-7 24h-74z" fill="{CREAM}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/><path d="M574 566h44M573 573h28" stroke="{NAVY}" stroke-width="3.5"/>'''
    mirror = f'''<path d="M836-10L842 40" stroke="{NAVY}" stroke-width="22"/><path d="M728 34Q846 12 962 38 974 60 958 92 846 104 734 88 716 62 728 34z" fill="{NAVY}"/><path d="M742 46Q846 28 948 50 954 64 946 80 846 90 746 76 736 60 742 46z" fill="{AQUA}"/><path d="M776 74L800 40M796 76L822 38M900 82L926 46" stroke="{CREAM}" stroke-width="8"/>'''
    gota = f'<g stroke="{NAVY}" stroke-width="6" stroke-linejoin="round"><path d="M0 452Q34 446 46 466T50 520Q50 538 38 538T27 520 14 494 0 498z" fill="#4FC3F7"/><path d="M38 556q-17 24-1 33 17 3 15-13-2-9-14-20z" fill="#4FC3F7"/></g>'
    return f'''<rect width="1000" height="600" fill="{SUN}"/><g fill="#FFD766">{rays}</g>
      <path d="M46 40Q500 8 954 40 976 200 986 420H14Q24 200 46 40z" fill="{CREAM}" stroke="{NAVY}" stroke-width="14"/><path d="M22 352Q500 326 978 352L986 430H14z" fill="{CORAL}" stroke="{NAVY}" stroke-width="10"/>
      {asiento(262, 356, 370, 3, -1.5)}{asiento(748, 344, 372, 5, 1.2)}{mirror}{pino(866, 176, .92, 11)}
      <g fill="{NAVY}"><text x="76" y="183" font-size="151" letter-spacing="-3">Acá adentro</text><text x="74" y="307" font-size="151" letter-spacing="-3">está todo bien.</text></g>
      {wheel}{cup}{dash}{pato(362, 548, .92)}{gota}<rect x="4" y="4" width="992" height="592" fill="none" stroke="{NAVY}" stroke-width="8"/>'''

qr = 'data:image/png;base64,' + base64.b64encode(open(os.path.join(MUNDOS, 'qr.png'), 'rb').read()).decode()
def columna(): return f'''<g transform="translate(1000 0)"><rect width="300" height="600" fill="{NAVY}"/>{logo(66, 74, .50)}<text x="112" y="92" font-size="78" fill="{CREAM}">{MARCA}</text><text x="28" y="152" font-size="27" fill="{SUN}" style="font-weight:600">{RUBRO}</text>
    <text x="27" y="238" font-size="60" fill="{CREAM}" letter-spacing="-1">¿Seguro?</text><text x="28" y="280" font-size="25.5" fill="{CREAM}" style="font-weight:600">Escaneá y apuntá al dibujo.</text>
    <rect x="26" y="306" width="248" height="248" rx="10" fill="#fff"/><image href="{qr}" x="34" y="314" width="232" height="232" style="image-rendering:pixelated"/><path d="M0 0V600" stroke="{NAVY}" stroke-width="2"/></g>'''
svg = lambda w, body, css: f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 600" style="{css}">{body}</svg>'
if __name__ == '__main__':
    want = sys.argv[2:]; go = lambda k: not want or k in want; ILU = ilustracion(); FULL = ILU + columna()
    if go('marcador'):
        chrome(page(svg(1000, ILU, 'width:1000px;height:600px')), f'{WORK}/marcador.png', 1000, 600, 2); Image.open(f'{WORK}/marcador.png').convert('RGB').quantize(128, dither=0).save(f'{DST}/marcador.png', optimize=True); print('marcador', os.path.getsize(f'{DST}/marcador.png'))
        chrome(page(svg(1300, FULL, 'width:1300px;height:600px')), f'{WORK}/parasol.png', 1300, 600, 1)
    if go('pdf'):
        chrome(page(svg(1300, FULL, 'width:1300mm;height:600mm'), '@page{size:1300mm 600mm;margin:0}'), f'{MUNDOS}/parasol-imprenta.pdf', 0, 0)
        chrome(page(f'<div style="padding:28mm 8.5mm 0">{svg(1300, FULL, "width:280mm;height:129.23mm")}<p style="font:400 11pt/1.5 \'Bricolage Grotesque\';margin-top:7mm;color:#222">Muestra a escala del parasol (el real mide 130 × 60 cm). Escaneá el código, activá la cámara y apuntá al dibujo.</p></div>', '@page{size:297mm 210mm;margin:0}'), f'{MUNDOS}/marcadores-auto.pdf', 0, 0)
    if go('tela'): chrome(page(f'<svg width="1024" height="1024" viewBox="0 0 400 400"><rect width="400" height="400" fill="{NAVY}"/>{tela(random.Random(3), 400, 400, 170, True)}</svg>'), f'{WORK}/tela.png', 1024, 1024)
    if go('carteles'):      # tres renglones de 1024 x 256: pregunta, respuesta, y la vuelta del salvavidas
        T = lambda s, y, z, c: f'<text x="512" y="{y}" font-size="{z}" text-anchor="middle" fill="{c}" stroke="{NAVY}" stroke-width="26" stroke-linejoin="round" paint-order="stroke">{s}</text>'
        ring = ''.join(f'<rect x="{q * 256 + 64}" y="512" width="128" height="256" fill="{CORAL}"/>' for q in range(4)) + ''.join(f'<text x="{q * 256 + 256}" y="{512 + 128 + 25}" font-size="66" text-anchor="middle" fill="{NAVY}">{s}</text>' for q, s in ((0, MARCA), (2, MARCA)))
        chrome(page(f'<svg width="1024" height="768" viewBox="0 0 1024 768">{T("¿Tu seguro", 112, 138, CREAM)}{T("cubre esto?", 230, 138, CREAM)}{T(MARCA + ", sí.", 440, 210, SUN)}<rect y="512" width="1024" height="256" fill="#fff"/>{ring}</svg>'), f'{WORK}/carteles.png', 1024, 768, 1, True); Image.open(f'{WORK}/carteles.png').save(f'{DST}/carteles.webp', quality=88, exact=True)
