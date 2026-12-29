# Interior del auto en Blender: modela, hornea la luz (dia y noche) y exporta. Uso: blender -b -P build.py -- <dir_trabajo> [preview] [dia] [noche] [export]
# Unidades: ancho de la imagen = 1, que en el parasol real es 1 metro. x derecha, y hacia adentro del auto, z arriba. Se mira desde el capot: el volante queda a la derecha.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
from kit import *
A = sys.argv[sys.argv.index('--') + 1:]; WORK = A[0]; DO = A[1:]; DST = os.path.abspath(os.path.join(HERE, '..', '..', 'mundos', 'auto')); J = lambda f: os.path.join(WORK, f)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in pr.devices]; sc.cycles.device = 'GPU'
NAVY, CORAL, SUN, CREAM, AQUA = (.0075, .021, .050), (.95, .095, .032), (1., .50, .018), (.86, .76, .58), (.012, .40, .37)
def grain(name, col, rough=.75, k=260, st=.25, var=.12):      # plastico y tapizado: grano fino y manchas suaves
    M[name] = mat(name, col, rough); n = N(M[name]); n.color(n.mix(n.rng(n.noise(5, 4), .3, .7), tuple(c * (1 - var) for c in col), tuple(min(1, c * (1 + var)) for c in col))); n.bump(n.noise(k, 2), st, .002)
grain('techo', (.80, .72, .58), .95, 420, .5); grain('puerta', AQUA, .6); grain('tablero', AQUA, .62, 330, .4); grain('crema', CREAM, .6); grain('coral', CORAL, .6); grain('oscuro', (.018, .024, .034), .6); grain('alfombra', (.030, .042, .060), .98, 180, .9); grain('sol', SUN, .5); grain('goma', (.012, .013, .015), .7); grain('metal', (.50, .51, .53), .35, 90, .05, .05); M['brillo'] = mat('brillo', (.02, .02, .02), .3, (.10, .85, .80), 1.2); M['espejo'] = mat('espejo', (.36, .50, .54), .25)
M['tela'] = mat('tela', NAVY, .95); n = N(M['tela']); im = n.n('ShaderNodeTexImage', projection='BOX', projection_blend=.25); im.image = bpy.data.images.load(J('tela.png')); n.link(n.pos((2.9, 2.9, 2.9)), im.inputs[0]); n.color(im.outputs[0]); n.bump(n.noise(500, 2), .4, .002)
for k in ('techo', 'puerta', 'alfombra', 'tablero'): M[k + '_'] = M[k]      # chapas de una sola cara

P = Part()
def path(m, p, r, seg=10): P.tube(m, p, r, seg)
def rbox(m, size, at, r, rot=(0, 0, 0), puff=0., n_=14, fn=None, part=None):
    """caja de esquinas redondas y caras infladas; fn deforma en coordenadas -1..1"""
    h = Vector(size) / 2; R = Euler(rot).to_matrix(); at = Vector(at)
    for ax in range(3):
        for s in (-1, 1):
            vs = []; u, v = (ax + 1) % 3, (ax + 2) % 3
            for i in range(n_ + 1):
                for j in range(n_ + 1):
                    c = [0, 0, 0]; c[ax] = s; f = lambda t: math.sin((t / n_ * 2 - 1) * PI / 2); c[u] = f(i); c[v] = f(j); q = Vector(c); p = Vector([a * b for a, b in zip(q, h)]); inn = Vector([clamp(p[k], -h[k] + r, h[k] - r) for k in range(3)]); d = p - inn; p = inn + (d.normalized() * r if d.length > 1e-9 else d)
                    w = (1 - q[u] ** 2) * (1 - q[v] ** 2); p[ax] += s * puff * w
                    if fn: p = Vector(fn(p, q))
                    vs.append(at + R @ p)
            k = n_ + 1; (part or P).put(vs, [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n_) for j in range(n_)], m, True)
