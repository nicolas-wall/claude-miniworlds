# Camellos, Reyes, Sagrada Familia y animales. Todos miran a +x, el piso es z=0 y el espectador esta hacia -y. Una persona parada mide ~1.5.
from formas import *

GOLD, WOOD, STRAW = (.80, .47, .07, ORO, 0.), (.20, .105, .048, MADERA, 0.), (.66, .43, .14, PAJA, 0.)
TRIM = of(GOLD, BORDADO); LEATHER = (.20, .075, .032, LISO, .6)
near = lambda a, w: abs(math.atan2(math.sin(a), math.cos(a))) < w      # el frente de la tela
gem = lambda c: of(c, BRILLO)


def tassel(p, v, col, L=.075, r=.017):
    """borla: nudo, atadura y flecos"""
    v = Vector(v); blob(p, GOLD, v, r * .80, 10); rg = random.Random(int((v.x * 7 + v.y * 13) * 1e4)); limb(p, of(col, PELO), [v - Vector((0, 0, r)), v - Vector((0, 0, L))], [r * .55, r * .95], 8, 2)
    for k in range(6): a = k / 6 * 2 * PI + rg.random(); d = Vector((math.cos(a), math.sin(a), 0)); lock(p, of(mul(col, rg.uniform(.75, 1.25)), PELO), [v - Vector((0, 0, r * .6)) + d * r * .4, v + d * r - Vector((0, 0, L * .5)), v + d * r * 1.15 - Vector((0, 0, L * rg.uniform(1.0, 1.2)))], r * .42, 4, 2)


