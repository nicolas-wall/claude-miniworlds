# Mundo "santa": el taller de Santa en el Polo Norte, visto de lejos y con el frente abierto como una maqueta. Hace patitos con gorro navidenio. Uso:
#   blender -b -P build.py -- <dir_trabajo> [preview|close|marker|bake|export ...]
# Unidades: el ancho del target = 1. x derecha, z arriba, y hacia ADENTRO del portal (y=0 es el papel).
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
from kit import *
ARGS = sys.argv[sys.argv.index('--') + 1:]; WORK, STAGES = ARGS[0], ARGS[1:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; random.seed(4)
PW, PH, EYE = 1.0, 1.25, (0, -2.3, 0.02)

# ───────────────────────────────────────── recorrido (el mismo que linea() en fabrica.js)
# El galpon y la linea se modelan en su propia escala; HALL los achica y los ubica en el mundo.
HK, HX = .33, -.09; HALL = Matrix.Translation((HX, .62 - .15 * HK, -.39 + .62 * HK)) @ Matrix.Scale(HK, 4)
FL, FRONT, BACK, SIDE, TOP = -.62, .15, 1.90, .98, .80       # piso, frente abierto, pared del fondo, lados, techo
Z1, Z2, STEP = -.01, -.36, .16                     # altura de las cintas y paso de la linea
SC, SR = Vector((.30, .85)), .30                   # tobogan en espiral
def path(u):
    """u = pasos desde que nacio el patito -> (posicion, rumbo)"""
    if u <= 5: return Vector((-.50 + STEP * u, 1.15, Z1)), 0.
    if u <= 7: t = (u - 5) / 2; a = PI / 2 - PI * t; return Vector((SC.x + SR * math.cos(a), SC.y + SR * math.sin(a), lerp(Z1, Z2, smooth(0, 1, t) * .6 + t * .4))), a - PI / 2
    d = (u - 7) * STEP
    if d <= .28: return Vector((.30 - d, .55, Z2)), -PI
    d -= .28; L = .16 * PI / 2
    if d <= L: a = PI / 2 + d / .16; return Vector((.02 + .16 * math.cos(a), .39 + .16 * math.sin(a), Z2)), a + PI / 2 - 2 * PI
    return Vector((-.14, .39 - (d - L), Z2)), -PI / 2
WIN = [(-.60, .42), (0., .42), (.60, .42)]; WZ0, WZ1 = .04, .56            # ventanas: centro y ancho; alto hasta el arranque del arco

# ───────────────────────────────────────── materiales
def edges(n, r=.0020):
    # filo gastado: donde la normal biselada se aparta de la real
    b = n.n('ShaderNodeBevel', samples=6); b.inputs['Radius'].default_value = r; d = n.n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); n.link(b.outputs[0], d.inputs[0]); n.link(n.n('ShaderNodeNewGeometry').outputs['Normal'], d.inputs[1]); return n.math('SUBTRACT', 1., d.outputs['Value'])
class N(N):
    """igual que el del kit, pero con coordenadas del objeto: el dibujo no cambia de tamano al achicar"""
    def __init__(s, m): super().__init__(m); g = s.geo; s.geo = type('G', (), {'outputs': {'Position': s.n('ShaderNodeTexCoord').outputs['Object'], 'Normal': g.outputs['Normal']}})()
def paint(key, col, rough=.42, wear=.75, under=(.16, .13, .11), spec=.45):
    m = M[key] = mat(key, col, rough); n = N(m); n.b.inputs['Specular IOR Level'].default_value = spec
    dark = tuple(k * .5 for k in col)
    c = n.mix(n.rng(n.noise(9, 6, .7), .35, .75, 0., .45), col, dark); c = n.mix(n.rng(n.noise(1, 7, .7, n.pos((70, 70, 5))), .54, .78, 0., .55), c, tuple(k * .3 for k in col))
    chip = n.math('MULTIPLY', n.rng(edges(n), .02, .16), n.rng(n.noise(70, 6, .7), .42, .60)); c = n.mix(n.math('MULTIPLY', chip, wear), c, (.42, .41, .39))
    c = n.mix(n.math('MULTIPLY', n.rng(n.noise(26, 9, .75), .70, .73), .7), c, under); n.color(c); n.bump(n.noise(130, 4), .12, .002)
def metal(key, col, rough, met=1., grime=.5):
    m = M[key] = mat(key, col, rough, metal=met); n = N(m); n.b.inputs['Specular IOR Level'].default_value = .5
    c = n.mix(n.rng(n.noise(18, 8, .7), .42, .72, 0., grime), col, tuple(k * .35 for k in col)); c = n.mix(n.rng(edges(n, .0016), .02, .2, 0., .6), c, tuple(min(1, k * 1.5 + .05) for k in col)); n.color(c)
    r = n.math('ADD', n.math('MULTIPLY', n.noise(26, 6, .7), .35), rough - .16); n.link(r, n.b.inputs['Roughness'])
