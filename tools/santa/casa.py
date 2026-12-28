# La casa de Santa y lo que la rodea: techo a dos aguas, ala con cupula y toldo, botella gigante, calesita, establo y trineo. Lo corre entorno.py y comparte sus variables.
import json as _json
XA, HW, ZB, HG = -.33, .69, TOP + .02, 1.0            # techo principal: centro, medio ancho, base y alto (escala del galpon)
AX, AR = .70, .35                                    # ala derecha: centro y radio de la cupula
CAR = (.405, .600, .135)                             # calesita: x, y, radio
BOT = (-.522, .690)                                  # botella
EST = (.600, 1.35, -.13)                             # establo, sobre una loma
BENCH = (-.66, .36, FL + .235)                       # mesa de juguetes

def casa_mats():
    m = M['stone'] = mat('stone', rough=.9); n = N(m); s = n.sep(n.geo.outputs['Position']); cx = n.n('ShaderNodeCombineXYZ'); n.link(n.math('ADD', s[0], s[1]), cx.inputs[0]); n.link(s[2], cx.inputs[1]); b = n.n('ShaderNodeTexBrick'); n.link(cx.outputs[0], b.inputs['Vector'])
    for k, v in {'Scale': 1., 'Brick Width': .13, 'Row Height': .062, 'Mortar Size': .004, 'Mortar Smooth': .5, 'Bias': 0.}.items(): b.inputs[k].default_value = v
    b.inputs['Color1'].default_value = (.60, .56, .50, 1); b.inputs['Color2'].default_value = (.36, .34, .32, 1); b.inputs['Mortar'].default_value = (.20, .18, .165, 1); n.color(n.mix(n.rng(n.noise(14, 7, .7), .4, .7, 0., .4), b.outputs[0], (.25, .23, .21))); n.bump(n.math('ADD', n.math('MULTIPLY', b.outputs[1], -1.), n.math('MULTIPLY', n.noise(50, 6), .5)), .6, .008)
    m = M['block'] = mat('block', rough=.9); n = N(m); rn = n.n('ShaderNodeNewGeometry').outputs['Random Per Island']; n.color(n.mix(n.rng(n.noise(16, 8, .72), .40, .68, 0., .55), n.ramp(rn, [(0, (.36, .33, .30)), (.5, (.50, .46, .41)), (1, (.60, .56, .50))]), (.24, .22, .20))); n.bump(n.noise(38, 8, .7), .6, .008)
    m = M['stucco'] = mat('stucco', rough=.9); n = N(m); n.color(n.mix(n.rng(n.noise(8, 7, .7), .4, .7, 0., .5), (.74, .66, .54), (.52, .44, .35))); n.bump(n.noise(60, 6, .7), .3, .004)
    m = M['timber'] = mat('timber', rough=.8); n = N(m); n.color(n.mix(n.noise(14, 7, .7), (.085, .042, .020), (.20, .105, .050))); n.bump(n.noise(50, 6, .7), .5, .004)
    m = M['shingle'] = mat('shingle', rough=.6); n = N(m); s = n.sep(n.geo.outputs['Position']); w = n.math('FRACT', n.math('MULTIPLY', s[2], 16.)); n.color(n.mix(n.rng(w, .0, .25, .7, 0.), n.mix(n.noise(20, 5), (.52, .022, .018), (.34, .014, .012)), (.10, .008, .006))); n.bump(w, .5, .01)
    m = M['cola'] = mat('cola', rough=.05); n = N(m); n.b.inputs['Specular IOR Level'].default_value = .45; n.b.inputs['Coat Weight'].default_value = .15; n.color(n.n('ShaderNodeAttribute', attribute_name='tint').outputs[0])
    for key, base, dot, kind in (('pw_red', (.50, .018, .015), (.82, .79, .72), 0), ('pw_green', (.018, .135, .050), (.70, .42, .10), 1), ('pw_cream', (.74, .68, .56), (.52, .02, .016), 0)):      # papeles de regalo
        m = M[key] = mat(key, rough=.38); n = N(m); s = n.sep(n.geo.outputs['Position']); u = n.math('ADD', s[0], s[1])
        if kind: q = n.math('ABSOLUTE', n.math('SUBTRACT', n.math('FRACT', n.math('MULTIPLY', n.math('ADD', u, s[2]), 26.)), .5)); f_ = n.rng(q, .07, .10, 1., 0.)
        else: q = n.n('ShaderNodeTexVoronoi', feature='F1'); q.inputs['Scale'].default_value = 30; q.inputs['Randomness'].default_value = .25; n.link(n.geo.outputs['Position'], q.inputs['Vector']); f_ = n.rng(q.outputs[0], .20, .25, 1., 0.)
        n.color(n.mix(f_, n.mix(n.noise(9, 4), base, tuple(k * .8 for k in base)), dot)); n.bump(n.noise(16, 4, .6), .18, .006)
    M['glass'] = mat('glass', (.52, .62, .60), .06); M['hay'] = mat('hay', (.62, .42, .13), .9)

