# Version detallada de los personajes, los pinos, el camion, el trineo, la botella y el hielo. Lo corre entorno.py al final: reemplaza las funciones de igual nombre.
sys.path.insert(0, HERE); from rama import sprig_image

def spline(pts, k=6, closed=False):
    """Catmull-Rom por los puntos dados"""
    P = [Vector(q) for q in pts]; L = len(P); out = []; g = (lambda i: P[i % L]) if closed else (lambda i: P[max(0, min(L - 1, i))])
    for i in range(L if closed else L - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(k): t = j / k; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out if closed else out + [P[-1]]
def taper(p, m, pts, rs, seg=8):
    """tubo con radio propio en cada punto"""
    pts = [Vector(q) for q in pts]; L = len(pts); vs = []; u = None
    for i, q in enumerate(pts):
        d = (pts[min(i + 1, L - 1)] - pts[max(i - 1, 0)]).normalized(); u = (u - d * u.dot(d)).normalized() if u else d.cross(Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((1, 0, 0))).normalized(); w = d.cross(u); vs += [q + (u * math.cos(a) + w * math.sin(a)) * rs[i] for a in (k / seg * 2 * PI for k in range(seg))]
    p.put(vs, [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(L - 1) for k in range(seg)] + [tuple(reversed(range(seg))), tuple(range((L - 1) * seg, L * seg))], m, True)
def fur(p, pts, r, seg=9, lump=.35, m='veg', seed=0.):
    """ribete de piel: tubo cerrado con bultos"""
    pts = [Vector(q) for q in pts]; L = len(pts); c = sum(pts, Vector()) / L; vs = []
    for i, q in enumerate(pts):
        d = (pts[(i + 1) % L] - pts[i - 1]).normalized(); u = (q - c); u = (u - d * u.dot(d)).normalized(); w = d.cross(u)
        for k in range(seg): a = k / seg * 2 * PI; vs.append(q + (u * math.cos(a) + w * math.sin(a)) * r * (1 + lump * noise.noise(Vector((i * .9, k * 1.3, seed)))))
    p.put(vs, [(i * seg + k, i * seg + (k + 1) % seg, ((i + 1) % L) * seg + (k + 1) % seg, ((i + 1) % L) * seg + k) for i in range(L) for k in range(seg)], m, True)
def ring(cx, cy, z, rx, ry, k=30): return [(cx + rx * math.cos(a), cy + ry * math.sin(a), z) for a in (i / k * 2 * PI for i in range(k))]
def rounded(o, w, seg=3, ang=35):
    """bisela los cantos vivos y aplica"""
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; b = o.modifiers.new('b', 'BEVEL'); b.width = w; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(ang); b.use_clamp_overlap = True; b.harden_normals = False; bpy.ops.object.modifier_apply(modifier='b'); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38)); return o

# ───────── pinos: ramas con agujas recortadas de una textura, mitad verde y mitad nevada
def sprig_mat():
    f_ = os.path.join(WORK, 'rama.png'); sprig_image(f_); im = bpy.data.images.load(f_); m = M['sprig'] = mat('sprig', rough=.75); t = m.node_tree; b = t.nodes['Principled BSDF']; x = t.nodes.new('ShaderNodeTexImage'); x.image = im; a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'tint'; mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    t.links.new(x.outputs[0], mx.inputs[6]); t.links.new(a.outputs[0], mx.inputs[7]); t.links.new(mx.outputs[2], b.inputs['Base Color']); g = t.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .45; t.links.new(x.outputs[1], g.inputs[0]); t.links.new(g.outputs[0], b.inputs['Alpha'])
class Leaves(P2):
    def __init__(s): super().__init__(); s.uv = {}
    def card(s, a, d, w, L, W, snow, tint, bend=0., n=3):
        """rama: nace en a, sale hacia d con largo L y ancho W; bend la curva hacia abajo"""
        o = len(s.v); a, d, w = Vector(a), Vector(d), Vector(w); s.tint = tint; vs = []; u0 = .5 if snow else 0.
        for k in range(n): t = k / (n - 1); c = a + d * L * t - Vector((0, 0, bend * L * t * t)); vs += [c - w * W / 2, c + w * W / 2]
        s.put(vs, [(k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2) for k in range(n - 1)], 'sprig', True)
        for k in range(n): t = .002 + k / (n - 1) * .996; s.uv[o + k * 2] = (t, u0 + .004); s.uv[o + k * 2 + 1] = (t, u0 + .496)
    def rows(s):
        r = [-1] * len(s.v)
        for k, i in enumerate(sorted(s.uv)[::2]): r[i] = r[i + 1] = k
        return r
    def obj(s, name, origin=(0, 0, 0)):
        o = super().obj(name, origin); L = o.data.uv_layers.new(name='UVMap')
        for l in o.data.loops: L.data[l.index].uv = s.uv.get(l.vertex_index, (0, 0))
        o.data.attributes.new('fila', 'INT', 'POINT').data.foreach_set('value', s.rows())      # que par de vertices de rama es cada uno; -1 = tronco
        return o
def fir(p, rg, x, y, h, n_, z=None, snow=.55, wide=.25, tone_=(1, 1, 1)):
    z = height(x, y) if z is None else z; p.tint = (.085, .058, .036); p.tube('veg', [(x, y, z - .01), (x, y, z + h * .92)], h * .020, 6, h * .004); p.tint = (.012, .030, .016); R = lambda t: h * wide * (1.03 - t) ** .92; p.lathe('veg', [(R(0) * (.42 if n_ > 100 else .26), h * .15), (R(.5) * (.36 if n_ > 100 else .24), h * .55), (0, h * .90)], (x, y, z), 9)
    for i in range(n_):
        t = ((i + rg.random()) / n_) ** 1.25; a = i * 2.39996 + rg.uniform(-.3, .3); L = R(t) * rg.uniform(.82, 1.14) + h * .012; dr = lerp(-.42, .55, t) + rg.uniform(-.12, .12); d = Vector((math.cos(a) * math.cos(dr), math.sin(a) * math.cos(dr), math.sin(dr))); s_ = Vector((-math.sin(a), math.cos(a), 0)); ro = rg.uniform(-.75, .75); w = s_ * math.cos(ro) + d.cross(s_) * math.sin(ro); g = rg.uniform(.72, 1.22)
        p.card((x, y, z + h * (.115 + .86 * t)), d, w, L, L * .62 + h * .010, rg.random() < snow, tuple(g * k for k in tone_), .16)
