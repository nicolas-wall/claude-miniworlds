# El campamento: tiendas, fogata, mapa de estrellas, regalos y los Reyes durmiendo. Mismas medidas que gente.py: el espectador esta hacia -y.
from gente import *

CREAM = (.80, .70, .52, TRAMA, 0.)


def rim(a, w, d, n=.55): f = lambda v: math.copysign(abs(v) ** n, v); return w * f(math.cos(a)), d * f(math.sin(a))


def tent(name, w, d, pk, ev, ridge, col, opening, seg=132, stripes=22, sq=.55):
    """tienda real: techo que cuelga de la cumbrera, cenefa con borlas y paredes con pliegues; opening: medio angulo del frente abierto"""
    p = Part(); col = of(col, TRAMA); rg = random.Random(len(name)); R = lambda j: rim(j / seg * 2 * PI, w, d, sq); K = 16
    band = lambda j: col if int((j + .5) / seg * stripes) % 2 else CREAM; P = []
    for i in range(K + 1):
        t = i / K; row = []
        for j in range(seg): x, y = R(j); tx = clamp(x / w * 1.5, -1, 1) * ridge; s = (j / seg * stripes) % 1; row.append(Vector((lerp(tx, x, t), lerp(0, y, t), ev + (pk - ev) * (1 - t) ** 1.55 - .045 * math.sin(PI * s) * t * (1.25 - t))))
        P.append(row)
    L = 2 * PI * (w + d) / 2; uv = lambda i, j: (j / seg * L, i / K * 1.2); sheet(p, P, lambda i, j: TRIM if i == K - 1 else band(j), uv, True)
    loop(p, of(GOLD, PELO), [q + Vector((0, 0, -.004)) for q in P[-1]], .017, 6, 20)
    V = [[Vector((P[-1][j].x * (1.012 + .012 * h), P[-1][j].y * (1.012 + .012 * h), P[-1][j].z - h * (.085 + .085 * math.sin(PI * ((j / seg * stripes) % 1)) ** .7))) for j in range(seg)] for h in (0, .3, .72, .86, 1)]; sheet(p, V, lambda i, j: TRIM if i == 3 else CREAM if int((j + .5) / seg * stripes) % 2 else col, lambda i, j: (j / seg * L, i * .04), True)
    for k in range(stripes): q = V[-1][int(k / stripes * seg)]; tassel(p, q + Vector((0, 0, -.002)), (.80, .47, .07) if k % 2 else col, .075, .016)
    # paredes: van por dentro del alero, y dejan el frente abierto
    a0 = -PI / 2 + opening; a1 = 3 * PI / 2 - opening; N_, H = 150, 10; W = []
    for i in range(H + 1):
        h = i / H; row = []
        for j in range(N_ + 1): a = lerp(a0, a1, j / N_); x, y = rim(a, w * .955, d * .955, sq); f = 1 + .030 * math.sin(j * .92) * (.35 + .65 * h) + .012 * math.sin(j * .37 + 1) * h; row.append(Vector((x * f, y * f, lerp(ev + .01, .004, h))))
        W.append(row)
    inner = lambda j: abs(j / N_ - .5) < .20 and sq < 1; sheet(p, W, lambda i, j: mul(col, .34) if inner(j) else TRIM if i == H - 1 else mul(col, .9) if int(j / N_ * stripes * .8) % 2 else mul(CREAM, .92), lambda i, j: (j / N_ * L, i * ev / H))
    for s, q in ((1, W[0][0]), (-1, W[0][-1])):                         # cortinas atadas a los lados del frente
        c = Vector((q.x, q.y, 0)); limb(p, col, [c + Vector((-s * .05, -.01, ev)), c + Vector((-s * .06, -.02, ev * .78)), c + Vector((s * .02, -.02, ev * .46)), c + Vector((-s * .01, -.02, ev * .20)), c + Vector((-s * .02, -.02, .03))], [.135, .120, .050, .095, .125], 26, 9, .16); loop(p, GOLD, circle(c + Vector((s * .02, -.02, ev * .46)), .060, .060, 20), .014, 8, 10); tassel(p, c + Vector((s * .02, -.085, ev * .45)), (.80, .47, .07), .11, .022)
        limb(p, WOOD, [c + Vector((s * .05, -.03, 0)), c + Vector((s * .05, -.03, ev + .02))], [.026, .024], 10); blob(p, GOLD, c + Vector((s * .05, -.03, ev + .05)), .036, 12)
    for x in ({-ridge, ridge} if ridge else {0}):                        # remates y banderines
        limb(p, WOOD, [(x, 0, pk - .06), (x, 0, pk + .30)], [.020, .014], 8); blob(p, GOLD, (x, 0, pk + .02), (.050, .050, .034), 16); blob(p, GOLD, (x, 0, pk + .31), .030, 12); fl = [[Vector((x + .02 + .34 * u, .035 * math.sin(u * 6), pk + .27 - v * .17 * (1 - u) - .085 * u - .02 * math.sin(u * 5))) for v in (0, .5, 1)] for u in (i / 9 for i in range(10))]; sheet(p, fl, lambda i, j: TRIM if i == 0 else col, lambda i, j: (i * .04, j * .08))
    for a in (.30, .70, 1.30, 1.70):                                     # vientos y estacas
        x, y = rim(a * PI, w, d, sq); q = Vector((x * 1.30, y * 1.34 - .02, .02)); limb(p, (.62, .50, .32, PELO, 0), [(x, y, ev), Vector((x, y, ev)).lerp(q, .5) - Vector((0, 0, .03)), q], [.007] * 3, 5, 4); limb(p, WOOD, [q + Vector((x * .03, y * .03, -.03)), q - Vector((x * .02, y * .02, -.075))], [.016, .020], 7, 2)
    return p