def materials():
    m = M['brick'] = mat('brick', rough=.9); n = N(m); s = n.sep(n.geo.outputs['Position']); cx = n.n('ShaderNodeCombineXYZ'); n.link(n.math('ADD', s[0], s[1]), cx.inputs[0]); n.link(s[2], cx.inputs[1])
    b = n.n('ShaderNodeTexBrick'); n.link(cx.outputs[0], b.inputs['Vector']); b.offset = .5
    for k, v in {'Scale': 1., 'Brick Width': .052, 'Row Height': .0195, 'Mortar Size': .0013, 'Mortar Smooth': .35, 'Bias': 0.}.items(): b.inputs[k].default_value = v
    b.inputs['Color1'].default_value = (.37, .115, .062, 1); b.inputs['Color2'].default_value = (.20, .058, .036, 1); b.inputs['Mortar'].default_value = (.36, .31, .26, 1)
    c = n.mix(n.rng(n.noise(4, 7, .7), .40, .70, 0., .55), b.outputs[0], (.11, .055, .04)); c = n.mix(n.rng(n.noise(3.1, 6, .65, n.pos((1, 1, .4))), .58, .72, 0., .55), c, (.62, .57, .49))      # revoque viejo
    c = n.mix(n.rng(s[2], FL, FL + .34, .55, 0.), c, (.045, .035, .03)); n.color(c); n.bump(n.math('ADD', n.math('MULTIPLY', b.outputs[1], -1.), n.math('MULTIPLY', n.noise(90, 6), .5)), .55, .004)
    m = M['floor'] = mat('floor', rough=.32); n = N(m); n.b.inputs['Specular IOR Level'].default_value = .5; s = n.sep(n.geo.outputs['Position'])
    c = n.ramp(n.noise(3.4, 9, .68), [(.30, (.135, .125, .112)), (.5, (.225, .212, .19)), (.72, (.33, .31, .28))]); c = n.mix(n.rng(n.noise(6.3, 8, .7, None, .6), .58, .70, 0., .75), c, (.045, .040, .036)); ck = n.voro(3.4, vec=n.pos((1, .8, 1)))
    c = n.mix(n.math('MULTIPLY', n.rng(ck, 0., .008, .8, 0.), n.rng(n.noise(4, 3), .45, .55)), c, (.03, .027, .024)); jx = n.math('ABSOLUTE', n.math('SUBTRACT', n.math('FRACT', n.math('ADD', n.math('DIVIDE', s[0], .49), .5)), .5)); jy = n.math('ABSOLUTE', n.math('SUBTRACT', n.math('FRACT', n.math('DIVIDE', s[1], .49)), .5))
    c = n.mix(n.rng(n.math('MINIMUM', jx, jy), .003, .009, .8, 0.), c, (.03, .028, .025))
    def band(v, a, b_): return n.math('MULTIPLY', n.math('GREATER_THAN', v, a), n.math('LESS_THAN', v, b_))
    line = n.math('MAXIMUM', n.math('MULTIPLY', band(s[1], .245, .262), n.math('GREATER_THAN', s[0], .02)), n.math('MULTIPLY', band(s[0], .020, .037), n.math('LESS_THAN', s[1], .262))); line = n.math('MAXIMUM', line, band(s[0], -.317, -.300)); line = n.math('MULTIPLY', line, n.rng(n.noise(40, 8, .75), .36, .46)); c = n.mix(n.math('MULTIPLY', line, .85), c, (.72, .46, .03)); n.color(c)
    n.link(n.math('ADD', n.math('MULTIPLY', n.noise(7, 8, .7), .55), .06), n.b.inputs['Roughness']); n.bump(n.noise(50, 8, .7), .10, .003)
    m = M['roof'] = mat('roof', (.17, .165, .155), .8); n = N(m); w = n.n('ShaderNodeTexWave', wave_type='BANDS', bands_direction='X'); w.inputs['Scale'].default_value = 14; n.link(n.geo.outputs['Position'], w.inputs['Vector']); n.color(n.mix(n.rng(n.noise(6, 7, .7), .45, .68, 0., .7), (.21, .205, .195), (.17, .085, .045))); n.bump(w.outputs[1], .5, .02)
    paint('green', (.016, .130, .050)); paint('blue', (.42, .022, .018)); paint('robot', (.70, .68, .62), .36, .4); paint('cream', (.60, .53, .38), wear=.5); paint('red', (.48, .030, .018)); paint('orange', (.80, .19, .012), .36, .5); paint('yellow', (.80, .46, .02), .4); paint('sill', (.10, .115, .11), .5, .5); paint('grey', (.22, .235, .24), .5)
    metal('steel', (.46, .46, .45), .30); metal('dark', (.075, .075, .08), .45, .6); metal('brass', (.72, .46, .16), .26, 1., .4); metal('copper', (.62, .27, .13), .30, 1., .55); metal('slide', (.60, .61, .62), .24, 1., .25)
    m = M['rubber'] = mat('rubber', (.022, .022, .024), .62); n = N(m); n.color(n.mix(n.rng(n.noise(30, 7, .7), .45, .7, 0., .6), (.024, .024, .026), (.075, .070, .062)))
    m = M['hazard'] = mat('hazard', rough=.5); n = N(m); s = n.sep(n.geo.outputs['Position']); st = n.math('GREATER_THAN', n.math('FRACT', n.math('MULTIPLY', n.math('ADD', n.math('ADD', s[0], s[1]), s[2]), 27.)), .5); c = n.mix(st, (.58, .018, .016), (.80, .78, .74)); n.color(n.mix(n.rng(n.noise(45, 8, .75), .60, .70, 0., .5), c, (.20, .15, .12)))
    def wood(key, a, b_):
        m = M[key] = mat(key, rough=.75); n = N(m); g = n.noise(1, 6, .65, n.pos((9, 60, 60))); pr = n.n('ShaderNodeNewGeometry').outputs['Random Per Island']; n.color(n.mix(n.rng(pr, 0, 1, 0., .5), n.ramp(g, [(.3, a), (.7, b_)]), (.13, .085, .045))); n.bump(g, .5, .003)
    wood('wood', (.30, .185, .090), (.58, .40, .215)); M['card'] = mat('card', (.44, .29, .155), .85); M['tape'] = mat('tape', (.60, .47, .30), .4); M['ink'] = mat('ink', (.025, .022, .02), .7)
    m = M['sign'] = mat('sign', rough=.8); n = N(m); n.color(n.mix(n.rng(n.noise(24, 9, .75), .50, .60), (.74, .70, .60), (.30, .12, .07)))
    M['white'] = mat('white', (.80, .78, .72), .4); M['black'] = mat('black', (.012, .012, .014), .4); M['pellet'] = mat('pellet', (.85, .50, .02), .4); M['enamel'] = mat('enamel', (.02, .085, .06), .25); M['bulb'] = mat('bulb', (1, .9, .7), .3, (1, .74, .40), 9)
    M['led_r'] = mat('led_r', (.30, .02, .01), .3); M['led_g'] = mat('led_g', (.02, .22, .04), .3); M['led_y'] = mat('led_y', (.35, .20, .01), .3); M['probe'] = mat('probe', (.8, .8, .8), 1.); M['probe'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0

# ───────────────────────────────────────── piezas chicas
def T(x=0, y=0, z=0, rx=0, ry=0, rz=0): return Matrix.Translation((x, y, z)) @ Euler((rx, ry, rz)).to_matrix().to_4x4()
GARL, SPACE = [], [Matrix()]      # recorrido de cada guirnalda, para vestirla con agujas; SPACE: escala en la que se esta modelando
class P2(Part):
    def tube(s, m, pts, r, seg=8, r1=None):
        if m == 'pine': GARL.append(([SPACE[0] @ (s.x @ Vector(q)) for q in pts], r * SPACE[0].to_scale().x)); r *= .62
        super().tube(m, pts, r, seg, r1)
    def at(s, m): s.x = m; return s
    def bolts(s, pts, r=.0035, m='steel'):
        base = s.x.copy()
        for x, y, z in pts: s.x = base @ T(x, y, z, PI / 2); s.lathe(m, [(r, 0), (r, r * .8), (r * .7, r * 1.1), (0, r * 1.1)], seg=6, sm=False)
        s.x = base
    def gauge(s, x, y, z, r=.02):
        base = s.x.copy(); s.x = base @ T(x, y, z, PI / 2); s.lathe('brass', [(r * 1.16, -.004), (r * 1.18, .006), (r, .009), (r, .005)], seg=28); s.lathe('white', [(r, .005), (0, .005)], seg=28)
        for i in range(9): a = math.radians(225 - i * 33.75); s.box('black', (.0014, r * .24, .0008), (r * .78 * math.cos(a), r * .78 * math.sin(a), .0056), (0, 0, a - PI / 2))
        s.x = base; GAUGES.append(tuple(base @ Vector((x, y - .0085, z))) + (r,))
    def valve(s, x, y, z, r=.022, m='red'):
        base = s.x.copy(); s.x = base @ T(x, y, z, PI / 2); s.tube(m, [(r * math.cos(i / 24 * 2 * PI), r * math.sin(i / 24 * 2 * PI), .018) for i in range(25)], .0032, 7); s.lathe('steel', [(.004, -.01), (.004, .020), (.0, .021)], seg=10)
        for i in range(4): a = i * PI / 2 + .4; s.tube(m, [(0, 0, .018), (r * math.cos(a), r * math.sin(a), .018)], .0022, 5)
        s.x = base
    def pipe(s, m, pts, r, bend=None, seg=14):
        """cano con codos redondeados y bridas en las puntas"""
        pts = [Vector(p) for p in pts]; b = bend or r * 2.4; out = [pts[0]]
        for a, c, d in zip(pts, pts[1:], pts[2:]):
            u, v = (a - c).normalized(), (d - c).normalized(); k = min(b, (a - c).length * .49, (d - c).length * .49); out += [(c + u * k).lerp(c, t).lerp(c.lerp(c + v * k, t), t) for t in (i / 6 for i in range(7))]
        s.tube(m, out + [pts[-1]], r, seg)
        for a, d in ((pts[0], pts[1]), (pts[-1], pts[-2])): q = (d - a).normalized(); s.tube(m, [a, a + q * .009], r * 1.45, seg)
    def ibeam(s, m, a, b, h=.05, w=.034, t=.006):
        a, b = Vector(a), Vector(b); d = b - a; L = d.length; base = s.x.copy(); q = d.to_track_quat('X', 'Z').to_matrix().to_4x4(); s.x = base @ Matrix.Translation((a + b) / 2) @ q
        s.box(m, (L, w, t), (0, 0, h / 2)); s.box(m, (L, w, t), (0, 0, -h / 2)); s.box(m, (L, t, h), (0, 0, 0)); s.x = base
    def gear(s, m, r, teeth, w=.022, spokes=5):
        """engranaje en el plano xz local, mirando a -y"""
        base = s.x.copy(); s.x = base @ T(0, 0, 0, PI / 2); th = 2 * PI * r / teeth * .5; ro, ri = r + th * .55, r - th * .65; pts = []
        for i in range(teeth):
            for f, q in ((-.30, ri), (-.17, ro), (.17, ro), (.30, ri)): a = (i + f) / teeth * 2 * PI; pts.append((q * math.cos(a), q * math.sin(a)))
        k = len(pts); rb = ri * .80; inn = [(rb * math.cos(i / k * 2 * PI - .3 / teeth * 2 * PI), rb * math.sin(i / k * 2 * PI - .3 / teeth * 2 * PI)) for i in range(k)]; vs = [(x, y, z) for z in (-w / 2, w / 2) for x, y in pts] + [(x, y, z) for z in (-w / 2, w / 2) for x, y in inn]; f = []
        for i in range(k): j = (i + 1) % k; f += [(i, j, k + j, k + i), (2 * k + j, 2 * k + i, 3 * k + i, 3 * k + j), (k + i, k + j, 3 * k + j, 3 * k + i), (j, i, 2 * k + i, 2 * k + j)]
        s.put(vs, f, m)
        for i in range(spokes): a = i / spokes * 2 * PI + .2; s.box(m, (rb * 1.02, .016 * r / .08, w * .55), (rb * .5 * math.cos(a), rb * .5 * math.sin(a), 0), (0, 0, a))
        s.lathe('steel', [(0, -w * .7), (.024 * r / .08, -w * .7), (.024 * r / .08, w * .7), (.012 * r / .08, w * .9), (0, w * .9)], seg=20); s.x = base
GAUGES = []
def text(word, at, size, m, rot=(PI / 2, 0, 0), ext=.0008):
    c = bpy.data.curves.new('txt', 'FONT'); c.body = word; c.size = size; c.extrude = ext; c.offset = 0 if m == 'ink' else size * .022; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 5; o = bpy.data.objects.new('txt', c); o.location = at; o.rotation_euler = rot; sc.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.convert(target='MESH'); o = bpy.context.object; o.data.materials.clear(); o.data.materials.append(M[m]); return o

# ───────────────────────────────────────── edificio
def arch(cx, w, k=14): return [(cx - w / 2, WZ0), (cx + w / 2, WZ0), (cx + w / 2, WZ1)] + [(cx + w / 2 * math.cos(a), WZ1 + w * .30 * math.sin(a)) for a in (i / k * PI for i in range(1, k))] + [(cx - w / 2, WZ1)]
def shell():
    bm = bmesh.new(); edges = []
    for loop in [[(-SIDE, FL), (SIDE, FL), (SIDE, TOP), (-SIDE, TOP)]] + [arch(*q) for q in WIN]: v = [bm.verts.new((x, BACK, z)) for x, z in loop]; edges += [bm.edges.new((v[i], v[(i + 1) % len(v)])) for i in range(len(v))]
    bmesh.ops.triangle_fill(bm, edges=edges, use_beauty=True, use_dissolve=False, normal=(0, -1, 0)); back = bpy.data.meshes.new('back'); inside = lambda c: any(abs(c.x - x) < w / 2 and WZ0 < c.z < WZ1 + .3 * w * math.sqrt(max(0, 1 - ((c.x - x) / (w / 2)) ** 2)) for x, w in WIN)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if inside(f.calc_center_median())], context='FACES'); vs = [tuple(v.co) for v in bm.verts]; bm.verts.index_update(); fs = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    p = Part(); p.put(vs, fs, 'brick'); n0 = len(p.f); quads = [([(-SIDE, FRONT, FL), (SIDE, FRONT, FL), (SIDE, BACK, FL), (-SIDE, BACK, FL)], 'floor'), ([(-SIDE, FRONT, FL), (-SIDE, BACK, FL), (-SIDE, BACK, TOP), (-SIDE, FRONT, TOP)], 'brick'), ([(SIDE, FRONT, FL), (SIDE, BACK, FL), (SIDE, BACK, TOP), (SIDE, FRONT, TOP)], 'brick'), ([(-SIDE, FRONT, TOP), (SIDE, FRONT, TOP), (SIDE, BACK, TOP), (-SIDE, BACK, TOP)], 'roof')]
    for q, m in quads: p.put(q, [(0, 1, 2, 3)], m)
    me = bpy.data.meshes.new('shell'); me.from_pydata(p.v, [], p.f); [me.materials.append(M[m]) for m in p.mats]; me.polygons.foreach_set('material_index', p.m); L = me.uv_layers.new(name='UVMap'); R = {'back': (.005, .005, .62, .56), 0: (.005, .575, .62, .42), 1: (.635, .005, .36, .32), 2: (.635, .335, .36, .32), 3: (.635, .665, .36, .33)}
    for i, poly in enumerate(me.polygons):
        k = 'back' if i < n0 else i - n0; u0, v0, uw, vh = R[k]
        for li, vi in zip(poly.loop_indices, poly.vertices):
            v = me.vertices[vi].co; a, b = {'back': ((v.x + SIDE) / 2 / SIDE, (v.z - FL) / (TOP - FL)), 0: ((v.x + SIDE) / 2 / SIDE, v.y / BACK), 1: (v.y / BACK, (v.z - FL) / (TOP - FL)), 2: (v.y / BACK, (v.z - FL) / (TOP - FL)), 3: ((v.x + SIDE) / 2 / SIDE, v.y / BACK)}[k]; L.data[li].uv = (u0 + a * uw, v0 + b * vh)
    o = bpy.data.objects.new('shell', me); sc.collection.objects.link(o); return o