def garlands(p, rg):
    """agujas sobre cada guirnalda y corona ya dibujada"""
    for pts, r in GARL:
        for a, b in zip(pts, pts[1:]):
            L = (b - a).length; k = max(1, round(L / (r * .95)))
            for i in range(k):
                d = (b - a) / L; u = Vector((rg.gauss(0, 1), rg.gauss(0, 1), rg.gauss(0, 1))); u = (u - d * u.dot(d)).normalized(); q = (u * .85 + d * rg.choice((-.7, .7))).normalized(); g = rg.uniform(.95, 1.5); p.card(a.lerp(b, (i + rg.random()) / k), q, d.cross(q).normalized(), r * 2.5, r * 1.9, rg.random() < .10, (g, g, g))
def vegetation():
    p, o = Leaves(), Leaves(); rg = random.Random(3)
    fir(p, rg, *XT[:2], XT[2], 620, RD, .10, .27, (1.15, 1.25, 1.1))
    for x, y, h, n_ in ((-.60, .92, .40, 230), (-.50, 1.22, .50, 230), (.68, .84, .24, 170), (-.41, .205, .15, 150), (.55, .29, .15, 150), (.88, 1.60, .42, 170), (.36, 1.62, .50, 170), (-.30, 1.80, .66, 190), (.10, 1.90, .68, 190), (-.66, 1.10, .46, 200), (-.545, .22, .21, 180), (.555, .17, .19, 160), (-.74, 1.42, .42, 170), (-.505, .115, .12, 130), (-.565, .42, .17, 150)): fir(p, rg, x, y, h, n_)
    for i in range(11): fir(p, rg, .98 + i * .10, 2.05 + i * .05, rg.uniform(.36, .56), 110)
    for i in range(11): fir(p, rg, -.62 - i * .10, 1.85 + i * .08, rg.uniform(.36, .56), 110)
    c = 0
    while c < 210:
        x, y = rg.uniform(-3.4, 3.4), rg.uniform(2.2, 5.6)
        if noise.noise(Vector((x * .9, y * .9, 4))) < -.02 or (2.9 < y < 4.7 and abs(x) < 2.4 and rg.random() < .5) or math.hypot(x - EST[0], y - EST[1]) < .95: continue
        fir(p, rg, x, y, rg.uniform(.15, .30), 44); c += 1
    for x, y, h in ((-.355, -.020, .125), (.365, -.150, .085), (-.215, -.175, .062)): fir(o, rg, x, y, h, 130, RD)
    garlands(p, rg); return p.obj('veg'), o.obj('veg_out')