def rrect(cx, cy, w, h, r, seg=10):
    out = []
    for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(seg + 1): a = (q + i / seg) * PI / 2; out.append((cx + sx * (w / 2 - r) + r * math.cos(a), cy + sy * (h / 2 - r) + r * math.sin(a)))
    return out
GLASS = Part(); GLASS.mats = []
def holed(F, m, box, win, r, seal=.008, skew=0.):
    """pared F(u, v) con una ventana de esquinas redondas"""
    (u0, u1, v0, v1), (cx, cy, w, h) = box, win; c = [(u + skew * (v - cy), v) for u, v in rrect(cx, cy, w, h, r, 12)]; k = len(c); out = []
    for u, v in c:
        dx, dy = u - cx, v - cy; t = min(((u1 if dx > 0 else u0) - cx) / dx if abs(dx) > 1e-6 else 9e9, ((v1 if dy > 0 else v0) - cy) / dy if abs(dy) > 1e-6 else 9e9); out.append((cx + dx * t, cy + dy * t))
    corners = [(u1, v1), (u0, v1), (u0, v0), (u1, v0)]
    for g in corners: i = min(range(k), key=lambda i: (out[i][0] - g[0]) ** 2 + (out[i][1] - g[1]) ** 2); out[i] = g
    rows = [[(lerp(a[0], b[0], t), lerp(a[1], b[1], t)) for a, b in zip(c, out)] for t in (0, .25, .5, .75, 1)]
    P.put([F(*q) for row in rows for q in row], [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(4) for j in range(k)], m + '_', True)
    path('goma', [F(*q) for q in c + c[:1]], seal, 8); GLASS.put([F(cx, cy)] + [F(*q) for q in c], [(0, i + 1, (i + 1) % k + 1) for i in range(k)], 'goma', True)
def sheet(F, m, us, vs): a, b = len(us), len(vs); P.put([F(u, v) for u in us for v in vs], [(i * b + j, (i + 1) * b + j, (i + 1) * b + j + 1, i * b + j + 1) for i in range(a - 1) for j in range(b - 1)], m + '_', True)
lin = lambda a, b, k: [lerp(a, b, i / k) for i in range(k + 1)]

# ── casco: puertas, ventanas, techo, luneta
BELT, TOP, FLOOR, BACK = -.015, .275, -.52, 1.72; wide = lambda y: 1 - .09 * smooth(.9, BACK, y) - .05 * smooth(.35, 0, y)
def sx(y, z): return wide(y) * (.665 - (.115 * ((z - BELT) / (TOP - BELT)) ** 1.25 if z > BELT else .02 * ((BELT - z) / .5) ** 2))
for s in (-1, 1):
    W_ = lambda y, z: (s * sx(y, z), y, z); sheet(W_, 'puerta', lin(-.02, BACK, 30), lin(FLOOR, BELT, 12)); holed(W_, 'techo', (-.02, .90, BELT, TOP), (.475, .128, .66, .205), .045, skew=.25); holed(W_, 'techo', (.90, BACK, BELT, TOP), (1.20, .128, .42, .200), .05, skew=-.15)
    path('coral', [(s * (sx(y, BELT - .03) - .004), y, BELT - .028) for y in lin(0, 1.6, 24)], .013); path('goma', [(s * (sx(.92, z) - .001), .92, z) for z in lin(FLOOR, BELT, 6)], .004, 6)
    for y, L in ((.50, .46), (1.18, .34)):      # apoyabrazos, manija y parlante
        rbox('crema', (.075, L, .050), (s * (sx(y, -.16) - .035), y, -.165), .022, puff=.004); rbox('metal', (.016, .085, .022), (s * (sx(y, -.07) - .012), y + .06, -.085), .007, n_=8)
        P.x = Matrix.Translation((s * (sx(y, -.32) - .003), y - .1, -.33)) @ Euler((0, -s * PI / 2, 0)).to_matrix().to_4x4(); P.lathe('oscuro', [(0, .010), (.03, .012), (.062, .006), (.070, .012), (.076, 0)], seg=36); [P.lathe('metal', [(q, .0095), (q + .002, .012), (q + .004, .0095)], seg=36) for q in (.030, .045)]; P.x = Matrix()
    path('crema', [(s * (sx(.94, z) - .012), .945, z) for z in lin(-.30, .235, 12)], .016); rbox('goma', (.020, .034, .06), (s * (sx(.94, .2) - .022), .935, .20), .008, n_=6)      # cinturon
    path('techo', [(s * q[0], q[1], q[2]) for q in ((.51, .40, .262), (.49, .43, .248), (.485, .52, .244), (.49, .61, .248), (.51, .64, .262))], .009)      # manija del techo