def structure(p):
    for cx, w in WIN:                                                  # ventanas: jamba, herrajes y alfeizar
        a = arch(cx, w); k = len(a); p.put([(x, BACK - .001, z) for x, z in a] + [(x, BACK + .07, z) for x, z in a], [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], 'brick'); y = BACK + .035
        p.tube('sill', [(x, y, z) for x, z in a + a[:1]], .007, 6); top = lambda x: WZ1 + .30 * w * math.sqrt(max(0, 1 - ((x - cx) / (w / 2)) ** 2))
        for i in range(1, 6): x = cx - w / 2 + w * i / 6; p.box('sill', (.0075 if i % 3 else .012, .012, top(x) - WZ0), (x, y, (WZ0 + top(x)) / 2))
        for i in range(1, 9):
            z = WZ0 + i * .0765; hw = w / 2 if z < WZ1 else w / 2 * math.sqrt(max(0, 1 - ((z - WZ1) / (.30 * w)) ** 2)); p.box('sill', (hw * 2, .010, .0065 if i % 4 else .011), (cx, y, z))
        p.box('grey', (w + .07, .07, .022), (cx, BACK - .012, WZ0 - .011), bev=.004)
        for i in range(-6, 7): q = i / 6; x = cx + (w / 2 + .012) * math.sin(q * PI / 2); z = WZ1 + (.30 * w + .012) * math.cos(q * PI / 2); p.box('brick', (.028, .012, .052), (x, BACK - .005, z), (0, math.atan2((x - cx) * .62, z - WZ1 + .06), 0), bev=.002)
    for x in (-.30, .30):                                              # pilares del fondo y viga de la grua
        p.box('brick', (.075, .05, TOP - FL), (x, BACK - .025, (TOP + FL) / 2)); p.box('grey', (.10, .075, .03), (x, BACK - .035, FL + .015), bev=.004)
    for y in (.55, 1.0, 1.45): p.ibeam('sill', (-SIDE, y, TOP - .035), (SIDE, y, TOP - .035), .05, .035, .006)
    # ventilador del muro izquierdo y caja
    p.x = T(-SIDE + .012, .72, .42, 0, PI / 2); p.lathe('dark', [(.165, -.012), (.165, .016), (.145, .020), (.140, 0), (.140, -.01)], seg=40); p.lathe('black', [(.14, -.008), (0, -.008)], seg=40); p.x = Matrix()
    # canos a lo largo del fondo y del muro derecho
    p.pipe('copper', [(-.97, 1.80, -.06), (-.33, 1.80, -.06), (-.33, 1.80, .74), (.98, 1.80, .74)], .013); p.pipe('cream', [(.93, .22, .30), (.93, 1.80, .30), (.93, 1.80, -.62)], .022); p.pipe('red', [(.95, .22, .22), (.95, 1.62, .22), (.95, 1.62, -.62)], .011); p.pipe('dark', [(-.97, 1.84, -.16), (.97, 1.84, -.16)], .010)
    for y in (.4, .9, 1.4): p.box('dark', (.05, .008, .13), (.955, y, .26))
    p.x = T(-.33, 1.785, .24); p.valve(0, 0, 0, .030); p.x = Matrix()
    # tablero electrico
    p.box('grey', (.20, .05, .30), (.80, 1.86, -.28), bev=.006); p.box('grey', (.088, .008, .27), (.752, 1.833, -.28), bev=.003); p.box('grey', (.088, .008, .27), (.848, 1.833, -.28), bev=.003); p.box('yellow', (.034, .002, .034), (.752, 1.828, -.21), (0, PI / 4, 0))
    for i in range(3): p.tube('dark', [(.74 + i * .05, 1.86, -.13), (.74 + i * .05, 1.86, .80)], .005, 6)
