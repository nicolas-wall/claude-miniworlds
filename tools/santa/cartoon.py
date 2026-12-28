# Personajes de dibujo animado (Santa, duendes y renos), pinos lejanos mas tupidos y humo continuo. Lo corre entorno.py despues de detalle.py y reemplaza las funciones de igual nombre.
ARM = {}      # hombro derecho de cada personaje (y, z), en unidades del mundo

def blob(p, tint, c, r, seg=20, rot=(0, 0, 0), f=None):
    """elipsoide r=(rx, ry, rz) rotado; f(direccion) devuelve un factor de radio"""
    p.tint = tint; R_ = Euler(rot).to_matrix(); r = r if isinstance(r, tuple) else (r,) * 3; rows = seg // 2; vs = []
    for j in range(rows + 1):
        e = -PI / 2 + PI * j / rows
        for i in range(seg): a = i / seg * 2 * PI; d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); k = f(d) if f else 1; vs.append(Vector(c) + R_ @ Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * k)
    p.put(vs, [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(rows) for i in range(seg)], 'veg', True)
def limb(p, tint, pts, rs, seg=16, k=5):
    """tubo suave de puntas redondas"""
    p.tint = tint; c = spline(pts, k); L = len(c) - 1; rr = [v.x for v in spline([(r, 0, 0) for r in rs], k)]; d0, d1 = (c[0] - c[1]).normalized(), (c[-1] - c[-2]).normalized(); cap = [(.95, .31), (.75, .66), (.40, .92)]
    q = [c[0] + d0 * rr[0] * b for a, b in reversed(cap)] + c + [c[-1] + d1 * rr[-1] * b for a, b in cap]; r = [rr[0] * a for a, b in reversed(cap)] + rr + [rr[-1] * a for a, b in cap]; taper(p, 'veg', q, r, seg)
def pera(p, tint, prof, seg=44, bx=lambda z: 0., f=lambda a, z: 1.):
    """cuerpo de revolucion con corrimiento bx(z) y deformacion f(angulo, z)"""
    p.tint = tint; pr = spline([(r, 0, z) for r, z in prof], 5); p.put([(bx(v.z) + v.x * math.cos(a) * f(a, v.z), v.x * math.sin(a) * f(a, v.z), v.z) for v in pr for a in (i / seg * 2 * PI for i in range(seg))], [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(pr) - 1) for i in range(seg)], 'veg', True)

def eye(p, c, r, look, tall=1.25):
    """ojo grande: blanco, iris oscuro y brillo; look = hacia donde mira"""
    c, d = Vector(c), Vector(look).normalized(); up = Vector((0, 0, 1)); s = d.cross(up).normalized(); blob(p, (.88, .88, .86), c, (r * .75, r, r * tall), 16, (0, 0, math.atan2(d.y, d.x))); blob(p, (.018, .012, .010), c + d * r * .42, (r * .50, r * .66, r * .84), 14, (0, 0, math.atan2(d.y, d.x))); blob(p, (.95, .95, .95), c + d * r * .86 + up * r * .34 + s * r * .22, r * .20, 8)