# ───────── logo: contornos sacados de la imagen de referencia (logo.json), ancho 1, centrado
def load_logo():
    c = bpy.data.curves.new('logo', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'FRONT'
    for q in _json.load(open(os.path.join(HERE, 'logo.json'))):
        s = c.splines.new('POLY'); s.points.add(len(q) - 1); s.use_cyclic_u = True
        for k, (x, y) in enumerate(q): s.points[k].co = (x, y, 0, 1)
    o = bpy.data.objects.new('logo', c); sc.collection.objects.link(o); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); out = [tuple(v.co[:2]) for v in me.vertices], [tuple(f.vertices) for f in me.polygons]; bpy.data.objects.remove(o); return out
LOGO = load_logo()
def logo(p, m, at, w, side=1):
    """plano, en el plano xz; side=1 mira a -y, side=-1 mira a +y"""
    p.put([(at[0] + side * x * w, at[1], at[2] + z * w) for x, z in LOGO[0]], LOGO[1], m)
def logo_round(p, m, at, r, w, a0=-PI / 2):
    """envuelto en un cilindro vertical de radio r"""
    p.put([(at[0] + r * math.cos(a0 + x * w / r), at[1] + r * math.sin(a0 + x * w / r), at[2] + z * w) for x, z in LOGO[0]], LOGO[1], m)