def lamps(p):
    for x, y, z in LAMPS:
        p.tube('dark', [(x, y, z + .085), (x, y, TOP)], .0028, 6); p.lathe('enamel', [(.013, .088), (.016, .060), (.030, .046), (.070, .012), (.086, -.004), (.087, -.007)], (x, y, z), 40); p.lathe('white', [(.0855, -.007), (.084, -.004), (.068, .010), (.028, .043), (.0, .045)], (x, y, z), 40)
        p.lathe('bulb', [(0, -.016), (.013, -.011), (.019, .002), (.015, .017), (.009, .030), (0, .032)], (x, y, z), 20)
LAMPS = [(-.24, .55, .50), (.40, .55, .50), (.10, 1.45, .56)]

# ───────────────────────────────────────── linea
def belt_frames(p):
    def leg(x, y, z): f = FL - (PLAT if y < FRONT - .06 else 0); p.box('grey', (.018, .018, z - f), (x, y, (z + f) / 2)); p.box('dark', (.034, .034, .008), (x, y, f + .004))
    def rail(us, off, z, m='steel', h=.030, t=.006, steps=60):
        pts = []
        for i in range(steps + 1): q, a = path(lerp(*us, i / steps)); s = Vector((-math.sin(a), math.cos(a), 0)); pts.append((q + s * off, s))
        vs = [tuple(c + s * (t / 2 * k) + Vector((0, 0, z - h * e))) for c, s in pts for k, e in ((-1, 0), (1, 0), (1, 1), (-1, 1))]; p.put(vs, [(i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k) for i in range(steps) for k in range(4)] + [(3, 2, 1, 0), tuple(steps * 4 + k for k in range(4))], m)
    for us in ((-.55, 4.999), (7., 14.05)):
        for s in (-1, 1): rail(us, s * .066, .006, 'cream', .034, .009)
        rail(us, 0, -.030, 'dark', .008, .10)
        for i in range(int((us[1] - us[0]) * 2)):
            q, a = path(us[0] + .3 + i * .5); s = Vector((-math.sin(a), math.cos(a), 0)); c = q + Vector((0, 0, -.014)); p.tube('steel', [c - s * .060, c + s * .060], .010, 10)
    for u in (.9, 2.1, 3.9, 4.8, 7.3, 8.6, 10., 11.4, 13.5):
        q, a = path(u); s = Vector((-math.sin(a), math.cos(a), 0)); [leg(*(q + s * k * .060)[:2], q.z - .03) for k in (-1, 1)]; z = lerp(FL, q.z, .35); p.box('grey', (.012, .12, .012), (q.x, q.y, z), (0, 0, a))
    for us in ((3.55, 4.95), (7.05, 13.9)):                             # barandas finitas que guian al pato
        for s in (-1, 1):
            pts = [path(lerp(*us, i / 40)) for i in range(41)]; p.tube('steel', [q + Vector((-math.sin(a), math.cos(a), 0)) * s * .060 + Vector((0, 0, .030)) for q, a in pts], .0028, 6); [p.tube('steel', [q + Vector((-math.sin(a), math.cos(a), 0)) * s * .062 + Vector((0, 0, z)) for z in (0, .030)], .0022, 5) for q, a in pts[::8]]
    q = path(-.62)[0]; p.lathe('dark', [(0, 0)], q)                      # rodillos de punta
    for u in (-.5, 5.0, 7.0): q, a = path(u); q = path(min(u, 4.99))[0] if u == 5 else q; p.tube('steel', [(q.x, q.y - .056, q.z - .014), (q.x, q.y + .056, q.z - .014)], .013, 16)
    q = path(14.05)[0]; p.tube('steel', [(q.x - .056, q.y, Z2 - .014), (q.x + .056, q.y, Z2 - .014)], .013, 16); p.box('blue', (.07, .06, .06), (.18, 1.06, -.075), bev=.006); p.x = T(.225, 1.06, -.075, 0, PI / 2); p.lathe('dark', [(.024, -.01), (.024, .05), (0, .05)], seg=18); p.x = Matrix()
    # tobogan
    NA, NK = 72, 10; vs = []
    for i in range(NA + 1):
        t = i / NA; q, a = path(5 + 2 * t); s = Vector((-math.sin(a), math.cos(a), 0)); bank = .16 * math.sin(PI * t)
        for k in range(NK + 1): f = k / NK * 2 - 1; h = .052 * max(0, abs(f) - .52) ** 1.6 * 3.2; vs.append(tuple(q + s * (f * .080) + Vector((0, 0, h + f * .080 * bank * 1.2 - .004))))
    K = NK + 1; f = [(i * K + k, i * K + k + 1, (i + 1) * K + k + 1, (i + 1) * K + k) for i in range(NA) for k in range(NK)]; p.put(vs, f, 'slide', True); p.put([(x, y, z - .005) for x, y, z in vs], [tuple(reversed(q)) for q in f], 'red', True)
    for k in (0, NK): p.tube('red', [Vector(vs[i * K + k]) for i in range(NA + 1)], .0058, 8)
    for t in (.16, .40, .62, .84): q, a = path(5 + 2 * t); s = Vector((-math.sin(a), math.cos(a), 0)); [p.tube('grey', [(q + s * k * .07)[:2] + (FL,), (q + s * k * .07)[:2] + (q.z - .004,)], .0075, 8) for k in (-1, 1)]
def belt():
    p = Part()
    for us, n_ in (((-.5, 4.999), 30), ((7., 14.05), 60)):
        vs = [];
        for i in range(n_ + 1): q, a = path(lerp(*us, i / n_)); s = Vector((-math.sin(a), math.cos(a), 0)); vs += [tuple(q + s * k * .056) for k in (-1, 0, 1)]
        p.put(vs, [(i * 3 + k, i * 3 + k + 1, i * 3 + k + 4, i * 3 + k + 3) for i in range(n_) for k in (0, 1)], 'rubber')
    return p.obj('belt')