def rug(p, x, y, w, d, col, kil, z=.010, rot=0.):
    b = p.x.copy(); p.x = b @ T(x, y, 0, 0, 0, rot); M_, N_ = 30, 22; P = [[Vector((lerp(-w, w, i / M_), lerp(-d, d, j / N_), z + .006 * math.sin(i * .9 + j * .5))) for j in range(N_ + 1)] for i in range(M_ + 1)]; e = lambda i, j: min((min(i, M_ - 1 - i) + .5) * 2 * w / M_, (min(j, N_ - 1 - j) + .5) * 2 * d / N_)
    sheet(p, P, lambda i, j: TRIM if e(i, j) < .05 else (*col, KILIM, kil), lambda i, j: (i / M_ * 2 * w, j / N_ * 2 * d))
    for s in (-1, 1):
        for k in range(20): y = lerp(-d, d, (k + .5) / 20); limb(p, CREAM, [(s * w, y, z), (s * (w + .035), y + .004, z + .004), (s * (w + .065), y - .004, .006)], [.006, .007, .005], 5, 2)
    p.x = b


def cushion(p, c, r, col, rot=0.):
    c = Vector(c); blob(p, of(col, TERCIO, 1.), c, r, 30, (0, 0, rot), lambda d: (abs(d.x) ** 3.2 + abs(d.y) ** 3.2 + abs(d.z) ** 2) ** -.26 * .94); R = Matrix.Rotation(rot, 3, 'Z')
    for sx in (-1, 1):
        for sy in (-1, 1): tassel(p, c + R @ Vector((sx * r[0] * 1.0, sy * r[1] * 1.0, 0)), (.80, .47, .07), .055, .014)


def big_tent():
    p = tent('tienda', 1.78, .92, 2.02, 1.24, .80, (.44, .030, .040), .98); rug(p, 0, -.05, 1.40, .80, (.40, .020, .030), .1)
    for x, y, r, c, a in ((-1.18, .48, .19, (.055, .062, .340), .3), (1.20, .50, .19, (.030, .250, .135), -.3), (.02, .60, .20, (.55, .30, .05), .05)): cushion(p, (x, y, r * .62), (r, r * .80, r * .50), c, a)
    q = Vector((.62, .10, 0)); limb(p, (.1, .08, .05, ORO, .3), [(0, .05, 1.90), (0, .05, 1.42)], [.006, .006], 5, 2); p.tint = GOLD; p.lathe('m', [(0, 1.16), (.055, 1.18), (.082, 1.25), (.070, 1.34), (.036, 1.40), (.012, 1.43), (0, 1.44)], (0, .05, 0), 22)      # lampara
    return done(p, 'tienda', 40, .74, 1.3)


def small_tent(name, col): return done(tent(name, .74, .74, 1.92, 1.12, 0, col, .50, 84, 14, 1.), name, 32, .72, 1.)