def outside(p):
    """la casa por fuera, en la escala del galpon"""
    S2, Y0, Y1 = SIDE + .035, FRONT - .03, BACK + .07; ym = (Y0 + Y1) / 2; h = TOP - FL; rg = random.Random(6); p.tint = SNOWY
    for s in (-1, 1): p.box('stone', (.03, Y1 - Y0, h + .02), (s * (SIDE + .02), ym, (TOP + FL) / 2))
    blk = random.Random(11); rows = 15; rh = (h + .02) / rows
    for s in (-1, 1):
        for j in range(rows): sp = blk.uniform(-.022, .022) + (.018 if j % 2 else -.018); [p.box('block', (w_ - .002, .10 + blk.uniform(-.003, .008), rh - .0025), (s * (SIDE - .005) + c_, FRONT - .005 - blk.uniform(0, .004), FL - .01 + (j + .5) * rh), (0, blk.uniform(-.012, .012), blk.uniform(-.02, .02)), .007) for c_, w_ in ((-.060 + (.060 + sp) / 2, .060 + sp), (sp + (.060 - sp) / 2, .060 - sp))]
    for j in range(2):
        x = -S2 - .05
        while x < S2 + .05: w_ = min(blk.uniform(.10, .19), S2 + .05 - x); rz = (PLAT - .03) / 2; p.box('block', (max(.01, w_ - .0025), .03, rz - .0025), (x + w_ / 2, Y0 - .032 - blk.uniform(0, .005), FL - .03 - (j + .5) * rz), (0, 0, blk.uniform(-.02, .02)), .006) if not .57 < x + w_ / 2 < .83 else None; x += w_
    p.box('timber', (.050, .050, h), (.37, FRONT, (TOP + FL) / 2), bev=.004); p.box('timber', (2 * S2 + .04, .07, .075), (0, FRONT - .01, TOP - .015), bev=.006)
    p.box('stone', (2 * S2 + .10, Y1 - Y0 + .06, PLAT - .003), (0, ym, FL - .003 - (PLAT - .003) / 2), bev=.006); p.box('candy', (2 * S2 + .10, .006, .026), (0, Y0 - .032, FL - .016))
    [p.box('stone', (.046, .006, PLAT - .034), (.50 + i * .045, Y0 - .036, FL - .031 - (PLAT - .034) / 2)) for i in range(10)]      # pared detras de la escalera, en tiras para que el recorte de caras ocultas no se lleve lo que asoma
    for i in range(4): t = PLAT * (4 - i) / 5; p.box('grey', (.22, .05, t), (.70, Y0 - .055 - i * .05, FL - PLAT + t / 2))
    # frente a dos aguas con vigas a la vista
    f = FRONT - .02; z_at = lambda x: ZB + HG * (1 - abs(x - XA) / HW)
    for y in (f, Y1): p.put([(XA - HW, y, ZB), (XA + HW, y, ZB), (XA, y, ZB + HG)], [(0, 1, 2)], 'stucco')
    def beam(a, b, w=.050): a, b = Vector((a[0], f - .014, a[1])), Vector((b[0], f - .014, b[1])); d = b - a; p.box('timber', (d.length, .035, w), (a + b) / 2, (0, -math.atan2(d.z, d.x), 0), .004)
    for s in (-1, 1): beam((XA + s * HW, ZB), (XA, ZB + HG), .075); beam((XA + s * .30, ZB), (XA + s * .30, z_at(XA + .30))); beam((XA + s * .30, ZB + .02), (XA + s * .56, ZB + .17), .04); beam((XA + s * .17, ZB + .56), (XA + s * .17, z_at(XA + .17)), .04)
    beam((XA - .30, ZB + .565), (XA + .30, ZB + .565))
    for s in (-1, 1):                                                     # techo: tabla, nieve y carambanos
        ex = HW + (.14 if s < 0 else .02); a = Vector((XA, 0, ZB + HG + .035)); d = Vector((s * ex, 0, -HG / HW * ex)); e = a + d; y0, y1 = Y0 - .13, Y1 + .04; dn = Vector((s * HG, 0, HW)).normalized() * .035
        q = [a, e, e - dn, a - dn]; p.put([(v.x, y, v.z) for y in (y0, y1) for v in q], [(0, 1, 2, 3), (7, 6, 5, 4)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], 'tile')
        o = Vector((a.x, y0 - .012, a.z + .004)); w = (0, y1 - y0 + .02, 0)
        snow_sheet(p, o, d * 1.01, w, .095, 40, 26) if s > 0 else snow_sheet(p, o + d * 1.01, -d * 1.01, w, .095, 40, 26)
        for k in range(13): t = (k + rg.random() * .8) / 13; L = rg.uniform(.025, .075); q = a + d * t; p.lathe('ice', [(0, 0), (.0062, 0), (.0026, -L * .6), (0, -L)], (q.x, y0 + .004, q.z - .045), 6)
        lights(p, [Vector((a.x, y0 - .012, a.z - .035)) + d * ((i + .5) / 11) for i in range(11)], .0125, HALL, 0 if s < 0 else 2)
    for y in (.55, 1.05):                                                 # mansardas rojas sobre el agua izquierda
        x = XA - .40; z = z_at(x) + .10; p.box('shingle', (.22, .22, .20), (x + .02, y, z)); p.box('pane', (.004, .11, .10), (x - .092, y, z + .02)); p.box('gold', (.24, .012, .012), (x + .02, y, z + .185)); p.put([(x + i, y + j, z + .10) for i in (-.11, .15) for j in (-.14, .14)] + [(x - .11, y, z + .19), (x + .15, y, z + .19)], [(0, 4, 5, 2), (1, 3, 5, 4), (0, 1, 4), (2, 5, 3)], 'shingle')
    p.x = T(XA + .30, 1.02, 0); p.box('stone', (.17, .17, 1.05), (0, 0, ZB + .72), bev=.006); p.box('stone', (.215, .215, .06), (0, 0, ZB + 1.25), bev=.01); p.box('black', (.10, .10, .01), (0, 0, ZB + 1.281)); snow_sheet(p, (-.11, -.11, ZB + 1.28), (.22, 0, 0), (0, .05, 0), .03, 8, 4); p.x = Matrix()
    # ventana de arriba con guirnalda, cartel redondo con el logo y cartel de madera
    p.tint = (1, 1, 1); z = ZB + .70; p.box('pane', (.17, .012, .17), (XA, f - .006, z)); [p.box('white', (w_, .024, h_), (XA + x, f - .012, z + k)) for w_, h_, x, k in ((.20, .016, 0, .09), (.20, .016, 0, -.09), (.016, .19, -.092, 0), (.016, .19, .092, 0), (.009, .18, 0, 0), (.18, .009, 0, 0))]
    q = [(XA - .12 + i * .024, f - .045, z - .105 - .012 * math.sin(i * 1.9)) for i in range(11)]; p.tube('pine', q, .022, 7); lights(p, [Vector(v) + Vector((0, -.022, 0)) for v in q[1::2]], .0095, HALL); bow(p, (XA, f - .075, z - .11), .035)
    p.x = T(XA, f - .035, ZB + .350, PI / 2); p.lathe('gold', [(.212, -.02), (.212, .010), (.200, .016), (.193, .008)], seg=56); p.lathe('bow', [(.195, .007), (0, .007)], seg=56); p.x = Matrix(); logo(p, 'white', (XA, f - .0445, ZB + .350), .345)
    p.box('green', (.86, .03, .105), (XA, f - .045, ZB + .080), bev=.006); [p.box('gold', (.84, .004, .006), (XA, f - .0615, ZB + .080 + k)) for k in (-.044, .044)]
    # guirnalda de luces en la viga del frente
    for k, (a, b) in enumerate(((-.96, -.52), (-.52, -.08), (-.08, .36))): q = swag((a, FRONT - .055, TOP - .03), (b, FRONT - .055, TOP - .03), .062, 14); p.tube('pine', q, .0155, 7); lights(p, [v + Vector((0, -.016, -.008)) for v in q[1:-1:2]], .0105, HALL, k); bow(p, (a, FRONT - .075, TOP - .035), .036)
    for s in (-1, 1): x = s * (SIDE - .005); q = [(x + .070 * math.sin(i / 60 * 2 * PI * 4), FRONT - .005 - .060 * math.cos(i / 60 * 2 * PI * 4), FL + .08 + i / 60 * (h - .20)) for i in range(61)]; p.tube('pine', q, .0135, 7); lights(p, [Vector(v) + Vector((0, -.014, 0)) for i, v in enumerate(q) if i % 15 in (0, 2, 13)], .0100, HALL)
    # cupula roja del ala, con el reloj
    p.tint = SNOWY; K = 28; arc = lambda r, a, y: (AX + r * math.cos(a), y, ZB + r * math.sin(a))
    def shellarc(r, a0, a1, ys, m, off=0.):
        vs = []
        for y in ys:
            for i in range(K + 1): v = (y - ys[0]) / (ys[-1] - ys[0]); e = off * math.sqrt(max(0, 1 - abs(2 * v - 1) ** 14)) * math.sin(PI * i / K) ** .5 * (.7 + .6 * noise.noise(Vector((i * .35, y * 4, 2)))) if off and 0 < i < K else 0; vs.append(arc(r + e, lerp(a0, a1, i / K), y))
        p.put(vs, [(j * (K + 1) + i, j * (K + 1) + i + 1, (j + 1) * (K + 1) + i + 1, (j + 1) * (K + 1) + i) for j in range(len(ys) - 1) for i in range(K)], m, True)
    shellarc(AR, PI, 0, [Y0 - .05, Y1], 'shingle'); shellarc(AR + .004, PI - .62, .62, [lerp(Y0 - .06, Y1, i / 14) for i in range(15)], 'snow', .050)
    for y in (f, Y1): p.put([arc(AR - .01, i / K * PI, y) for i in range(K + 1)], [tuple(range(K + 1))], 'stucco')
    p.tint = (1, 1, 1); p.tube('white', [arc(AR - .012, i / 40 * PI, Y0 - .05) for i in range(41)], .022, 8); lights(p, [arc(AR - .012, (i + .5) / 13 * PI, Y0 - .076) for i in range(13)], .0110, HALL)
    p.x = T(AX, f - .012, ZB + .150, PI / 2); p.lathe('gold', [(.118, -.02), (.118, .010), (.110, .016), (.104, .012), (.104, .004)], seg=48); p.lathe('white', [(.104, .004), (0, .004)], seg=48)
    for i in range(12): a = i / 12 * 2 * PI; p.box('black' if i % 3 else 'bow', (.006 if i % 3 else .011, .024, .001), (.085 * math.sin(a), .085 * math.cos(a), .0048), (0, 0, -a))
    p.x = Matrix(); wreath(p, (AX, f - .018, ZB + .150), .138, .024)
    # toldo rayado
    W0, W1, NS, NP = .335, 1.085, 11, 8; prof = [(FRONT - .03 - .27 * math.sin(t * PI / 2), TOP + .005 - .19 * (1 - math.cos(t * PI / 2)) - .03 * t) for t in (i / NP for i in range(NP + 1))]
    for i in range(NS):
        a, b = lerp(W0, W1, i / NS), lerp(W0, W1, (i + 1) / NS); m = 'white' if i % 2 else 'red'; p.put([(x, y, z) for y, z in prof for x in (a, b)], [(k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2) for k in range(NP)], m, True); y, z = prof[-1]; c, r = (a + b) / 2, (b - a) / 2
        p.put([(a, y, z), (b, y, z)] + [(c + r * math.cos(t), y - .002, z - .030 - r * .8 * math.sin(t)) for t in (k / 8 * PI for k in range(9))], [(1, 0, *range(10, 1, -1))], m); ball(p, 'gold', (c, y - .004, z - .034 - r * .8), .0075, 8)
    y, z = prof[-1]; p.tube('white', [(lerp(W0, W1, i / 30), y - .003, z + .010 * abs(math.sin(i * 1.7))) for i in range(31)], .013, 7); [p.tube('gold', [(x, y + .006, z), (x, FRONT - .02, z - .17)], .006, 6) for x in (W0 + .03, W1 - .06)]
    # adentro: guirnaldas sobre las ventanas y mesa de juguetes
    for k, (a, b) in enumerate(((-.94, -.32), (-.32, .32), (.32, .94))): q = swag((a, BACK - .06, .745), (b, BACK - .06, .745), .075, 12); p.tube('pine', q, .010, 6); lights(p, q[1:-1:2], .009, HALL, k)
    x, y, z = BENCH; p.box('wood', (.46, .20, .022), (x, y, z), bev=.004); [p.box('wood', (.026, .026, z - FL), (x + i, y + j, (z + FL) / 2)) for i in (-.20, .20) for j in (-.075, .075)]; toys(p, x, y, z + .011)