def molder(p):
    """Maquina 1: funde bolitas y moldea el pato. Boca en u=0."""
    x, y = -.50, 1.15; W, D = .25, .27; b = lambda m, size, at, bev=.006, rot=(0, 0, 0): p.box(m, size, (x + at[0], y + at[1], at[2]), rot, bev)
    b('green', (W, D, Z1 - .035 - FL), (-.03, .01, (Z1 - .035 + FL) / 2), .010); b('dark', (W + .04, D + .04, .03), (-.03, .01, FL + .015)); b('steel', (.15, .15, .025), (.0, 0, Z1 - .018), .004)
    for sx, sy in ((-.13, .10), (-.13, -.095), (.055, .10)): p.lathe('steel', [(.013, 0), (.013, .26)], (x + sx, y + sy, Z1 - .03), 18); p.lathe('dark', [(.020, 0), (.020, .018), (.013, .022)], (x + sx, y + sy, Z1 - .03), 18)
    b('green', (W + .02, D, .17), (-.03, .01, .315), .014); b('green', (W * .8, D * .8, .035), (-.03, .01, .415), .008); b('hazard', (W + .022, .004, .022), (-.03, .01 - D / 2 - .001, .243), 0)
    p.x = T(x - .03, y + .01, .43); p.lathe('steel', [(.030, 0), (.036, .035), (.125, .150), (.128, .185), (.120, .185), (.116, .152), (.03, .04)], seg=48); p.lathe('dark', [(.128, .150), (.133, .152), (.133, .160), (.128, .162)], seg=48); p.x = Matrix()
    rg = random.Random(2)
    for i in range(420): a, r = rg.random() * 2 * PI, .114 * math.sqrt(rg.random()); s = .0068; p.box('pellet', (s, s, s), (x - .03 + r * math.cos(a), y + .01 + r * math.sin(a), .43 + .150 + .042 * (1 - (r / .114) ** 2) + rg.uniform(-.003, .004)), (rg.random() * 3, rg.random() * 3, 0), .0016)
    f = y + .01 - D / 2; p.x = T(x - .055, f, .325, PI / 2); p.lathe('brass', [(.056, -.004), (.056, .010), (.046, .014), (.044, .004)], seg=36); p.lathe('black', [(.044, .003), (0, .003)], seg=36); p.x = Matrix()        # mirilla: las bolitas caen en la web
    p.x = T(x - .055, f - .010, .325); p.bolts([(.051 * math.cos(a), 0, .051 * math.sin(a)) for a in (i / 8 * 2 * PI for i in range(8))], .0032); p.x = Matrix(); p.gauge(x + .050, f - .002, .355, .022); p.gauge(x + .050, f - .002, .296, .016)
    p.bolts([(x + sx, f, z) for sx in (-.143, .083) for z in (.262, .30, .34, .378)], .0035); p.bolts([(x + sx, f, z) for sx in (-.140, .080) for z in (-.10, -.25, -.40, -.55)], .004)
    p.box('sign', (.150, .004, .042), (x - .03, f - .002, -.115)); p.pipe('copper', [(x - .11, f - .02, .24), (x - .11, f - .02, -.03), (x - .11, f + .01, -.03)], .007); p.pipe('steel', [(x + .10, y + .08, .33), (x + .16, y + .08, .33), (x + .16, y + .08, -.30)], .010)
def silo(p):
    x, y = -.80, 1.62; p.lathe('yellow', [(.02, -.32), (.03, -.30), (.13, -.16), (.135, .55), (.10, .64), (.03, .68), (0, .68)], (x, y, 0), 48)
    for z in (-.12, .10, .32, .54): p.lathe('grey', [(.134, -.008), (.140, -.006), (.140, .006), (.134, .008)], (x, y, z), 48)
    for i in range(4): a = i * PI / 2 + PI / 4; c, s = math.cos(a), math.sin(a); p.box('grey', (.016, .016, .55), (x + c * .115, y + s * .115, FL + .275))
def press(p):
    """Maquina 2: sello que pinta pico y ojos, en u=3."""
    x, y = path(3)[0][:2]; b = lambda m, size, at, bev=.006, rot=(0, 0, 0): p.box(m, size, (x + at[0], y + at[1], at[2]), rot, bev)
    for s in (-1, 1): b('blue', (.052, .20, .30 - FL), (s * .098, .02, (.30 + FL) / 2), .008); b('dark', (.075, .23, .03), (s * .098, .02, FL + .015)); b('hazard', (.054, .003, .09), (s * .098, -.0815, .05), 0); p.bolts([(x + s * .098 + k * .015, y - .080, z) for k in (-1, 1) for z in (.14, .22, -.12, -.30)], .0036)
    b('blue', (.262, .22, .13), (0, .02, .335), .014); b('steel', (.146, .13, .022), (0, 0, Z1 - .020), .004); p.lathe('steel', [(.042, -.03), (.042, 0), (.034, .004)], (x, y, .275), 28); b('sign', (.115, .003, .040), (-.045, -.0915, .345), 0); p.gauge(x + .070, y - .0915, .345, .025)
    for i, (sx, m) in enumerate(((-.062, 'orange'), (.062, 'black'))): p.lathe(m, [(0, 0), (.040, 0), (.040, .10), (.034, .112), (.012, .118), (.012, .13), (0, .13)], (x + sx, y + .02, .40), 32); [p.lathe('steel', [(.0405, 0), (.0425, .002), (.0425, .008), (.0405, .010)], (x + sx, y + .02, .40 + z), 32) for z in (.012, .086)]; p.pipe('rubber', [(x + sx * .6, y - .062, .41), (x + sx * .6, y - .105, .41), (x + sx * .6, y - .105, .255), (x + sx * .45, y - .06, .20)], .0055, .02)
    b('red', (.020, .012, .020), (.150, -.03, .12), .004); b('yellow', (.034, .03, .05), (.145, -.02, .12), .004)
def props(p):
    # tablero de control, a la derecha adelante
    p.x = T(.40, .33, 0, 0, 0, .35); p.box('grey', (.15, .10, .22), (0, 0, FL + .11), bev=.006); p.box('grey', (.17, .13, .012), (0, -.005, FL + .245), (.45, 0, 0), .004); p.box('dark', (.15, .105, .004), (0, -.0085, FL + .2525), (.45, 0, 0))
    base = p.x.copy(); p.x = base @ T(0, -.0095, FL + .2545, .45)
    for i in range(4):
        for j, m in enumerate(('led_r', 'led_y', 'led_g')): p.lathe(('led_g', 'red', 'yellow', 'white')[(i + j) % 4], [(.0075, 0), (.0075, .004), (.005, .006), (0, .006)], (-.054 + i * .022, -.030 + j * .022, .001), 14)
    p.lathe('red', [(.008, 0), (.008, .008), (.017, .010), (.017, .016), (.010, .020), (0, .020)], (.050, .018, 0), 24); p.box('dark', (.006, .006, .034), (.040, -.024, .016), (.35, 0, 0)); p.lathe('red', [(0, 0), (.006, .006), (0, .012)], (.040, -.036, .030), 12); p.x = Matrix()
    [gift(p, *a) for a in ((-.42, .56, FL, .17, .15, .125, .2, 'red', 'gold'), (-.41, .58, FL + .125, .125, .115, .095, -.15, 'cream', 'bow'), (-.43, .36, FL, .13, .12, .105, -.35, 'green', 'gold'), (.80, .85, FL, .20, .17, .145, .1, 'green', 'bow'), (.79, .86, FL + .145, .15, .13, .11, .3, 'red', 'gold'), (.82, 1.12, FL, .19, .16, .14, -.1, 'cream', 'bow'), (.62, 1.62, FL, .20, .17, .145, .05, 'red', 'cream'), (.42, 1.66, FL, .17, .15, .12, -.2, 'gold', 'bow'), (.61, 1.61, FL + .145, .15, .13, .11, -.12, 'green', 'gold'))]
    # tambores
    for x, y, m in ((-.70, .82, 'blue'), (-.83, .92, 'red'), (-.78, .68, 'grey')): p.lathe(m, [(0, 0), (.064, 0), (.066, .004), (.064, .010), (.064, .066), (.067, .070), (.064, .074), (.064, .130), (.067, .134), (.064, .138), (.064, .194), (.066, .198), (.062, .200), (.060, .194), (0, .194)], (x, y, FL), 40)
    # torre de cascos junto al robot
    x, y = HATS; p.box('grey', (.075, .075, .012), (x, y, FL + .006)); p.lathe('steel', [(.010, 0), (.010, HZ - FL - .02)], (x, y, FL), 14); p.lathe('cream', [(0, -.02), (.044, -.02), (.044, -.010), (0, -.010)], (x, y, HZ), 28)