def figure(name, coat, trim, tall, fat, beard, seat=False):
    """miran a +x, parados en z=0, alto 1 hasta la coronilla; el brazo derecho va aparte para que saluden"""
    H = tall * (1.12 if beard else 1.05); p = P2(); p.x = Matrix.Scale(H, 4); skin = (.80, .43, .28); pink = (.82, .22, .15); dark = (.022, .018, .017); gold = (.84, .52, .09); hair = (.86, .85, .82) if beard else (.30, .115, .035); trim_ = (.86, .85, .82) if beard else trim; W = 1. if beard else .74
    # piernas y botas
    for s in () if seat else (-1, 1):
        y = s * .105 * W; limb(p, coat if beard else (.74, .70, .62), [(0, y, .25), (0, y, .10)], [.082 * W, .076 * W])
        if not beard: p.tint = (.62, .03, .022); [fur(p, ring(0, y, z, .079 * W, .079 * W, 20), .0095, 6, 0) for z in (.135, .170, .205)]
        blob(p, dark if beard else coat, (.045, y * 1.08, .050), (.135 * (W + .1), .080 * (W + .1), .058), 22, (0, 0, s * .18), lambda d: 1 if d.z > -.55 else .93)
        if beard: limb(p, dark, [(-.005, y, .06), (-.005, y, .115)], [.080, .082])
        else: limb(p, coat, [(.13, y * 1.25, .060), (.185, y * 1.32, .085), (.180, y * 1.32, .135)], [.040, .026, .014]); blob(p, gold, (.176, y * 1.32, .150), .022, 12)
        fur(p, ring(-.005, y, .130 if beard else .105, .080 * W, .080 * W, 24), .026 if beard else .020, 9, .22, seed=s)
    # abrigo en forma de pera
    bx = lambda z: .030 * math.exp(-((z - .32) / .13) ** 2) if beard else 0.; fold = lambda a, z: 1 + .020 * math.cos(a * 9 + 1) * smooth(.30, .17, z)
    pera(p, coat, [(r * (1 if beard else .74), z) for r, z in ((.06, .185), (.225, .170), (.262, .215), (.272, .290), (.262, .370), (.232, .450), (.190, .520), (.130, .580), (.05, .610))] if beard else [(.05, .200), (.225, .180), (.195, .240), (.165, .310), (.158, .370), (.160, .440), (.145, .510), (.100, .565), (.04, .590)], 48, bx, fold)
    if beard: fur(p, [(bx(.18) + .245 * math.cos(a), .245 * math.sin(a), .180) for a in (i / 44 * 2 * PI for i in range(44))], .040, 11, .22)
    else:
        for i in range(9): a = i / 9 * 2 * PI; p.tint = trim_; limb(p, trim_, [(.186 * math.cos(a), .186 * math.sin(a), .172), (.215 * math.cos(a), .215 * math.sin(a), .135)], [.034, .010], 10, 3); blob(p, gold, (.219 * math.cos(a), .219 * math.sin(a), .124), .015, 10)
    R0 = (lambda z: (.272 if z < .33 else lerp(.272, .19, smooth(.30, .54, z)))) if beard else (lambda z: .162)
    if beard:
        limb(p, trim_, [(bx(z) + R0(z) - .012, 0, z) for z in (.20, .23, .265)], [.034] * 3); limb(p, trim_, [(bx(z) + R0(z) - .010, 0, z) for z in (.37, .43, .50)], [.036] * 3)
    bz = .325 if beard else .335; br = .273 if beard else .163; hb = .032 if beard else .026; p.tint = dark; b = p.x.copy(); p.x = b @ T(bx(bz), 0, 0); p.lathe('veg', [(br - .02, bz - hb), (br + .006, bz - hb), (br + .013, bz - hb * .6), (br + .013, bz + hb * .6), (br + .004, bz + hb), (br - .03, bz + hb)], (0, 0, 0), 48); p.x = b
    q = [(bx(bz) + br + .018, y, bz + z) for y, z in ((-.052 * W, -.045), (.052 * W, -.045), (.052 * W, .045), (-.052 * W, .045))]; q = [Vector(q[i]).lerp(Vector(q[(i + 1) % 4]), t) for i in range(4) for t in (0.08, .5, .92)]; p.tint = gold; fur(p, q, .0125, 8, 0); limb(p, gold, [(bx(bz) + br + .024, 0, bz), (bx(bz) + br + .024, .046 * W, bz)], [.008, .008], 8, 2)
    # cabeza
    hz, hr = .745, .168; hx = .015; S = lambda az, el, k=1.: (hx + hr * k * math.cos(az) * math.cos(el), hr * 1.04 * k * math.sin(az) * math.cos(el), hz + hr * k * math.sin(el)); blob(p, skin, (hx, 0, hz), (hr, hr * 1.04, hr), 32)
    for s in (-1, 1):
        blob(p, pink if beard else (.84, .30, .19), S(s * .66, -.12, .93), (.036, .046, .038), 16); eye(p, S(s * .34, .24 if beard else .16, .93), .031 if beard else .038, (1, s * .16, .02)); limb(p, hair, [S(s * .12, .50 if beard else .47, 1.05), S(s * .34, .60 if beard else .56, 1.08), S(s * .60, .47 if beard else .46, 1.04)], [.010, .021, .009] if beard else [.006, .011, .005], 10)
        if beard: blob(p, skin, S(s * 1.60, 0, 1.0), (.022, .026, .040), 12)
        else: limb(p, skin, [S(s * 1.50, .0, .95), S(s * 1.62, .10, 1.25), S(s * 1.80, .22, 1.72)], [.046, .040, .006], 14); limb(p, (.80, .30, .20), [S(s * 1.46, .02, 1.10), S(s * 1.58, .11, 1.34)], [.022, .010], 10, 3)
    blob(p, pink if beard else (.84, .32, .20), S(0, -.02, 1.10), (.040, .046, .040) if beard else (.034, .032, .030), 20)
    # pelo de atras
    blob(p, hair, (hx - .028, 0, hz + .005), (hr * 1.05, hr * 1.12, hr * 1.02), 36, (0, 0, 0), lambda d: (1 + .035 * abs(math.sin(math.atan2(d.y, d.x) * 7))) if d.x < .25 else .80)
    if beard:
        def curls(d):                                                       # mechones ondulados que bajan
            a = math.atan2(d.y, d.x); w = a * 5.5 + 1.1 * math.sin(d.z * 4.2); return 1 + .085 * abs(math.cos(w)) ** .7 - .04 + .02 * math.sin(d.z * 13 + a * 3)
        vs0 = len(p.v); inv = p.x.inverted(); blob(p, trim_, (.088, 0, .600), (.112, .180, .165), 64, (0, 0, 0), curls)
        for i in range(vs0, len(p.v)): v = inv @ Vector(p.v[i]); t = clamp((.62 - v.z) / .19); v.y *= 1 - .52 * t ** 1.5; v.x += .035 * t - .055 * smooth(.09, .18, abs(v.y)); p.v[i] = p.x @ v
        for s in (-1, 1):
            [blob(p, hair, S(s * az, el, 1.03), r, 14) for az, el, r in ((1.16, .22, .034), (1.13, -.02, .042), (1.02, -.28, .050))]
            limb(p, (.93, .92, .90), [(.186, s * .006, .698), (.205, s * .050, .690), (.182, s * .108, .676), (.140, s * .150, .702), (.128, s * .160, .732)], [.024, .038, .034, .020, .005], 16)
        blob(p, (.45, .05, .04), (.186, 0, .655), (.020, .034, .018), 14)
    else:
        limb(p, (.42, .05, .035), [S(-.30, -.36, 1.0), S(-.12, -.46, 1.005), S(.12, -.46, 1.005), S(.30, -.36, 1.0)], [.005, .010, .010, .005], 8); [limb(p, hair, [S(s * 1.25, .42, 1.02), S(s * 1.20, .10, 1.07), S(s * 1.12, -.16, 1.02)], [.030, .034, .008], 12) for s in (-1, 1)]; [limb(p, hair, [S(a, .72, 1.02), S(a + .16, .52, 1.09), S(a + .34, .42, 1.05)], [.028, .026, .006], 10, 4) for a in (-.55, -.25, .05)]; fur(p, ring(0, 0, .572, .088, .088, 24), .032, 9, .1)
        for i in range(8): a = (i + .5) / 8 * 2 * PI; limb(p, trim_, [(.08 * math.cos(a), .08 * math.sin(a), .572), (.170 * math.cos(a), .170 * math.sin(a), .530)], [.040, .010], 10, 3)
    # gorro caido hacia un costado
    zb = hz + (.098 if beard else .108); tl = .10; b = p.x.copy(); p.x = b @ T(hx - .012, 0, zb, 0, -tl, 0); p.tint = trim_; fur(p, ring(0, 0, 0, .150, .156, 40), .044 if beard else .034, 12, .20, seed=4.)
    q = [(0, 0, .0), (-.005, 0, .075), (-.030, .020, .150), (-.075, .075, .195), (-.110, .150, .170), (-.120, .200, .090)] if beard else [(0, 0, 0), (-.005, 0, .09), (-.020, .010, .18), (-.060, .035, .26), (-.120, .060, .30), (-.175, .080, .275)]; q = spline(q, 6); L = len(q) - 1; p.tint = coat; taper(p, 'veg', q, [lerp(.158, .026, (i / L) ** .80) * (1 + .022 * math.sin(i * 1.15) * smooth(.15, .4, i / L)) for i in range(L + 1)], 30)
    blob(p, trim_ if beard else gold, q[-1] + Vector((0, 0, -.025)), .052 if beard else .030, 24, (0, 0, 0), (lambda d: 1 + .16 * noise.noise(d * 4.)) if beard else None); p.x = b
    def arm(q_, pts, s):
        a, e, h = (Vector(v) for v in pts); r = .070 if beard else .046; limb(q_, coat, [a, e, h], [r * 1.05, r, r * .92], 20); d = (h - e).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); c = h + d * .022; q_.tint = trim_; fur(q_, [c + (u * math.cos(t) + w * math.sin(t)) * r * .80 for t in (i / 24 * 2 * PI for i in range(24))], r * .46, 9, .20, seed=s)
        c = h + d * (r * 1.45); m = dark if beard else (.62, .03, .022); blob(q_, m, c + d * .012, r * .98, 20); t = Vector((.6, -s * .75, .15)); t = (t - d * t.dot(d)).normalized(); limb(q_, m, [c, c + t * r * .85 + d * r * .35, c + t * r * 1.05 + d * r * .85], [r * .42, r * .42, r * .34], 12, 3)
    sy, sz = (.172, .515) if beard else (.120, .500); arm(p, [(0, sy, sz), (.035, sy + .105, sz - .115), (.150, sy + .055, sz - .185)] if beard else [(0, sy, sz), (.010, sy + .085, sz - .100), (.075, sy + .070, sz - .185)], 1)
    q = P2(); q.x = Matrix.Scale(H, 4); arm(q, [(0, 0, 0), (.010, -.030, .110), (.040, -.005, .215)], -1); ARM[name] = (-sy * H, sz * H); return p.obj(name), q.obj(name + '_arm')