# ───────── Santa y duendes
def figure(name, coat, trim, tall, fat, beard):
    """miran a +x, parados en z=0; el brazo derecho va aparte para que saluden"""
    p = P2(); k = tall / .100; F = fat * k; skin, cheek = (.74, .42, .29), (.74, .27, .19); gold, dark = (.80, .48, .09), (.020, .016, .015); boot = (.060, .030, .018); pants = coat if beard else (.45, .022, .018)
    def body(q, chains, tris, tint, fold=0., vox=.00125, sc_=(1, 1, 1), sm=3):
        vs, fs = fuse([[(a, r) for a, r in ch] for ch in chains], vox, tris, sm); q.tint = tint; out = []
        for v in vs: v = Vector(v); n_ = noise.noise(Vector((v.x * 160, v.y * 160, v.z * 55 + v.y * 90))) * fold; e = Vector((v.x, v.y, 0)); v = v + (e.normalized() * n_ if e.length > 1e-5 else e); out.append((v.x * F * sc_[0], v.y * F * sc_[1], v.z * k * sc_[2]))
        q.put(out, fs, 'veg', True)
    b_ = .0205 if beard else .0142; Zb = .0435
    for s in (-1, 1):
        y = s * (.0098 if beard else .0070); body(p, [[((0, y, .031), .0092 if beard else .0066), ((.001, y * 1.05, .016), .0078 if beard else .0056)]], 320, pants, .0006); body(p, [[((0, y * 1.05, .0185), .0074 if beard else .0058), ((-.0005, y * 1.05, .0065), .0066 if beard else .0052)], [((-.002, y * 1.05, .0058), .0060 if beard else .0048), ((.0125, y * 1.15, .0045), .0052 if beard else .0038)] + ([] if beard else [((.0175, y * 1.15, .0085), .0022)])], 420, boot, .0004)
        p.tint = trim; fur(p, ring(-.0003 * F, y * 1.05 * F, .0190 * k, (.0082 if beard else .0063) * F, (.0082 if beard else .0063) * F, 20), .0019 * k, 7, seed=s)
    # abrigo: panza, pecho, hombros y falda
    body(p, [[((.0030 if beard else .001, 0, .0420), b_), ((.0020 if beard else 0, 0, .0540), b_ * .86), ((0, 0, .0655), b_ * .56)], [((0, -.0118, .0632), .0072), ((0, .0118, .0632), .0072)], [((0, 0, .0400), b_ * .98), ((0, 0, .0330), b_ * 1.02)]], 2200 if beard else 1300, coat, .0011)
    q = [(b_ * (1.02 + .10 * j) + .0008 * math.sin(i * PI / 4 + j) * j, i / 40 * 2 * PI, lerp(.036, .0245, j / 2)) for j in range(3) for i in range(40)]; p.tint = coat; p.put([(r * math.cos(a) * F, r * math.sin(a) * F, z * k) for r, a, z in q], [(j * 40 + i, j * 40 + (i + 1) % 40, (j + 1) * 40 + (i + 1) % 40, (j + 1) * 40 + i) for j in range(2) for i in range(40)], 'veg', True)
    p.tint = trim; fur(p, [((b_ * 1.22 + .0016 * math.sin(i * PI / 4 + 2)) * math.cos(a) * F, (b_ * 1.22 + .0016 * math.sin(i * PI / 4 + 2)) * math.sin(a) * F, .0242 * k) for i, a in ((i, i / 40 * 2 * PI) for i in range(40))], .0030 * k, 9)
    fx = lambda z: ((.0030 if beard else .001) + math.sqrt(max(0, (b_ * lerp(1, .86, clamp((z - .042) / .012))) ** 2 - max(0, z - .054) ** 2)) + .0006) * F      # frente del abrigo a la altura z
    [taper(p, 'veg', spline([(fx(z), 0, z * k) for z in zz], 5), [.0024 * k * (1 + .5 * noise.noise(Vector((i * .8, zz[0] * 99, 0)))) for i in range(len(zz) * 5 - 4)], 9) for zz in ((.0265, .0315, .0375), (.0460, .0510, .0560, .0610))]
    c0 = .0030 if beard else .001; p.tint = dark; zs = [(b_ * 1.015, .0385), (b_ * 1.050, .0390), (b_ * 1.050, .0445), (b_ * 1.015, .0450)]; p.lathe('veg', [(r * F, z * k) for r, z in zs], (c0 * F, 0, 0), 40)      # cinturon y hebilla
    bx, bz, bw, bh = (c0 + b_ * 1.055) * F, .04175 * k, .0058 * k, .0048 * k; p.tint = gold; [p.box('veg', (.0016 * k, w_, h_), (bx, y_, bz + z_), bev=.0004 * k) for w_, h_, y_, z_ in ((bw * 2, .0017 * k, 0, bh), (bw * 2, .0017 * k, 0, -bh), (.0017 * k, bh * 2, bw, 0), (.0017 * k, bh * 2, -bw, 0), (bw, .0011 * k, bw * .4, 0))]
    if beard: [ball(p, 'veg', (fx(z) + .0022 * k, .0046 * k, z * k), .0012 * k, 8) for z in (.0485, .0545)]
    # cabeza
    hz = .0835; body(p, [[((0, 0, hz + .0010), .0103), ((.0010, 0, hz - .0040), .0092)], [((.0060, -.0044, hz - .0022), .0042), ((.0060, .0044, hz - .0022), .0042)], [((0, 0, .070), .0060), ((0, 0, hz - .005), .0070)]], 900, skin, 0, .0011, (k / F, k / F, 1), 5); X = lambda x, y, z: (x * k, y * k, (hz + z) * k)
    p.tint = cheek; [ball(p, 'veg', X(.0088, s * .0052, -.0024), .0024 * k, 10, (.7, 1, .85)) for s in (-1, 1)]; ball(p, 'veg', X(.0118, 0, -.0012), .0026 * k, 12, (1, 1, .9))
    for s in (-1, 1):
        p.tint = (.80, .80, .78); ball(p, 'veg', X(.0092, s * .0038, .0024), .0016 * k, 10); p.tint = (.05, .10, .16); ball(p, 'veg', X(.0103, s * .0038, .0024), .0009 * k, 8); p.tint = (.80, .78, .74) if beard else (.20, .09, .04); taper(p, 'veg', [X(.0106, s * .0016, .0050), X(.0106, s * .0040, .0060), X(.0086, s * .0066, .0050)], [.0006 * k, .0011 * k, .0004 * k], 6); p.tint = skin
        if beard: ball(p, 'veg', X(-.0005, s * .0104, 0), .0022 * k, 8, (.7, .6, 1.2))
        else: taper(p, 'veg', [X(.0010, s * .0092, -.0010), X(-.0005, s * .0145, .0018), X(-.0030, s * .0200, .0058)], [.0030 * k, .0026 * k, .0004 * k], 8)
    if beard:
        rg = random.Random(5); p.tint = (.80, .78, .74); vs, fs = fuse([[((.0060, y, hz - .0068), .0042), ((.0085, y * .7, hz - .0150), .0036), ((.0095, y * .3, hz - .0215), .0020)] for y in (-.0062, -.0021, .0021, .0062)], .0011, 700, 2); p.put([(x * k, y * k, z * k) for x, y, z in vs], fs, 'veg', True)
        for i in range(44):                                               # mechones de la barba y del pelo
            a = lerp(-1.45, 1.45, (i + rg.random()) / 44); L = lerp(.0195, .0075, abs(a) / 1.45) * rg.uniform(.85, 1.1); r0 = .0112; sx, sy = r0 * math.cos(a), r0 * math.sin(a); w = rg.uniform(-.0012, .0012); g = rg.uniform(.90, 1.04); p.tint = (.80 * g, .785 * g, .75 * g); up = rg.uniform(-.0085, -.0040); taper(p, 'veg', spline([X(sx * .9, sy * .92, up), X(sx * 1.08 + .001, sy + w, up - L * .35), X(sx * .98 + .002, sy * .85 - w, up - L * .7), X(sx * .92 + .003, sy * .62 + w, up - L)], 2), [r * k for r in (.0014, .0020, .0021, .0019, .0015, .0010, .0002)], 6)
        for i in range(16): a = lerp(1.5, 2 * PI - 1.5, i / 15); taper(p, 'veg', [X(.0100 * math.cos(a), .0100 * math.sin(a), .004), X(.0118 * math.cos(a), .0118 * math.sin(a), -.002), X(.0104 * math.cos(a), .0104 * math.sin(a), -.0075)], [.0022 * k, .0026 * k, .0004 * k], 6)
        p.tint = (.84, .82, .79); [taper(p, 'veg', spline([X(.0125, s * .0004, -.0042), X(.0128, s * .0040, -.0054), X(.0105, s * .0082, -.0052), X(.0082, s * .0108, -.0030)], 3), [r * k for r in (.0012, .0017, .0021, .0023, .0023, .0021, .0017, .0011, .0006, .0002)], 8) for s in (-1, 1)]; p.tint = (.30, .05, .04); ball(p, 'veg', X(.0106, 0, -.0070), .0016 * k, 8, (.6, 1.2, .7))
    else:
        p.tint = (.30, .06, .05); taper(p, 'veg', [X(.0098, -.0030, -.0050), X(.0106, 0, -.0060), X(.0098, .0030, -.0050)], [.0003 * k, .0006 * k, .0003 * k], 5); p.tint = (.24, .11, .045); [taper(p, 'veg', [X(.0095 * math.cos(a), .0095 * math.sin(a), .0065), X(.0112 * math.cos(a), .0112 * math.sin(a), .001), X(.0104 * math.cos(a), .0104 * math.sin(a), -.0042)], [.0022 * k, .0022 * k, .0004 * k], 6) for a in (lerp(1.25, 2 * PI - 1.25, i / 15) for i in range(16))]
        for i in range(10): a = i / 10 * 2 * PI; p.tint = trim; p.put([(.0095 * k * math.cos(a - .32), .0095 * k * math.sin(a - .32), .0705 * k), (.0095 * k * math.cos(a + .32), .0095 * k * math.sin(a + .32), .0705 * k), (.0185 * k * math.cos(a), .0185 * k * math.sin(a), .0650 * k)], [(0, 1, 2)], 'veg'); p.tint = gold; ball(p, 'veg', (.0188 * k * math.cos(a), .0188 * k * math.sin(a), .0643 * k), .0010 * k, 6)
    # gorro: cae para atras, con pliegues, ribete y pompon
    p.tint = trim; fur(p, ring(-.0008 * k, 0, (hz + .0082) * k, .0108 * k, .0108 * k, 26), .0028 * k, 9, seed=4.); p.tint = coat; q = spline([(-.0008, 0, hz + .0085), (-.0015, 0, hz + .0165), (-.0060, .0010, hz + .0245), (-.0135, .0030, hz + .0260), (-.0190, .0045, hz + .0190), (-.0205, .0050, hz + .0110)], 4); rs = [lerp(.0112, .0018, (i / (len(q) - 1)) ** .85) * (1 + .07 * math.sin(i * 1.9)) for i in range(len(q))]; taper(p, 'veg', [v * k for v in q], [r * k for r in rs], 18)
    p.tint = trim; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); c = Vector((-.0207, .0050, hz + .0082)); p.put([(c + v.co * .0042 * (1 + .22 * noise.noise(v.co * 3.5))) * k for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces], 'veg', True); bm.free()
    def arm(q, pts, side):
        a, e, h_ = (Vector(v) for v in pts); r = .0066 if beard else .0048; vs, fs = fuse([[(a, r), (e, r * .92), (h_, r * .86)]], .0011, 520); q.tint = coat; q.put([Vector(v) * k + (Vector(v) - a).normalized() * .0005 * k * noise.noise(Vector(v) * 260) for v in vs], fs, 'veg', True); d = (h_ - e).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); q.tint = trim; fur(q, [(h_ + d * .0010 + (u * math.cos(t) + w * math.sin(t)) * r * .80) * k for t in (i / 18 * 2 * PI for i in range(18))], .0021 * k, 7, seed=side)
        g = h_ + d * .0058; vs, fs = fuse([[(h_ + d * .0015, r * .62), (g, r * .80), (g + d * .0042, r * .66)], [(g, r * .4), (g + d * .0022 + Vector((.0034, -side * .0036, 0)), r * .36)]], .0009, 420); q.tint = (.14, .070, .034) if beard else dark; q.put([Vector(v) * k for v in vs], fs, 'veg', True)
    b = p.x.copy(); p.x = T(0, .0155 * F, .0635 * k); arm(p, [(0, 0, 0), (.0025, .0095, -.0125), (.0125, .0070, -.0185)], 1); p.x = b; q = P2(); arm(q, [(0, 0, 0), (.0030, -.0010, .0130), (.0055, .0010, .0235)], -1); return p.obj(name), q.obj(name + '_arm')