def camel(name, coat, cloth_a, cloth_b, kil, tris=13500, lying=False):
    """una sola piel, parado: las patas las mueve el shader. lying: echado, con las patas dobladas debajo del cuerpo"""
    p = Part(); coat = of(coat, PELAJE); dk, lt = mul(coat, .42), of(tuple(min(1, c * 1.45 + .04) for c in coat[:3]), PELAJE); rg = random.Random(len(name) + int(coat[0] * 100))
    fl = lambda s: [((.26, s * .10, .90), .130), ((.30, s * .125, .66), .080), ((.31, s * .125, .56), .058), ((.315, s * .125, .455), .068), ((.31, s * .125, .37), .046), ((.30, s * .125, .22), .037), ((.305, s * .125, .12), .047), ((.32, s * .125, .06), .042)]
    hl = lambda s: [((-.36, s * .09, .92), .165), ((-.31, s * .125, .70), .112), ((-.37, s * .125, .55), .068), ((-.415, s * .125, .465), .062), ((-.39, s * .125, .36), .042), ((-.375, s * .125, .22), .036), ((-.37, s * .125, .12), .046), ((-.355, s * .125, .06), .042)]
    body = [((-.42, 0, .94), .165), ((-.22, 0, .92), .222), ((.08, 0, .89), .245), ((.33, 0, .92), .195)]; hump = [((-.12, 0, 1.06), .185), ((-.09, 0, 1.20), .125), ((-.07, 0, 1.28), .080)]
    neck = [((.36, 0, .93), .170), ((.50, 0, .84), .130), ((.62, 0, .82), .112), ((.73, 0, .89), .096), ((.80, 0, 1.03), .084), ((.845, 0, 1.20), .074), ((.87, 0, 1.36), .080)]
    hd = [((.88, 0, 1.40), .092), ((.965, 0, 1.415), .084), ((1.06, 0, 1.385), .062), ((1.14, 0, 1.355), .062), ((1.20, 0, 1.340), .056)]; jaw = [((.93, 0, 1.345), .055), ((1.08, 0, 1.318), .038), ((1.185, 0, 1.300), .034)]; brow = [((.945, s * .055, 1.470), .034) for s in (-1, 1)]
    if lying:
        fl = lambda s: [((.24, s * .11, .88), .130), ((.36, s * .165, .76), .078), ((.47, s * .180, .695), .064), ((.34, s * .195, .675), .046), ((.17, s * .200, .672), .042)]
        hl = lambda s: [((-.36, s * .10, .90), .165), ((-.24, s * .190, .77), .110), ((-.08, s * .230, .700), .062), ((-.24, s * .245, .675), .044), ((-.42, s * .240, .672), .042)]
    vs, fs = fuse([body, hump, neck, hd, jaw, brow, fl(1), fl(-1), hl(1), hl(-1)], .0100, tris, 7); bvh = BVHTree.FromPolygons([Vector(v) for v in vs], fs); cs = []
    for x, y, z in vs:                                                   # panza y garganta claras; rodillas, patas y hocico oscuros; lana mas oscura en la joroba
        n = .86 + .24 * noise.noise(Vector((x * 5, y * 5, z * 5))) + .10 * noise.noise(Vector((x * 17, y * 17, z * 9))); c = mixc(coat, lt, .55 * smooth(.80, .66, z) * smooth(.45, .30, abs(x)) + .35 * smooth(.95, .80, z) * smooth(.45, .6, x))
        knee = 0 if lying else math.exp(-((z - .455) / .045) ** 2) * smooth(.60, .52, z); c = mixc(c, dk, max(smooth(.18, .05, z) * .50, knee * .40, smooth(1.12, 1.19, x) * smooth(1.25, 1.31, z) * .40, .38 * smooth(1.10, 1.30, z) * smooth(.35, .2, abs(x)))); cs.append(mul(c, n))
    painted(p, vs, fs, cs)
    # lana larga: joroba, hombros, garganta, nuca y muslos
    V = [Vector(v) for v in vs]; N_ = [Vector() for _ in V]
    for f in fs:
        a = (V[f[1]] - V[f[0]]).cross(V[f[2]] - V[f[0]])
        for j in f: N_[j] += a
    pick = list(range(len(V))); rg.shuffle(pick); count = 0
    for i in pick:
        v, n = V[i], N_[i].normalized(); x, z = v.x, v.z; under = .44 < x < .84 and z < 1.24 and (n.z < -.05 or n.x > .45); w = 1 if under else .9 if z > 1.02 and abs(x + .1) < .26 else .5 if .26 < x < .5 and z > .82 else .35 if x < -.30 and .72 < z < 1.02 else .8 if .80 < x < .92 and z > 1.42 else 0
        if rg.random() > w: continue
        count += 1; L = rg.uniform(.040, .070) if under else rg.uniform(.030, .055); fd = Vector((-.45, 0, -1)); fd = (fd - n * fd.dot(n)).normalized() if n.z < .9 else Vector((-1, 0, 0)); fd = (fd + Vector((rg.uniform(-.35, .35), rg.uniform(-.35, .35), 0))).normalized() + (Vector((0, 0, -.7)) if under else Vector())
        lock(p, mul(cs[i], rg.uniform(.78, 1.22)), [v - n * .006, v + n * .010 + fd * L * .5, v + n * .004 + fd * L], rg.uniform(.007, .011), 4, 2)
        if count > (330 if lying else 460): break
    for x, y, z, s in ((.10, .200, .640, 1), (.10, .200, .640, -1), (-.49, .240, .640, 1), (-.49, .240, .640, -1)) if lying else ((.345, .125, 0, 1), (.345, .125, 0, -1), (-.335, .125, 0, 1), (-.335, .125, 0, -1)):        # dos dedos con una
        w = -1 if lying else 1
        for t in (-1, 1): blob(p, mul(dk, 1.1), (x + .004, s * y + t * .034, z + .034), (.082, .042, .038), 16, (0, 0, t * .10)); blob(p, (.05, .035, .025, BRILLO, 0), (x + w * .078, s * y + t * .040, z + .026), (.018, .020, .017), 8)
    for k in range(34): a = rg.uniform(0, 2 * PI); q = Vector((.865 + .045 * math.cos(a), .040 * math.sin(a), 1.475)); lock(p, mul(dk, rg.uniform(.7, 1.3)), [q, q + Vector((.012, .012 * math.sin(a), .035)), q + Vector((.045, .035 * math.sin(a), .030 + rg.uniform(-.01, .02)))], .011, 4, 3)      # flequillo
    limb(p, coat, [(-.55, 0, 1.0), (-.63, 0, .88), (-.62, 0, .70)], [.030, .022, .017], 10)
    for k in range(18): a = k * 2.4; d = Vector((math.cos(a), math.sin(a), 0)); lock(p, mul(dk, rg.uniform(.6, 1.1)), [(-.62, 0, .70 + rg.uniform(0, .05)), Vector((-.62, 0, .63)) + d * .026, Vector((-.615, 0, .53 + rg.uniform(-.03, .03))) + d * .012], .012, 4, 3)
    for s in (-1, 1):
        blob(p, coat, (.835, s * .098, 1.470), (.030, .050, .042), 16, (s * .5, 0, .3 * s), lambda d: 1 - .35 * smooth(.2, .9, d.x)); eye(p, (.972, s * .066, 1.432), .027, (.72, s, -.02), 1.05, (.04, .025, .015, PELO, 0), of(coat, PIEL))
        limb(p, (.05, .03, .022, LISO, 0), [(1.232, s * .022, 1.372), (1.244, s * .036, 1.356)], [.007, .005], 6); limb(p, mul(dk, .8), [(1.248, s * .004, 1.312), (1.20, s * .050, 1.306), (1.10, s * .055, 1.322)], [.005, .005, .003], 6); blob(p, lt, (1.212, s * .022, 1.336), (.050, .036, .032), 16)
    # manta: calca el lomo tirando rayos hacia el eje del cuerpo
    J, K, A = 72, 34, 1.98; P = []
    for i in range(K + 1):
        ax = Vector((lerp(-.40, .245, i / K), 0, .92)); row = []; prev = None
        for j in range(J + 1):
            a = lerp(-A, A, j / J); d = Vector((0, math.sin(a), math.cos(a))); h = bvh.ray_cast(ax + d * .9, -d, 2); r = max((h[0] - ax).length if h[0] else 0, .235); hang = smooth(.9, 1.9, abs(a)); row.append(ax + d * (r + .024 + .016 * math.sin(i * .62 + (2 if a > 0 else 0)) * hang))
        P.append(row)
    def rug(i, j): e = min(min(i + .5, K - i - .5) * .645 / K, (A - abs(lerp(-A, A, (j + .5) / J))) * .27); return TRIM if e < .022 else (*cloth_b, LISO, .3) if e < .034 else TRIM if e < .058 else (*cloth_a, KILIM, kil)
    uv = lambda i, j: (i / K * .645, lerp(-A, A, j / J) * .27 + .55); sheet(p, P, rug, uv); C = Vector((-.08, 0, .92)); sheet(p, [[v + (Vector((v.x, 0, .92)) - v).normalized() * .011 for v in r] for r in P], lambda i, j: (*mul(cloth_a, .5), LISO, 0), uv)
    for r in (P[0], P[-1]): p.tint = of(GOLD, PELO); taper(p, r[::2], [.0085] * len(r[::2]), 6)
    for j in (0, J):
        for i in range(0, K + 1, 3): tassel(p, P[i][j] - Vector((0, 0, .008)), cloth_b if i % 2 else (.80, .47, .07), .080, .0155)
    # alforjas, alfombra enrollada y cantimplora
    for s in (-1, 1):
        blob(p, (*cloth_b, KILIM, (kil + .5) % 1), (-.325, s * .300, .905), (.095, .058, .115), 30, (s * -.10, 0, 0), lambda d: (abs(d.x) ** 4 + abs(d.y) ** 4 + abs(d.z) ** 4) ** -.17 * .93); limb(p, LEATHER, [(-.325, s * .16, 1.13), (-.325, s * .30, 1.03), (-.325, s * .365, .93), (-.325, s * .362, .86)], [.011] * 4, 8); blob(p, GOLD, (-.325, s * .374, .905), (.020, .008, .020), 12)
        for k in range(4): tassel(p, (-.385 + k * .04, s * .312, .800), cloth_a, .055, .012)
    limb(p, (*cloth_a, KILIM, kil), [(-.375, -.205, 1.185), (-.375, 0, 1.190), (-.375, .205, 1.185)], [.062, .064, .062], 20, 4); [loop(p, LEATHER, [(-.375 + .067 * math.cos(a), y, 1.187 + .067 * math.sin(a)) for a in (i / 20 * 2 * PI for i in range(20))], .009, 6) for y in (-.12, .12)]
    # cabezada, riendas y collar con borlas
    around = lambda c, r, t, k=30: [Vector(c) + Vector((math.sin(t) * math.sin(a) * r[1], math.cos(a) * r[0], math.cos(t) * math.sin(a) * r[1])) for a in (i / k * 2 * PI for i in range(k))]; band = (*cloth_a, PELO, 0)
    loop(p, band, around((1.09, 0, 1.350), (.066, .068), -.25), .0095, 8, 14); loop(p, band, around((.925, 0, 1.395), (.096, .100), .30), .0095, 8, 14)
    for s in (-1, 1):
        limb(p, band, [(1.09, s * .066, 1.352), (.94, s * .098, 1.385)], [.0085, .0085], 8); blob(p, GOLD, (1.09, s * .073, 1.352), .015, 12); blob(p, GOLD, (.935, s * .103, 1.388), .016, 12); tassel(p, (.94, s * .112, 1.362), cloth_b, .07, .013)
        limb(p, LEATHER, [(1.09, s * .080, 1.345), (.92, s * .135, 1.17), (.62, s * .165, 1.09), (.30, s * .120, 1.165), (.16, s * .05, 1.27)], [.0065] * 5, 6, 6)
    c = around((.735, 0, .935), (.108, .116), -.72); loop(p, (*cloth_b, PELO, 0), c, .017, 8, 18); loop(p, GOLD, around((.752, 0, .960), (.104, .112), -.72), .007, 6)
    for v in c[::2]:
        if v.z < .97: tassel(p, v + Vector((.008, 0, -.010)), cloth_a if round(v.y * 50) % 2 else (.80, .47, .07), .070, .0135)
    p.tint = GOLD; p.lathe('m', [(0, .048), (.012, .046), (.018, .030), (.030, .010), (.040, -.020), (.043, -.026), (.034, -.024), (0, .010)], (.822, 0, .800), 22); blob(p, GOLD, (.822, 0, .772), .011, 8)
    if lying: p.v = [(x, y, max(z - .640, .004)) for x, y, z in p.v]
    return done(p, name)


