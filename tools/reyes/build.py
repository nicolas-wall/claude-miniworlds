# Mundo "Los Reyes Magos": modelos con color y sombra de contacto por vertice, sin texturas. El desierto, el cielo y la estrella los dibuja reyes.js.
# Uso: blender -b -P tools/reyes/build.py [-- camino campamento pesebre]        escribe mundos/reyes/<nombre>.glb
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from campamento import *
M['m'] = bpy.data.materials.new('m')


def stable():
    p = Part(); rg = random.Random(4); W, D, H, R = 1.45, 1.05, 1.62, 2.30; F = -D * .55; wood = lambda k=1.: (lambda g: (.27 * g, .150 * g * rg.uniform(.94, 1.04), .075 * g, MADERA, 0.))(k * rg.uniform(.72, 1.25))
    for x in (-W, W):
        for y in (F, D): limb(p, wood(1.1), [(x, y, 0), (x + rg.uniform(-.02, .02), y, H * .5), (x, y, H)], [.070, .064, .062], 10)
        limb(p, wood(), [(x, F, H), (x, D, H)], [.05, .05], 10); limb(p, wood(), [(x, F, H * .72), (x * .80, F, H)], [.036, .036], 8)
    for y in (F, D): limb(p, wood(1.1), [(-W - .16, y, H), (0, y, H + .015), (W + .16, y, H)], [.060] * 3, 10); [limb(p, wood(), [(s * (W + .1), y, H), (0, y, R)], [.052, .052], 10) for s in (-1, 1)]; limb(p, wood(), [(0, y, H), (0, y, R)], [.045, .045], 10)
    for i in range(17): x = lerp(-W, W, i / 16); h = H + (R - H) * (1 - abs(x) / W) * .92; p.tint = wood(.85); p.box('m', (2 * W / 17 * .93, .035, h - rg.uniform(0, .03)), (x, D + rg.uniform(-.008, .008), h / 2), (0, rg.uniform(-.008, .008), 0), bev=.006)      # tablas del fondo
    for s in (-1, 1):
        for i in range(8): h = H - rg.uniform(.02, .10); p.tint = wood(.85); p.box('m', (.035, .125, h), (s * W, lerp(-.05, D - .06, i / 7), h / 2), bev=.006)
        for k in range(7):                                               # techo de paja, en capas
            t0, t1 = k / 7 - .02, (k + 1) / 7 + .10; m = 48; vs = []; cs = []
            for i in range(m + 1):
                j = rg.uniform(-.035, .035); f = rg.uniform(.72, 1.22)
                for t, dz in ((t0, .12), (t1 + j, .075), (t1 + j, .035)): vs.append((s * lerp(0, W + .30, t), lerp(F - .24, D + .16, i / m), lerp(R + .02, H - .13, t) + dz + .02 * math.sin(i * 1.7 + k))); cs.append(mul(STRAW, f * (1. if dz > .05 else .6)))
            painted(p, vs, [(i * 3 + q, i * 3 + q + 1, (i + 1) * 3 + q + 1, (i + 1) * 3 + q) for i in range(m) for q in (0, 1)], cs, [(i / m * 1.9 + k * .37, q * .25) for i in range(m + 1) for q in (0, 1, 1.05)])
            for _ in range(24): t = rg.uniform(t0, t1 - .06); y = lerp(F - .24, D + .16, rg.random()); q = lambda t, h: (s * lerp(0, W + .30, t), y + rg.uniform(-.02, .02), lerp(R + .02, H - .13, t) + h); limb(p, mul(STRAW, rg.uniform(.65, 1.35)), [q(t, .115), q(t + .07, .125 + rg.uniform(0, .02)), q(t + .15, .085 + rg.uniform(-.02, .03))], [.007, .006, .003], 4, 2)      # pajas sueltas
    limb(p, mul(STRAW, .8), [(0, F - .26, R + .13), (0, 0, R + .15), (0, D + .18, R + .13)], [.055] * 3, 14, 8, .12)
    for _ in range(210): a = rg.uniform(0, PI); c = Vector((clamp(rg.gauss(0, .62), -1.3, 1.3), rg.uniform(-.55, .9), .018)); d = Vector((math.cos(a), math.sin(a), rg.uniform(-.05, .12))) * rg.uniform(.05, .12); limb(p, mul(STRAW, rg.uniform(.6, 1.2)), [c - d, c + Vector((0, 0, .012)), c + d], [.0055] * 3, 4, 2)
    for x, y, r in ((-1.12, .74, .30), (1.12, .74, .28)): blob(p, STRAW, (x, y, .16), (r, r * .8, .24), 26, f=lambda d: 1 + .16 * noise.noise(d * 6))
    dark = (.10, .07, .04, ORO, .5); L = Vector((.52, F, 0)); limb(p, dark, [L + Vector((0, 0, H)), L + Vector((0, 0, H - .16))], [.006, .006], 5, 2); p.tint = dark; p.lathe('m', [(0, H - .36), (.055, H - .36), (.055, H - .34), (.045, H - .335)], L, 14); p.lathe('m', [(.045, H - .20), (.060, H - .20), (.030, H - .16), (0, H - .15)], L, 14)      # farol
    for q in circle(L, .045, .045, 6): limb(p, dark, [q + Vector((0, 0, H - .345)), q + Vector((0, 0, H - .195))], [.005, .005], 5, 2)
    return done(p, 'establo', 48, .70, 1.4)