HATS, HZ, ROBOT = (-.03, .80), -.30, (.29, .84)     # estante de cascos, su altura, y base del robot

# ───────────────────────────────────────── piezas que se mueven (cada una con su origen)
RZ, L1, L2 = -.20, .21, .20      # altura del hombro y largo de los brazos
def movers():
    o = {}
    p = P2(); p.box('steel', (.118, .108, .088), (0, 0, .058), bev=.008); p.box('dark', (.124, .114, .012), (0, 0, .020), bev=.003); p.box('red', (.09, .004, .026), (0, -.055, .068)); p.lathe('steel', [(.022, .10), (.022, .32)], seg=24); p.lathe('dark', [(.034, .10), (.034, .118), (.022, .122)], seg=24); o['mold'] = p.obj('mold')        # sube y baja en u=0
    p = P2(); p.lathe('red', [(0, 0), (.040, 0), (.044, .004), (.044, .030), (.038, .036), (0, .036)], seg=36); p.lathe('rubber', [(0, -.010), (.034, -.010), (.036, 0)], seg=36); p.lathe('steel', [(.017, .034), (.017, .26)], seg=24); [p.tube('steel', [(s * .036, .02, .03), (s * .036, .02, .22)], .004, 8) for s in (-1, 1)]; o['stamp'] = p.obj('stamp')
    p = P2(); p.gear('steel', .078, 22, .020, 5); o['gear_a'] = p.obj('gear_a'); p = P2(); p.gear('brass', .046, 13, .020, 4); o['gear_b'] = p.obj('gear_b')
    p = P2(); p.x = T(0, 0, 0, PI / 2); R = .118; p.lathe('red', [(R - .018, -.014), (R, -.014), (R + .003, 0), (R, .014), (R - .018, .014), (R - .018, -.014)], seg=64); [p.box('red', (R, .016, .012), (R / 2 * math.cos(a), R / 2 * math.sin(a), 0), (0, 0, a), .003) for a in (i / 6 * 2 * PI for i in range(6))]; p.lathe('steel', [(0, -.02), (.020, -.02), (.020, .02), (.010, .026), (0, .026)], seg=24); o['wheel'] = p.obj('wheel')
    p = P2(); p.x = T(0, 0, 0, 0, PI / 2)
    for i in range(5): p.x = T(0, 0, 0, 0, PI / 2) @ Matrix.Rotation(i / 5 * 2 * PI, 4, 'Z'); p.box('steel', (.115, .058, .003), (.070, 0, 0), (.55, 0, 0), .001)
    p.x = T(0, 0, 0, 0, PI / 2); p.lathe('dark', [(0, -.01), (.024, -.01), (.024, .014), (0, .018)], seg=20); o['fan'] = p.obj('fan')
    # robot: columna, brazo, antebrazo, mano
    p = P2(); p.lathe('dark', [(.052, -.05), (.052, -.034), (.040, -.030)], seg=32); p.lathe('robot', [(.044, -.030), (.044, -.012), (.032, -.004)], seg=32); [p.box('robot', (.062, .016, .062), (0, s * .032, .006), bev=.006) for s in (-1, 1)]; p.x = T(0, 0, 0, PI / 2); p.lathe('dark', [(0, -.046), (.021, -.046), (.021, .046), (0, .046)], seg=24); o['r_yaw'] = p.obj('r_yaw')
    def link(L, w, r0, r1, name, m='robot'):
        p = P2(); p.x = T(0, 0, 0, PI / 2); p.lathe(m, [(0, -w), (r0, -w), (r0, w), (0, w)], seg=28); p.x = T(L, 0, 0, PI / 2); p.lathe(m, [(0, -w), (r1, -w), (r1, w), (0, w)], seg=28); p.x = Matrix(); vs = [(x, y, z * r) for x, r in ((r0 * .4, r0 * .82), (L - r1 * .4, r1 * .82)) for y in (-w * .8, w * .8) for z in (-1, 1)]; p.put(vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)], m)
        p.x = T(0, 0, 0, PI / 2); p.lathe('steel', [(0, w), (r0 * .55, w), (r0 * .55, w + .004), (0, w + .004)], seg=20); p.x = T(L, 0, 0, PI / 2); p.lathe('dark', [(0, w), (r1 * .6, w), (r1 * .6, w + .005), (0, w + .005)], seg=20); p.x = Matrix(); p.tube('rubber', [(r0 * .2, w * .6, r0 * .9), (L * .3, w * .8, r0 * 1.35), (L * .75, w * .8, r1 * 1.6), (L, w * .6, r1 * .9)], .0045, 7); return p.obj(name)
    o['r_arm'] = link(L1, .020, .031, .024, 'r_arm'); o['r_fore'] = link(L2, .015, .024, .017, 'r_fore')
    p = P2(); p.lathe('dark', [(0, .016), (.014, .016), (.014, -.022), (.010, -.026), (.010, -.040)], seg=20); p.lathe('rubber', [(.010, -.036), (.020, -.050), (.018, -.050), (0, -.040)], seg=20); o['r_hand'] = p.obj('r_hand')
    return o

def duck():
    """Patito en unidades finales, mirando a +x, apoyado en z=0. Color de vertice: r = cuerpo, g = pico, b = ojo."""
    def blob(parts, vox, it):
        bm = bmesh.new()
        for c, r, rot in parts:
            m = Matrix.Translation(c) @ Euler((0, rot, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((*r, 1)); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1, matrix=m)
        me = bpy.data.meshes.new('blob'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('blob', me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o
        r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox; s = o.modifiers.new('s', 'SMOOTH'); s.factor = .6; s.iterations = it; return o
    body = blob([((-.002, 0, .026), (.044, .034, .026), 0), ((-.036, 0, .040), (.018, .015, .010), .75), ((.012, 0, .040), (.022, .022, .018), 0), ((.018, 0, .064), (.0245, .024, .0235), 0), ((-.010, .029, .034), (.024, .009, .015), .25), ((-.010, -.029, .034), (.024, .009, .015), .25)], .0022, 7)
    beak = blob([((.044, 0, .0605), (.013, .0125, .0042), -.18), ((.0425, 0, .0565), (.010, .0105, .0036), .10)], .0011, 3); eyes = []
    for s in (-1, 1):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1, matrix=Matrix.Translation((.0355, s * .0135, .0715)) @ Matrix.Diagonal((.0040, .0036, .0052, 1))); me = bpy.data.meshes.new('eye'); bm.to_mesh(me); bm.free(); e = bpy.data.objects.new('eye', me); sc.collection.objects.link(e); eyes.append(e)
    dg = bpy.context.evaluated_depsgraph_get(); parts = []
    for o, col, tris in ((body, (1, 0, 0), 1700), (beak, (0, 1, 0), 320), (eyes[0], (0, 0, 1), 0), (eyes[1], (0, 0, 1), 0)):
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = bpy.data.objects.new('part', me); sc.collection.objects.link(q); bpy.context.view_layer.objects.active = q; bpy.ops.object.select_all(action='DESELECT'); q.select_set(True)
        if tris: d = q.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / sum(len(f.vertices) - 2 for f in me.polygons)); bpy.ops.object.modifier_apply(modifier='d')
        c = q.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.array([(*col, 1)] * len(q.data.vertices), np.float32).ravel()); q.data.polygons.foreach_set('use_smooth', [True] * len(q.data.polygons)); parts.append(q); bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in parts]; bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); D = parts[0]; D.name = 'duck'; D.data.materials.clear(); D.data.materials.append(duck_mat()); return D