def head(p, c, r, skin, look=0., brow=None):
    """cabeza de dibujo girada look; devuelve S(azimut, elevacion, k), que ubica puntos sobre la cara, y hacia donde mira"""
    skin = of(skin, PIEL); c = Vector(c); R = Matrix.Rotation(look, 3, 'Z'); S = lambda az, el, k=1.: c + R @ Vector((r * k * math.cos(az) * math.cos(el), r * k * math.sin(az) * math.cos(el), r * 1.08 * k * math.sin(el))); warm = tuple(min(1, a * b) for a, b in zip(skin[:3], (1.10, .80, .76))) + (PIEL, 0.)
    def face(d):                                                         # cuencas, cejas, pomulos y menton
        if d.x < 0: return 1.
        y = abs(d.y); return 1 - .075 * math.exp(-((y - .34) ** 2 * 26 + (d.z - .13) ** 2 * 34)) + .045 * math.exp(-((y - .26) ** 2 * 9 + (d.z - .40) ** 2 * 50)) + .050 * math.exp(-((y - .52) ** 2 * 16 + (d.z + .18) ** 2 * 18)) - .06 * smooth(-.30, -.62, d.z) * smooth(.2, .7, y) + .05 * math.exp(-(y ** 2 * 20 + (d.z + .78) ** 2 * 30))
    blob(p, skin, c, (r, r, r * 1.08), 56, (0, 0, look), face)
    for s in (-1, 1):
        eye(p, S(s * .36, .13, .905), r * .185, R @ Vector((1, s * .14, 0)), 1.12, None, skin); blob(p, mixc(skin, warm, .45), S(s * .66, -.20, .83), (r * .17, r * .26, r * .22), 18); e = S(s * 1.56, .02, 1.0); blob(p, skin, e, (r * .12, r * .09, r * .22), 16, (0, 0, look)); loop(p, mul(skin, .85), [e + R @ Vector((r * .10 * math.cos(a), s * r * .07, r * .19 * math.sin(a))) for a in (i / 14 * 2 * PI for i in range(14))], r * .028, 6)
        if brow:
            for k in range(9): t = k / 8; az = s * lerp(.12, .60, t); el = .40 + .10 * math.sin(PI * min(1, t * 1.2)); lock(p, mul(of(brow, PELO), .8 + .05 * (k % 5)), [S(az, el - .05, 1.02), S(az + s * .06, el + .03, 1.07), S(az + s * .16, el + .02, 1.03)], r * .042, 5, 2)
    limb(p, skin, [S(0, .24, 1.00), S(0, .06, 1.07), S(0, -.09, 1.15)], [r * .070, r * .085, r * .125], 14, 4); [blob(p, warm, S(s * .10, -.13, 1.07), (r * .080, r * .085, r * .070), 12) for s in (-1, 1)]; return S, R @ Vector((1, 0, 0))


def smile(p, S, col=(.58, .16, .13), w=.24, r=.008): limb(p, of(col, PIEL), [S(-w * 1.25, -.34, .99), S(-w * .6, -.46, 1.0), S(0, -.50, 1.01), S(w * .6, -.46, 1.0), S(w * 1.25, -.34, .99)], [r * .3, r * .8, r * .9, r * .8, r * .3], 8); limb(p, of(mul(col, 1.15), PIEL), [S(-w * .6, -.52, .99), S(0, -.57, 1.0), S(w * .6, -.52, .99)], [r * .3, r * .85, r * .3], 8)


def mane(p, S, c, r, col, look, low=-.75, a0=.95, n=64, wave=.10, seed=1, crown=1.05, fringe=0):
    """melena: casco con mechones que bajan de la coronilla"""
    col = of(col, PELO); c = Vector(c); rg = random.Random(seed); R = Matrix.Rotation(look, 3, 'Z'); blob(p, mul(col, .75), c - R @ Vector((r * .16, 0, 0)) + Vector((0, 0, r * .08)), (r * 1.00, r * 1.05, r * 1.08), 34, (0, 0, look), lambda q: .80 if q.x > .25 else 1)
    for k in range(n):
        a = lerp(a0, 2 * PI - a0, (k + rg.random()) / n); z1 = low + rg.uniform(-.14, .14); w = rg.uniform(-1, 1); pts = []
        for i in range(6): t = i / 5; el = lerp(crown, -.05, min(1, t * 1.7)); q = 1.10 + .05 * rg.random() + .12 * t * t; b = a + wave * math.sin(t * 7 + w * 3) * t; z = 1.12 * math.sin(el) if t < .588 else lerp(-.05, low - .0 if low < -.05 else -.05, (t - .588) / .412) + (z1 - low) * t; h = q * math.cos(el) if t < .588 else q * (1 - .06 * (t - .588)); pts.append(c + R @ Vector((r * (h * math.cos(b) - .08), r * h * math.sin(b), r * z)))
        lock(p, mul(col, rg.uniform(.72, 1.28)), pts, r * rg.uniform(.085, .125), 6, 2)


    for k in range(fringe):                                              # el pelo de adelante, peinado al costado
        a = rg.uniform(-1.05, 1.05); s = 1 if a > -.25 else -1; lock(p, mul(col, rg.uniform(.75, 1.25)), [c + R @ Vector((r * q * math.cos(b) * math.cos(e), r * q * math.sin(b) * math.cos(e), r * 1.08 * q * math.sin(e))) for b, e, q in ((a * .3 - .1, 1.45, 1.08), (a * .8 + s * .10, 1.12, 1.13), (a + s * .28, rg.uniform(.62, .85), 1.09))], r * .115, 6, 3)


def beard(p, S, r, col, long, look, seed=2):
    col = of(col, PELO); C = S(0, -.62, .72); R = Matrix.Rotation(look, 3, 'Z'); rg = random.Random(seed); deep = .90 + .78 * long; n0 = len(p.v); inv = p.x.inverted()
    blob(p, mul(col, .70), C + Vector((0, 0, -r * .28 * long)), (r * .56, r * .86, r * (.58 + .48 * long)), 30, (0, 0, look))
    for i in range(n0, len(p.v)): u = inv @ Vector(p.v[i]) - C; t = clamp((r * .30 - u.z) / (r * 1.6 * long)); u.x *= 1 - .45 * t; u.y *= 1 - .60 * t ** 1.4; p.v[i] = tuple(p.x @ (C + u))      # termina en punta
    for k in range(int(70 + 60 * long)):
        az = rg.uniform(-1.75, 1.75); f0 = rg.uniform(.92, 1.06); top = lerp(-.02, .72, (abs(az) / 1.75) ** 1.6) - rg.random() ** 2 * .7 * long; end = -deep * rg.uniform(.72, 1.05) * (1 - .22 * abs(az) / 1.75); w = rg.uniform(0, 6); pts = []
        for i in range(6): t = i / 5; z = lerp(top, end, t); g = clamp((.2 - z) / (deep + .2)); f = f0 * (1.03 - .66 * g ** 1.5); b = az + .10 * math.sin(t * 6 + w) * (.3 + t); pts.append(C + R @ Vector((r * .66 * f * math.cos(b), r * .95 * f * math.sin(b), r * z)))
        lock(p, mul(col, rg.uniform(.74, 1.30)), pts, r * rg.uniform(.070, .110), 6, 2)
    for s in (-1, 1):                                                    # bigote
        for k in range(8): j = k / 7; lock(p, mul(col, rg.uniform(.85, 1.35)), [S(s * .03, -.20 - .10 * j, 1.08), S(s * .26, -.26 - .13 * j, 1.13), S(s * .50, -.36 - .11 * j, 1.10), S(s * .76, -.24 - .10 * j, 1.07)], r * .062, 6, 3)
    blob(p, (.42, .075, .060, PIEL, 0), S(0, -.50, .99), (r * .08, r * .16, r * .055), 12, (0, 0, look))


def crown(p, c, r, gems, look=0., spikes=8, h=.62):
    """corona calada: aro con piedras y perlas, puntas y arquitos"""
    c = Vector(c); n = spikes * 12; prof = lambda i: abs((i / 12) % 1 - .5) * 2; P = []
    for q, off in ((0, 1.), (1, .95)):
        P.append([[c + Vector((r * off * (1 + .12 * v) * math.cos(a), r * off * (1 + .12 * v) * math.sin(a), r * v * (.34 + h * prof(i) ** 2.2))) for i, a in ((i, i / n * 2 * PI + look) for i in range(n))] for v in (0, .33, .66, 1)])
    P[1][-1] = P[0][-1]; [sheet(p, g, lambda i, j: GOLD, lambda i, j: (j / n * 6.28 * r, i * .03), True) for g in P]
    loop(p, GOLD, circle(c + Vector((0, 0, r * .03)), r * 1.02, r * 1.02, 48), r * .075); loop(p, GOLD, circle(c + Vector((0, 0, r * .36)), r * 1.045, r * 1.045, 48), r * .038, 6)
    for i in range(spikes * 4): a = i / spikes / 4 * 2 * PI + look; blob(p, (.86, .82, .74, BRILLO, 0), c + Vector((r * 1.10 * math.cos(a), r * 1.10 * math.sin(a), r * .035)), r * .034, 8)      # perlas
    for i in range(spikes):
        a = i / spikes * 2 * PI + look; d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); g = gems[i % len(gems)]; rot = (0, 0, a); blob(p, GOLD, c + d * r * 1.03 + Vector((0, 0, r * .20)), (r * .05, r * .135, r * .135), 14, rot); blob(p, gem(g), c + d * r * 1.06 + Vector((0, 0, r * .20)), (r * .07, r * .095, r * .095), 12, rot)
        t = c + d * r * 1.12 + Vector((0, 0, r * (.40 + h))); blob(p, GOLD, t, r * .070, 10); [blob(p, GOLD, t + s * k * r * .10 - Vector((0, 0, r * .10)), r * .050, 8) for k in (-1, 1)]; b = a + PI / spikes; blob(p, gem(gems[(i + 1) % len(gems)]), c + Vector((r * 1.06 * math.cos(b), r * 1.06 * math.sin(b), r * .20)), r * .050, 8)