horse = animal      # la calesita sigue con los caballos de detalle.py
def animal(p, deer=False, still=False, red=False):
    """reno de dibujo: cabezon, hocico claro y patas cortas; mira a +x, apoya en z=0"""
    if not deer: return horse(p, deer, still)
    coat, cream, dk, horn = (.36, .155, .060), (.78, .60, .40), (.045, .022, .014), (.60, .40, .20); gold = (.84, .52, .09)
    if still: legs = [([(x, s * .105, .46), (x + .01, s * .112, .26), (x, s * .115, .07)], s) for x in (.17, -.20) for s in (-1, 1)]
    else: legs = [([(.18, -.105, .46), (.38, -.115, .40), (.44, -.115, .22)], -1), ([(.18, .105, .46), (.36, .115, .30), (.32, .115, .12)], 1), ([(-.21, -.105, .47), (-.34, -.115, .30), (-.52, -.115, .20)], -1), ([(-.21, .105, .47), (-.29, .115, .26), (-.44, .115, .10)], 1)]
    neck = [((.17, 0, .60), .150), ((.255, 0, .78), .118), ((.310, 0, .93), .112)]; body = [((-.20, 0, .545), .172), ((-.04, 0, .520), .165), ((.13, 0, .550), .178)]
    v0 = len(p.v); p.tint = coat; p.put(*fuse([body, neck, [((.330, 0, 1.030), .158), ((.375, 0, 1.010), .150)], *[[(q[0], .108), (q[1], .062), (q[2], .050)] for q, s in legs]], .0125, 4200, 14), 'veg', True)
    blob(p, cream, (.225, 0, .640), (.125, .118, .165), 24, (0, -.35, 0)); blob(p, cream, (-.05, 0, .465), (.22, .125, .125), 24)                  # pechera y panza
    for q, s in legs: d = (Vector(q[2]) - Vector(q[1])).normalized(); limb(p, dk, [Vector(q[2]) + d * .020, Vector(q[2]) + d * .062], [.055, .064], 16, 3)
    blob(p, cream, (.515, 0, .945), (.128, .118, .098), 30); blob(p, (.72, .52, .33), (.500, 0, .895), (.100, .092, .062), 20); limb(p, (.20, .06, .04), [(.560, -.098, .935), (.618, -.052, .898), (.632, 0, .890), (.618, .052, .898), (.560, .098, .935)], [.005, .009, .009, .009, .005], 8)
    blob(p, (.85, .022, .014) if red else (.050, .026, .020), (.632, 0, .995), (.052, .060, .048) if red else (.040, .050, .036), 22); blob(p, (.95, .75, .70), (.668, -.022, 1.022), .009, 8)
    for s in (-1, 1):
        eye(p, (.452, s * .083, 1.075), .046, (1, s * .62, .02), 1.3); limb(p, dk, [(.470, s * .050, 1.158), (.445, s * .100, 1.166), (.400, s * .138, 1.140)], [.008, .014, .006], 8)
        blob(p, coat, (.285, s * .215, 1.085), (.034, .115, .058), 20, (s * .30, 0, s * .25)); blob(p, (.80, .48, .36), (.307, s * .218, 1.085), (.022, .082, .036), 16, (s * .30, 0, s * .25))
        limb(p, horn, [(.300, s * .070, 1.150), (.265, s * .125, 1.275), (.250, s * .205, 1.385), (.290, s * .235, 1.500)], [.034, .031, .029, .022], 14); limb(p, horn, [(.268, s * .120, 1.265), (.335, s * .125, 1.330), (.365, s * .115, 1.405)], [.026, .025, .019], 12); limb(p, horn, [(.250, s * .200, 1.375), (.190, s * .245, 1.425), (.175, s * .260, 1.490)], [.024, .023, .017], 12)
    limb(p, coat, [(.345, 0, 1.165), (.385, .012, 1.215), (.440, .005, 1.205)], [.045, .032, .008], 12, 4); limb(p, coat, [(.320, 0, 1.165), (.330, -.030, 1.225), (.375, -.045, 1.240)], [.040, .028, .006], 12, 4)          # flequillo
    limb(p, cream, [(-.345, 0, .640), (-.410, 0, .700), (-.440, 0, .765)], [.050, .058, .018], 16)
    p.tint = (.62, .020, .014); fur(p, [(.250 + .060 * math.cos(a), .136 * math.sin(a), .790 - .068 * math.cos(a)) for a in (i / 32 * 2 * PI for i in range(32))], .026, 9, 0); blob(p, gold, (.345, 0, .690), .044, 18); blob(p, dk, (.352, 0, .660), (.040, .012, .010), 8)
    N_, M_ = 22, 8; vs = []; X0, X1 = -.19, .07                                       # manta roja con borde dorado
    for i in range(M_ + 1):
        for j in range(N_ + 1): a = lerp(-1.75, 1.75, j / N_); x = lerp(X0, X1, i / M_); r = .190 + .004 * math.cos(j * 1.7); vs.append((x, r * math.sin(a), .535 + r * math.cos(a)))
    p.tint = (.60, .020, .014); p.put(vs, [(i * (N_ + 1) + j, i * (N_ + 1) + j + 1, (i + 1) * (N_ + 1) + j + 1, (i + 1) * (N_ + 1) + j) for i in range(M_) for j in range(N_)], 'veg', True); p.tint = gold; fur(p, [vs[j] for j in range(N_ + 1)] + [vs[i * (N_ + 1) + N_] for i in range(1, M_)] + [vs[M_ * (N_ + 1) + j] for j in reversed(range(N_ + 1))] + [vs[i * (N_ + 1)] for i in reversed(range(1, M_))], .012, 7, 0)
    if not still:                                                                      # al galope baja la cabeza y mira hacia adelante
        inv = p.x.inverted()
        for i in range(v0, len(p.v)):
            v = inv @ Vector(p.v[i]); g = .42 * smooth(.72, .98, v.z + .35 * max(0, v.x - .30))
            if g > 0 and v.x > .05: c = Vector((.27, 0, .86)); p.v[i] = p.x @ (c + Matrix.Rotation(g, 3, 'Y') @ (v - c))