def roof(u, y): x = sx(min(y, BACK), TOP); d = smooth(1.40, 1.50, y); return (u * x, y, TOP + .070 * (1 - abs(u) ** 2.6) * (1 - .55 * d))
sheet(roof, 'techo', lin(-1, 1, 32), lin(-.02, 1.50, 24)); LZ_ = lambda v: lerp(1.68, 1.48, clamp((v + .02) / .32))
holed(lambda u, v: (u, LZ_(v), v), 'techo', (-.64, .64, -.03, .33), (0, .150, .98, .225), .07, .011)
sheet(lambda x, y: (x, y, -.022 + .004 * math.sin(x * 3)), 'alfombra', lin(-.63, .63, 12), lin(1.28, 1.70, 6)); sheet(lambda x, y: (x, y, FLOOR), 'alfombra', lin(-.66, .66, 8), lin(0, 1.4, 8))
rbox('techo', (.13, .10, .022), (0, .56, .338), .010); rbox('crema', (.085, .055, .012), (0, .56, .325), .005)
for s in (-1, 1): rbox('techo', (.36, .125, .018), (s * .27, .115, .300), .008, (.12, 0, 0), .002)      # parasoles de techo

# ── asientos
def seat(x, y, w, head=True, k=1.):
    back = lambda p, q: (p.x * (1 - .13 * smooth(.2, 1, q.z)) , p.y + .10 * (p.z + .22) - .030 * abs(q.x) ** 3, p.z)
    rbox('tela', (w * .70, .13, .50 * k), (x, y, -.135), .05, puff=.022, fn=back, n_=20)
    for s in (-1, 1): rbox('coral', (w * .19, .165, .49 * k), (x + s * w * .405, y - .012, -.150), .040, (0, 0, s * .12), .006, 14, lambda p, q, s=s: (p.x - s * .055 * smooth(-.1, 1, q.z), p.y + .10 * (p.z + .22), p.z)); path('crema', [(x + s * (w * .335 - .032 * smooth(-.1, .22, z)), y - .092 + .10 * (z + .22), z) for z in lin(-.36, .065, 12)], .0045, 6)
    rbox('tela', (w * .72, .42, .13), (x, y - .235, -.375), .05, puff=.018, n_=18)
    for s in (-1, 1): rbox('coral', (w * .17, .42, .15), (x + s * w * .42, y - .235, -.365), .045, puff=.004)
    if head: rbox('tela', (.215, .085, .135), (x, y + .032, .192), .038, (-.08, 0, 0), .010, 16); [path('metal', [(x + s * .05, y + .026, .08), (x + s * .05, y + .032, .15)], .0075) for s in (-1, 1)]