def gift(p, kind, c):
    b = p.x.copy(); p.x = b @ Matrix.Translation(c); chest = (.26, .085, .030, MADERA, 0)
    if kind == 'oro':                                                    # cofre con monedas
        p.tint = chest; p.box('m', (.13, .19, .085), (0, 0, .040), bev=.008); p.box('m', (.022, .19, .105), (-.078, 0, .125), (0, -.35, 0), bev=.006); p.tint = GOLD; rg = random.Random(1)
        for y in (-.075, 0, .075): p.box('m', (.138, .016, .092), (0, y, .040), bev=.004)
        for z in (.006, .076): p.box('m', (.136, .196, .012), (0, 0, z), bev=.004)
        blob(p, gem((.55, .02, .03)), (.071, 0, .050), (.010, .016, .016), 12); [blob(p, GOLD, (.070, y, z), .006, 6) for y in (-.09, -.055, .055, .09) for z in (.02, .06)]
        for _ in range(46): blob(p, mul(GOLD, rg.uniform(.85, 1.15)), (rg.uniform(-.052, .052), rg.uniform(-.082, .082), .086 + rg.uniform(0, .026)), (.017, .017, .0045), 10, (rg.uniform(-.7, .7), rg.uniform(-.7, .7), 0))
        for _ in range(7): blob(p, gem(rg.choice(((.55, .02, .03), (.04, .16, .45), (.03, .30, .14)))), (rg.uniform(-.045, .045), rg.uniform(-.07, .07), .112), .010, 8)
    elif kind == 'incienso':
        p.tint = GOLD; p.lathe('m', [(0, 0), (.050, 0), (.052, .005), (.045, .012), (.022, .020), (.016, .026), (.022, .031), (.018, .036), (.046, .048), (.064, .064), (.071, .086), (.074, .092), (.070, .098), (.062, .101), (.058, .116), (.046, .134), (.026, .150), (.012, .157), (.016, .165), (.012, .174), (0, .182)], seg=40)
        for i, q in enumerate(circle((0, 0, .078), .070, .070, 10)): blob(p, gem(((.05, .30, .16), (.55, .02, .03))[i % 2]), q, .0095, 10)
        for q in circle((0, 0, .122), .054, .054, 9): blob(p, (.05, .025, .012, LISO, 0), q, (.006, .006, .010), 8)
    else:                                                                # anfora de mirra
        p.tint = (.045, .17, .33, BRILLO, 0); p.lathe('m', [(0, 0), (.036, 0), (.038, .006), (.030, .014), (.050, .035), (.066, .058), (.071, .082), (.062, .112), (.040, .132), (.026, .144), (.024, .160), (.036, .172), (.030, .176), (0, .176)], seg=40)
        for z, q in ((.048, .060), (.082, .0725), (.112, .063), (.146, .028), (.172, .037)): loop(p, GOLD, circle((0, 0, z), q, q, 36), .0045, 6)
        for q in circle((0, 0, .097), .069, .069, 12): blob(p, GOLD, q, (.007, .007, .010), 8)
        blob(p, GOLD, (0, 0, .188), .018, 12); blob(p, gem((.55, .02, .03)), (0, 0, .207), .010, 8)
        for s in (-1, 1): limb(p, GOLD, [(0, s * .026, .158), (0, s * .078, .152), (0, s * .084, .122), (0, s * .064, .100)], [.006, .008, .007, .006], 8)
    p.x = b


KINGS = {
    'melchor': dict(skin=(.76, .43, .28), robe=(.40, .020, .032), trim=(.86, .82, .74, LANA, 0.), under=(.78, .62, .36, TRAMA, 0.), cape=(.48, .024, .036), hair=(.80, .79, .76), long=1.15, gift='oro', gem=[(.55, .02, .03), (.04, .16, .45)]),
    'gaspar': dict(skin=(.66, .35, .20), robe=(.026, .200, .105), trim=TRIM, under=(.72, .58, .30, TRAMA, 0.), cape=(.030, .250, .135), hair=(.25, .085, .025), long=.55, gift='incienso', gem=[(.03, .30, .14), (.55, .02, .03)]),
    'baltasar': dict(skin=(.125, .052, .027), robe=(.105, .034, .270), trim=TRIM, under=(.82, .74, .60, TRAMA, 0.), cape=(.055, .062, .340), hair=(.022, .015, .012), long=0, gift='mirra', gem=[(.04, .16, .45), (.55, .02, .03)]),
}