# ───────── pinos lejanos: mas ramas, copa ancha y sin la punta de cono
fir_near = fir
def fir(p, rg, x, y, h, n_, z=None, snow=.55, wide=.25, tone_=(1, 1, 1)):
    if n_ > 110: return fir_near(p, rg, x, y, h, n_, z, snow, wide, tone_)
    z = height(x, y) if z is None else z; wide = rg.uniform(.27, .36); lean = rg.uniform(-.03, .03) * h; p.tint = (.060, .042, .028); p.tube('veg', [(x, y, z - .01), (x + lean, y, z + h * .95)], h * .018, 5, h * .002); p.tint = (.020, .045, .026); p.lathe('veg', [(h * wide * .24, h * .18), (h * wide * .17, h * .42), (h * wide * .07, h * .68), (0, h * .76)], (x, y, z), 7); tiers = 12; k = max(11, n_ // 8)
    for t_ in range(tiers):
        t = t_ / (tiers - 1); R = h * wide * (1 - t) ** .80 + h * .035; m = max(4, round(k * (1 - .60 * t)))
        for i in range(m):
            a = (i + rg.uniform(-.3, .3)) / m * 2 * PI + t_ * 1.3; dr = lerp(-.50, .35, t ** 2) + rg.uniform(-.10, .10); L = R * rg.uniform(.82, 1.12); d = Vector((math.cos(a) * math.cos(dr), math.sin(a) * math.cos(dr), math.sin(dr))); s_ = Vector((-math.sin(a), math.cos(a), 0)); ro = rg.uniform(-1., 1.); w = s_ * math.cos(ro) + d.cross(s_) * math.sin(ro); g = rg.uniform(.85, 1.35)
            p.card((x + lean * t, y, z + h * (.15 + .77 * t) + rg.uniform(-.015, .015) * h), d, w, L, L * .85, rg.random() < .62, (g, g, g), 0, 2)

# ───────── humo: un volumen continuo que se abre y se deshace
def smoke_puffs(x, y, z):
    """humo solo para los renders de prueba: en la web lo dibuja santa.js"""
    H = .40; X = .30; m = M['humo'] = bpy.data.materials.new('humo'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N_ = lambda k, **kw: (lambda q: ([setattr(q, a, b) for a, b in kw.items()], q)[1])(t.nodes.new(k)); L = t.links.new
    def M2(op, a, b=0., c=None):
        q = N_('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L(v, q.inputs[i])
        return q.outputs[0]
    g = N_('ShaderNodeNewGeometry'); s = N_('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], s.inputs[0]); k = M2('DIVIDE', M2('SUBTRACT', s.outputs[2], z), H); kp = M2('MAXIMUM', k, 0.)
    def nz(scale, det, off): q = N_('ShaderNodeTexNoise'); mp = N_('ShaderNodeMapping'); mp.inputs['Location'].default_value = off; mp.inputs['Scale'].default_value = (1, 1, .7); L(g.outputs['Position'], mp.inputs[0]); L(mp.outputs[0], q.inputs['Vector']); q.inputs['Scale'].default_value = scale; q.inputs['Detail'].default_value = det; q.inputs['Roughness'].default_value = .58; return M2('SUBTRACT', q.outputs[0], .5)
    amp = M2('MULTIPLY', kp, .16); cx = M2('ADD', x, M2('MULTIPLY', M2('POWER', kp, 1.7), X)); dx = M2('ADD', M2('SUBTRACT', s.outputs[0], cx), M2('MULTIPLY', nz(9, 2, (0, 0, 0)), amp)); dy = M2('ADD', M2('SUBTRACT', s.outputs[1], y), M2('MULTIPLY', nz(9, 2, (5, 3, 1)), amp)); r = M2('ADD', .013, M2('MULTIPLY', M2('POWER', kp, .8), .060)); dist = M2('DIVIDE', M2('SQRT', M2('ADD', M2('MULTIPLY', dx, dx), M2('MULTIPLY', dy, dy))), r)
    e = M2('ADD', M2('SUBTRACT', 1., dist), M2('MULTIPLY', nz(34, 6, (1, 2, 3)), 1.7)); e = M2('MINIMUM', M2('MAXIMUM', e, 0.), 1.); fade = M2('MAXIMUM', M2('SUBTRACT', 1., kp), 0.); thin = M2('DIVIDE', 1., M2('ADD', 1., M2('MULTIPLY', kp, 5.))); dens = M2('MULTIPLY', M2('MULTIPLY', e, M2('MULTIPLY', M2('POWER', fade, .8), thin)), M2('GREATER_THAN', k, 0.)); v = N_('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value = (.99, .99, .99, 1); v.inputs['Anisotropy'].default_value = 0; L(M2('MULTIPLY', dens, 230.), v.inputs['Density']); o_ = N_('ShaderNodeOutputMaterial'); L(v.outputs[0], o_.inputs['Volume']); m.cycles.volume_step_rate = .25; sc.cycles.volume_bounces = 8; sc.cycles.volume_max_steps = 512
    p = P2(); p.box('humo', (X + .22, .24, H), (x + X / 2 + .02, y, z + H / 2), bev=0); o = p.obj('humo'); o.visible_shadow = False; return o