# ───────── caballos y renos
def animal(p, deer=False, still=False):
    """mira a +x, apoya en z=0, alto de la cruz ~.70; galopa, o queda parado si still"""
    c = lambda col: setattr(p, 'tint', col); coat = (.27, .130, .055) if deer else (.84, .81, .76); th = .82 if deer else 1.
    def leg(hip, knee, fet, hoof, s, r): return [((hip[0], s * .070, hip[1]), r), ((lerp(hip[0], knee[0], .55), s * .078, lerp(hip[1], knee[1], .55)), r * .72), ((knee[0], s * .080, knee[1]), .040 * th), ((lerp(knee[0], fet[0], .5), s * .080, lerp(knee[1], fet[1], .5)), .026 * th), ((fet[0], s * .080, fet[1]), .031 * th), ((hoof[0], s * .080, hoof[1]), .026 * th)]
    if still: legs = [leg((.20, .52), (.215, .30), (.205, .09), (.225, .045), s, .078 * th) for s in (-1, 1)] + [leg((-.22, .52), (-.27, .30), (-.235, .09), (-.215, .045), s, .100 * th) for s in (-1, 1)]
    else: legs = [leg((.20, .52), (.40, .44), (.44, .25), (.41, .20), -1, .080 * th), leg((.20, .52), (.33, .33), (.20, .20), (.17, .22), 1, .080 * th), leg((-.22, .53), (-.36, .33), (-.52, .20), (-.56, .16), -1, .104 * th), leg((-.22, .53), (-.25, .30), (-.42, .15), (-.46, .11), 1, .104 * th)]
    n_ = 1. if deer else 1.12; neck = [((.20, 0, .60), .130 * n_), ((.31, 0, .76), .098 * n_), ((.385, 0, .92), .076 * n_), ((.415, 0, 1.01), .070)]; hd = [((.415, 0, 1.015), .074), ((.485, 0, .985), .062), ((.565, 0, .935), .044), ((.635, 0, .895), .040)]
    c(coat); p.put(*fuse([[((-.26, 0, .575), .138), ((-.10, 0, .545), .130), ((.05, 0, .535), .136), ((.19, 0, .565), .142)], neck, hd, *legs, [((.43, -.030, .965), .046), ((.43, .030, .965), .046)]], .0125, 3000, 5), 'veg', True)
    for s in (-1, 1): taper(p, 'veg', [(.395, s * .045, 1.06), (.375, s * .075, 1.115), (.350, s * .100, 1.185)], [.016, .026, .003], 7)
    c((.022, .016, .013)); [ball(p, 'veg', (.482, s * .055, 1.005), .0125, 8) for s in (-1, 1)]; [ball(p, 'veg', (.664, s * .018, .905), .007, 6) for s in (-1, 1)]
    for L in legs: (a, _), (b, _) = L[-2], L[-1]; a, b = Vector(a), Vector(b); d = (b - a).normalized(); taper(p, 'veg', [b - d * .012, b + d * .040], [.027 * th, .036 * th], 9)
    if deer:
        c((.70, .60, .47)); p.put(*fuse([[((.275, 0, .72), .090), ((.255, 0, .60), .098), ((.225, 0, .50), .070)]], .014, 420), 'veg', True); taper(p, 'veg', [(-.375, 0, .66), (-.420, 0, .655), (-.450, 0, .60)], [.030, .038, .006], 8); ball(p, 'veg', (.640, 0, .885), .037, 10, (1, .95, .8)); c((.56, .40, .22))
        for s in (-1, 1): taper(p, 'veg', spline([(.405, s * .035, 1.06), (.345, s * .095, 1.17), (.325, s * .165, 1.30), (.375, s * .205, 1.43), (.470, s * .190, 1.52)], 3), [lerp(.021, .006, i / 12) for i in range(13)], 7); [taper(p, 'veg', spline(q, 3), [lerp(.014, .003, i / 6) for i in range(7)], 6) for q in (((.360, s * .085, 1.15), (.450, s * .085, 1.20), (.520, s * .075, 1.29)), ((.325, s * .160, 1.29), (.245, s * .200, 1.35), (.215, s * .205, 1.45)), ((.365, s * .200, 1.41), (.300, s * .235, 1.49), (.300, s * .235, 1.57)))]
        c((.58, .02, .016)); fur(p, [(.300 + .050 * math.sin(a), .112 * math.cos(a), .765 + .095 * math.sin(a)) for a in (i / 24 * 2 * PI for i in range(24))], .020, 7, .05); [fur(p, [(x, .150 * math.cos(a), .545 + .150 * math.sin(a)) for a in (i / 24 * 2 * PI for i in range(24))], .012, 6, .05) for x in (.06,)]; c((.82, .50, .10)); [ball(p, 'veg', (.352 + .02 * abs(j), j * .055, .680 + .012 * abs(j)), .020, 9) for j in (-1, 0, 1)]; c((.025, .018, .016)); ball(p, 'veg', (.672, 0, .912), .021, 9)
    else:
        rg = random.Random(3); c((.60, .55, .48))
        for i in range(16): t = i / 15; x, z = lerp(.445, .115, t), lerp(1.085, .715, t ** .9); s = 1 if i % 2 else -1; taper(p, 'veg', spline([(x, 0, z), (x - .035, s * .055, z - .02), (x - .045, s * .100, z - .09), (x - .030, s * .105, z - .16)], 2), [.022, .030, .030, .026, .020, .012, .003], 6)
        for i in range(8): y = (i - 3.5) * .010; taper(p, 'veg', spline([(-.375, y * .5, .665), (-.47, y, .665), (-.565, y * 1.8, .56), (-.60 + rg.uniform(-.02, .02), y * 2.4, .40), (-.565 + rg.uniform(-.03, .03), y * 2.6, .27)], 2), [.016, .022, .024, .025, .023, .020, .016, .010, .003], 6)
        c((.52, .02, .016)); vs = [(lerp(-.17, .15, i / 10), (.146 + .008 * math.sin(i / 10 * PI)) * math.sin(a), .553 + (.146 + .030 * abs(i / 5 - 1) ** 2) * math.cos(a)) for i in range(11) for a in (lerp(-1.45, 1.45, j / 14) for j in range(15))]; p.put(vs, [(i * 15 + j, i * 15 + j + 1, (i + 1) * 15 + j + 1, (i + 1) * 15 + j) for i in range(10) for j in range(14)], 'veg', True); c((.82, .50, .10)); [p.tube('veg', [vs[i * 15 + j] for j in range(15)], .009, 6) for i in (0, 10)]; [p.tube('veg', [vs[i * 15 + j] for i in range(11)], .009, 6) for j in (0, 14)]
        ball(p, 'veg', (-.16, 0, .735), .018, 8); fur(p, [(.545, .052 * math.cos(a), .945 + .050 * math.sin(a)) for a in (i / 16 * 2 * PI for i in range(16))], .008, 6, 0); [p.tube('veg', [(.545, s * .050, .955), (.43, s * .075, 1.03), (.30, s * .110, .86), (.16, s * .100, .70)], .006, 5) for s in (-1, 1)]; fur(p, [(.225 + .055 * math.sin(a), .150 * math.cos(a), .620 + .125 * math.sin(a)) for a in (i / 24 * 2 * PI for i in range(24))], .012, 6, 0)