def sleeper(name):
    """boca arriba, con los pies hacia +x; la cabeza la pone reyes.js en (-.42, 0, .235)"""
    k = KINGS[name]; p = Part(); cape = of(k['cape'], TERCIO, 1.); robe = of(k['robe'], TERCIO, .55); sd = len(name) + 3; rug(p, .10, 0, .82, .37, k['cape'], .5 if name == 'melchor' else .9 if name == 'gaspar' else .1); cushion(p, (-.50, 0, .085), (.17, .25, .085), k['gem'][1] if name != 'gaspar' else (.55, .30, .05))
    M_, N_ = 64, 40; P = []                                              # manta sobre el cuerpo: pecho, piernas y punta de los pies
    for i in range(M_ + 1):
        t = i / M_; x = lerp(-.20, .86, t); top = .215 - .075 * smooth(.10, .55, t) + .075 * math.exp(-((t - .90) / .055) ** 2) - .13 * smooth(.95, 1, t); wd = lerp(.225, .165, smooth(.1, .8, t)); row = []
        for j in range(N_ + 1): v = lerp(-1, 1, j / N_); y = v * .345; s = clamp(abs(y) / wd); bod = top * math.sqrt(max(0, 1 - s ** 2.6)); f = .012 * math.sin(x * 21 + 3 * math.sin(v * 3 + sd)) * (1 - .5 * s) + .016 * math.sin(y * 34 + x * 6 + sd) * smooth(.5, 1, abs(v)); row.append(Vector((x + .02 * math.sin(v * 7 + sd), y * (1 + .05 * math.sin(x * 9 + sd)), max(bod, .022) + max(f, -.010))))
        P.append(row)
    sheet(p, P, lambda i, j: (k['trim'] if i < 5 else TRIM if i < 7 or i > M_ - 4 or j < 2 or j > N_ - 3 else cape), lambda i, j: (j / N_ * .75, i / M_ * 1.1))
    blob(p, robe, (-.20, 0, .125), (.17, .215, .115), 30); ring = [(-.31 + .035 * math.cos(a), .125 * math.sin(a), .150 + .085 * math.cos(a)) for a in (i / 40 * 2 * PI for i in range(40))]; loop(p, k['trim'] if name == 'melchor' else TRIM, ring, .034, 12)
    for s in (-1, 1):                                                    # las manos sobre la panza
        limb(p, robe, [(-.20, s * .215, .130), (-.03, s * .275, .135), (.075, s * .125, .232)], [.060, .064, .058], 18, 9, .16); loop(p, GOLD, [Vector((.080, s * .118, .234)) + Vector((.35 * math.cos(a), .15 * s * math.cos(a), math.sin(a))) * .062 for a in (i / 24 * 2 * PI for i in range(24))], .010, 7); h = Vector((.108, s * .062, .248)); sk = of(k['skin'], PIEL); blob(p, sk, h, (.036, .042, .026), 16)
        for i in range(4): limb(p, sk, [h + Vector((.022 - .015 * i, -s * .020, .008)), h + Vector((.024 - .015 * i, -s * .050, .010)), h + Vector((.022 - .015 * i, -s * .072, .000))], [.0100, .0098, .0080], 7, 2)
    done(p, f'{name}_duerme', 32, .70, .5)
    p = Part(); r = .135; e = r * .185; sk = of(k['skin'], PIEL); S = lambda az, el, q=1.: Vector((r * q * math.cos(az) * math.cos(el), r * q * math.sin(az) * math.cos(el), r * 1.08 * q * math.sin(el)))      # parpados cerrados, en el sistema de la cabeza
    for s in (-1, 1):
        c = S(s * .36, .13, .905); blob(p, mul(sk, .93), c, (e * 1.06, e * 1.20, e * 1.30), 26); rad_ = lambda u: c + Vector((e * 1.10 * math.sqrt(max(0, 1 - (u * .85) ** 2 - .10)), e * 1.12 * u * .92, -e * (.52 - .30 * u * u))); limb(p, (.045, .025, .018, PELO, 0), [rad_(u) for u in (-1, -.5, 0, .5, 1)], [e * .06, e * .12, e * .13, e * .12, e * .06], 6, 4)
    done(p, f'{name}_parpados', 8, 0, .1, False)


def fire():
    """piedras, lenos y una tetera en su tripode; las llamas las dibuja reyes.js"""
    p = Part(); rg = random.Random(12)
    for k in range(13): a = k / 13 * 2 * PI; r = rg.uniform(.055, .080); o = Vector((k * 3.1, 0, 0)); blob(p, mul((.40, .27, .19, ROCA, 0), rg.uniform(.7, 1.1)), (.27 * math.cos(a), .27 * math.sin(a), r * .45), (r * 1.15, r, r * .8), 16, (0, 0, a), lambda d: 1 + .28 * noise.noise(d * 1.8 + o))
    blob(p, (.045, .038, .035), (0, 0, .004), (.24, .24, .022), 20)
    for k in range(6): a = k / 6 * 2 * PI + .3; d = Vector((math.cos(a), math.sin(a), 0)); limb(p, mul(WOOD, .55), [d * .235 + Vector((0, 0, .030)), d * .10 + Vector((0, 0, .085)), d * -.02 + Vector((0, 0, .150))], [.030, .029, .022], 9, 3)
    for k in range(3): a = k / 3 * 2 * PI + .55; d = Vector((math.cos(a), math.sin(a), 0)); limb(p, WOOD, [d * .40, d * .02 + Vector((0, 0, .78)), d * -.03 + Vector((0, 0, .85))], [.016, .014, .012], 8, 3)
    limb(p, (.10, .08, .06, ORO, .4), [(0, 0, .77), (0, 0, .47)], [.005, .005], 5, 2); cu = (.50, .20, .075, ORO, .1); p.tint = cu; p.lathe('m', [(0, .265), (.070, .265), (.105, .300), (.112, .345), (.088, .395), (.050, .415), (.052, .425), (.020, .442), (0, .445)], (0, 0, 0), 28); blob(p, cu, (0, 0, .455), .014, 10); limb(p, cu, [(.095, 0, .320), (.155, 0, .350), (.175, 0, .400)], [.022, .014, .010], 10, 4); limb(p, cu, [(0, -.080, .395), (0, -.060, .470), (0, .060, .470), (0, .080, .395)], [.007] * 4, 7, 5)
    return done(p, 'fogata', 32, .75, .5)


