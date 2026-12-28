# Lo que rodea al taller: fachada, nieve, calle, camion, pueblo, arbol, luces, Santa y duendes. Lo corre build.py y comparte sus variables.
RD, BASE = -.46, -.39                    # altura del suelo y del piso del taller
PLAT = (BASE - RD) / HK                  # alto del anden, en la escala del galpon
RY, RW = .36, .062                       # la calle cruza de lado a lado: centro y medio ancho
STOP = -.14 * HK + .0385; TRIP = 1.6     # x del camion mientras carga, y cuanto recorre para entrar o salir
RIDGE = BASE + (TOP - FL + .25) * HK
CHIM = [(-.345, 1.80, .046, 1.30), (-.185, 1.90, .038, 1.08)]; TANK = (.70, 1.45); POSTS = [(-.315, .462, 1), (.30, .462, -1)]; XT = (.485, .555, .47)      # XT: arbol de navidad (x, y, alto)
XMAS = []                                # lucecitas: (posicion en el mundo, color 0..3)

def height(x, y):
    d = max(abs(x) - .60, 0) + max(y - 1.75, 0); free = smooth(.09, .40, abs(y - RY)); h = RD + .05 * smooth(0, .5, d) * (1 + fbm((x * 2, y * 2, 3))) * free
    hill = smooth(1.9, 5.2, y + .55 * abs(x)) * (.42 + .40 * noise.noise(Vector((x * .55 + 2.3, y * .30, 1.7))) + .10 * noise.noise(Vector((x * 1.7, y * .9, 6))))
    peak = smooth(4.6, 7.2, y) * max(0, .55 + ridged((x * .42 + 5, y * .42, 2)) * .62)
    bank = .012 * math.exp(-((abs(y - RY) - .094) / .020) ** 2) * (.7 + .8 * noise.noise(Vector((x * 14, y * 9, 1)))) * (1 if y < RY else .35)
    drift = .012 * (.5 + noise.noise(Vector((x * 5.5, y * 6.5, 8)))) * smooth(.0, .06, y) * smooth(.11, .16, abs(y - RY)) * (1 if y < RY else smooth(.50, .56, abs(x)))
    return h + max(hill, 0) + peak + bank * smooth(0, .05, y) + drift + .10 * smooth(.62, 1.5, abs(x)) * (1 + .6 * noise.noise(Vector((x * 1.4, y * 1.1, 9)))) * free

def ground_mat():
    m = M['ground'] = mat('ground', rough=.75); n = N(m); x, y, z = n.sep(n.geo.outputs['Position'])[:3]; ab = lambda v: n.math('ABSOLUTE', v); mul = lambda a, b: n.math('MULTIPLY', a, b); sub = lambda a, b: n.math('SUBTRACT', a, b); nz = n.sep(n.geo.outputs['Normal'])[2]
    fine = n.noise(160, 5, .7); g = n.ramp(n.noise(7, 8, .65), [(.30, (.66, .74, .86)), (.52, (.80, .85, .92)), (.75, (.88, .90, .94))]); g = n.mix(mul(n.rng(nz, .74, .60), n.rng(z, -.10, .15)), g, n.ramp(n.noise(5, 9, .75), [(.35, (.075, .085, .105)), (.65, (.24, .25, .28))]))      # piedra en las laderas empinadas
    wob = mul(sub(n.noise(30, 6, .7), .5), .030); d = ab(sub(y, RY))
    pk = n.ramp(n.noise(22, 8, .75, n.pos((.25, 1, 1))), [(.3, (.30, .31, .34)), (.7, (.58, .61, .67))]); pk = n.mix(mul(n.rng(ab(sub(n.math('ADD', d, mul(wob, .12)), .040)), .0065, .0095, 1., 0.), n.rng(n.noise(18, 7, .7, n.pos((.3, 1, 1))), .34, .5, .35, .95)), pk, (.115, .11, .115))      # nieve pisada con dos huellas de ruedas
    tread = n.math('GREATER_THAN', n.math('SINE', mul(x, 700.)), .2); pk = n.mix(mul(mul(tread, .30), n.rng(ab(sub(d, .040)), .006, .009, 1., 0.)), pk, (.05, .05, .055)); g = n.mix(n.rng(n.math('ADD', d, wob), RW - .004, RW + .012, 1., 0.), g, pk)
    yard = mul(mul(n.rng(y, .425, .445), n.rng(y, .70, .72, 1., 0.)), n.rng(n.math('ADD', ab(x), wob), .47, .53, 1., 0.)); cc = n.ramp(n.noise(12, 9, .72), [(.3, (.17, .165, .16)), (.7, (.34, .335, .33))]); g = n.mix(mul(yard, n.rng(n.noise(13, 8, .7), .42, .52)), g, cc)      # cemento que asoma entre la nieve
    n.color(g); n.bump(n.math('ADD', mul(fine, .6), n.noise(26, 6, .65)), .40, .006)
    # corte: nieve arriba y hielo azul abajo
    m = M['soil'] = mat('soil', rough=.25); n = N(m); z = n.sep(n.geo.outputs['Position'])[2]; w = n.math('ADD', z, n.math('MULTIPLY', n.math('SUBTRACT', n.noise(16, 6), .5), .018))
    c = n.ramp(n.rng(w, RD - .056, RD), [(0, (.045, .17, .32)), (.40, (.13, .36, .54)), (.70, (.34, .60, .75)), (.80, (.80, .87, .93)), (1, (.86, .90, .94))]); n.color(n.mix(n.math('MULTIPLY', n.math('MULTIPLY', n.rng(n.voro(15), 0., .020, .55, 0.), n.rng(n.noise(9, 4), .42, .62)), n.rng(w, RD - .014, RD - .022)), c, (.72, .88, .95))); n.bump(n.noise(40, 7, .7), .5, .006)
    m = M['snow'] = mat('snow', (.84, .88, .94), .7); n = N(m); n.bump(n.noise(60, 6, .65), .35, .004); M['ice'] = mat('ice', (.66, .83, .94), .12); M['tile'] = mat('tile', (.33, .095, .050), .75); M['plaster'] = mat('plaster', (.52, .30, .16), .85); M['pane'] = mat('pane', (.10, .13, .15), .15, (1, .66, .32), 0)
    m = M['candy'] = mat('candy', rough=.3); n = N(m); s = n.sep(n.geo.outputs['Position']); st = n.math('FRACT', n.math('ADD', mul2(n, s[2], 15.), n.math('MULTIPLY', n.math('ADD', s[0], s[1]), 15.))); n.color(n.mix(n.rng(n.math('ABSOLUTE', n.math('SUBTRACT', st, .5)), .235, .265), (.62, .018, .016), (.84, .82, .78)))
    m = M['pine'] = mat('pine', rough=.7); n = N(m); n.color(n.mix(n.rng(n.noise(90, 5, .7), .40, .62), (.012, .045, .016), (.055, .15, .045))); n.bump(n.noise(130, 4), 1., .010); M['gold'] = mat('gold', (.85, .50, .10), .25, metal=.85); M['bow'] = mat('bow', (.62, .018, .016), .35)
    for i, c in enumerate(((.85, .03, .02), (.04, .55, .08), (.95, .52, .04), (.05, .20, .85))): M[f'x{i}'] = mat(f'x{i}', c, .2, c, 0)
    m = M['veg'] = mat('veg', rough=.7); a = m.node_tree.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'tint'; m.node_tree.links.new(a.outputs[0], m.node_tree.nodes['Principled BSDF'].inputs[0])