def toys(p, x, y, z):
    ball(p, 'blue', (x - .185, y - .03, z + .034), .034, 18); p.tube('white', [(x - .185 + .0345 * math.cos(a), y - .03, z + .034 + .0345 * math.sin(a)) for a in (i / 20 * 2 * PI for i in range(21))], .004, 5)
    b = p.x.copy(); p.x = b @ T(x - .075, y - .04, z)                       # locomotora
    p.box('green', (.080, .036, .020), (0, 0, .022), bev=.003); p.x = b @ T(x - .079, y - .04, z + .044, 0, PI / 2); p.lathe('red', [(0, 0), (.017, 0), (.017, .040), (0, .040)], seg=16); p.x = b @ T(x - .075, y - .04, z); p.box('yellow', (.028, .036, .042), (-.024, 0, .050), bev=.002); p.box('black', (.034, .042, .006), (-.024, 0, .074)); p.lathe('black', [(.005, 0), (.005, .016), (.009, .024), (0, .024)], (.026, 0, .058), 10)
    for i in (-.024, .002, .026):
        for s in (-1, 1): p.x = b @ T(x - .075 + i, y - .04 + s * .019, z + .011, PI / 2); p.lathe('red', [(0, -.003), (.011, -.003), (.011, .003), (0, .003)], seg=14)
    p.x = b @ T(x + .045, y - .01, z)                                     # osito
    for c, r, q in (((0, 0, .026), .026, (1, .85, 1)), ((0, -.004, .066), .021, (1, 1, 1)), ((-.016, 0, .084), .008, (1, 1, 1)), ((.016, 0, .084), .008, (1, 1, 1)), ((-.024, -.012, .034), .010, (1, 1, 1)), ((.024, -.012, .034), .010, (1, 1, 1)), ((-.016, -.022, .010), .012, (1, 1, 1)), ((.016, -.022, .010), .012, (1, 1, 1))): ball(p, 'card', c, r, 12, q)
    [ball(p, 'black', c, .003, 6) for c in ((-.007, -.024, .071), (.007, -.024, .071), (0, -.026, .063))]; bow(p, (0, -.022, .048), .012); p.x = b
    gift(p, x + .150, y + .01, z, .075, .070, .060, .3, 'green', 'gold')