def king(name, pose):
    """monta: z=0 es el asiento, sobre la joroba. adora: de rodillas, z=0 es el piso. lee: de rodillas con las manos libres. da: parado, con una brazada de pasto. agua: parado, con un balde"""
    k = KINGS[name]; p = Part(); ride, stand = pose == 'monta', pose in ('da', 'agua'); look = 0.; trim = k['trim']; robe, cape = of(k['robe'], TERCIO, .55), of(k['cape'], TERCIO, 1.); boot = LEATHER; sd = len(name)
    tunic = lambda e: (lambda a, t: k['under'] if near(a, .30) and t > .10 else TRIM if near(a, .40) and t > .10 else trim if t > 1 - e else TRIM if t > 1 - e * 1.55 else robe)
    if ride:
        cloth(p, [(-.40, .235, .330, .02), (-.22, .225, .310, .02), (-.02, .195, .240, .01), (.14, .150, .170, 0), (.30, .130, .165, 0), (.40, .100, .135, 0), (.455, .050, .060, 0)], tunic(.08), g=sd)
        for s in (-1, 1): limb(p, boot, [(.10, s * .315, -.36), (.12, s * .330, -.47)], [.047, .042], 14, 5, .10); blob(p, boot, (.150, s * .335, -.500), (.088, .046, .042), 20); limb(p, boot, [(.21, s * .335, -.500), (.255, s * .335, -.482), (.272, s * .335, -.445)], [.030, .018, .008], 10, 3); loop(p, GOLD, circle((.112, s * .325, -.415), .050, .050, 20), .008, 6); limb(p, GOLD, [(.12, s * .385, -.36), (.12, s * .392, -.50), (.12, s * .335, -.548), (.12, s * .28, -.50)], [.007] * 4, 6)      # bota de punta y estribo
    elif stand:
        cloth(p, [(.035, .235, .265, -.01), (.20, .215, .240, 0), (.50, .175, .205, .005), (.78, .150, .185, .01), (1.00, .135, .170, .01), (1.18, .105, .140, .01), (1.245, .050, .060, .01)], tunic(.05), g=sd)
        for s in (-1, 1): blob(p, boot, (.185, s * .095, .038), (.105, .050, .040), 18); limb(p, boot, [(.26, s * .095, .035), (.315, s * .095, .055), (.325, s * .095, .095)], [.030, .018, .008], 10, 3)
    else:
        cloth(p, [(.0, .33, .235, -.10), (.09, .30, .215, -.08), (.24, .215, .190, -.02), (.42, .150, .170, .02), (.62, .130, .165, .035), (.76, .100, .135, .045), (.815, .050, .060, .05)], tunic(.07), g=sd); [blob(p, boot, (-.43, y, .045), (.095, .045, .045), 16) for y in (-.07, .09)]
    b = p.x.copy(); p.x = b if ride else b @ T(.01, 0, .80) if stand else b @ T(.05, 0, .36, 0, .10, 0)      # de la cadera para arriba es igual en las dos poses
    loop(p, (*k['gem'][0], PELO, 0), circle((0, 0, .150), .158, .186, 44), .026, 10, 22); loop(p, GOLD, circle((0, 0, .182), .150, .180, 44), .007, 6); loop(p, GOLD, circle((0, 0, .118), .164, .194, 44), .007, 6); blob(p, GOLD, (.178, -.03, .150), (.020, .036, .036), 18); blob(p, gem(k['gem'][1]), (.192, -.03, .150), (.016, .022, .022), 14)
    for y in (-.075, .000): limb(p, (*k['gem'][0], TRAMA, 0), [(.172, y, .13), (.186, y - .006, .03), (.190, y - .008, -.06)], [.014, .017, .020], 10, 4, .08); tassel(p, (.190, y - .008, -.078), (.80, .47, .07), .070, .016)
    for i in range(3): blob(p, GOLD, (.146 - .012 * i, 0, .235 + .055 * i), .012, 10)
    def cape_at(t, u):
        a = lerp(.80 + .25 * t, 2 * PI - .80 - .25 * t, u); f = folds(a, t, 9, sd + 1.); rx = lerp(.115, .345 if ride else .330 if stand else .415, t ** 1.1); ry = lerp(.155, .395 if ride else .315, t ** .8); w = 1 + .20 * f
        return rx * w * math.cos(a) - (.03 if ride else .10) * t, ry * w * math.sin(a), lerp(.435, -.34 if ride else -.70 if stand else -.345, t) + (.018 * math.sin(a * 5 + sd) * smooth(.75, 1, t) if ride else 0)
    drape(p, 92, 32, cape_at, lambda t, u: trim if min(u, 1 - u) < .048 or t > .935 else TRIM if min(u, 1 - u) < .066 or t > .905 else cape, (*mul(k['gem'][1] if name != 'gaspar' else (.45, .28, .08), .8), TRAMA, 0))
    ring = [(.125 * math.cos(a) - .005, .150 * math.sin(a), .425 - .022 * math.cos(a)) for a in (i / 52 * 2 * PI for i in range(52))]
    if name == 'melchor':                                                # armino, con pelitos en el borde
        loop(p, trim, ring, .040, 14); rg = random.Random(5); [lock(p, (.03, .025, .025, PELO, 0), [(.160 * math.cos(a) - .005, .186 * math.sin(a), .438 + z), (.172 * math.cos(a) - .005, .198 * math.sin(a), .420 + z), (.168 * math.cos(a) - .005, .194 * math.sin(a), .402 + z)], .010, 6, 2) for a, z in ((i / 18 * 2 * PI, rg.uniform(-.012, .016)) for i in range(18))]
        for i in range(110): a = rg.uniform(0, 2 * PI); e = rg.uniform(-1.2, 1.4); q = lambda R_, e_: Vector(((.125 + R_ * math.cos(e_)) * math.cos(a) - .005, (.150 + R_ * math.cos(e_)) * math.sin(a), .425 - .022 * math.cos(a) + R_ * math.sin(e_))); lock(p, mul(trim, rg.uniform(.9, 1.1)), [q(.036, e), q(.050, e - .2), q(.052, e - .55)], .009, 4, 2)
    else: loop(p, TRIM, ring, .034, 14); loop(p, GOLD, [Vector(v) * 1. + Vector((v[0] * .20, v[1] * .20, -.022)) for v in ring], .008, 6)
    for i in range(15): a = lerp(-1.15, 1.15, i / 14); blob(p, GOLD, (.175 * math.cos(a) - .01, .175 * math.sin(a), .385 - .075 * math.cos(a) ** 2), .0125, 10)      # cadena y medallon
    blob(p, GOLD, (.168, 0, .288), (.012, .034, .038), 18); blob(p, gem(k['gem'][0]), (.178, 0, .288), (.012, .020, .024), 14)
    body = p; p = Part(); r = .135; c = Vector(); up = lambda q: c + Vector((0, 0, r * q)); hair = k['hair']; S, d = head(p, c, r, k['skin'], look, hair)
    if name != 'baltasar': mane(p, S, c, r, hair, look, -.92, .98, 78, .10, sd)
    if k['long']: beard(p, S, r, hair, k['long'], look, sd)
    else:                                                                # barba corta y enrulada
        rg = random.Random(3); blob(p, of(hair, PELO), up(.02) - d * r * .20, (r * .98, r * 1.05, r * 1.02), 26, (0, 0, look), lambda q: .80 if q.x > .20 else 1)
        for i in range(150): az = rg.uniform(-1.35, 1.35); el = lerp(-.80, -.05, (abs(az) / 1.35) ** 2.2) + rg.uniform(-.16, .12); blob(p, mul(of(hair, LANA), rg.uniform(.7, 1.6)), S(az, el, rg.uniform(.98, 1.04)), r * rg.uniform(.062, .088), 6)
        for s in (-1, 1):
            for i in range(5): lock(p, of(hair, PELO), [S(s * .03, -.25 - .02 * i, 1.08), S(s * .22, -.28 - .025 * i, 1.10), S(s * .42, -.42 - .02 * i, 1.05)], r * .045, 5, 3)
        smile(p, S, (.34, .10, .085), .27, r * .075)
    if name == 'baltasar':                                               # turbante de vueltas cruzadas, con corona y pluma
        for i in range(7): z = .50 + .08 * i; q = (1.10, 1.13, 1.13, 1.09, 1.00, .86, .66)[i]; loop(p, (*mul((.86, .80, .70), 1 - .04 * (i % 2)), TRAMA, 0), [c + Vector((r * q * math.cos(a), r * q * math.sin(a), r * (z + .13 * math.sin(a + look + (PI if i % 2 else 0) * .9)))) for a in (j / 44 * 2 * PI for j in range(44))], r * .150, 10)
        blob(p, (.80, .74, .64, TRAMA, 0), up(.88), (r * .84, r * .84, r * .42), 24); crown(p, up(.74), r * 1.22, k['gem'], look, 8, .42); g = up(.92) + d * r * 1.36; blob(p, GOLD, g, (r * .16, r * .20, r * .24), 16, (0, 0, look)); blob(p, gem((.05, .20, .50)), g + d * r * .07, (r * .13, r * .14, r * .17), 14, (0, 0, look)); sp = spline([g, g + Vector((0, 0, r * .8)) - d * r * .10, g + Vector((0, 0, r * 1.45)) - d * r * .62], 12); side = Vector((-d.y, d.x, 0))
        for i in range(1, len(sp)):
            for s in (-1, 1): L = r * .34 * math.sin(PI * min(1, i / len(sp) * .9 + .12)); f = (sp[i] - sp[i - 1]).normalized(); lock(p, (.90, .88, .82, PELO, 0), [sp[i], sp[i] + side * s * L * .6 + f * L * .35, sp[i] + side * s * L + f * L * .3], r * .050, 4, 2)
    else: blob(p, cape, up(.80), (r * .90, r * .90, r * .62), 30, f=lambda q: 1 + .05 * abs(math.cos(math.atan2(q.y, q.x) * 4))); crown(p, up(.52), r * 1.08, k['gem'], look)
    if stand or pose == 'lee': pass
    elif ride: done(p, f'{name}_cabeza', floor=False)                       # la cabeza va aparte: sirve para las dos poses y puede girar
    p = body
    def arm(s, e, h):
        e, h = Vector(e), Vector(h); limb(p, robe, [(0, s * .135, .375), e, h], [.064, .070, .072], 18, 11, .17); q = (h - e).normalized(); u = q.orthogonal().normalized(); w = q.cross(u); ringp = lambda o, R_, n=30: [h + q * o + (u * math.cos(t) + w * math.sin(t)) * R_ for t in (i / n * 2 * PI for i in range(n))]
        sheet(p, [ringp(-.050, .070), ringp(-.020, .080), ringp(.012, .086)], lambda i, j: trim, lambda i, j: (j / 30 * .5, i * .032), True); loop(p, GOLD, ringp(.012, .085), .007, 6); loop(p, GOLD, ringp(-.050, .072), .006, 6); p.tint = mul(robe, .35); p.put(ringp(.004, .083), [tuple(range(30))], 'm', True); limb(p, k['under'], [h, h + q * .034], [.044, .040], 16, 3, .06)
        sk = of(k['skin'], PIEL); hd = h + q * .066; blob(p, sk, hd, (.036, .034, .040), 18); n = Vector((0, 0, 1)); gx = q.cross(n).normalized()
        for i in range(4): z = .026 - .017 * i; a = hd + n * z + q * .016; lat = gx * (-s if ride else -s); limb(p, sk, [a, a + q * .026 + lat * .006, a + q * .034 + lat * .026], [.0105, .0105, .0085], 8, 3)      # dedos
        limb(p, sk, [hd + n * .020, hd + n * .044 + q * .014, hd + n * .054 + q * .030], [.013, .012, .009], 8, 3); loop(p, GOLD, [hd + n * .009 + q * .026 + (n * math.cos(t) + gx * math.sin(t)) * .012 for t in (i / 12 * 2 * PI for i in range(12))], .0035, 5)
    if ride: arm(-1, (.045, -.245, .245), (.190, -.150, .210)); arm(1, (.045, .240, .230), (.220, .120, .130)); gift(p, k['gift'], (.285, -.095, .195))
    elif pose == 'lee': arm(-1, (.080, -.225, .215), (.215, -.165, .150)); arm(1, (.080, .225, .215), (.215, .165, .150))
    elif stand:
        arm(-1, (.085, -.225, .200), (.235, -.105, .205)); arm(1, (.085, .225, .200), (.235, .105, .205)); 
        if pose == 'da': hay(p, (.345, 0, .235), (.10, .17, .075), 170, sd)
        else: q = p.x.copy(); p.x = q @ T(.330, 0, .110); p.tint = WOOD; p.lathe('m', [(0, .008), (.080, .008), (.084, 0), (.104, .165), (.094, .165), (.086, .130), (0, .130)], seg=26); [loop(p, (.12, .10, .08, ORO, .4), circle((0, 0, z), g, g, 28), .007, 6) for z, g in ((.035, .090), (.125, .101))]; p.tint = (.05, .13, .16, BRILLO, 0); p.lathe('m', [(.088, .140), (0, .141)], seg=24); p.x = q
    else: arm(-1, (.080, -.215, .225), (.235, -.110, .240)); arm(1, (.080, .215, .225), (.235, .110, .240)); gift(p, k['gift'], (.335, 0, .235))
    p.x = b; return done(p, f'{name}_{pose}', floor=not ride)