# ───────── trineo: costados curvos, hueco, con asiento tapizado
def sleigh():
    """mira a +x, largo ~1, apoya en z=0"""
    red, gold, W = (.50, .016, .013), (.82, .50, .10), .20; up = spline([(-.50, 0, .30), (-.575, 0, .48), (-.610, 0, .66), (-.565, 0, .80), (-.480, 0, .80), (-.430, 0, .70), (-.36, 0, .57), (-.20, 0, .465), (0, 0, .435), (.18, 0, .470), (.32, 0, .565), (.44, 0, .665), (.555, 0, .690), (.620, 0, .610), (.590, 0, .490), (.50, 0, .36), (.36, 0, .255), (.10, 0, .215), (-.20, 0, .215), (-.40, 0, .235)], 5, True); k = len(up); p = P2(); p.tint = red
    for s in (-1, 1): y0, y1 = s * (W - .030), s * W; p.put([(v.x, y, v.z) for y in (y0, y1) for v in up], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], 'veg')
    a = rounded(p.obj('sl_a'), .008, 2); p = P2(); p.tint = (.20, .035, .022); low = [(x, z) for x, z in ((-.53, .70), (-.47, .70), (-.42, .60), (-.36, .43), (.16, .36), (.34, .47), (.50, .60), (.55, .57), (.50, .40), (.35, .26), (-.38, .25), (-.52, .42))]; low = [(v.x, v.z) for v in spline([(x, 0, z) for x, z in low], 3, True)]; j = len(low)
    p.put([(x, s * (W - .028), z) for s in (-1, 1) for x, z in low], [(i, (i + 1) % j, j + (i + 1) % j, j + i) for i in range(j)], 'veg', True)
    for y in (-.10, 0, .10): [ball(p, 'veg', (-.445 + .055 * i, y, .70 - .105 * i), .066, 12, (.55, 1, 1)) for i in range(3)]      # respaldo capitone
    for s in (-1, 1):
        y = s * (W + .004); p.tint = gold; fur(p, [(v.x, y - s * .010, v.z) for v in up], .0125, 7, 0); taper(p, 'veg', spline([(-.66, y, .115), (-.60, y, .050), (-.45, y, .030), (.30, y, .030), (.56, y, .055), (.70, y, .160), (.725, y, .290), (.655, y, .370), (.575, y, .335), (.585, y, .270)], 5), [lerp(.017, .009, abs(i / 45 * 2 - 1) ** 3) for i in range(46)], 8)
        for x in (-.36, -.02, .32): taper(p, 'veg', spline([(x - .05, y, .235), (x - .015, y, .14), (x, y, .035)], 3), [.012] * 7, 7); taper(p, 'veg', spline([(x + .05, y, .235), (x + .015, y, .14), (x, y, .035)], 3), [.012] * 7, 7)
        for cx, cz, r0, d in ((-.475, .60, .062, 1), (.505, .56, .055, -1)): q = [(cx + d * r0 * (1 - i / 34) * math.cos(i / 4.2), y + s * .003, cz + r0 * (1 - i / 34) * math.sin(i / 4.2)) for i in range(30)]; p.tube('veg', q, .0055, 6)
        p.tint = (.84, .82, .78); logo(p, 'veg', (.02, s * (W + .0015), .325), .56, 1 if s < 0 else -1)
    p.tint = (.34, .20, .10); vs, fs = fuse([[((-.27, .02, .50), .135), ((-.30, .02, .66), .135), ((-.30, .02, .82), .085)]], .02, 1500); p.put([Vector(v) + Vector((v[0] + .28, v[1], 0)) * .10 * noise.noise(Vector((v[0] * 9, v[1] * 9, v[2] * 4))) for v in vs], fs, 'veg', True); fur(p, ring(-.30, .02, .88, .088, .088, 24), .018, 7, .5)
    for x, y, z, w, c, r in ((-.27, -.08, .88, .115, (.03, .22, .07), gold), (-.36, .06, .90, .125, (.74, .68, .54), red), (-.26, .075, .94, .085, (.05, .16, .42), gold)):
        b = p.x.copy(); p.x = b @ T(x, y, z, .15, .2, .3); p.tint = c; p.box('veg', (w, w, w), (0, 0, w / 2), bev=.006); p.tint = r; p.box('veg', (w * .2, w * 1.03, w * 1.03), (0, 0, w / 2)); p.box('veg', (w * 1.03, w * .2, w * 1.03), (0, 0, w / 2)); bow(p, (0, 0, w * 1.08), w * .30, 'veg'); p.x = b
    return join([a], p.obj('sleigh'))