def duck_mat():
    m = M['duck'] = mat('duck', rough=.35); n = N(m); a = n.n('ShaderNodeVertexColor', layer_name='Color'); s = n.sep(a.outputs[0]); n.color(n.mix(s[2], n.mix(s[1], (.90, .52, .015), (.85, .16, .005)), (.01, .01, .01))); return m
def hat():
    p = P2(); p.tint = (.80, .79, .76); p.lathe('hat', [(.0205, .0000), (.0262, .0008), (.0282, .0048), (.0262, .0092), (.0205, .0098)], seg=22); p.tint = (.50, .022, .018); q = []
    for i in range(11): t = i / 10; a = t * 1.9; q.append(((-.0215 * (1 - math.cos(a)) , .0075 + .0290 * math.sin(a) * (1 - .10 * t)), .0225 * (1 - t) ** .80 + .0022, a))
    vs = [(x + r * math.cos(b) * math.cos(a * .85), r * math.sin(b), z + r * math.cos(b) * math.sin(a * .85)) for (x, z), r, a in q for b in (k / 18 * 2 * PI for k in range(18))]; p.put(vs, [(i * 18 + k, i * 18 + (k + 1) % 18, (i + 1) * 18 + (k + 1) % 18, (i + 1) * 18 + k) for i in range(10) for k in range(18)], 'hat', True); (x, z), r, a = q[-1]; p.tint = (.80, .79, .76); ball(p, 'hat', (x - .003, 0, z - .003), .0072, 12); return p.obj('hat')
HATM = T(.0165, 0, .0785, 0, -.12); HTOP = .0335      # como va puesto, y a que altura lo agarra la mano

exec(compile(open(os.path.join(HERE, 'entorno.py'), encoding='utf8').read(), 'entorno.py', 'exec'))

# ───────────────────────────────────────── armado
materials(); ground_mat(); casa_mats(); sprig_mat(); m = M['hat'] = mat('hat', rough=.6); n = N(m); n.color(n.n('ShaderNodeAttribute', attribute_name='tint').outputs[0]); snow_all(); SH = shell(); p = P2(); structure(p); SPACE[0] = HALL; outside(p); SPACE[0] = Matrix(); lamps(p); belt_frames(p); molder(p); silo(p); press(p); props(p)
p.lathe('dark', [(.075, 0), (.075, .02), (.055, .03), (.050, RZ - .05 - FL), (0, RZ - .05 - FL)], (*ROBOT, FL), 32); p.lathe('orange', [(.0505, 0), (.0535, .002), (.0535, .05), (.0505, .052)], (*ROBOT, FL + .10), 32)
ST = p.obj('static'); f1 = 1.15 + .01 - .135
labels = [text('TALLER DE SANTA', (XA, FRONT - .0835, ZB + .080), .080, 'gold', ext=.003), text('MOLDE', (-.53, f1 - .0045, -.115), .030, 'ink'), text('PINTURA', (path(3)[0].x - .045, 1.15 - .0935, .345), .024, 'ink')]
bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in labels]; ST.select_set(True); bpy.context.view_layer.objects.active = ST; bpy.ops.object.join(); BT = belt()
MV = movers(); DK, HT = duck(), hat()
REST = {'mold': (-.50, 1.15, Z1 + .105), 'stamp': (path(3)[0].x, 1.15, Z1 + .145), 'gear_a': (-.565, f1 - .024, -.28), 'gear_b': (-.565 + .1255, f1 - .024, -.255), 'wheel': (-.700, 1.03, .06), 'fan': (-SIDE + .034, .72, .42)}
for k, v in REST.items(): MV[k].location = v
def ik(tx, ty, tz):
    """pose del robot con la mano en (tx, ty, tz); la misma cuenta que en la web"""
    dx, dy = tx - ROBOT[0], ty - ROBOT[1]; yaw = math.atan2(dy, dx); r, h = math.hypot(dx, dy), tz + .050 - RZ; d = min(math.hypot(r, h), L1 + L2 - .001); a = math.atan2(h, r) + math.acos(clamp((L1 ** 2 + d * d - L2 ** 2) / (2 * L1 * d), -1, 1)); e = (L1 * math.cos(a), L1 * math.sin(a)); b = math.atan2(h - e[1], r - e[0]); return yaw, a, b
def pose(t):
    yaw, a, b = ik(*t); Y = Matrix.Translation((*ROBOT, RZ)) @ Matrix.Rotation(yaw, 4, 'Z'); MV['r_yaw'].matrix_world = Y; MV['r_arm'].matrix_world = Y @ Matrix.Rotation(-a, 4, 'Y'); E = Y @ Matrix.Translation((L1 * math.cos(a), 0, L1 * math.sin(a))); MV['r_fore'].matrix_world = E @ Matrix.Rotation(-b, 4, 'Y'); MV['r_hand'].matrix_world = E @ Matrix.Translation((L2 * math.cos(b), 0, L2 * math.sin(b)))
pose((.06, .66, -.13))
# patos y cascos de muestra para los renders: el horneado no los incluye
DEMO = []
def show(o, m): q = bpy.data.objects.new('demo', o.data); q.matrix_world = m; sc.collection.objects.link(q); DEMO.append(q); return q
for u in range(0, 15):
    q, a = path(u + (.3 if u == 5 else 0)); m = Matrix.Translation(q) @ Matrix.Rotation(a, 4, 'Z'); show(DK, m)
    if u >= 8: show(HT, m @ HATM)