def hay(p, c, r, n, seed):
    """brazada de pasto seco"""
    rg = random.Random(seed); c = Vector(c); blob(p, mul(STRAW, .75), c, r, 22, f=lambda d: 1 + .2 * noise.noise(d * 6))
    for _ in range(n): d = Vector((rg.gauss(0, 1), rg.gauss(0, 1), rg.gauss(.1, .8))).normalized(); q = c + Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * .92; e = (Vector((rg.uniform(-.5, .5), rg.choice((-1, 1)), rg.uniform(-.5, .25))) + d * .6).normalized() * rg.uniform(.05, .11); limb(p, mul((.52, .47, .13, PAJA, 0) if rg.random() < .35 else STRAW, rg.uniform(.65, 1.3)), [q - e * .5, q + d * .014, q + e], [.0045, .0045, .002], 4, 2)


def sleeve(p, col, s, e, h, skin, r=.062, hand=.038):
    e, h = Vector(e), Vector(h); limb(p, col, [s, e, h], [r, r * 1.05, r * 1.10], 18, 11, .15); q = (h - e).normalized(); u = q.orthogonal().normalized(); w = q.cross(u); loop(p, mul(col, .8), [h + q * r * .55 + (u * math.cos(t) + w * math.sin(t)) * r * .95 for t in (i / 24 * 2 * PI for i in range(24))], r * .16, 7); hd = h + q * (r + hand * .55); skin = of(skin, PIEL); blob(p, skin, hd, (hand * .9, hand * .8, hand), 16)
    for i in range(4): z = Vector((0, 0, hand * (.6 - .4 * i))); limb(p, skin, [hd + z + q * hand * .3, hd + z + q * hand * 1.0, hd + z + q * hand * 1.35 + Vector((0, 0, -.004))], [hand * .28, hand * .27, hand * .20], 7, 2)


def maria():
    p = Part(); blue, white, pink, skin = (.050, .175, .440, TRAMA, 0.), (.84, .80, .74, TRAMA, 0.), (.76, .43, .47, TRAMA, 0.), (.74, .43, .29)
    cloth(p, [(.0, .33, .25, -.08), (.09, .30, .225, -.06), (.24, .205, .180, -.01), (.42, .135, .150, .02), (.58, .115, .140, .03), (.69, .085, .115, .035), (.74, .045, .05, .04)], lambda a, t: TRIM if .93 < t < .965 else pink, g=2.); loop(p, white, circle((.025, 0, .44), .140, .156, 34), .014, 8, 12)
    c = Vector((.065, 0, .865)); S, d = head(p, c, .122, skin, -.42, (.14, .055, .022)); smile(p, S, (.56, .12, .10), .21, .009); mane(p, S, c, .122, (.17, .065, .026), -.42, -.95, .92, 60, .14, 4, 1.05, 30)
    def veil(t, u):                                                      # manto: cubre la cabeza y cae por los hombros
        s = smooth(0, .22, t); q = smooth(.26, .42, t); f = smooth(.5, 1, t); a = lerp(1.02 - .15 * q, 2 * PI - 1.02 + .15 * q, u); w = 1 + .17 * folds(a, t, 8, 3.) * smooth(.15, .6, t)
        return c.x * (1 - q) + .02 * q - .06 * f + (lerp(lerp(.03, .160, s), .250, q) + .08 * f) * w * math.cos(a), (lerp(lerp(.03, .166, s), .220, q) + .06 * f) * w * math.sin(a), lerp(1.034, .15, t)
    drape(p, 84, 40, veil, lambda t, u: white if min(u, 1 - u) < .028 else TRIM if min(u, 1 - u) < .046 or .955 < t < .98 else blue, white)
    for s in (-1, 1): sleeve(p, pink, (.03, s * .115, .64), (.09, s * .185, .50), (.200, s * .060, .52), skin, .054, .030)
    return done(p, 'maria')