# ───────── camion de reparto clasico, cantos redondeados
def truck():
    """caja abierta; mira a +x, ruedas apoyadas en z=0. Las ruedas aparte."""
    red, white, dark, chrome, glass, wood, green, gold = (.52, .016, .013), (.80, .77, .70), (.030, .030, .034), (.55, .55, .56), (.045, .070, .085), (.36, .21, .10), (.02, .13, .045), (.82, .50, .10); p = P2()
    def slab_(c, prof, w, y=0): k = len(prof); p.tint = c; p.put([(x, y + s * w / 2, z) for s in (-1, 1) for x, z in prof], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], 'veg')
    slab_(red, [(.041, .026), (.041, .092), (.047, .1005), (.068, .1010), (.0745, .096), (.0815, .072), (.099, .067), (.1065, .060), (.1085, .050), (.1085, .026)], .078); a = rounded(p.obj('tk_a'), .0052, 4); p = P2()
    b = lambda c, size, at, rot=(0, 0, 0): (setattr(p, 'tint', c), p.box('veg', size, at, rot, 0)); b(dark, (.206, .046, .009), (-.002, 0, .0245)); b(wood, (.134, .102, .006), (-.0385, 0, .0355))
    for s in (-1, 1):
        for i in range(3): b(red, (.133, .0045, .0118), (-.0385, s * .0505, .0465 + i * .0132)); b(red, (.0045, .100, .0118), (-.0385 + s * .0655, 0, .0465 + i * .0132))
        [b(gold, (.0055, .0035, .043), (-.0385 + j * .0615, s * .0540, .0580)) for j in (-1, 1)]
    e = rounded(p.obj('tk_b'), .0011, 2); p = P2()
    for s in (-1, 1):
        y = s * .0394; p.tint = glass; p.put([(x, y, z) for x, z in ((.0475, .0715), (.0475, .0915), (.0510, .0945), (.0665, .0945), (.0700, .0915), (.0755, .0715))], [(0, 1, 2, 3, 4, 5)], 'veg'); p.tint = chrome; fur(p, [(x, y, z) for x, z in ((.0475, .0715), (.0475, .0920), (.0515, .0948), (.0660, .0948), (.0700, .0920), (.0757, .0715))], .0009, 6, 0); p.box('veg', (.0055, .0016, .0014), (.0500, y + s * .0006, .0640), bev=.0005)
        p.tint = white; p.box('veg', (.062, .0006, .0022), (.0740, y + s * .0002, .0585))                                       # filete y guardabarros
        for wx in (-.066, .074): p.tint = red; q = [(wx + .0200 * math.cos(t), s * .0440, .0155 + .0200 * math.sin(t)) for t in (lerp(-.12, PI + .12, i / 18) for i in range(19))]; vs = [(x, y_, z) for x, y_, z0 in [(v[0], v[1], v[2]) for v in q] for y_, z in ((y_ - .0085, z0 - .0004), (y_, z0 + .0014), (y_ + .0085, z0 - .0004))]; p.put(vs, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(18) for j in (0, 1)], 'veg', True)
        b_ = p.x.copy(); p.x = T(.1075, s * .0290, .0470, 0, PI / 2); p.tint = chrome; p.lathe('veg', [(.0070, -.004), (.0074, .001), (.0062, .0022)], seg=22); p.tint = (.95, .88, .66); p.lathe('veg', [(.0062, .0020), (.0040, .0036), (0, .0042)], seg=22); p.x = b_; p.tint = (.60, .02, .01); ball(p, 'veg', (-.1050, s * .038, .030), .0030, 8); p.tint = dark; p.tube('veg', [(.079, s * .040, .073), (.081, s * .048, .078)], .0008, 5); p.box('veg', (.0022, .0060, .0120), (.081, s * .0495, .0800), bev=.0009)
        p.tint = (.86, .84, .80); logo(p, 'veg', (-.0385, s * .0531, .0597), .098, 1 if s < 0 else -1)
    p.tint = glass; p.put([(.0748, y, z) if z > .08 else (.0812, y, z) for y, z in ((-.0325, .0740), (.0325, .0740), (.0300, .0945), (-.0300, .0945))], [(0, 1, 2, 3)], 'veg'); p.tint = chrome; fur(p, [(.0815, -.0330, .0735), (.0815, .0330, .0735), (.0750, .0305, .0952), (.0750, -.0305, .0952)], .0009, 6, 0); p.tube('veg', [(.0780, 0, .0735), (.0750, 0, .0950)], .0007, 5)
    [p.box('veg', (.0016, .036, .0017), (.1092, 0, .0350 + i * .0042), bev=.0005) for i in range(6)]; taper(p, 'veg', [(.1060, -.0480, .0245), (.1125, -.0400, .0245), (.1135, 0, .0245), (.1125, .0400, .0245), (.1060, .0480, .0245)], [.0024] * 5, 9); p.tint = green
    GT = [(.1112, .0118 * math.cos(a), .0470 + .0118 * math.sin(a)) for a in (i / 22 * 2 * PI for i in range(22))]; fur(p, GT, .0032, 7, .8); p.tint = red; ball(p, 'veg', (.1140, 0, .0352), .0022, 8); [taper(p, 'veg', [(.1135, 0, .0352), (.1140, j * .0050, .0380), (.1140, j * .0068, .0345)], [.0010, .0022, .0014], 6) for j in (-1, 1)]
    t = join([a, e], p.obj('truck')); p = P2(); p.x = T(0, 0, 0, PI / 2); p.tint = (.028, .028, .030); p.lathe('veg', [(.0088, -.0060), (.0132, -.0066), (.0150, -.0052), (.0155, -.0030), (.0155, .0030), (.0150, .0052), (.0132, .0066), (.0088, .0060)], seg=36); p.tint = (.78, .76, .70); p.lathe('veg', [(.0126, .00665), (.0110, .0070), (.0094, .0066)], seg=36); p.tint = red; p.lathe('veg', [(.0092, .0062), (.0074, .0040), (.0050, .0050)], seg=30); p.tint = chrome; p.lathe('veg', [(.0050, .0048), (.0042, .0070), (0, .0078)], seg=24)
    return t, p.obj('twheel')