def mul2(n, a, b): return n.math('MULTIPLY', a, b)
SNOWY = (1, 1, 2)                        # las piezas con este tinte juntan nieve en lo que mira para arriba
def snow_all():
    for key, m in M.items():
        if key in ('ground', 'soil', 'snow', 'ice', 'veg', 'duck', 'hat', 'bulb', 'pane', 'probe', 'x0', 'x1', 'x2', 'x3', 'floor'): continue
        n = N(m); inp = n.b.inputs['Base Color']; src = inp.links[0].from_socket if inp.links else tuple(inp.default_value[:3]); at = n.n('ShaderNodeAttribute', attribute_name='tint'); on = n.math('GREATER_THAN', n.sep(at.outputs[0])[2], 1.5); up = n.math('ADD', n.sep(n.geo.outputs['Normal'])[2], n.math('MULTIPLY', n.math('SUBTRACT', n.noise(22, 6, .7), .5), .5)); n.color(n.mix(n.math('MULTIPLY', on, n.rng(up, .50, .62)), src, (.84, .88, .94)))

def grid(name, xs, ys, uv, dz=0., skip=None):
    vs = [(x, y, height(x, y) + dz) for y in ys for x in xs]; nx = len(xs)
    fs = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(len(ys) - 1) for i in range(nx - 1) if not (skip and skip((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2))]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.materials.append(M['ground']); me.polygons.foreach_set('use_smooth', [True] * len(fs)); L = me.uv_layers.new(name='UVMap')
    for l in me.loops: j, i = divmod(l.vertex_index, nx); L.data[l.index].uv = uv(i / (nx - 1), j / (len(ys) - 1))
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def terrain():
    lin = lambda a, b, k: [a + (b - a) * i / k for i in range(k + 1)]
    near = grid('near', lin(-.76, .76, 84), lin(0, 1.0, 72), lambda i, j: (.004 + i * .655, .004 + j * .432))
    xs = [math.copysign(7.2 * abs(t) ** 2.1, t) for t in lin(-1, 1, 130)]; ys = [8.5 * t ** 1.8 for t in lin(0, 1, 100)]
    return near, grid('far', xs, ys, lambda i, j: (.004 + i * .992, .445 + j * .55), -.004, lambda x, y: abs(x) < .70 and y < .94)