for i in range(5): show(HT, T(*HATS, HZ - .008 + i * .0100))
# el galpon pasa a la escala del mundo; el resto ya esta en unidades de imagen
bpy.context.view_layer.update()
for o in (SH, ST, BT, *MV.values(), *DEMO): o.matrix_world = HALL @ o.matrix_world
def join(objs, into):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in (*objs, into)]; bpy.context.view_layer.objects.active = into; bpy.ops.object.join(); return into
p = P2(); site(p); SI = p.obj('site')
SI.data.transform(Matrix.Scale(1 / HK, 4)); SI.matrix_world = Matrix.Scale(HK, 4)      # asi los ladrillos salen del mismo tamano que los del galpon
NEAR, FAR = terrain(); SB = slab(); CUT = section(); p = P2(); deco(p); DS = join([text('POLO NORTE', (.272, -.0935 - .0085, RD + .0515), .0185, 'ink')], p.obj('deco_out')); DS.data.transform(Matrix.Scale(1 / HK, 4)); DS.matrix_world = Matrix.Scale(HK, 4); V, VO = vegetation(); TR, TW = truck(); SN, SNA = figure('santa', (.55, .025, .020), (.80, .79, .76), .118, 1.18, True); SS, SSA = figure('santa_sentado', (.55, .025, .020), (.80, .79, .76), .118, 1.18, True, True); EL, ELA = figure('elf', (.022, .20, .055), (.62, .030, .022), .088, .92, False)
def truck_at(x, load):
    m = Matrix.Translation((x, RY, RD)); show(TR, m); [show(TW, m @ Matrix.Translation((wx, k * .046, .0155)) @ Matrix.Rotation(0 if k < 0 else PI, 4, 'Z')) for wx in (-.066, .074) for k in (-1, 1)]
    for i in range(load): q = m @ T(-.0385 + (i % 3 - 1) * .040, (i // 3 - .5) * .044, .040) @ Matrix.Scale(HK, 4); show(DK, q); show(HT, q @ HATM)
SANTA = (.115, .468, RD, -PI / 2 - .25); ELVES = [(*(HALL @ Vector((.60, .52, FL))), -PI / 2 - .35), (*(HALL @ Vector((-.24, .92, FL))), -PI / 2 + .3), (-.275, .462, RD, -PI / 2 + .15), (*(HALL @ Vector((BENCH[0] + .05, BENCH[1] + .20, FL))), -PI / 2)]      # donde se paran (x, y, z, rumbo)
def stand(o, a, at, r, f): m = T(at[0], at[1], at[2], 0, 0, r); show(o, m); show(a, m @ T(0, *ARM[o.name], f))
truck_at(STOP, 4); stand(SN, SNA, SANTA, SANTA[3], .45); [stand(EL, ELA, e, e[3], .45 if i == 2 else 2.2) for i, e in enumerate(ELVES)]
FOLK = DEMO[-10:]; TB = P2(); animal(TB, True); RF = TB.obj('reno'); TB = P2(); animal(TB, True, False, True); RR = TB.obj('rodolfo'); TB = P2(); animal(TB, True, True); RQ = TB.obj('reno_quieto'); SL = sleigh(); CB, CR = carousel(); [setattr(o, 'location', (CAR[0], CAR[1], RD + .002)) for o in (CB, CR)]
# el trineo: de dia vuela; al atardecer esta estacionado y los renos en el establo
n0 = len(DEMO); flight = lambda x: .540 + .10 * smooth(-.10, .55, x) + .12 * max(0, x) ** 1.5; tilt = lambda x: -math.atan((flight(x + .02) - flight(x - .02)) / .04); at = lambda x, y, k: T(x, y, flight(x), 0, tilt(x)) @ Matrix.Scale(k, 4)
SM = at(.0, .74, .155); show(SL, SM); show(SS, SM @ T(.04, 0, .235, 0, 0, -.55) @ Matrix.Scale(4.7, 4)); show(SSA, SM @ T(.04, 0, .235, 0, 0, -.55) @ Matrix.Scale(4.7, 4) @ T(0, *ARM['santa'], .35)); TB = P2(); TB.tint = (.85, .50, .08)
for i in range(3): [show(RR if i == 2 and s < 0 else RF, at(.140 + i * .108 + (s > 0) * .030, .74 + s * .034, .092)) for s in (1, -1)]
for s in (-1, 1): TB.tube('veg', [SM @ Vector((.5, s * .12, .5))] + [at(.135 + i * .105, .74 + s * .012, .088) @ Vector((.1, 0, .66)) for i in range(3)], .0011, 5)
DEMO.append(TB.obj('riendas')); FLY = DEMO[n0:]; n0 = len(DEMO); show(SL, T(.085, -.125, RD + .004, 0, 0, .35) @ Matrix.Scale(.135, 4)); [show(RQ, m) for m in HERD]; HOME = DEMO[n0:]; PUFF = smoke_puffs(*CHIM[0])
def vis(st):
    for g, on in ((FOLK[2:], st != 'noche'), (FOLK[:2], st == 'tarde'), (FLY, st == 'dia'), (HOME, st != 'dia'), ([PUFF], st == 'tarde')):
        for o in g: o.hide_render = not on
for o in (DK, HT, TR, TW, SN, SNA, SS, SSA, EL, ELA, RF, RR, RQ, SL): o.hide_render = True

# ───────────────────────────────────────── luz
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; ENV = nt.nodes.new('ShaderNodeTexEnvironment'); BG = nt.nodes['Background']      # el mismo cielo que el faro
mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, -PI / 2); tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], ENV.inputs[0]); nt.links.new(ENV.outputs[0], BG.inputs[0])
SUN = bpy.data.lights.new('sun', 'SUN'); SUN.angle = math.radians(1.2); SUNO = bpy.data.objects.new('sun', SUN); sc.collection.objects.link(SUNO)
def bulb(at, e, r): l = bpy.data.lights.new('bulb', 'POINT'); l.color = (1, .70, .38); l.shadow_soft_size = r; o = bpy.data.objects.new('bulb', l); o.location = at; sc.collection.objects.link(o); return l, e
BULBS = [bulb(HALL @ Vector((x, y, z - .024)), .30, .010) for x, y, z in LAMPS] + [bulb((x + d * .042, y - .012, RD + .188), .030, .006) for x, y, d in POSTS] + [bulb((XT[0] - .05, XT[1] - .13, RD + .16), .030, .03), bulb((CAR[0], CAR[1] - .06, RD + .17), .035, .02), bulb((EST[0], EST[1] - .03, EST[2] + .10), .030, .01)]
fl = bpy.data.lights.new('roof', 'AREA'); fl.shape = 'RECTANGLE'; fl.size, fl.size_y = 1.8 * HK, 1.4 * HK; fo = bpy.data.objects.new('roof', fl); fo.location = HALL @ Vector((0, 1.0, TOP - .08)); sc.collection.objects.link(fo); fo.visible_camera = fo.visible_glossy = False      # claridad que baja por los dientes de sierra
LUZ = {  # hacia el sol o la luna, energia, color | cielo | claridad del techo, color | lamparas | ventanitas
    'dia': ((-.62, -.55, .56), 2.7, (1, .93, .84), .80, 3.9, (.94, .96, 1), 2.0, .5), 'tarde': ((-.80, -.40, .20), 1.3, (1, .50, .30), .42, .35, (1, .74, .52), 13., 5.), 'noche': ((-.45, -.45, .70), .11, (.62, .78, 1), .70, .030, (.5, .65, 1), 0, 0)}
def light(st):
    d, e, c, env_, roof, rc, on, glow = LUZ[st]; SUNO.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); SUN.energy = e; SUN.color = c; BG.inputs[1].default_value = env_; ENV.image = bpy.data.images.load(os.path.join(WORK, f'env_{st}.exr'), check_existing=True); fl.energy = roof; fl.color = rc
    for l, k in BULBS: l.energy = k * on
    M['bulb'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 9 if on else 0; M['pane'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = glow
    for i in range(4): M[f'x{i}'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = {'dia': .5, 'tarde': 2.2, 'noche': 0}[st]
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type != 'CPU'
sc.cycles.device = 'GPU'; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8; sc.cycles.diffuse_bounces = 6
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
co.location = EYE; co.rotation_euler = (PI / 2, 0, 0); cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36; cam.lens = 36 * -EYE[1] / PW; cam.shift_y = -EYE[2] / PW; cam.clip_start = .5; cam.clip_end = 200
tri = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons); print('TRIS', {o.name: tri(o) for o in (SH, ST, SI, BT, NEAR, FAR, SB, CUT, DS, V, VO, TR, TW, SN, SNA, EL, ELA, DK, HT, *MV.values())})
DM, SKYIM = dome()
light('dia'); exec(compile(open(os.path.join(HERE, 'stages.py'), encoding='utf8').read(), 'stages.py', 'exec'))