def jose():
    p = Part(); brown, tan, skin, hair = (.33, .165, .070, TRAMA, 0.), (.62, .46, .24, TRAMA, 0.), (.68, .37, .22), (.15, .055, .020); stripe = lambda a, t: mul(brown, .62) if int(a * 5) % 4 == 0 else brown
    cloth(p, [(.02, .215, .230, 0), (.30, .185, .200, 0), (.65, .155, .175, 0), (.88, .140, .172, 0), (1.05, .110, .140, 0), (1.12, .05, .06, 0)], lambda a, t: tan if near(a, .5) else mul(tan, .55) if near(a, .57) else stripe(a, t), g=5., n=7); loop(p, tan, circle((0, 0, .72), .160, .190, 40), .020, 8, 20)
    for y in (-.06, -.03): limb(p, tan, [(.165, y, .71), (.185, y, .60), (.190, y - .01, .50)], [.012, .013, .015], 8, 4, .1)
    for s in (-1, 1): blob(p, of(skin, PIEL), (.17, s * .085, .030), (.090, .046, .030), 16); [limb(p, LEATHER, [(x, s * .085 - .05, .025), (x, s * .085, .066), (x, s * .085 + .05, .025)], [.007] * 3, 6) for x in (.16, .205)]
    c = Vector((.02, 0, 1.245)); S, d = head(p, c, .130, skin, .50, hair); mane(p, S, c, .130, hair, .50, -.88, .95, 84, .12, 6, 1.45, 46); beard(p, S, .130, hair, .60, .50, 8)
    sleeve(p, brown, (0, -.135, 1.02), (.07, -.215, .85), (.200, -.165, .93), skin); limb(p, WOOD, [(.275, -.150, .01), (.262, -.146, .35), (.268, -.152, .70), (.262, -.148, 1.0), (.268, -.150, 1.30), (.235, -.145, 1.42), (.170, -.140, 1.41), (.165, -.140, 1.34)], [.019, .017, .019, .017, .018, .017, .016, .014], 12, 5)
    sleeve(p, brown, (0, .135, 1.02), (.06, .195, .84), (.150, .080, .80), skin); return done(p, 'jose')


def nino():
    """el Nino en la cuna de paja"""
    p = Part(); rg = random.Random(8); sk = (.80, .48, .33, PIEL, 0.); linen = (.88, .85, .78, TRAMA, 0.)
    for s in (-1, 1):
        for k, (y, z) in enumerate(((.178, .345), (.150, .285), (.112, .215))): p.tint = mul(WOOD, rg.uniform(1.0, 1.4)); p.box('m', (.62, .028, .070), (rg.uniform(-.008, .008), s * y, z), (s * -.42, 0, rg.uniform(-.01, .01)), bev=.006)
    for x in (-.24, .24):
        for s in (-1, 1): p.tint = WOOD; p.box('m', (.045, .045, .56), (x, 0, .215), (s * .62, 0, 0), bev=.006)
        p.tint = mul(WOOD, 1.2); p.box('m', (.030, .27, .17), (x * 1.25, 0, .27), bev=.006); blob(p, (.1, .08, .06, ORO, 0), (x * 1.32, 0, .27), .010, 8)
    blob(p, STRAW, (0, 0, .335), (.31, .175, .075), 30, f=lambda d: 1 + .18 * noise.noise(d * 7))
    for _ in range(200): a = rg.uniform(0, 2 * PI); q = Vector((rg.uniform(-.30, .30), rg.uniform(-.17, .17), .365 + rg.uniform(0, .03))); d = Vector((math.cos(a), math.sin(a), rg.uniform(-.3, .5))) * rg.uniform(.04, .10); limb(p, mul(STRAW, rg.uniform(.65, 1.3)), [q - d, q + Vector((0, 0, .012)), q + d], [.0032] * 3, 4, 2)
    blob(p, linen, (.045, 0, .425), (.205, .105, .080), 60, f=lambda d: 1 + .055 * abs(math.sin(d.x * 9 + d.y * 4 + 2 * d.z)) ** .6)
    for i in range(6): x = -.09 + i * .055; w = .105 * math.sqrt(max(.1, 1 - ((x - .045) / .215) ** 2)); limb(p, mul(linen, .93), [(x - .02, -w, .42), (x + .01, -.02, .425 + w * .80), (x + .04, w, .43)], [.010, .013, .010], 8, 5)
    blob(p, sk, (-.175, 0, .475), (.082, .082, .080), 36)
    for s in (-1, 1): limb(p, (.05, .025, .018, PELO, 0), [(-.138, s * .016, .546), (-.134, s * .030, .543), (-.140, s * .044, .538)], [.002, .0045, .002], 6); blob(p, of((.86, .40, .29), PIEL), (-.118, s * .046, .520), (.014, .017, .013), 12); limb(p, sk, [(-.03, s * .085, .46), (-.040, s * .108, .50), (-.045, s * .112, .530)], [.024, .021, .018], 12, 4); [limb(p, sk, [(-.045, s * .112 + k * .010, .540), (-.045, s * .114 + k * .013, .562)], [.0065, .005], 6, 2) for k in (-1, 0, 1)]
    blob(p, of((.84, .46, .33), PIEL), (-.108, 0, .533), .011, 10); limb(p, of((.60, .18, .15), PIEL), [(-.092, -.018, .512), (-.084, 0, .508), (-.092, .018, .512)], [.003, .0045, .003], 6)
    for k in range(46): a = rg.uniform(0, 2 * PI); q = lambda e, R_: Vector((-.178, 0, .478)) + Matrix.Rotation(-1.0, 3, 'Y') @ (Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * R_); lock(p, (.24 * rg.uniform(.7, 1.3), .10, .04, PELO, 0), [q(1.5, .084), q(1.1, .090), q(rg.uniform(.35, .8), .086)], .011, 5, 3)
    return done(p, 'nino')


def sheep():
    p = Part(); dk, wool = (.10, .070, .055, PELAJE, 0.), (.80, .74, .63, LANA, 0.); rg = random.Random(4)
    curl = lambda q: 1 + .10 * (1 - min(1, noise.voronoi(q * 4.6)[0][0] * 1.7)) + .10 * noise.noise(q * 2.4)
    blob(p, wool, (-.03, 0, .33), (.255, .170, .180), 72, f=curl); blob(p, dk, (.265, 0, .455), (.115, .072, .078), 26, (0, .45, 0), lambda d: 1 - .12 * smooth(.2, .8, d.x)); blob(p, wool, (.200, 0, .515), (.080, .080, .060), 40, f=lambda d: curl(d * .6))
    for s in (-1, 1): blob(p, dk, (.205, s * .105, .470), (.028, .060, .024), 14, (s * .35, 0, 0)); eye(p, (.310, s * .050, .480), .017, (.7, s, 0), 1.1, None, of(dk, PIEL)); blob(p, (.03, .02, .018, LISO, 0), (.362, s * .016, .412), .007, 6); [(limb(p, dk, [(x, s * .085, .22), (x + .008, s * .085, .12), (x, s * .085, .04)], [.032, .023, .024], 10, 3), blob(p, (.04, .03, .025, BRILLO, 0), (x + .006, s * .085, .022), (.030, .025, .022), 10)) for x in (-.17, .13)]
    return done(p, 'oveja')