# ───────── botella contour, perfil medido de la foto de referencia (alto 1)
def bottle(p):
    x, y = BOT; H = .400; p.box('stone', (.150, .150, .060), (x, y, RD + .02), bev=.005); snow_sheet(p, (x - .077, y - .077, RD + .049), (.154, 0, 0), (0, .154, 0), .013, 14, 14); z = RD + .056
    keys = [(0, .100), (.012, .114), (.035, .119), (.10, .117), (.16, .119), (.23, .133), (.31, .152), (.39, .166), (.46, .170), (.54, .169), (.60, .159), (.665, .136), (.73, .109), (.79, .089), (.845, .080), (.875, .0800)]; ks = spline([(h, r, 0) for h, r in keys], 8)
    def R(h):
        for a, b in zip(ks, ks[1:]):
            if h <= b.x: return lerp(a.y, b.y, clamp((h - a.x) / max(1e-6, b.x - a.x)))
        return ks[-1].y
    S, NZ = 120, 110; vs = []; stops = [(0, (.030, .004, .003)), (.05, (.085, .006, .004)), (.30, (.130, .007, .004)), (.50, (.185, .009, .005)), (.62, (.300, .020, .008)), (.70, (.560, .110, .022)), (.735, (.640, .230, .080)), (.745, (.50, .56, .53)), (.88, (.60, .66, .64))]; o = len(p.v)
    for j in range(NZ + 1):
        h = .875 * j / NZ; fl = smooth(.045, .09, h) * (1 - smooth(.30, .375, h)) + smooth(.595, .64, h) * (1 - smooth(.80, .86, h)); em = .0028 * (math.exp(-((h - .395) / .005) ** 2) + math.exp(-((h - .578) / .005) ** 2))
        for (h0, c0), (h1, c1) in zip(stops, stops[1:]):
            if h <= h1: break
        t = clamp((h - h0) / (h1 - h0)); p.tint = tuple(lerp(q, w, t) for q, w in zip(c0, c1)); row = []
        for i in range(S): a = i / S * 2 * PI; r = (R(h) + em - .0060 * fl * abs(math.cos(a * 5)) ** 6) * H; row.append((x + r * math.cos(a), y + r * math.sin(a), z + h * H))
        p.put(row, [], 'cola'); vs += row
    k = p.mats.index('cola')
    for j in range(NZ):
        for i in range(S): p.f.append((o + j * S + i, o + j * S + (i + 1) % S, o + (j + 1) * S + (i + 1) % S, o + (j + 1) * S + i)); p.m.append(k); p.sm.append(True)
    p.tint = (.60, .66, .64); p.lathe('cola', [(q * H, h * H) for q, h in ((.080, .875), (.090, .882), (.093, .895), (.093, .925), (.088, .936), (.084, .945))], (x, y, z), 48); p.tint = (1, 1, 1); logo_round(p, 'white', (x, y, z + .486 * H), .1722 * H, .108)
    n_ = 21; vs = [((r * (1 + (.045 * math.cos(i * PI) if e else 0))) * H, i / (n_ * 2) * 2 * PI, h * H) for r, h, e in ((.099, .940, 1), (.097, .955, 1), (.092, .975, 0), (.082, .985, 0)) for i in range(n_ * 2)]; S = n_ * 2; p.put([(x + r * math.cos(a), y + r * math.sin(a), z + h) for r, a, h in vs], [(j * S + i, j * S + (i + 1) % S, (j + 1) * S + (i + 1) % S, (j + 1) * S + i) for j in range(3) for i in range(S)], 'steel', True); p.lathe('bow', [(.083 * H, .985 * H), (.05 * H, .988 * H), (0, .988 * H)], (x, y, z), 36)