seat(-.285, .80, .44); seat(.285, .80, .44)
rbox('tela', (.98, .13, .42), (0, 1.26, -.17), .05, (-.12, 0, 0), .012, 26); rbox('coral', (1.0, .10, .055), (0, 1.285, .045), .026, (-.12, 0, 0)); [rbox('tela', (.19, .07, .105), (x, 1.30, .105), .032, (-.12, 0, 0), .006) for x in (-.33, .33)]; rbox('coral', (1.06, .42, .14), (0, 1.03, -.40), .05)
rbox('oscuro', (.13, .60, .20), (0, .58, -.42), .035); path('metal', [(0, .42, -.33), (0, .40, -.25), (0, .39, -.215)], .009); rbox('sol', (.046, .046, .052), (0, .388, -.195), .021)      # consola y palanca

# ── tablero, bajo a proposito: deja ver el agua desde temprano
def dash(x, v): e = abs(x) / .64; y = lerp(.0, .235, v) ; z = -.305 + .030 * math.sin(PI * min(1, v * 1.15)) ** .7 + .020 * math.exp(-((x - .27) / .17) ** 2) * smooth(.25, .8, v) - .012 * e ** 4; return (x, y - .02 * e ** 2, z - (.05 * smooth(.88, 1, v)))
sheet(dash, 'tablero', lin(-.66, .66, 60), lin(0, 1, 22)); sheet(lambda x, z: (x, .235 - .02 * (abs(x) / .64) ** 2, z), 'tablero', lin(-.66, .66, 30), lin(-.52, -.35, 3))
for x0, x1 in ((-.46, -.27), (-.22, -.03), (.03, .13)): rbox('oscuro', (x1 - x0, .026, .010), ((x0 + x1) / 2, .050, -.281), .004, n_=6); [rbox('crema', (.003, .024, .012), (x, .050, -.279), .0012, n_=3) for x in np.arange(x0 + .012, x1 - .005, .016)]
path('crema', [(x, .105 - .02 * (x / .64) ** 2, dash(x, .5)[2] + .001) for x in lin(-.6, .6, 60)], .0022, 6); rbox('oscuro', (.23, .10, .035), (.27, .185, -.262), .016)
path('oscuro', [(.27, .19, -.33), (.27, .285, -.215)], .027, 16)
T_ = Matrix.Translation((.27, .305, -.185)) @ Euler((PI / 2 - .42, 0, 0)).to_matrix().to_4x4(); P.x = T_      # volante
ring = [(.150 * math.cos(a), .150 * math.sin(a), 0) for a in (i / 64 * 2 * PI for i in range(65))]; path('crema', ring, .0155, 16)
for a in (-.05, PI + .05, PI * 1.5): c, s_ = math.cos(a), math.sin(a); path('sol', [(.03 * c, .03 * s_, .012), (.09 * c, .09 * s_, .010), (.146 * c, .146 * s_, 0)], .012, 10)
P.lathe('sol', [(0, .030), (.030, .028), (.048, .016), (.050, -.010), (.036, -.020), (0, -.022)], seg=40); P.x = Matrix()
rbox('oscuro', (.235, .038, .070), (0, .10, .218), .018, (.10, 0, 0), .004); rbox('espejo', (.205, .010, .050), (0, .0815, .216), .004, (.10, 0, 0)); path('oscuro', [(0, .11, .24), (0, .10, .32)], .009)
CAR = P.obj('auto')
g = Part(); g.v, g.f, g.m, g.sm, g.mats, g.col = GLASS.v, GLASS.f, GLASS.m, GLASS.sm, GLASS.mats, GLASS.col; VID = g.obj('vidrio'); VID.hide_render = True