# ───────── animales: esferas fundidas, para que no se vean las uniones
def fuse(chains, vox, tris, smooth_=4):
    bm = bmesh.new()
    for pts in chains:
        for (a, ra), (b, rb) in zip(pts, pts[1:]):
            a, b = Vector(a), Vector(b); k = max(1, int((b - a).length / (min(ra, rb) * .45)))
            for i in range(k + 1): bmesh.ops.create_icosphere(bm, subdivisions=2, radius=lerp(ra, rb, i / k), matrix=Matrix.Translation(a.lerp(b, i / k)))
    me = bpy.data.meshes.new('f'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('f', me); sc.collection.objects.link(o); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox; s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = smooth_
    n_ = sum(len(f.vertices) - 2 for f in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / max(1, n_)); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; out = [tuple(v.co) for v in me.vertices], [tuple(f.vertices) for f in me.polygons]; bpy.data.objects.remove(o); return out
def animal(p, deer=False, still=False):
    """mira a +x, apoya en z=0, alto de la cruz ~.70; galopa, o queda parado si still"""
    c = lambda col: setattr(p, 'tint', col); coat = (.30, .150, .065) if deer else (.84, .81, .76); th = .85 if deer else 1.
    if still: legs = [[((x, s * .075, .50), .060 * th), ((x + .01, s * .075, .27), .036 * th), ((x, s * .075, .035), .034 * th)] for x in (.20, -.22) for s in (-1, 1)]
    else: legs = [[((.20, -.075, .50), .065 * th), ((.40, -.075, .42), .042 * th), ((.42, -.075, .22), .032 * th)], [((.20, .075, .50), .065 * th), ((.34, .075, .32), .042 * th), ((.24, .075, .16), .032 * th)], [((-.22, -.075, .50), .080 * th), ((-.34, -.075, .30), .044 * th), ((-.50, -.075, .16), .032 * th)], [((-.22, .075, .50), .080 * th), ((-.24, .075, .28), .044 * th), ((-.40, .075, .10), .032 * th)]]
    nk = [((.24, 0, .62), .125), ((.36, 0, .84), .085), ((.42, 0, .98), .070)]; hd = [((.42, 0, 1.0), .076), ((.54, 0, .94), .056), ((.62, 0, .90), .046)]
    c(coat); p.put(*fuse([[((-.24, 0, .57), .145), ((0, 0, .54), .135), ((.20, 0, .57), .140)], nk, hd, *legs], .018, 1500), 'veg', True)
    for s in (-1, 1): p.tube('veg', [(.39, s * .045, 1.05), (.37, s * .065, 1.14)], .022, 6, .004)
    c((.02, .015, .012)); [ball(p, 'veg', (.485, s * .056, 1.005), .013, 6) for s in (-1, 1)]; [ball(p, 'veg', L[-1][0], .040, 8, (1.1, 1, .9)) for L in legs]
    if deer:
        c((.78, .68, .54)); ball(p, 'veg', (.27, 0, .62), .115, 10, (.8, .9, 1.2)); ball(p, 'veg', (-.37, 0, .64), .055, 8); c((.60, .42, .22))
        for s in (-1, 1): p.tube('veg', [(.40, s * .035, 1.05), (.34, s * .12, 1.20), (.36, s * .20, 1.36), (.44, s * .20, 1.50)], .020, 6, .008); [p.tube('veg', [a, b], .014, 5, .006) for a, b in (((.345, s * .13, 1.22), (.46, s * .15, 1.32)), ((.355, s * .19, 1.34), (.27, s * .25, 1.46)))]
        c((.62, .02, .016)); p.tube('veg', [(.30 + .042 * math.sin(a), .115 * math.cos(a), .76 + .10 * math.sin(a)) for a in (i / 16 * 2 * PI for i in range(17))], .022, 6); c((.85, .50, .08)); ball(p, 'veg', (.37, 0, .69), .030, 8); c((.03, .02, .02)); ball(p, 'veg', (.655, 0, .905), .022, 8)
    else:
        c((.55, .50, .44)); p.tube('veg', [(.40, 0, 1.08), (.30, 0, 1.00), (.22, 0, .86), (.14, 0, .72)], .036, 7, .020); p.tube('veg', [(-.36, 0, .66), (-.50, 0, .62), (-.56, 0, .42), (-.52, 0, .28)], .045, 7, .012)
        c((.55, .02, .016)); ball(p, 'veg', (-.02, 0, .585), .165, 14, (1., .90, .72)); c((.85, .50, .08)); [p.tube('veg', [(x, .150 * math.cos(a), .55 + .155 * math.sin(a)) for a in (i / 18 * 2 * PI for i in range(19))], .012, 5) for x in (-.16, .13)]; p.tube('veg', [(.54, .060 * math.cos(a), .94 + .062 * math.sin(a)) for a in (i / 12 * 2 * PI for i in range(13))], .009, 5)

def carousel():
    """plataforma fija y parte que gira (origen en el eje, piso en z=0)"""
    R = CAR[2]; p = P2(); K = 40
    p.lathe('white', [(R * 1.06, 0), (R * 1.06, .010), (0, .010)], seg=56)
    for i in range(K): a, b = i / K * 2 * PI, (i + 1) / K * 2 * PI; p.put([(r * math.cos(t), r * math.sin(t), .0112) for r, t in ((R * .90, a), (R * 1.06, a), (R * 1.06, b), (R * .90, b))], [(0, 1, 2, 3)], 'bow' if i % 2 else 'white')
    [ball(p, 'bulb', (R * 1.065 * math.cos(a), R * 1.065 * math.sin(a), .006), .0026, 6) for a in (i / 44 * 2 * PI for i in range(44))]; base = p.obj('car_base'); p = P2()
    p.lathe('bow', [(R * .90, .010), (R * .90, .030), (0, .030)], seg=56); p.tube('gold', [(R * .905 * math.cos(a), R * .905 * math.sin(a), .029) for a in (i / 56 * 2 * PI for i in range(57))], .0018, 6); [logo_round(p, 'white', (0, 0, .0195), R * .907, .046, i / 8 * 2 * PI - PI / 2) for i in range(8)]
    p.lathe('candy', [(R * .24, .030), (R * .24, .200)], seg=32); [p.tube('gold', [(R * .245 * math.cos(a), R * .245 * math.sin(a), z) for a in (i / 32 * 2 * PI for i in range(33))], .0025, 6) for z in (.034, .19)]
    ZC, N8 = .188, 8                                                      # corona ondulada, con el logo, adornos y lamparitas
    vs = [(R * (1.0 + .02 * k) * math.cos(a), R * (1.0 + .02 * k) * math.sin(a), ZC + (-.012 * abs(math.cos(a * N8 / 2)) if k == 0 else .034 + .004 * math.cos(a * N8))) for a in (i / 96 * 2 * PI for i in range(96)) for k in (0, 1)]; p.put(vs, [(i * 2, (i * 2 + 2) % 192, (i * 2 + 3) % 192, i * 2 + 1) for i in range(96)], 'bow', True)
    for k in (0, 1): p.tube('white', [vs[(i * 2 + k) % 192] for i in range(97)], .0028, 6)
    [logo_round(p, 'white', (0, 0, ZC + .017), R * 1.025, .072, i / 8 * 2 * PI - PI / 2 + PI / 8) for i in range(8)]
    cone = [(R * 1.03, ZC + .034), (R * .55, ZC + .078), (R * .16, ZC + .128), (R * .10, ZC + .134)]
    for i in range(16): a, b = i / 16 * 2 * PI, (i + 1) / 16 * 2 * PI; p.put([(r * math.cos(t), r * math.sin(t), z) for r, z in cone for t in (a, (a + b) / 2, b)], [(j * 3 + k, j * 3 + k + 1, j * 3 + k + 4, j * 3 + k + 3) for j in range(3) for k in (0, 1)], 'white' if i % 2 else 'bow', True)
    p.lathe('white', [(R, ZC + .02), (0, ZC + .02)], seg=40); p.lathe('white', [(R * .11, ZC + .130), (R * .09, ZC + .155), (R * .05, ZC + .162), (0, ZC + .164)], seg=24); ball(p, 'gold', (0, 0, ZC + .174), .010, 14)
    for i in range(N8):
        a = (i + .5) / N8 * 2 * PI; c, s = math.cos(a), math.sin(a); p.tube('candy', [(R * .96 * c, R * .96 * s, .030), (R * .96 * c, R * .96 * s, ZC + .02)], .0028, 8); a = i / N8 * 2 * PI; c, s = math.cos(a), math.sin(a); ball(p, ('gold', 'white')[i % 2], (R * 1.05 * c, R * 1.05 * s, ZC + .010), .0105, 14, (1, 1, 1.25))
        for t in range(7): j = t / 6 * 2.999; k = int(j); r = lerp(cone[k][0], cone[k + 1][0], j - k); ball(p, 'bulb', (r * c, r * s, lerp(cone[k][1], cone[k + 1][1], j - k) + .002), .0030, 6)
    [ball(p, 'bulb', (R * 1.04 * math.cos(a), R * 1.04 * math.sin(a), ZC + .038), .0024, 6) for a in (i / 32 * 2 * PI for i in range(32))]
    for i in range(6):
        a = i / 6 * 2 * PI + .3; r = R * .64; x, y = r * math.cos(a), r * math.sin(a); p.x = Matrix(); p.tube('gold', [(x, y, .030), (x, y, ZC + .02)], .0018, 7); p.x = T(x, y, .040 + .012 * (i % 2), 0, 0, a + PI / 2) @ Matrix.Scale(.082, 4); animal(p)
    return base, p.obj('car_rotor')

def sleigh():
    """mira a +x, largo ~1, apoya en z=0"""
    p = P2(); red, gold = (.56, .020, .016), (.85, .50, .08); W = .21; prof = [(-.46, .20), (-.56, .50), (-.54, .74), (-.44, .74), (-.36, .50), (-.10, .40), (.14, .42), (.30, .58), (.44, .66), (.54, .58), (.50, .36), (.36, .20)]; k = len(prof); p.tint = red
    p.put([(x, s * W, z) for s in (-1, 1) for x, z in prof], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], 'veg')
    for s in (-1, 1):
        p.tint = gold; y = s * (W + .008); p.tube('veg', [(x, y, z) for x, z in prof[1:11]], .018, 6); p.tube('veg', [(-.62, y, .10), (-.56, y, .04), (.40, y, .04), (.60, y, .10), (.68, y, .24), (.60, y, .34), (.52, y, .27)], .020, 7); [p.tube('veg', [(x, y, .04), (x, y, .24)], .015, 6) for x in (-.34, 0, .30)]; p.tint = (.84, .82, .78); logo(p, 'veg', (.02, s * (W + .006), .305), .60, 1 if s < 0 else -1)
    p.tint = (.36, .22, .11); p.put(*fuse([[((-.30, 0, .58), .17), ((-.32, 0, .76), .13)]], .03, 500), 'veg', True)
    for x, y, z, w, c, r in ((-.24, -.10, .74, .15, (.03, .24, .08), gold), (-.36, .08, .82, .14, (.72, .66, .52), red), (-.40, -.10, .84, .12, red, gold)):
        b = p.x.copy(); p.x = b @ T(x, y, z, .15, .2, .3); p.tint = c; p.box('veg', (w, w, w), (0, 0, w / 2)); p.tint = r; p.box('veg', (w * .2, w * 1.03, w * 1.03), (0, 0, w / 2)); p.box('veg', (w * 1.03, w * .2, w * 1.03), (0, 0, w / 2)); p.x = b
    return p.obj('sleigh')