def beast(name):
    """buey y burro echados"""
    p = Part(); ox = name == 'buey'; coat, lt, th = ((.33, .135, .055, PELAJE, 0.), (.74, .60, .44, PELAJE, 0.), 1.) if ox else ((.27, .235, .215, PELAJE, 0.), (.72, .68, .62, PELAJE, 0.), .80); h = 1 if ox else .86; rg = random.Random(ox)
    trunk = [((-.38, 0, .27), .225 * th), ((-.05, 0, .27), .250 * th), ((.28, 0, .29), .215 * th)]; neck = [((.34, 0, .34), .165 * th), ((.50, 0, .52), .125 * th), ((.58, 0, .62), .115 * th)]; hd = [((.60, 0, .66), .125 * h), ((.80, 0, .58), .090 * h), ((.86, 0, .555), .085 * h)]
    legs = [q for s in (-1, 1) for q in ([((.24, s * .15, .20), .095 * th), ((.44, s * .17, .10), .060 * th), ((.24, s * .19, .05), .046 * th)], [((-.38, s * .15, .20), .125 * th), ((-.18, s * .23, .09), .062 * th), ((-.36, s * .25, .05), .046 * th)])]
    vs, fs = fuse([trunk, neck, hd, *legs], .014, 6000, 7); painted(p, vs, fs, [mul(mixc(coat, lt, max(smooth(.80, .90, x) * .9, smooth(.12, .05, z) * .3)), .88 + .24 * noise.noise(Vector((x, y, z)) * 6)) for x, y, z in vs])
    for s in (-1, 1):
        eye(p, (.675, s * (.098 if ox else .083), .690), .025, (.6, s, 0), 1.05, (.04, .025, .02, PELO, 0), of(coat, PIEL)); blob(p, (.05, .03, .025, LISO, 0), (.938, s * .034, .575), (.012, .014, .012), 10)
        if ox: blob(p, coat, (.565, s * .185, .700), (.038, .085, .046), 16, (s * .1, 0, 0)); limb(p, (.74, .66, .50, BRILLO, 0), [(.590, s * .095, .765), (.595, s * .175, .800), (.620, s * .200, .885)], [.030, .024, .006], 14, 6)
        else: limb(p, coat, [(.565, s * .055, .745), (.545, s * .085, .870), (.560, s * .095, .990)], [.030, .044, .012], 14); limb(p, lt, [(.585, s * .060, .775), (.572, s * .085, .870), (.578, s * .094, .940)], [.012, .024, .008], 10)
    for k in range(60 if ox else 110):                                   # flequillo o crin
        if ox: a = rg.uniform(-1, 1); q = Vector((.60, a * .06, .775)); e = q + Vector((.085, a * .035, -.045 + rg.uniform(-.02, .02)))
        else: t = rg.random(); q = Vector((lerp(.61, .32, t), 0, lerp(.755, .470, t))); e = q + Vector((-.03, rg.choice((-1, 1)) * rg.uniform(.03, .06), rg.uniform(-.01, .05)))
        lock(p, mul((.17, .07, .03, PELO, 0) if ox else (.08, .06, .055, PELO, 0), rg.uniform(.7, 1.4)), [q, (q + e) / 2 + Vector((0, 0, .03)), e], .012, 4, 3)
    limb(p, coat, [(-.58, 0, .36), (-.66, .06, .18), (-.60, .16, .05)], [.026, .020, .018], 8); [lock(p, (.07, .04, .03, PELO, 0), [(-.60, .16, .05), (-.58 + rg.uniform(-.03, .03), .20, .045 + rg.uniform(-.02, .02)), (-.55 + rg.uniform(-.04, .04), .25, .025)], .014, 4, 3) for _ in range(14)]; return done(p, name)


def angel():
    p = Part(); wh, sk, hair = (.88, .84, .76, TRAMA, 0.), (.78, .47, .32), (.72, .42, .12, PELO, 0.); cloth(p, [(-.02, .19, .19, -.10), (.10, .165, .170, -.07), (.34, .110, .125, 0), (.50, .095, .115, .01), (.60, .075, .095, .015), (.645, .035, .04, .02)], lambda a, t: TRIM if t > .92 else wh, g=1.); loop(p, GOLD, circle((0, 0, .37), .120, .136, 34), .010, 8, 16); limb(p, GOLD, [(.122, -.02, .37), (.140, -.024, .28), (.150, -.026, .20)], [.007, .008, .009], 7)
    c = Vector((.035, 0, .760)); S, d = head(p, c, .115, sk, 0, (.50, .27, .08)); smile(p, S); rg = random.Random(9); mane(p, S, c, .115, hair, 0, -.55, 1.0, 40, .3, 5, 1.4)
    for k in range(75):                                                  # rulos
        a = rg.uniform(-PI, PI); e = rg.uniform(.50, 1.45) if abs(a) < 1.2 else rg.uniform(-.6, 1.3); q = S(a, e, 1.08); n = (q - c).normalized(); u = n.orthogonal().normalized(); w = n.cross(u); g = rg.uniform(.013, .020); lock(p, mul(hair, rg.uniform(.75, 1.3)), [q + (u * math.cos(t * 2.1) + w * math.sin(t * 2.1)) * g + n * t * .004 for t in range(5)], .012, 5, 2)
    loop(p, (.95, .70, .20, ORO, 0), circle((c.x - .02, 0, .945), .098, .098, 40), .009, 10)
    for s in (-1, 1):
        sleeve(p, wh, (.02, s * .10, .56), (.10, s * .165, .47), (.185, s * .055, .50), sk, .046, .024)
        for lay in range(3):                                             # tres capas de plumas
            for i in range(11):
                t = i / 10; a = lerp(1.30, -.60, t); L = lerp(.31, .20, t) * (1 + .5 * math.sin(PI * t)) * (1, .68, .40)[lay]; q = Vector((-.10 - .02 * t + .012 * lay, s * (.06 + .02 * t), .52 - .10 * t)); e = q + Vector((-.10 * t - .02, s * L * math.cos(a) * 1.15, L * math.sin(a) + .08 * (1 - .25 * lay))); p.tint = mul((.92, .90, .86, PELO, 0), 1 - .035 * (i % 2)); g = spline([q, q.lerp(e, .55) + Vector((0, 0, .025)), e], 6); taper(p, g, [.030 * (.45 + 1.3 * v * (1 - v) * 2) * (1 - v ** 4) + .002 for v in (j / (len(g) - 1) for j in range(len(g)))], 6, 0, False)
    return done(p, 'angel', floor=False)


def shepherd():
    p = Part(); skin, wool, lin = (.66, .36, .22), (.46, .30, .15, TRAMA, 0.), (.62, .48, .30, TRAMA, 0.); cloth(p, [(.0, .20, .20, 0), (.30, .175, .185, 0), (.62, .150, .165, 0), (.85, .135, .160, 0), (.98, .100, .125, 0), (1.04, .05, .05, 0)], lambda a, t: wool if int(t * 9) % 2 else lin, g=7., n=7); loop(p, LEATHER, circle((0, 0, .64), .158, .175, 36), .015, 8)
    c = Vector((.02, 0, 1.165)); S, d = head(p, c, .122, skin, .55, (.10, .04, .02)); smile(p, S); beard(p, S, .122, (.12, .05, .025), .30, .55, 3); R = Matrix.Rotation(.55, 3, 'Z')
    def scarf(t, u): a = lerp(.95, 2 * PI - .95, u); q = smooth(0, .3, t); w = 1 + .16 * folds(a, t, 7, 4.) * smooth(.3, .8, t); g = lerp(.02, .142, q) + .035 * smooth(.6, 1, t); return c + R @ Vector((g * w * math.cos(a) - .012, g * 1.06 * w * math.sin(a), lerp(.150, -.24, t)))
    drape(p, 60, 26, scarf, lambda t, u: (.40, .10, .05, TRAMA, 0) if .86 < t < .90 or .93 < t < .96 else (.72, .64, .50, TRAMA, 0), lin); loop(p, (.40, .10, .05, PELO, 0), [c + Vector((.137 * math.cos(a), .143 * math.sin(a), .070)) for a in (i / 34 * 2 * PI for i in range(34))], .012, 8, 18)
    sleeve(p, wool, (0, -.125, .94), (.07, -.205, .78), (.185, -.160, .86), skin, .056, .034); limb(p, WOOD, [(.25, -.150, 0), (.238, -.147, .4), (.246, -.152, .8), (.24, -.150, 1.25), (.21, -.145, 1.38), (.14, -.14, 1.36), (.145, -.14, 1.29)], [.017, .015, .017, .015, .015, .014, .012], 10, 5); sleeve(p, wool, (0, .125, .94), (.05, .185, .76), (.12, .10, .66), skin, .056, .034); blob(p, LEATHER, (-.02, .20, .56), (.09, .05, .09), 20); return done(p, 'pastor')