# ───────── lengua de hielo
def slab():
    NX, NY, NC, NE = 70, 40, 36, 9; p = Part(); lump = lambda x, y: (.010 * max(0, .5 + noise.noise(Vector((x * 7, y * 8, 3)))) + .0022 * noise.noise(Vector((x * 34, y * 34, 5)))) * smooth(0, -.03, y) * smooth(SY, SY + .05, y) * smooth(0, .06, slab_w(y) - abs(x)); top = [(lerp(-1, 1, i / NX) * slab_w(SY * j / NY), SY * j / NY) for j in range(NY + 1) for i in range(NX + 1)]; top = [(x, y, RD + lump(x, y)) for x, y in top]
    p.put(top, [(j * (NX + 1) + i + 1, j * (NX + 1) + i, (j + 1) * (NX + 1) + i, (j + 1) * (NX + 1) + i + 1) for j in range(NY) for i in range(NX)], 'ground', True); n0, nt = len(p.f), len(top)
    ys = [SY * j / NY for j in range(NY + 1)]; out = [(slab_w(y), y) for y in ys] + [(lerp(1, -1, i / NC) * slab_w(SY), SY) for i in range(1, NC)] + [(-slab_w(y), y) for y in reversed(ys)]; k = len(out); side = []
    for j in range(NE + 1):
        e = j / NE
        for x, y in out: v = Vector((x * 11, y * 11, e * 1.3)); lip = .006 * math.sin(min(1, e * 4) * PI); f = 1 - .10 * e ** 1.5 - e * .16 * abs(noise.noise(v)) - .05 * smooth(0, .3, e) * abs(noise.noise(v * 3.1)) + lip; side.append((x * f, y * f, RD - STH * e * (1 + .75 * noise.noise(Vector((x * 9, y * 9, 7))) + .35 * abs(noise.noise(Vector((x * 26, y * 26, 2)))))))
    p.put(side, [(e * k + i, e * k + i + 1, (e + 1) * k + i + 1, (e + 1) * k + i) for e in range(NE) for i in range(k - 1)], 'soil', True); n1 = len(p.f); p.put([(x * .80, y * .80, RD - STH * .8) for x, y in out], [tuple(range(k))], 'soil')
    me = bpy.data.meshes.new('slab'); me.from_pydata(p.v, [], p.f); [me.materials.append(M[q]) for q in p.mats]; me.polygons.foreach_set('material_index', p.m); me.polygons.foreach_set('use_smooth', p.sm); L = me.uv_layers.new(name='UVMap')
    for i, poly in enumerate(me.polygons):
        for li, vi in zip(poly.loop_indices, poly.vertices): v = me.vertices[vi].co; q = vi - nt; u, w = .668 + (v.x + SX) / 2 / SX * .328, (v.y - SY) / -SY; L.data[li].uv = (u, .004 + w * .128) if i < n0 else ((.668 + (q % k) / (k - 1) * .328, .140 + (q // k) / NE * .028) if i < n1 else (u, .176 + w * .06))
    o = bpy.data.objects.new('slab', me); sc.collection.objects.link(o); return o