# ── cosas que flotan: color por vertice, luz en el shader
grain('m', (.5, .5, .5)); FREE = []
def weld(bm): bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00002); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)      # las cajas nacen de seis lados sueltos: hay que soldarlas para saber cual es el lado de afuera
def free(name, make): global P; keep = P; P = Part(); make(); o = P.obj(name); P = keep; bm = bmesh.new(); bm.from_mesh(o.data); weld(bm); bm.to_mesh(o.data); bm.free(); o.hide_render = True; FREE.append(o)
def tint(c): P.tint = c
def duck():
    tint(SUN); rbox('m', (.125, .085, .070), (0, 0, .034), .034, puff=.004, n_=14, fn=lambda p, q: (p.x, p.y * (1 - .45 * smooth(.1, 1, -q.x)), p.z + .034 * smooth(.2, 1, -q.x) ** 1.5)); rbox('m', (.068, .064, .064), (.030, 0, .090), .031); [rbox('m', (.062, .014, .036), (-.006, s * .042, .040), .007, (s * .15, .25, 0), .003, 8) for s in (-1, 1)]
    tint(CORAL); rbox('m', (.034, .036, .011), (.070, 0, .084), .0052, (0, .12, 0), 0, 8); tint((.01, .012, .02)); [rbox('m', (.010, .006, .012), (.050, s * .0285, .098), .003, (0, 0, -s * .5), 0, 6) for s in (-1, 1)]
def cup():
    tint(CREAM); P.lathe('m', [(0, 0), (.026, 0), (.036, .098), (.0365, .1)], seg=36); tint(CORAL); P.lathe('m', [(.0296, .030), (.0305, .031), (.0350, .070), (.0342, .071)], seg=36); tint(AQUA); P.lathe('m', [(.036, .097), (.040, .098), (.040, .106), (.036, .108), (.034, .118), (.030, .120), (0, .119)], seg=36)
def umbrella():
    tint(CORAL); k = 40; prof = [(.004, .0), (.012, .04), (.020, .14), (.024, .25), (.020, .30), (.008, .315)]; P.put([(r * (1 + .24 * math.cos(8 * a + z * 14)) * math.cos(a), r * (1 + .24 * math.cos(8 * a + z * 14)) * math.sin(a), z) for r, z in prof for a in (i / k * 2 * PI for i in range(k))], [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(len(prof) - 1) for i in range(k)], 'm', True)
    tint((.5, .5, .5)); path('m', [(0, 0, -.03), (0, 0, .40)], .0035, 8); tint((.30, .13, .05)); path('m', [(0, 0, .39), (0, 0, .43)] + [(.022 - .022 * math.cos(a), 0, .43 + .022 * math.sin(a)) for a in lin(.3, PI + .5, 10)], .0075, 10)
def ball():
    tint((.72, .85, .06)); P.lathe('m', [(.033 * math.sin(a), -.033 * math.cos(a)) for a in lin(0, PI, 18)], seg=32); tint((.9, .9, .85)); path('m', [(.0335 * math.cos(a) * math.cos(b), .0335 * math.sin(a) * math.cos(b), .0335 * math.sin(b)) for a in lin(0, 2 * PI, 60) for b in (.55 * math.sin(2 * a),)], .0016, 6)
def pine():
    q = [(0, .0), (.030, -.040), (.019, -.040), (.044, -.076), (.029, -.076), (.056, -.118), (.012, -.118), (.012, -.140)]; q = q + [(-x, z) for x, z in q[::-1][:-1]]; k = len(q); tint(AQUA); P.put([(x, y, z) for y in (-.0018, .0018) for x, z in q], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], 'm'); tint(CREAM); [rbox('m', (w, .006, .006), (0, 0, z), .001, n_=2) for w, z in ((.034, -.062), (.044, -.100))]; path('m', [(0, 0, -.004), (0, 0, .055)], .0011, 5)