def bottle(p):
    """botella contour gigante"""
    x, y = BOT; p.box('stone', (.125, .125, .060), (x, y, RD + .02), bev=.004); snow_sheet(p, (x - .064, y - .064, RD + .049), (.128, 0, 0), (0, .128, 0), .012, 8, 8); z = RD + .054; p.tint = (1, 1, 1)
    keys = [(0, .034), (.010, .0385), (.055, .0365), (.090, .0330), (.125, .0365), (.170, .0425), (.215, .0425), (.255, .0350), (.300, .0240), (.340, .0180), (.375, .0165)]
    def R(h):
        for (a, ra), (b, rb) in zip(keys, keys[1:]):
            if h <= b: return lerp(ra, rb, smooth(0, 1, (h - a) / (b - a)))
        return keys[-1][1]
    S, NZ = 64, 60; vs = []                                               # costillas verticales abajo y en el hombro, lisa en la banda del logo
    for j in range(NZ + 1):
        h = .335 * j / NZ; rib = .0016 * (smooth(.012, .035, h) * (1 - smooth(.120, .145, h)) + smooth(.235, .255, h) * (1 - smooth(.290, .325, h)))
        for i in range(S): a = i / S * 2 * PI; r = R(h) + rib * math.cos(a * 16); vs.append((x + r * math.cos(a), y + r * math.sin(a), z + h))
    p.put(vs, [(j * S + i, j * S + (i + 1) % S, (j + 1) * S + (i + 1) % S, (j + 1) * S + i) for j in range(NZ) for i in range(S)], 'cola', True)
    p.lathe('glass', [(R(.335), .335), (R(.36), .360), (.0165, .372), (.0190, .376), (.0190, .384)], (x, y, z), 32); logo_round(p, 'white', (x, y, z + .1925), .0436, .082)
    p.lathe('bow', [(.0190, .380), (.0230, .381), (.0220, .392), (.019, .396), (0, .397)], (x, y, z), 22, False); p.lathe('snow', [(.0205, .391), (.021, .398), (.012, .409), (0, .411)], (x, y, z), 20)