def star_map():
    """pergamino con las estrellas dibujadas; se sostiene de los dos rollos"""
    p = Part(); pg, ink = (.80, .62, .36, TRAMA, 0.), (.060, .075, .26, LISO, 0.); W, H = .19, .125; z = lambda x: .030 * (x / W) ** 2
    sheet(p, [[Vector((lerp(-H, H, i / 16), lerp(-W, W, j / 24), z(lerp(-W, W, j / 24)))) for j in range(25)] for i in range(17)], lambda i, j: mul(pg, .72) if min(i, 15 - i) < 1 else pg, lambda i, j: (i * .016, j * .016))
    for s in (-1, 1): limb(p, mul(pg, .85), [(-H, s * W, .046), (H, s * W, .046)], [.022, .022], 14); limb(p, WOOD, [(-H - .035, s * W, .046), (H + .035, s * W, .046)], [.009, .009], 8); [blob(p, GOLD, (q * (H + .040), s * W, .046), .015, 10) for q in (-1, 1)]
    pts = [(.075, -.13), (.050, -.075), (.070, -.02), (.025, .015), (-.035, .000), (-.055, .060), (-.010, .095), (-.070, -.10), (-.030, -.06)]; at = lambda q: Vector((q[0], q[1], z(q[1]) + .004))
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (3, 6), (4, 8), (8, 7)): limb(p, ink, [at(pts[a]), at(pts[b])], [.0022, .0022], 4, 2)
    for q in pts: blob(p, ink, at(q), (.0075, .0075, .003), 8)
    c = at((.055, .115))
    for k in range(8): a = k / 8 * 2 * PI; limb(p, GOLD, [c, c + Vector((math.cos(a), math.sin(a), 0)) * (.034 if k % 2 == 0 else .018)], [.0055, .001], 5, 2)
    return done(p, 'mapa', 16, .4, .1, False)


def gifts():
    """los tres regalos sobre una alfombrita"""
    p = Part(); rug(p, 0, 0, .27, .40, (.055, .062, .340), .1)
    for kind, x, y, s, a in (('oro', .0, 0, 1.55, 0), ('incienso', -.03, .27, 1.30, 0), ('mirra', -.03, -.27, 1.30, 0)): p.x = T(x, y, .014, 0, 0, a) @ Matrix.Scale(s, 4); gift(p, kind, (0, 0, 0)); p.x = Matrix.Identity(4)
    return done(p, 'regalos', 32, .7, .4)


def fodder(): p = Part(); hay(p, (0, 0, .055), (.23, .17, .085), 260, 9); return done(p, 'pasto', 24, .6, .3)


def pail():
    p = Part(); p.tint = WOOD; p.lathe('m', [(0, .012), (.105, .012), (.110, 0), (.135, .215), (.122, .215), (.108, .165), (0, .165)], seg=26); [loop(p, (.12, .10, .08, ORO, .4), circle((0, 0, z), q, q, 30), .008, 6) for z, q in ((.045, .118), (.165, .132))]; p.tint = (.05, .13, .16, BRILLO, 0); p.lathe('m', [(.112, .180), (0, .181)], seg=24); limb(p, (.60, .48, .30, PELO, 0), [(0, -.130, .205), (.05, -.10, .31), (.05, .10, .31), (0, .130, .205)], [.007] * 4, 6, 5); return done(p, 'balde', 24, .6, .3)


def camp():
    camel('camello_echado', (.56, .335, .165), (.40, .020, .030), (.05, .10, .30), .1, lying=True); king('melchor', 'lee'); king('gaspar', 'da'); king('baltasar', 'agua'); [sleeper(k) for k in KINGS]
    big_tent(); small_tent('tienda_verde', (.035, .200, .110)); fire(); star_map(); gifts(); fodder(); pail()