def fish():      # pez de colores, mira a +x
    L = 24; k = 20; R = lambda t: .021 * math.sin(PI * clamp(t * .93 + .06) ** .72) ** .85; vs = []; cols = []; band = lambda t: CREAM if .28 < t < .36 or .58 < t < .66 else CORAL
    for i in range(L + 1):
        t = i / L; tint(band(t)); P.put([(.055 - .105 * t, .62 * R(t) * math.cos(a), 1.05 * R(t) * math.sin(a)) for a in (j / k * 2 * PI for j in range(k))], [], 'm')
    o = len(P.v) - (L + 1) * k; P.f += [(o + i * k + j, o + i * k + (j + 1) % k, o + (i + 1) * k + (j + 1) % k, o + (i + 1) * k + j) for i in range(L) for j in range(k)]; P.m += [0] * L * k; P.sm += [True] * L * k
    tint((1, .30, .03)); fin = lambda q, y=.0011: P.put([(a, s * y, b) for s in (-1, 1) for a, b in q], [tuple(range(len(q))), tuple(range(2 * len(q) - 1, len(q) - 1, -1))] + [(i, (i + 1) % len(q), len(q) + (i + 1) % len(q), len(q) + i) for i in range(len(q))], 'm')
    fin([(-.046, .004), (-.064, .020), (-.082, .024), (-.074, .0), (-.082, -.024), (-.064, -.020), (-.046, -.004)]); fin([(.022, .017), (.004, .033), (-.020, .029), (-.030, .013)]); fin([(.004, -.018), (-.010, -.031), (-.024, -.014)]); tint((1, 1, 1)); [rbox('m', (.009, .004, .009), (.037, s * .0098, .005), .0018, (0, 0, -s * .35), 0, 5) for s in (-1, 1)]; tint((.005, .005, .008)); [rbox('m', (.005, .0035, .005), (.0385, s * .0113, .005), .0014, (0, 0, -s * .35), 0, 5) for s in (-1, 1)]
for a in (('pato', duck), ('vaso', cup), ('paraguas', umbrella), ('pelota', ball), ('pino', pine), ('pez', fish)): free(*a)

# ── luces
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0]); e = rp.color_ramp.elements; e[0].position = .0; e[1].position = .5
lamp = lambda n_, kind, col, at, rot=(0, 0, 0), **k: [setattr(l := bpy.data.lights.new(n_, kind), 'color', col), [setattr(l, a, b) for a, b in k.items()], o := bpy.data.objects.new(n_, l), setattr(o, 'location', at), setattr(o, 'rotation_euler', rot), sc.collection.objects.link(o), o][-1]
SOL = lamp('sol', 'SUN', (1, .88, .70), (0, 0, 3), (math.radians(48), 0, math.radians(-34)), energy=5.5, angle=.012); PLAF = lamp('plafon', 'AREA', (1, .72, .42), (0, .56, .312), (0, 0, 0), energy=1.5, size=.10); FAROL = lamp('farol', 'SPOT', (1, .55, .22), (2.2, .1, 1.6), (0, math.radians(55), 0), energy=90, spot_size=1.2, shadow_soft_size=.05); LUNA = lamp('frente', 'AREA', (.45, .65, 1), (-.5, -1.4, 1.0), (math.radians(58), 0, math.radians(-15)), energy=9, size=1.2)
def light(st):
    d = st == 'dia'; e[0].color = (.42, .40, .36, 1) if d else (.05, .04, .06, 1); e[1].color = (.55, .75, 1, 1) if d else (.02, .04, .10, 1); bg.inputs[1].default_value = 2.1 if d else .5; SOL.hide_render = not d; PLAF.hide_render = FAROL.hide_render = LUNA.hide_render = d
EXPO = {'dia': 1.0, 'noche': 1.55}; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
if 'preview' in DO:
    c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (0, -1.75, .10); c.sensor_fit = 'HORIZONTAL'; c.lens = 36 * 1.75; c.shift_y = -.10; cam.rotation_euler = (PI / 2, 0, 0); c.clip_start = 1.7
    sc.render.resolution_x, sc.render.resolution_y = 1200, 720; sc.cycles.samples = 64; sc.cycles.use_denoising = True
    for st in ('dia', 'noche'): light(st); sc.view_settings.exposure = math.log2(EXPO[st]); sc.render.filepath = J(f'auto_{st}.png'); bpy.ops.render.render(write_still=True)