SX, SY, SRAD, STH = .415, -.240, .20, .056            # la lengua de hielo y nieve que sale del papel
def slab_w(y): return SX if y > SY + SRAD else SX - SRAD + math.sqrt(max(0, SRAD ** 2 - (SY + SRAD - y) ** 2))
def slab():
    NX, NY = 40, 16; p = Part(); lump = lambda x, y: .010 * max(0, .5 + noise.noise(Vector((x * 7, y * 8, 3)))) * smooth(0, -.03, y) * smooth(SY, SY + .05, y) * smooth(0, .06, slab_w(y) - abs(x)); top = [(lerp(-1, 1, i / NX) * slab_w(SY * j / NY), SY * j / NY) for j in range(NY + 1) for i in range(NX + 1)]; top = [(x, y, RD + lump(x, y)) for x, y in top]
    p.put(top, [(j * (NX + 1) + i + 1, j * (NX + 1) + i, (j + 1) * (NX + 1) + i, (j + 1) * (NX + 1) + i + 1) for j in range(NY) for i in range(NX)], 'ground', True); n0, nt = len(p.f), len(top)
    ys = [SY * j / NY for j in range(NY + 1)]; out = [(slab_w(y), y) for y in ys] + [(lerp(1, -1, i / 12) * slab_w(SY), SY) for i in range(1, 12)] + [(-slab_w(y), y) for y in reversed(ys)]; k = len(out); jag = lambda i, e: 1 - .06 * e - (.05 * abs(noise.noise(Vector((i * .55, e * 3, 5)))) if e else 0)
    p.put([(x * jag(i, e), y * jag(i, e), RD - STH * e * (1 + (.5 * noise.noise(Vector((i * .7, 1, 1))) if e == 1 else 0))) for e in (0, .5, 1) for i, (x, y) in enumerate(out)], [(e * k + i, e * k + i + 1, (e + 1) * k + i + 1, (e + 1) * k + i) for e in (0, 1) for i in range(k - 1)], 'soil'); n1 = len(p.f); p.put([(x * .92, y * .92, RD - STH * .9) for x, y in out], [tuple(range(k))], 'soil')
    me = bpy.data.meshes.new('slab'); me.from_pydata(p.v, [], p.f); [me.materials.append(M[q]) for q in p.mats]; me.polygons.foreach_set('material_index', p.m); me.polygons.foreach_set('use_smooth', p.sm); L = me.uv_layers.new(name='UVMap')
    for i, poly in enumerate(me.polygons):
        for li, vi in zip(poly.loop_indices, poly.vertices):
            v = me.vertices[vi].co; q = vi - nt; u, w = .668 + (v.x + SX) / 2 / SX * .328, (v.y - SY) / -SY
            L.data[li].uv = (u, .004 + w * .128) if i < n0 else ((.668 + (q % k) / (k - 1) * .328, .140 + (q // k) * .014) if i < n1 else (u, .176 + w * .06))
    o = bpy.data.objects.new('slab', me); sc.collection.objects.link(o); return o
def section():
    """corte de hielo apenas detras del papel: lo que se ve por debajo del suelo"""
    xs = [lerp(-.52, .52, i / 20) for i in range(21)]; zs = [lerp(RD - .0004, -.64, j / 6) for j in range(7)]; p = Part(); p.put([(x, .0002, z) for z in zs for x in xs], [(j * 21 + i, j * 21 + i + 1, (j + 1) * 21 + i + 1, (j + 1) * 21 + i) for j in range(6) for i in range(20)], 'soil'); o = p.obj('cut')
    L = o.data.uv_layers.new(name='UVMap')
    for l in o.data.loops: v = o.data.vertices[l.vertex_index].co; L.data[l.index].uv = (.668 + (v.x + .52) / 1.04 * .328, .250 + (RD - v.z) / (.64 + RD) * .18)
    return o

# ───────── adornos
def ball(p, m, at, r, seg=12, sq=(1, 1, 1)):
    b = p.x.copy(); p.x = b @ Matrix.Translation(at) @ Matrix.Diagonal((*sq, 1)); k = max(4, seg // 2); p.lathe(m, [(r * math.sin(i / k * PI), -r * math.cos(i / k * PI)) for i in range(k + 1)], seg=seg); p.x = b
def snow_sheet(p, o, du, dv, t, nu, nv):
    """manto de nieve sobre el paralelogramo o + a du + b dv, con borde redondeado y lomo irregular"""
    o, du, dv = Vector(o), Vector(du), Vector(dv); vs = []
    for j in range(nv + 1):
        for i in range(nu + 1): a, b = i / nu, j / nv; q = o + du * (a * 1.03 - .015) + dv * (b * 1.02 - .01); e = math.sqrt(max(0, (1 - abs(2 * a - 1) ** 8) * (1 - abs(2 * b - 1) ** 12))); vs.append(q + Vector((0, 0, t * e * (.85 + .55 * noise.noise(q * 6)) - .006 * (1 - min(1, e * 4)))))
    p.put(vs, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], 'snow', True)
def swag(a, b, drop, k): a, b = Vector(a), Vector(b); return [a.lerp(b, i / k) - Vector((0, 0, drop * (1 - (2 * i / k - 1) ** 2))) for i in range(k + 1)]
def lights(p, pts, r, world, c0=0):
    for i, q in enumerate(pts): c = (i + c0) % 4; ball(p, f'x{c}', tuple(q), r, 8); XMAS.append((tuple(world @ Vector(q)), c))
def bow(p, at, s, m='bow'):
    b = p.x.copy(); p.x = b @ Matrix.Translation(at)
    for k in (-1, 1): p.tube(m, [(0, 0, 0), (k * s * .55, -s * .12, s * .42), (k * s, -s * .05, s * .20), (k * s * .75, 0, -s * .10), (0, 0, 0)], s * .13, 6); p.tube(m, [(0, 0, 0), (k * s * .32, -s * .05, -s * .45), (k * s * .55, 0, -s * .95)], s * .10, 5, s * .13)
    ball(p, m, (0, -s * .1, 0), s * .20, 8); p.x = b
def cane(p, x, y, z, h, r, hook, d=1): p.tube('candy', [(x, y, z), (x, y, z + h * .5), (x, y, z + h - hook)] + [(x + d * hook * (1 - math.cos(a)), y, z + h - hook + hook * math.sin(a)) for a in (i / 10 * PI * 1.08 for i in range(1, 11))], r, 10)
def wreath(p, at, R, r):
    b = p.x.copy(); p.x = b @ Matrix.Translation(at); k = 40; p.tube('pine', [((R + .12 * r * math.sin(i * 2.7)) * math.cos(i / k * 2 * PI), 0, (R + .12 * r * math.sin(i * 2.7)) * math.sin(i / k * 2 * PI)) for i in range(k + 1)], r, 9)
    for i in range(12): a = i / 12 * 2 * PI + .13; ball(p, 'gold' if i % 2 else 'bow', (R * math.cos(a), -r * .85, R * math.sin(a)), r * .36, 8)
    p.x = b

def outside(p):
    """el taller por fuera, en su escala"""
    S2, Y0, Y1 = SIDE + .035, FRONT - .03, BACK + .07; ym = (Y0 + Y1) / 2; h = TOP - FL; rg = random.Random(6); p.tint = SNOWY
    for s in (-1, 1):
        p.box('brick', (.03, Y1 - Y0, h + .02), (s * (SIDE + .02), ym, (TOP + FL) / 2)); p.box('brick', (.105, .085, h + .035), (s * (SIDE - .005), FRONT - .005, (TOP + FL) / 2), bev=.004); p.box('grey', (.125, .105, .05), (s * (SIDE - .005), FRONT - .005, FL + .025), bev=.004); p.box('grey', (.125, .105, .022), (s * (SIDE - .005), FRONT - .005, TOP + .012), bev=.004)
        snow_sheet(p, (s * (SIDE - .005) - .066, FRONT - .062, TOP + .022), (.132, 0, 0), (0, .114, 0), .030, 6, 6); x = s * (SIDE - .005)      # guirnalda en espiral sobre cada pilar
        pts = [(x + .062 * math.sin(i / 60 * 2 * PI * 5), FRONT - .005 - .052 * math.cos(i / 60 * 2 * PI * 5), FL + .10 + i / 60 * (h - .20)) for i in range(61)]; p.tube('pine', pts, .0125, 7); lights(p, [Vector(q) + Vector((0, -.012, 0)) for i, q in enumerate(pts) if i % 12 in (0, 2, 10)], .0085, HALL, 1 if s > 0 else 0)
    p.tint = (1, 1, 1); p.box('green', (2 * SIDE, .05, .165), (0, FRONT, TOP - .078), bev=.006); [p.box('gold', (2 * SIDE - .06, .008, .008), (0, FRONT - .026, z)) for z in (TOP - .012, TOP - .146)]; p.tint = SNOWY
    p.box('grey', (2 * S2 + .10, Y1 - Y0 + .06, PLAT - .003), (0, ym, FL - .003 - (PLAT - .003) / 2), bev=.006); p.box('candy', (2 * S2 + .10, .006, .026), (0, Y0 - .032, FL - .016)); [p.box('rubber', (.05, .02, .06), (x, Y0 - .040, FL - .085), bev=.006) for x in (-.62, -.42, .16, .36)]
    for i in range(4): t = PLAT * (4 - i) / 5; p.box('grey', (.20, .05, t), (.62, Y0 - .055 - i * .05, FL - PLAT + t / 2))
    p.x = T(0, FRONT - .030, TOP - .055, PI / 2); p.tint = (1, 1, 1); p.lathe('gold', [(.118, -.02), (.118, .010), (.110, .016), (.104, .012), (.104, .004)], seg=48); p.lathe('white', [(.104, .004), (0, .004)], seg=48)      # reloj: las agujas se mueven en la web
    for i in range(12): a = i / 12 * 2 * PI; p.box('black' if i % 3 else 'bow', (.005 if i % 3 else .0095, .022, .001), (.085 * math.sin(a), .085 * math.cos(a), .0048), (0, 0, -a))
    p.x = Matrix(); wreath(p, (0, FRONT - .034, TOP - .055), .136, .023); bow(p, (0, FRONT - .066, TOP - .198), .050)
    ends = [-.93, -.62, -.31, -.145]; [(p.tube('pine', q, .0125, 7), lights(p, [v + Vector((0, -.012, -.010)) for v in q[1:-1:2]], .0085, HALL, k), bow(p, (s * a, FRONT - .040, TOP - .162), .026)) for s in (-1, 1) for k, (a, b) in enumerate(zip(ends, ends[1:])) for q in [swag((s * a, FRONT - .030, TOP - .162), (s * b, FRONT - .030, TOP - .162), .050, 12)]]
    p.tint = SNOWY; W = 2 * S2 / 4; H = .23; z = TOP + .010; sl = math.atan2(H + .012, W)          # techo en dientes de sierra
    for i in range(4):
        x0 = -S2 + i * W; x1 = x0 + W; p.put([(x0 + .01, Y0, z), (x1, Y0, z), (x0 + .01, Y0, z + H), (x0 + .01, Y1, z), (x1, Y1, z), (x0 + .01, Y1, z + H)], [(0, 1, 2), (3, 5, 4)], 'brick')
        a, b, c, d = Y0 - .02, Y1 + .02, z + H + .010, z - .002; p.put([(x0 - .015, a, c), (x1 + .01, a, d), (x1 + .01, b, d), (x0 - .015, b, c), (x0 - .015, a, c - .016), (x1 + .01, a, d - .016), (x1 + .01, b, d - .016), (x0 - .015, b, c - .016)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 'roof')
        p.put([(x0, Y0, z), (x0, Y1, z), (x0, Y1, z + H), (x0, Y0, z + H)], [(0, 1, 2, 3)], 'pane'); [p.box('sill', (.012, .012, H), (x0, lerp(Y0, Y1, k / 8), z + H / 2)) for k in range(9)]; p.box('sill', (.012, Y1 - Y0, .012), (x0, ym, z + H * .5))
        snow_sheet(p, (x0 - .026, a - .014, c), (x1 - x0 + .030, 0, d - c), (0, b - a + .02, 0), .046, 14, 20)
        for k in range(15): t = (k + rg.random() * .8) / 15; L = rg.uniform(.018, .060) * (1.2 - .5 * t); p.lathe('ice', [(0, 0), (rg.uniform(.0040, .0062), 0), (.0022, -L * .6), (0, -L)], (lerp(x0 - .010, x1, t), a - .004, lerp(c, d, t) - .012), 6)      # estalactitas de hielo
        lights(p, [(lerp(x0 + .02, x1 - .02, t / 7), a - .012, lerp(c, d, (t / 7 * .96 + .02)) - .020) for t in range(8)], .0085, HALL, i)
        p.x = T(x0 + W * .27, Y0 - .003, z + H * .36, PI / 2); p.lathe('cream', [(.046, -.004), (.046, .006), (.036, .006), (.036, 0)], seg=28); p.lathe('pane', [(.036, .001), (0, .001)], seg=28); p.box('cream', (.006, .072, .004), (0, 0, .002)); p.box('cream', (.072, .006, .004), (0, 0, .002)); p.x = Matrix()
    p.tint = (1, 1, 1); [(p.tube('pine', q, .010, 6), lights(p, q[1:-1:2], .009, HALL, k)) for k, (a, b) in enumerate(((-.94, -.32), (-.32, .32), (.32, .94))) for q in [swag((a, BACK - .06, .745), (b, BACK - .06, .745), .075, 12)]]      # adentro, sobre las ventanas

def gift(p, x, y, z, w, d, h, r, m, rb):
    b = p.x.copy(); p.x = b @ T(x, y, z, 0, 0, r); p.box(m, (w, d, h), (0, 0, h / 2), bev=.002); e = w * .012; q = w * .13; p.box(rb, (q, d + e, h + e), (0, 0, h / 2)); p.box(rb, (w + e, q, h + e), (0, 0, h / 2)); p.x = p.x @ T(0, 0, h)
    for k in range(4): a = k * PI / 2 + .6; c, s = math.cos(a), math.sin(a); u = w * .24; p.tube(rb, [(0, 0, 0), (c * u * .7, s * u * .7, u * .75), (c * u * 1.2, s * u * 1.2, u * .35), (c * u * .5, s * u * .5, 0)], w * .035, 5)
    p.x = b
def site(p):
    """chimeneas, tanque, faroles, regalos, pueblo: en unidades de imagen"""
    p.tint = SNOWY
    for x, y, r, h in CHIM:
        z0 = RD + .10; q = lambda k: r * lerp(1.12, .74, k); p.box('brick', (r * 3, r * 3, .16), (x, y, z0)); p.lathe('brick', [(q(i / 20), h * i / 20) for i in range(21)], (x, y, z0), 28); z = z0 + h; p.lathe('brick', [(r * .74, -.03), (r * .92, -.018), (r * .92, 0), (r * .80, .004), (r * .66, .004), (r * .62, -.05)], (x, y, z), 28); p.lathe('black', [(r * .62, -.03), (0, -.03)], (x, y, z), 28)
        [p.lathe('white', [(q(k) + .0012, 0), (q(k) + .0002, h * .040)], (x, y, z0 + h * k), 28) for k in (.50, .58, .66, .74, .82, .90)]; p.lathe('snow', [(r * .94, -.012), (r * 1.00, .002), (r * .90, .016), (r * .72, .014), (r * .62, .0)], (x, y, z), 28)
    x, y = TANK; z = .10; leg = lambda i, h: (x + math.cos(i * PI / 2 + PI / 4) * lerp(.105, .070, h), y + math.sin(i * PI / 2 + PI / 4) * lerp(.105, .070, h), lerp(RD, z, h))          # tanque de chocolate caliente
    [p.tube('grey', [leg(i, 0), leg(i, 1)], .0055, 8) for i in range(4)]; [p.tube('grey', [leg(i, h), leg(i + 1, h)], .003, 6) for h in (.33, .66) for i in range(4)]; p.tube('grey', [(x, y, RD), (x, y, z)], .010, 10)
    p.lathe('grey', [(0, -.004), (.108, -.004), (.108, .004), (0, .004)], (x, y, z), 32); p.lathe('candy', [(.088, .004), (.088, .150), (0, .150)], (x, y, z), 40); p.lathe('snow', [(.096, .144), (.103, .152), (.094, .164), (.05, .188), (0, .212)], (x, y, z), 40)
    for x, y, d in POSTS: p.lathe('snow', [(.017, -.004), (.012, .006), (0, .010)], (x, y, RD), 12); cane(p, x, y, RD, .235, .0048, .021, d); q = (x + d * .042, y, RD + .196); p.lathe('dark', [(.002, .020), (.011, .010), (.012, .006), (.009, .006), (.009, .004)], q, 6, False); p.lathe('bulb', [(0, -.012), (.0075, -.010), (.0085, .005), (0, .006)], q, 6, False); p.lathe('dark', [(0, -.016), (.0095, -.013), (.0095, -.010), (0, -.010)], q, 6, False); bow(p, (x, y - .007, RD + .165), .013)
    for s in (-1, 1):
        for i in range(6):
            y = .50 + i * .13; p.box('wood', (.006, .006, .050), (s * .620, y, RD + .022)); [p.box('wood', (.0035, .13, .006), (s * .620, y + .065, RD + q)) for q in ((.022, .038) if i < 5 else ())]
    p.tint = (1, 1, 1); [gift(p, *a) for a in ((-.470, .505, RD, .080, .072, .060, .15, 'red', 'gold'), (-.462, .507, RD + .060, .058, .054, .046, -.25, 'cream', 'bow'), (-.466, .505, RD + .106, .038, .036, .030, .3, 'green', 'gold'), (-.395, .478, RD, .050, .046, .040, -.35, 'green', 'bow'), (-.525, .470, RD, .044, .042, .050, .4, 'gold', 'bow'),
        (.400, .487, RD, .052, .048, .040, .25, 'cream', 'bow'), (.452, .458, RD, .046, .042, .046, -.2, 'red', 'gold'), (.505, .455, RD, .040, .040, .032, .5, 'green', 'gold'), (.408, .487, RD + .040, .032, .030, .026, -.3, 'red', 'cream'))]
    # adornos del arbol
    x, y, h = XT; z0 = RD; rg = random.Random(9); R = lambda t: h * .27 * (1.02 - t) * .97; pts = [(x + R(t) * math.cos(a), y + R(t) * math.sin(a), z0 + h * (.16 + .82 * t) - R(t) * .22) for t, a in ((i / 58, i * 2.399 - .4) for i in range(58))]
    for i, q in enumerate(pts):
        if q[1] > y + .035: continue
        if i % 2: lights(p, [q], .0044, Matrix(), i // 2)
        else: ball(p, ('gold', 'bow', 'white')[i // 2 % 3], q, .0080, 12)
    zt = z0 + h * 1.02; star = [(rr * math.sin(i / 10 * 2 * PI), rr * math.cos(i / 10 * 2 * PI)) for i in range(10) for rr in [.030 if i % 2 == 0 else .0125]]; p.put([(x + a, y, zt + b) for a, b in star] + [(x, y - .009, zt), (x, y + .009, zt)], [(i, (i + 1) % 10, 10) for i in range(10)] + [((i + 1) % 10, i, 11) for i in range(10)], 'gold'); XMAS.append(((x, y - .010, zt), 4))
    p.tint = SNOWY; rg = random.Random(12)                                               # pueblo a lo lejos
    for i in range(34):
        x, y, k = rg.uniform(-2.3, 2.3), rg.uniform(3.0, 4.6), rg.uniform(.055, .085); p.x = T(x, y, height(x, y), 0, 0, rg.uniform(-.5, .5)); w, d, h, r = k * 1.25, k, k * rg.uniform(.65, 1.0), k * .62; p.box(rg.choice(('plaster', 'wood', 'red')), (w, d, h + .04), (0, 0, h / 2 - .02))
        p.put([(-w * .58, -d * .62, h - .004), (w * .58, -d * .62, h - .004), (w * .58, d * .62, h - .004), (-w * .58, d * .62, h - .004), (-w * .58, 0, h + r), (w * .58, 0, h + r)], [(0, 1, 5, 4), (2, 3, 4, 5)], 'snow'); p.put([(-w * .5, -d * .5, h), (-w * .5, d * .5, h), (-w * .5, 0, h + r * .86), (w * .5, -d * .5, h), (w * .5, d * .5, h), (w * .5, 0, h + r * .86)], [(0, 2, 1), (3, 4, 5)], 'plaster'); [p.box('pane', (w * .18, .002, h * .32), (w * q, -d / 2 - .001, h * .50)) for q in (-.26, .26)]; p.box('brick', (k * .16, k * .16, k * .5), (w * .28, d * .12, h + r * .75))
    p.x = Matrix(); p.tint = (1, 1, 1)
def deco(p):
    """sobre la lengua de nieve que sale del papel: munieco, cartel, bastones y regalos"""
    x, y, z = -.265, -.105, RD + .002; [ball(p, 'snow', (x, y, z + a), r, 24, (1, 1, .92)) for a, r in ((.026, .033), (.069, .0235), (.103, .0165))]; p.lathe('bow', [(.0125, .000), (.0190, .001), (.0190, .008), (.0125, .010)], (x, y, z + .083), 20); p.tube('bow', [(x + .010, y - .016, z + .088), (x + .014, y - .026, z + .074), (x + .015, y - .027, z + .058)], .0042, 6)
    p.tube('robot', [(x + .002, y - .014, z + .103), (x + .004, y - .036, z + .101)], .0036, 8, .0004); [ball(p, 'black', (x + a, y - b, z + c), .0021, 8) for a, b, c in ((-.0062, .0148, .1075), (.0062, .0148, .1075), (0, .0232, .076), (0, .0225, .064), (0, .0318, .036))]; [p.tube('dark', [(x + s * .020, y, z + .073), (x + s * .042, y - .004, z + .088), (x + s * .054, y - .006, z + .104)], .0016, 5) for s in (-1, 1)]
    p.lathe('black', [(0, 0), (.0195, 0), (.0195, .002), (.0125, .003), (.0118, .021), (0, .022)], (x, y, z + .115), 22); p.lathe('bow', [(.0127, .003), (.0127, .007)], (x, y, z + .115), 22)
    x, y = .285, -.090; cane(p, x, y, RD - .004, .150, .0050, .018, -1); p.lathe('snow', [(.022, -.004), (.015, .008), (0, .013)], (x, y, RD), 16); p.box('wood', (.120, .006, .030), (x - .012, y - .008, RD + .090), bev=.001); p.put([(x - .072, y - .011, RD + .110), (x - .072, y - .011, RD + .070), (x - .096, y - .011, RD + .090), (x - .072, y - .005, RD + .110), (x - .072, y - .005, RD + .070), (x - .096, y - .005, RD + .090)], [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (2, 1, 4, 5)], 'wood'); snow_sheet(p, (x - .073, y - .013, RD + .105), (.122, 0, 0), (0, .011, 0), .009, 14, 4)
    [gift(p, *a) for a in ((.055, -.130, RD + .002, .040, .036, .030, .3, 'red', 'gold'), (.012, -.118, RD + .002, .030, .030, .036, -.3, 'green', 'cream'), (.030, -.158, RD + .002, .026, .026, .020, .7, 'cream', 'bow'))]; [cane(p, s * .372, -.050, RD - .004, .085, .0042, .013, -s) for s in (-1, 1)]

# ───────── arboles: hojas sueltas con color por vertice, con nieve en las puntas
WHITE, DARK, XGREEN = (.74, .80, .88), (.022, .062, .030), (.014, .080, .026)
def leaf(p, at, size, dirn, tint, wd=.32):
    d = Vector(dirn).normalized(); u = d.cross(Vector((random.random() - .5, random.random() - .5, random.random() - .5))).normalized(); at = Vector(at); p.tint = tint; p.put([at - u * size * wd, at + u * size * wd, at + d * size], [(0, 1, 2)], 'veg')
def tone(c, k=.25): f = 1 + random.uniform(-k, k); return tuple(clamp(x * f * (1 + random.uniform(-.08, .08))) for x in c)
def pine(p, x, y, h, n_, z=None, col=DARK, snow=.55, wide=.24, tiers=7):
    z = height(x, y) if z is None else z; p.tint = (.085, .058, .036); p.tube('veg', [(x, y, z - .01), (x, y, z + h * .9)], h * .022, 6, h * .004)
    for i in range(n_):
        t = random.random() ** .8; a = random.random() * 2 * PI; f = (t * tiers) % 1; e = math.sqrt(random.uniform(.25, 1)); r = h * wide * (1.02 - t) * e * (1 - .28 * f); white = e > .66 and random.random() < snow * (.45 + .75 * f)
        leaf(p, (x + r * math.cos(a), y + r * math.sin(a), z + h * (.16 + .84 * t) - r * .25 + (.006 * h if white else 0)), h * (.075 if white else .085), (math.cos(a), math.sin(a), (.12 if white else -.15) + random.uniform(-.3, .3)), tone(WHITE, .06) if white else tone(col, .4), .46 if white else .36)
def vegetation():
    p, o = Part(), Part(); rg = random.Random(3); random.seed(8)
    pine(p, *XT, 3600, RD, XGREEN, .10, .27, 9)
    for x, y, h, n_ in ((-.575, .66, .30, 1000), (.625, .80, .34, 900), (-.64, 1.05, .40, 900), (.60, 1.18, .34, 800), (-.545, .20, .17, 800), (.535, .16, .15, 700), (-.72, 1.40, .36, 600), (-.50, .115, .10, 500)): pine(p, x, y, h, n_)
    for i in range(11): pine(p, .56 + i * .10, 2.05 + i * .05, rg.uniform(.34, .52), 220)
    for i in range(10): pine(p, -.60 - i * .10, 1.85 + i * .08, rg.uniform(.32, .50), 220)
    c = 0
    while c < 190:
        x, y = rg.uniform(-3.4, 3.4), rg.uniform(2.2, 5.6)
        if noise.noise(Vector((x * .9, y * .9, 4))) < -.02 or (2.9 < y < 4.7 and abs(x) < 2.4 and rg.random() < .5): continue
        pine(p, x, y, rg.uniform(.13, .27), 70); c += 1
    for x, y, h in ((-.355, -.020, .105), (.345, -.150, .070), (-.185, -.165, .055)): pine(o, x, y, h, 520, RD)
    return p.obj('veg'), o.obj('veg_out')

# ───────── camion, Santa y duendes: color por vertice, la luz la toman de sondas en la web
def truck():
    """Camion con caja abierta; mira a +x, ruedas apoyadas en z=0. Las ruedas aparte."""
    p = P2(); C = dict(cab=(.55, .025, .020), white=(.78, .74, .66), dark=(.035, .035, .04), wood=(.40, .245, .115), wood2=(.30, .18, .085), glass=(.05, .085, .11), steel=(.30, .30, .30), lamp=(.95, .85, .55), red=(.6, .02, .01), green=(.02, .14, .05), gold=(.85, .50, .08))
    def b(c, size, at, bev=0., rot=(0, 0, 0)): p.tint = C[c]; p.box('veg', size, at, rot, bev)
    b('cab', (.052, .086, .040), (.076, 0, .042), .006); b('cab', (.046, .080, .036), (.071, 0, .076), .008); b('white', (.0475, .0805, .0045), (.0712, 0, .0605)); b('white', (.040, .070, .004), (.069, 0, .0955), .0015); b('glass', (.002, .064, .022), (.0940, 0, .078), 0, (0, -.05, 0))
    b('steel', (.003, .054, .016), (.1025, 0, .040)); [b('dark', (.0035, .052, .0018), (.1028, 0, .035 + i * .005)) for i in range(3)]; b('white', (.008, .092, .009), (.104, 0, .022), .002); b('wood2', (.130, .100, .006), (-.0385, 0, .036))
    for s in (-1, 1):
        b('dark', (.200, .007, .010), (-.004, s * .022, .024)); b('glass', (.026, .002, .020), (.074, s * .0402, .078)); b('lamp', (.003, .012, .010), (.1030, s * .034, .040), .001); b('dark', (.004, .006, .014), (.090, s * .046, .076), .001); b('red', (.002, .012, .006), (-.1045, s * .036, .030))
        for i in range(3): b(('green', 'white', 'cab')[i], (.130, .004, .0105), (-.0385, s * .050, .046 + i * .0125)); b(('green', 'white', 'cab')[i], (.004, .100, .0105), (-.0385 + s * .064, 0, .046 + i * .0125))
        [b('gold', (.005, .003, .042), (-.0385 + k * .042, s * .0525, .056)) for k in (-1.4, 0, 1.4)]; [b('dark', (.040, .010, .003), (x, s * .046, .0325)) for x in (-.066, .074)]
        p.tint = C['green']; p.tube('veg', [(.076 + .0125 * math.cos(i / 16 * 2 * PI), s * .0445, .042 + .0125 * math.sin(i / 16 * 2 * PI)) for i in range(17)], .0036, 6); b('gold', (.006, .003, .006), (.076, s * .0478, .029), .001)      # corona en cada puerta
    p.tint = C['green']; p.tube('veg', [(.1055, .0125 * math.cos(i / 16 * 2 * PI), .042 + .0125 * math.sin(i / 16 * 2 * PI)) for i in range(17)], .0034, 6)
    t = p.obj('truck'); p = P2(); p.x = T(0, 0, 0, PI / 2); p.tint = (.030, .030, .032); p.lathe('veg', [(0, -.0065), (.0135, -.0065), (.0155, -.004), (.0155, .004), (.0135, .0065), (.0085, .0065)], seg=20); p.tint = (.62, .60, .55); p.lathe('veg', [(.0085, .0060), (.0070, .0050), (.003, .0072), (0, .0072)], seg=14); p.tint = (.05, .05, .05); [p.box('veg', (.0022, .0022, .002), (.0055 * math.cos(a), .0055 * math.sin(a), .0060)) for a in (i / 5 * 2 * PI for i in range(5))]; return t, p.obj('twheel')
def figure(name, coat, trim, tall, fat, beard):
    """miran a +x, parados en z=0; el brazo derecho va aparte para que saluden"""
    p = P2(); c = lambda col: setattr(p, 'tint', col); skin, dark, red = (.72, .40, .27), (.022, .018, .016), (.55, .025, .020); k = tall / .100; F = fat * k; Zk = lambda *q: [(r * F, z * k) for r, z in q]
    for s in (-1, 1): c(dark); ball(p, 'veg', (.004 * k, s * .010 * F, .007 * k), .0095 * k, 10, (1.35, .9, .8)); p.lathe('veg', Zk((.0085, .006), (.0085, .020), (0, .020)), (0, s * .010 * F, 0), 10); c(coat); p.lathe('veg', Zk((.0095, .018), (.0100, .030)), (0, s * .010 * F, 0), 10)
    c(coat); p.lathe('veg', Zk((0, .024), (.0230, .024), (.0262, .036), (.0250, .050), (.0190, .064), (.0110, .072), (0, .074)), seg=20); c(trim); p.lathe('veg', Zk((.0225, .0215), (.0262, .0225), (.0268, .0275), (.0245, .0290)), seg=20); c(dark); p.lathe('veg', Zk((.0262, .0405), (.0276, .0415), (.0272, .0465), (.0254, .0475)), seg=20); c((.85, .50, .08)); p.box('veg', (.003, .010 * k, .0075 * k), (.0270 * F, 0, .044 * k))
    c(skin); ball(p, 'veg', (.001, 0, .083 * k), .0128 * k, 14); ball(p, 'veg', (.0142 * k, 0, .0825 * k), .0030 * k, 8); c(dark); [ball(p, 'veg', (.0120 * k, s * .0048 * k, .0862 * k), .0015 * k, 6) for s in (-1, 1)]
    if beard: c((.80, .79, .76)); ball(p, 'veg', (.0085 * k, 0, .0745 * k), .0105 * k, 14, (.80, 1.02, 1.05)); [ball(p, 'veg', (.0135 * k, s * .0045 * k, .0800 * k), .0040 * k, 8, (.8, 1.35, .7)) for s in (-1, 1)]; c(trim); p.tube('veg', [(.0105 * F, 0, .066 * k), (.0205 * F, 0, .052 * k), (.0250 * F, 0, .040 * k)], .0032 * k, 6)
    else: c(skin); [p.tube('veg', [(0, s * .010 * k, .083 * k), (-.002 * k, s * .0215 * k, .0885 * k)], .0038 * k, 6, .0004) for s in (-1, 1)]; c(trim); p.lathe('veg', Zk((.0120, .0690), (.0175, .0670), (.0120, .0735)), seg=8)
    c(trim); p.lathe('veg', [(.0118 * k, .0895 * k), (.0148 * k, .0900 * k), (.0148 * k, .0940 * k), (.0118 * k, .0950 * k)], seg=16); c(coat); p.tube('veg', [(0, 0, .092 * k), (-.001 * k, 0, .104 * k), (-.006 * k, 0, .114 * k), (-.014 * k, 0, .117 * k), (-.0205 * k, 0, .110 * k)], .0122 * k, 14, .0020 * k); c(trim); ball(p, 'veg', (-.0225 * k, 0, .107 * k), .0048 * k, 10)
    def arm(q, s): c(coat); q.tube('veg', [(0, 0, 0), (.004 * k, s * .009 * F, -.012 * k), (.008 * k, s * .010 * F, -.022 * k)], .0062 * k, 9); c(trim) if q is p else setattr(q, 'tint', trim); ball(q, 'veg', (.0085 * k, s * .010 * F, -.0235 * k), .0066 * k, 9, (1, 1, .6)); q.tint = dark; ball(q, 'veg', (.0105 * k, s * .010 * F, -.0290 * k), .0058 * k, 9)
    b = p.x.copy(); p.x = T(0, .0155 * F, .0635 * k); arm(p, 1); p.x = b; q = P2(); q.tint = coat; q.tube('veg', [(0, 0, 0), (.003 * k, 0, .013 * k), (.006 * k, 0, .024 * k)], .0062 * k, 9); q.tint = trim; ball(q, 'veg', (.0062 * k, 0, .0255 * k), .0066 * k, 9, (1, 1, .6)); q.tint = dark; ball(q, 'veg', (.0070 * k, 0, .0310 * k), .0062 * k, 9); q.tube('veg', [(.007 * k, -.004 * k, .030 * k), (.007 * k, -.0095 * k, .034 * k)], .0024 * k, 6); return p.obj(name), q.obj(name + '_arm')

def giant_duck():
    """el pato del techo, con su gorro, sobre un bastidor nevado"""
    x, y, z = .12, .86, RIDGE + .025; big = Matrix.Translation((x, y, z + .012)) @ Matrix.Rotation(-1.05, 4, 'Z') @ Matrix.Scale(2.7, 4); d = bpy.data.objects.new('bd', DK.data.copy()); h = bpy.data.objects.new('bh', HT.data.copy()); [sc.collection.objects.link(o) for o in (d, h)]; d.matrix_world = big; h.matrix_world = big @ HATM
    p = P2(); p.box('sill', (.27, .19, .008), (x, y, z)); [p.tube('sill', [(x + i, y + j, z - .16), (x + i, y + j, z)], .005, 6) for i in (-.10, .10) for j in (-.07, .07)]; snow_sheet(p, (x - .137, y - .097, z + .003), (.274, 0, 0), (0, .194, 0), .017, 16, 12); rg = random.Random(2)
    for k in range(16): L = rg.uniform(.010, .030); p.lathe('ice', [(0, 0), (.0026, 0), (.001, -L * .6), (0, -L)], (x - .13 + k * .0173, y - .095, z - .003), 6)
    lights(p, [(x - .125 + i * .0357, y - .098, z - .001) for i in range(8)], .0042, Matrix()); return [d, h, p.obj('fr')]

# cupula del cielo, igual a la de la web (y a la del faro)
DOME, HOR = 16., -.64
def dome():
    NA, NE = 96, 32; AZ, LO, HI = map(math.radians, (100, -4, 60)); vs = []; uv = []
    for j in range(NE + 1):
        for i in range(NA + 1): a, e = lerp(-AZ, AZ, i / NA), lerp(0, HI, j / NE); vs.append((DOME * math.sin(a) * math.cos(e), DOME * math.cos(a) * math.cos(e), HOR + DOME * math.sin(e))); uv.append((i / NA, (e - LO) / (HI - LO)))
    me = bpy.data.meshes.new('dome'); me.from_pydata(vs, [], [(j * (NA + 1) + i, j * (NA + 1) + i + 1, (j + 1) * (NA + 1) + i + 1, (j + 1) * (NA + 1) + i) for j in range(NE) for i in range(NA)]); L = me.uv_layers.new()
    for k, l in enumerate(me.loops): L.data[k].uv = uv[l.vertex_index]
    m = bpy.data.materials.new('dome_sky'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); im = t.nodes.new('ShaderNodeTexImage'); e = t.nodes.new('ShaderNodeEmission'); u = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(im.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], u.inputs[0]); e.inputs[1].default_value = 1.15
    me.materials.append(m); o = bpy.data.objects.new('dome', me); sc.collection.objects.link(o); o.visible_diffuse = o.visible_shadow = o.visible_transmission = o.visible_glossy = False; return o, im