def palm(i):
    rg = random.Random(20 + i); p = Part(); H = (2.6, 2.1)[i]; bend = (.35, -.28)[i]; tr = spline([(0, 0, -.05), (bend * .15, 0, H * .35), (bend * .55, .03, H * .72), (bend, .04, H)], 9); L = len(tr) - 1
    p.tint = (.25, .150, .080, MADERA, 0); taper(p, tr, [lerp(.115, .062, k / L) for k in range(L + 1)], 14); [lock(p, mul((.27, .165, .090, MADERA, 0), rg.uniform(.7, 1.3)), [q + d * w * .85, q + d * w * 1.12 + Vector((0, 0, .06)), q + d * w * 1.32 + Vector((0, 0, .11))], .034, 5, 2) for k in range(74) for q, w, d in [(tr[min(L - 1, int(k / 74 * L))].lerp(tr[min(L, int(k / 74 * L) + 1)], k / 74 * L % 1), lerp(.115, .062, k / 74), Vector((math.cos(k * 2.399), math.sin(k * 2.399), 0)))]]; top = tr[-1]; blob(p, (.22, .14, .06), top, (.10, .10, .12), 12); [blob(p, mul((.36, .115, .025, BRILLO, 0), rg.uniform(.6, 1.2)), top + Vector((.13 * math.cos(k * 2.4), .13 * math.sin(k * 2.4), -.10 - .022 * (k % 6))), (.024, .024, .034), 8) for k in range(34)]
    for k in range(20):                                                  # hojas: nervio curvo con foliolos a los dos lados
        a = k * 2.399; e = lerp(1.15, -.25, k / 16); Lh = rg.uniform(.95, 1.2); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); g = rg.uniform(.75, 1.2); vs = []; fs = []; cs = []; m = 24
        pt = lambda t: top + d * Lh * (math.cos(e) * t + .10 * t) + Vector((0, 0, Lh * (math.sin(e) * t - (.72 + .15 * e) * t * t))); limb(p, (.20, .24, .05), [pt(0), pt(.5), pt(1)], [.014, .010, .003], 5, 3)
        for q in range(m):
            t = .10 + .90 * q / (m - 1); c = pt(t); f = (pt(min(1, t + .02)) - pt(t - .02)).normalized(); w = .34 * math.sin(PI * min(.96, t * .82 + .14)) ** .8; h = f * .017; col = mul((.095, .185, .040, HOJA, 0), g * lerp(.85, 1.15, t))
            for sg in (-1, 1): o = len(vs); tip = c + s * sg * w + f * w * .55 - Vector((0, 0, w * .42)); vs += [c - h, c + h, c.lerp(tip, .55) + h * .8 + Vector((0, 0, .012)), tip]; fs += [(o, o + 1, o + 2), (o, o + 2, o + 3)]; cs += [col, col, col, mul(col, 1.35)]
        painted(p, vs, fs, cs)
    return done(p, f'palmera{i}', 24, .55, .8)


def rocks(i):
    p = Part(); rg = random.Random(40 + i)
    for k in range((3, 4, 5)[i]):
        o = Vector((rg.uniform(0, 50), rg.uniform(0, 50), i * 7)); r = (.55, .42, .34)[i] * rg.uniform(.55, 1.1); g = rg.uniform(.85, 1.15); vz = (.8, 1.5, .7)[i]; n0 = len(p.v)
        blob(p, (.5, .3, .2), (rg.uniform(-.5, .5), rg.uniform(-.3, .3), r * vz * .32), (r * 1.15, r * .9, r * vz), 50, (0, 0, rg.uniform(0, 3)), lambda d: .85 + ridged(d * 1.2 + o, 6) * .13 + noise.noise(d * 1.6 + o) * .42 + .035 * abs(noise.noise(d * 7 + o)))
        for q in range(n0, len(p.v)): p.col[q] = mul(mixc((.44, .235, .125, ROCA, 0), (.62, .375, .215), .5 + .5 * math.sin(p.v[q][2] * 26 + 2 * noise.noise(Vector(p.v[q]) * 3))), g)      # vetas
    return done(p, f'roca{i}')