if {'dia', 'noche', 'export'} & set(DO):
    # solo lleva textura lo que se puede ver desde afuera; el resto queda dando sombra
    me = CAR.data; shell = {i for i, k in enumerate(P.mats) if k.endswith('_')}; mid = Vector((0, .75, -.05)); bm = bmesh.new(); bm.from_mesh(me); weld(bm)
    for f in bm.faces:      # las chapas miran hacia adentro (el tablero, hacia arriba)
        if f.material_index in shell and f.normal.dot((Vector((0, .1, 1)) if P.mats[f.material_index] == 'tablero_' else mid) - f.calc_center_median()) < 0: f.normal_flip()
    bm.to_mesh(me); bm.free(); eyes = [Vector((x, y, z)) for x in (-1.6, 0, 1.6) for z in (-.6, .1, 1.2) for y in (-.7, -2.2)]; hid = [all(p.normal.dot(q - p.center) < 0 for q in eyes) for p in me.polygons]
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm2 = bm.copy(); bmesh.ops.delete(bm2, geom=[f for f in bm2.faces if hid[f.index]], context='FACES'); see = bpy.data.meshes.new('ve'); bm2.to_mesh(see); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not hid[f.index]], context='FACES'); bm.to_mesh(me); print('CARAS', len(see.polygons), 'ocultas', sum(hid), flush=True)
    for m_ in CAR.data.materials: see.materials.append(m_)
    VE = bpy.data.objects.new('ve', see); sc.collection.objects.link(VE); bpy.ops.object.select_all(action='DESELECT'); VE.select_set(True); bpy.context.view_layer.objects.active = VE; see.uv_layers.new(name='uv')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.00002); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0015, area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
    for st in ('dia', 'noche'):
        if st not in DO: continue
        light(st); img = bpy.data.images.new(st, 2048, 2048, float_buffer=True); sc.cycles.samples = 256; sc.render.bake.margin = 8
        for m_ in set(see.materials): t = m_.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img; m_.node_tree.nodes.active = t
        import time; t0 = time.time(); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT', 'COLOR'}); print('HORNEADO', st, round(time.time() - t0), 's', flush=True); a = np.empty(2048 * 2048 * 4, np.float32); img.pixels.foreach_get(a); np.save(J(f'horno_{st}.npy'), a.reshape(2048, 2048, 4)[::-1])
if 'export' in DO:
    # sombra propia de lo que flota
    for o in (CAR, VE, VID, *FREE): o.hide_render = True
    sc.cycles.samples = 64; sc.world.light_settings.distance = .12
    for o in FREE:
        o.hide_render = False; d = o.data; a = d.color_attributes.new('ao', 'FLOAT_COLOR', 'POINT'); d.color_attributes.active_color = a; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); k = len(d.vertices); x, t = np.empty(k * 4, np.float32), np.empty(k * 4, np.float32); d.color_attributes['ao'].data.foreach_get('color', x); d.color_attributes['tint'].data.foreach_get('color', t); t = t.reshape(-1, 4); t[:, :3] *= .45 + .55 * np.clip(x.reshape(-1, 4)[:, :1], 0, 1); d.color_attributes['tint'].data.foreach_set('color', t.ravel()); d.color_attributes.remove(d.color_attributes['ao']); o.hide_render = True
    for o in (VE, VID): [o.data.color_attributes.remove(q) for q in list(o.data.color_attributes)]
    for o in (VE, VID, *FREE): o.data.materials.clear(); o.hide_render = False
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in (VE, VID, *FREE)]; out = os.path.join(DST, 'auto.glb')
    bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_normals=True, export_materials='NONE', export_yup=True, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_active_vertex_color_when_no_material=True, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=13, export_draco_texcoord_quantization=13, export_draco_normal_quantization=8, export_draco_color_quantization=8)
    print('EXPORT', os.path.getsize(out), {o.name: len(o.data.vertices) for o in (VE, VID, *FREE)})