def stable(p):
    """establo abierto, con farol y heno"""
    b = p.x.copy(); p.x = b @ T(*EST, 0, 0, -.12); p.tint = SNOWY; W, D, H = .27, .15, .125
    p.box('wood', (W, D, .008), (0, 0, .002)); p.box('red', (W, .006, H), (0, D / 2, H / 2)); [p.box('red', (.006, D, H), (s * W / 2, 0, H / 2)) for s in (-1, 1)]; [p.box('white', (.012, .012, H), (x, -D / 2, H / 2)) for x in (-W / 2, -W / 6, W / 6, W / 2)]; p.box('white', (W + .012, .012, .012), (0, -D / 2, H))
    p.put([(-W / 2, -D / 2, H), (W / 2, -D / 2, H), (0, -D / 2, H + .095)], [(0, 1, 2)], 'red'); [p.box('white', (.166, .010, .012), (s * W / 4, -D / 2 - .004, H + .048), (0, s * .613, 0)) for s in (-1, 1)]
    for s in (-1, 1): p.put([(0, y, H + .108) for y in (-D / 2 - .02, D / 2 + .01)] + [(s * (W / 2 + .025), y, H - .010) for y in (-D / 2 - .02, D / 2 + .01)], [(0, 1, 3, 2)], 'tile')
    snow_sheet(p, (0, -D / 2 - .024, H + .110), (W / 2 + .028, 0, -.120), (0, D + .035, 0), .020, 14, 8); snow_sheet(p, (-W / 2 - .028, -D / 2 - .024, H - .010), (W / 2 + .028, 0, .120), (0, D + .035, 0), .020, 14, 8)
    p.tint = (1, 1, 1); [p.box('wood', (W / 3 - .014, .005, .010), (x, -D / 2, z)) for x in (-W / 3, 0, W / 3) for z in (.026, .044)]; [ball(p, 'hay', (x, .035, .012), .026, 9, (1.3, 1, .6)) for x in (-.09, 0, .09)]; ball(p, 'bulb', (0, -D / 2 - .012, H + .014), .006, 10); wreath(p, (0, -D / 2 - .012, H + .062), .017, .0042); p.x = b
HERD = [(T(*EST, 0, 0, -.12) @ T(x, -.012, .006, 0, 0, -PI / 2 + r)) @ Matrix.Scale(.082, 4) for x, r in ((-.09, .25), (0., -.2), (.09, -.35))]

def smoke_puffs(x, y, z):
    """humo solo para los renders de prueba: en la web lo dibuja santa.js"""
    m = M['humo'] = mat('humo', (.92, .92, .95), 1.); t = m.node_tree; b = t.nodes['Principled BSDF']; lw = t.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; mr = t.nodes.new('ShaderNodeMapRange'); t.links.new(lw.outputs['Facing'], mr.inputs[0])
    for i, v in enumerate((0., .85, .30, 0.)): mr.inputs[i + 1].default_value = v
    t.links.new(mr.outputs[0], b.inputs['Alpha']); p = P2()
    for i in range(16): k = i / 15; ball(p, 'humo', (x + .26 * k * k + .014 * math.sin(k * 9), y, z + .34 * k), .016 + .042 * k, 20)
    o = p.obj('humo'); o.visible_shadow = False; return o