def bush():
    p = Part(); rg = random.Random(60)
    for k in range(70):
        a = rg.uniform(0, 2 * PI); e = rg.uniform(.35, 1.4); L = rg.uniform(.16, .34); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); s = d.cross(Vector((0, 0, 1))).normalized() * .014; c = Vector((rg.uniform(-.06, .06), rg.uniform(-.06, .06), -.01)); col = mul((.27, .26, .10), rg.uniform(.7, 1.3)); m = c + d * L * .6
        painted(p, [c - s, c + s, m + s, m - s, c + d * L + Vector((d.x, d.y, -.5)) * L * .25], [(0, 1, 2, 3), (3, 2, 4)], [mul(col, .6)] * 2 + [col] * 2 + [mul(col, 1.3)])
    return done(p, 'mata', 20, .5, .3)


def town():
    """Belen: casas de adobe escalonadas en una loma; las ventanas van aparte, para encenderlas"""
    p = Part(); w = Part(); rg = random.Random(77); used = []
    for k in range(400):
        x = rg.gauss(0, 1.25); y = rg.uniform(-.5, .9); s = rg.uniform(.30, .52); h = rg.uniform(.28, .62)
        if len(used) > 46 or abs(x) > 2.7 or any(abs(x - a) < (s + b) * .43 and abs(y - c) < .36 for a, c, b in used): continue
        used.append((x, y, s)); z = .85 * math.exp(-(x / 1.5) ** 2) * (.55 + .45 * smooth(-.5, .8, y)); col = mul(rg.choice(((.70, .50, .32), (.76, .60, .42), (.62, .42, .27))), rg.uniform(.82, 1.15)) + (ADOBE, 0.); p.tint = col; p.box('m', (s, s * .9, h + .9), (x, y, z + h / 2 - .45), bev=.014); top = z + h; q = rg.random(); f = y - s * .45
        if q < .30: p.lathe('m', [(s * .40, top - .01), (s * .385, top + s * .10), (s * .30, top + s * .25), (s * .16, top + s * .34), (0, top + s * .37)], (x, y, 0), 20)
        elif q < .75: [p.box('m', (a, b, .05), (x + c, y + d, top + .02)) for a, b, c, d in ((s, .03, 0, -s * .435), (s, .03, 0, s * .435), (.03, s * .9, -s * .485, 0), (.03, s * .9, s * .485, 0))]
        else: p.box('m', (s * .5, s * .5, .22), (x + s * .15, y + s * .1, top + .10), bev=.01)
        for i in range(rg.choice((1, 2, 2))):
            wx = x + (i - .5) * s * .46 * rg.uniform(.6, 1); wz = z + h * rg.uniform(.45, .72); p.tint = mul(col, .30); p.box('m', (.066, .012, .092), (wx, f - .002, wz))
            if rg.random() < .72: w.box('m', (.050, .010, .075), (wx, f - .008, wz))
        if rg.random() < .5: p.tint = (.16, .075, .035); p.box('m', (.09, .012, .17), (x + s * .1, f - .003, z + .085))
    p.tint = (.72, .54, .36, ADOBE, 0); p.lathe('m', [(.19, .5), (.18, 1.55), (.21, 1.57), (.21, 1.64), (.16, 1.65), (.15, 1.78), (.10, 1.90), (0, 1.95)], (.25, .75, 0), 18); done(p, 'pueblo', 32, .6, .6, False); OUT.append(w.obj('ventanas'))


DST = os.path.abspath(os.path.join(HERE, '..', '..', 'mundos', 'reyes')); os.makedirs(DST, exist_ok=True); WANT = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def pack(name, make):
    """cada momento del viaje va en su archivo, y se baja solo el que se va a ver"""
    if WANT and name not in WANT: return
    OUT.clear(); make(); bpy.ops.object.select_all(action='DESELECT'); dst = os.path.join(DST, name + '.glb')
    for o in OUT: me = o.data; me.color_attributes.active_color = me.color_attributes['tint']; me.color_attributes.render_color_index = 0; me.materials.clear(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=dst, use_selection=True, export_format='GLB', export_normals=False, export_materials='NONE', export_yup=True, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_active_vertex_color_when_no_material=True,
        export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=12, export_draco_color_quantization=7, export_draco_texcoord_quantization=10, export_texcoords=True, export_draco_generic_quantization=8)
    print('EXPORT', name, os.path.getsize(dst), sum(len(o.data.vertices) for o in OUT), 'vertices')


def road():
    camel('camello', (.56, .335, .165), (.40, .020, .030), (.05, .10, .30), .1); [king(k, 'monta') for k in KINGS]      # los otros dos camellos los pinta reyes.js
    sheep(); shepherd(); palm(0); palm(1); [rocks(i) for i in range(3)]; bush(); town()


def crib(): [king(k, 'adora') for k in KINGS]; maria(); jose(); nino(); beast('buey'); beast('burro'); angel(); stable()


pack('camino', road); pack('campamento', camp); pack('pesebre', crib)
