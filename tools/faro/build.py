# Mundo "faro": geometria + materiales + luz. Uso:
#   blender -b -P build.py -- <dir_trabajo> [preview|bake|marker ...]
# Unidades: el ancho del target = 1. Blender: x derecha, z arriba, y hacia ADENTRO del portal (y=0 es el papel).
# Al exportar a glTF (+Y arriba) queda x derecha, y arriba, -z hacia adentro, que es el sistema del anchor de MindAR.
import bpy, bmesh, math, sys, os, random
import numpy as np
from mathutils import Vector, Matrix, noise

ARGS = sys.argv[sys.argv.index('--') + 1:]
WORK, STAGES = ARGS[0], ARGS[1:]
SUN = (-0.80, -0.36, 0.21)      # el mismo de sky.py
PW, PH = 1.0, 1.25              # portal (4:5)
SEA = -0.64
EYE = (0, -2.3, 0.02)           # desde donde se compone la escena
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
PI = math.pi

def blocks(p, k, tilt=.5):
    # cada celda es un bloque con su propia salida e inclinacion: caras de fractura, no surcos
    q = Vector(p) * k; q += Vector((noise.noise(q * .9), noise.noise(q * .9 + Vector((5, 0, 0))), noise.noise(q * .9 + Vector((0, 9, 0))))) * .35
    d, pts = noise.voronoi(q); h = noise.cell_vector(pts[0] * 7.31 + Vector((.5, .5, .5))); g = noise.cell_vector(pts[0] * 3.17 + Vector((9.5, 2.5, 4.5)))
    return (h.x - .5) + (q - pts[0]).dot(g - Vector((.5, .5, .5))) * tilt * 2
def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def smooth(a, b, x): t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)
def fbm(p, o=4): return noise.fractal(Vector(p), 0.55, 2.1, o)
def ridged(p, o=5): return noise.ridged_multi_fractal(Vector(p), 0.9, 2.1, o, 1.0, 2.0)

# ───────────────────────────────────────── materiales
def mat(name, color=(.5, .5, .5), rough=.7, emit=None, power=1., metal=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = .25
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = power
    return m

class N:
    """Atajo para armar nodos."""
    def __init__(s, m): s.t = m.node_tree; s.b = s.t.nodes['Principled BSDF']; s.geo = s.t.nodes.new('ShaderNodeNewGeometry')
    def n(s, kind, **kw):
        x = s.t.nodes.new(kind)
        for k, v in kw.items(): setattr(x, k, v)
        return x
    def link(s, a, b): s.t.links.new(a, b)
    def pos(s, scale=(1, 1, 1)):
        m = s.n('ShaderNodeMapping'); m.inputs['Scale'].default_value = scale; s.link(s.geo.outputs['Position'], m.inputs[0]); return m.outputs[0]
    def noise(s, scale, detail=6, rough=.6, vec=None, dist=0.):
        x = s.n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = detail; x.inputs['Roughness'].default_value = rough; x.inputs['Distortion'].default_value = dist
        s.link(vec or s.geo.outputs['Position'], x.inputs['Vector']); return x.outputs[0]
    def voro(s, scale, feature='DISTANCE_TO_EDGE', vec=None):
        x = s.n('ShaderNodeTexVoronoi', feature=feature); x.inputs['Scale'].default_value = scale; s.link(vec or s.geo.outputs['Position'], x.inputs['Vector']); return x.outputs[0]
    def ramp(s, fac, stops, interp='LINEAR'):
        x = s.n('ShaderNodeValToRGB'); x.color_ramp.interpolation = interp; e = x.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for i, (p, c) in enumerate(stops): e[i].position = p; e[i].color = (*c, 1) if len(c) == 3 else c
        s.link(fac, x.inputs[0]); return x.outputs[0]
    def math(s, op, a, b=0., c=0.):
        x = s.n('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b, c)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: s.link(v, x.inputs[i])
        return x.outputs[0]
    def rng(s, v, a, b, c=0., d=1.):
        x = s.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); s.link(v, x.inputs[0])
        for i, k in enumerate((a, b, c, d)): x.inputs[i + 1].default_value = k
        return x.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        x = s.n('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            elif isinstance(v, tuple): x.inputs[i].default_value = (*v, 1)
            else: s.link(v, x.inputs[i])
        return x.outputs[2]
    def sep(s, v): x = s.n('ShaderNodeSeparateXYZ'); s.link(v, x.inputs[0]); return x.outputs
    def bump(s, h, strength, dist=.01):
        x = s.n('ShaderNodeBump'); x.inputs['Strength'].default_value = strength; x.inputs['Distance'].default_value = dist; s.link(h, x.inputs['Height']); s.link(x.outputs[0], s.b.inputs['Normal'])
    def color(s, c): s.link(c, s.b.inputs['Base Color'])

def rock_mat(name, grass=True):
    m = mat(name, rough=.88); n = N(m); P = n.geo.outputs['Position']; z = n.sep(P)[2]
    strata = n.noise(1, 5, .65, n.pos((2.2, 2.2, 26)), .4); big = n.noise(3.2, 8, .62); fine = n.noise(48, 8, .7); crack = n.voro(15, vec=n.pos((1, 1, .55)))
    base = n.ramp(big, [(.30, (.085, .070, .060)), (.48, (.195, .165, .138)), (.62, (.285, .250, .212)), (.78, (.40, .36, .315))])
    base = n.mix(.55, base, n.ramp(strata, [(.36, (.12, .095, .08)), (.5, (.36, .30, .24)), (.64, (.50, .44, .37))]), 'MIX')
    base = n.mix(n.rng(fine, .35, .7, 0., .45), base, (.58, .53, .46))
    base = n.mix(n.math('MULTIPLY', n.rng(crack, 0., .035, .5, 0.), n.rng(n.noise(6, 4), .45, .62)), base, (.06, .048, .040))
    pt = n.n('ShaderNodeNewGeometry').outputs['Pointiness']; base = n.mix(n.rng(pt, .39, .48, .42, 0.), base, (.055, .043, .034)); base = n.mix(n.rng(pt, .52, .62, 0., .42), base, (.66, .60, .51))
    # liquen
    base = n.mix(n.rng(n.noise(11, 6, .7), .60, .72, 0., .5), base, (.40, .33, .12))
    # franja mojada y algas en la linea de agua
    wob = n.math('ADD', z, n.math('MULTIPLY', n.math('SUBTRACT', n.noise(9, 5), .5), .07))
    base = n.mix(n.rng(wob, SEA + .035, SEA + .085, .80, 0.), base, (.028, .030, .024))
    base = n.mix(n.rng(wob, SEA + .012, SEA + .035, .45, 0.), base, (.05, .075, .022))
    h = n.math('ADD', n.math('MULTIPLY', strata, .8), n.math('ADD', n.math('MULTIPLY', fine, .5), n.math('MULTIPLY', n.noise(120, 6, .7), .5)))
    if grass:
        nz = n.sep(n.geo.outputs['Normal'])[2]; patch = n.noise(7, 6, .65)
        g = n.rng(n.math('ADD', nz, n.math('MULTIPLY', n.math('SUBTRACT', patch, .5), .75)), .70, .84)
        g = n.math('MULTIPLY', g, n.rng(wob, SEA + .10, SEA + .16))
        gc = n.ramp(n.noise(26, 8, .75), [(.28, (.045, .070, .016)), (.48, (.105, .140, .032)), (.62, (.215, .215, .062)), (.76, (.36, .30, .11))])
        gc = n.mix(n.rng(n.noise(5, 4), .45, .65, 0., .6), gc, (.27, .225, .085))
        # senderos de tierra (atributo pintado en los vertices)
        at = n.n('ShaderNodeAttribute', attribute_name='path'); pth = n.math('MULTIPLY', at.outputs['Fac'], n.rng(n.noise(30, 5), .3, .55, .55, 1.))
        gc = n.mix(pth, gc, n.ramp(n.noise(60, 5), [(.35, (.24, .175, .11)), (.65, (.45, .36, .25))]))
        base = n.mix(g, base, gc)
    n.color(base); n.bump(h, .9, .012); return m

M = {}
def materials():
    M['rock'] = rock_mat('rock'); M['stone'] = rock_mat('stone', False)
    # revoque de la torre: bandas rojas, mugre que chorrea
    m = M['tower'] = mat('tower', rough=.55); n = N(m); z = n.sep(n.geo.outputs['Position'])[2]
    t = n.rng(z, TZ, TZ + TH, 0, 1); band = n.n('ShaderNodeMapRange'); n.link(z, band.inputs[0])
    for i, k in enumerate((TZ, TZ + TH, 0, 5)): band.inputs[i + 1].default_value = k
    odd = n.math('MODULO', n.math('FLOOR', band.outputs[0]), 2.); c = n.mix(odd, (.55, .045, .028), (.86, .82, .74))
    streak = n.noise(1, 7, .7, n.pos((55, 55, 4))); c = n.mix(n.rng(streak, .50, .75, 0., .42), c, (.24, .17, .12))
    chip = n.noise(38, 8, .7); c = n.mix(n.rng(chip, .64, .69, 0., .8), c, (.50, .46, .40)); n.color(c); n.bump(n.math('ADD', n.noise(90, 6), n.rng(chip, .64, .69, 0., -1.)), .30, .004)
    # paredes encaladas de piedra
    m = M['white'] = mat('white', rough=.8); n = N(m); k = n.voro(52, vec=n.pos((1, 1, 1.7))); d = n.noise(22, 7, .7)
    c = n.mix(n.rng(d, .45, .72, 0., .5), (.80, .75, .66), (.42, .36, .29)); c = n.mix(n.rng(k, 0., .07, .22, 0.), c, (.42, .37, .30)); n.color(c); n.bump(n.rng(k, 0., .16), .45, .003)
    def grain(key, a, b, axis, sc_=60):
        m = M[key] = mat(key, rough=.75); n = N(m); v = [sc_, sc_, sc_]; v[axis] = sc_ * .06; g = n.noise(1, 6, .65, n.pos(tuple(v)))
        pr = n.n('ShaderNodeNewGeometry').outputs['Random Per Island']; c = n.ramp(g, [(.3, a), (.7, b)]); c = n.mix(n.rng(pr, 0, 1, 0., .55), c, (.10, .085, .07), 'MIX'); n.color(c); n.bump(g, .6, .003)
    grain('plank', (.13, .095, .065), (.40, .315, .225), 0); grain('post', (.09, .065, .045), (.27, .205, .145), 2)
    m = M['slate'] = mat('slate', rough=.55); n = N(m); pr = n.n('ShaderNodeNewGeometry').outputs['Random Per Island']
    c = n.ramp(pr, [(0, (.052, .062, .078)), (.5, (.095, .108, .128)), (1, (.165, .165, .170))]); c = n.mix(n.rng(n.noise(35, 6), .55, .72, 0., .6), c, (.22, .19, .09)); n.color(c); n.bump(n.noise(120, 4), .4, .002)
    M['iron'] = mat('iron', (.035, .037, .042), .45); M['dome'] = mat('dome', (.36, .045, .028), .4); m = M['dome']; n = N(m); n.color(n.mix(n.rng(n.noise(40, 6), .5, .75, 0., .6), (.40, .040, .024), (.13, .055, .035)))
    M['glow'] = mat('glow', (.10, .06, .03), .5, (1, .47, .13), 2.6); M['lens'] = mat('lens', (1, .9, .7), .3, (1, .78, .42), 3.2)
    M['frame'] = mat('frame', (.80, .76, .68), .6); M['door'] = mat('door', (.045, .115, .135), .55); M['trim'] = mat('trim', (.50, .055, .03), .5)
    M['hullA'] = mat('hullA', (.030, .115, .205), .4); m = M['hullA']; n = N(m); z = n.sep(n.n('ShaderNodeTexCoord').outputs['Object'])[2]
    c = n.ramp(n.rng(z, -.03, .05), [(0, (.36, .04, .025)), (.40, (.80, .77, .70)), (.47, (.022, .10, .18)), (.93, (.80, .77, .70))], 'CONSTANT'); c = n.mix(n.rng(n.noise(45, 6, .7), .55, .75, 0., .5), c, (.20, .13, .09)); n.color(c)
    M['cabin'] = mat('cabin', (.80, .76, .68), .5); M['rope'] = mat('rope', (.42, .33, .20), .9); M['buoy'] = mat('buoy', (.85, .20, .03), .5); M['dark'] = mat('dark', (.02, .02, .022), .6)
    # vegetacion y aves: color por vertice
    m = M['veg'] = mat('veg', rough=.7); a = m.node_tree.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'tint'; m.node_tree.links.new(a.outputs[0], m.node_tree.nodes['Principled BSDF'].inputs[0]); m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = 0

# ───────────────────────────────────────── piezas
class Part:
    """Acumula geometria con material por cara; al final hace un solo objeto."""
    def __init__(s): s.v = []; s.f = []; s.m = []; s.sm = []; s.mats = []; s.x = Matrix(); s.col = []; s.tint = (1, 1, 1)
    def put(s, vs, fs, m, sm=False):
        o = len(s.v); s.v += [tuple(s.x @ Vector(v)) for v in vs]; s.col += [s.tint] * len(vs)
        if m not in s.mats: s.mats.append(m)
        i = s.mats.index(m)
        for f in fs: s.f.append(tuple(o + k for k in f)); s.m.append(i); s.sm.append(sm)
    def box(s, m, size, at=(0, 0, 0), rot=(0, 0, 0), bev=0.):
        a, b, c = (k / 2 for k in size); from mathutils import Euler; R = Euler(rot).to_matrix(); at = Vector(at)
        if bev:
            vs = []; fs = []; e = min(bev, a * .9, b * .9, c * .9)
            for sz in (-1, 1):
                for ex, z in ((e, c), (0, c - e)):
                    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): vs.append(at + R @ Vector((sx * (a - ex), sy * (b - ex), sz * z)))
            for i in range(4):
                j = (i + 1) % 4; fs += [(4 + i, 4 + j, 12 + j, 12 + i), (i, j, 4 + j, 4 + i), (12 + i, 12 + j, 8 + j, 8 + i)]
            fs += [(3, 2, 1, 0), (8, 9, 10, 11)]; return s.put(vs, fs, m)
        vs = [at + R @ Vector((x * a, y * b, z * c)) for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        s.put(vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    def lathe(s, m, prof, at=(0, 0, 0), seg=48, sm=True):
        vs = [(at[0] + r * math.cos(a), at[1] + r * math.sin(a), at[2] + z) for r, z in prof for a in (i / seg * 2 * PI for i in range(seg))]
        s.put(vs, [(k * seg + i, k * seg + (i + 1) % seg, (k + 1) * seg + (i + 1) % seg, (k + 1) * seg + i) for k in range(len(prof) - 1) for i in range(seg)], m, sm)
    def tube(s, m, pts, r, seg=8, r1=None):
        pts = [Vector(p) for p in pts]; vs = []; L = len(pts); r1 = r if r1 is None else r1
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, L - 1)] - pts[max(i - 1, 0)]).normalized(); u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((1, 0, 0))).normalized(); w = d.cross(u); q = lerp(r, r1, i / (L - 1))
            vs += [p + (u * math.cos(a) + w * math.sin(a)) * q for a in (k / seg * 2 * PI for k in range(seg))]
        fs = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(L - 1) for k in range(seg)]
        s.put(vs, fs + [tuple(reversed(range(seg))), tuple(range((L - 1) * seg, L * seg))], m, True)
    def obj(s, name, origin=(0, 0, 0)):
        me = bpy.data.meshes.new(name); o0 = Vector(origin); me.from_pydata([Vector(v) - o0 for v in s.v], [], s.f)
        for m in s.mats: me.materials.append(M[m])
        me.polygons.foreach_set('material_index', s.m); me.polygons.foreach_set('use_smooth', s.sm)
        c = me.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.array([(*k, 1) for k in s.col], np.float32).ravel())
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(name, me); o.location = o0; sc.collection.objects.link(o); return o

# ───────────────────────────────────────── terreno
CX, CY, RX, RY = .13, 1.42, .66, .50
TX, TY = .285, 1.50                       # torre
HX, HY, HA = -.125, 1.36, -.16            # casa
LX, LY = -.47, 1.10                       # embarcadero
TH = .56                                  # alto de la torre hasta la galeria

def outline(a):
    d = Vector((math.cos(a), math.sin(a), 0)); k = 1 + .16 * noise.noise(d * 1.6 + Vector((3.1, 0, 0))) + .07 * noise.noise(d * 4.2 + Vector((0, 7, 0))) + .03 * noise.noise(d * 11)
    k += .13 * math.exp(-((a - PI * 1.22 + PI) % (2 * PI) - PI) ** 2 / .05)         # punta hacia el embarcadero
    return k
def ground0(x, y):
    h = lerp(-.525, -.290, smooth(-.52, -.23, x + .10 * (y - 1.2))); h = lerp(h, -.165, smooth(-.02, .20, x))
    return h - .05 * smooth(.45, .75, x)
def ground(x, y):
    flat = max(math.exp(-((x - TX) ** 2 + (y - TY) ** 2) / .022), math.exp(-((x - HX) ** 2 / .035 + (y - HY) ** 2 / .018)))
    h = ground0(x, y); h = lerp(h, ground0(TX, TY), math.exp(-((x - TX) ** 2 + (y - TY) ** 2) / .022)); h = lerp(h, ground0(HX, HY), math.exp(-((x - HX) ** 2 / .035 + (y - HY) ** 2 / .018)))
    return h + (.030 * fbm((x * 4, y * 4, 1)) + .008 * fbm((x * 17, y * 17, 5))) * (1 - .9 * flat)
PATH = [Vector(p) for p in ((LX + .03, LY + .02), (-.40, 1.17), (-.31, 1.19), (-.225, 1.215), (-.12, 1.225), (-.01, 1.25), (.09, 1.31), (.17, 1.36), (.245, 1.42))]
def on_path(x, y):
    p = Vector((x, y)); d = 9
    for a, b in zip(PATH, PATH[1:]): t = clamp((p - a).dot(b - a) / (b - a).length_squared); d = min(d, (p - a - (b - a) * t).length)
    return d

def terrain():
    NA, NP, NC = 440, 56, 84; vs, uv, pth = [], [], []; BOT = SEA - .10
    for i in range(NP + NC + 1):
        for j in range(NA):
            a = j / NA * 2 * PI; k = outline(a); ex, ey = CX + RX * k * math.cos(a), CY + RY * k * math.sin(a); rad = Vector((math.cos(a) / RX, math.sin(a) / RY, 0)).normalized()
            if i <= NP:
                t = i / NP; x, y = lerp(CX, ex, t), lerp(CY, ey, t); z = ground(x, y) - .030 * smooth(.88, 1., t) ** 2; p = Vector((x, y, z)); f = smooth(.93, 1., t)
            else:
                t = (i - NP) / NC; top = ground(ex, ey) - .030; z = lerp(top, BOT, t); tall = top - SEA; w = (.018 + .16 * tall * t ** 1.5 + .05 * t); p = Vector((ex, ey, z)) + rad * w; f = 1
            if f:
                q = Vector((p.x, p.y, p.z * .75)); tall = clamp((ground(ex, ey) - SEA) / .30, .25, 1)
                big = noise.noise(q * 4.0) * .080 + (ridged(q * 6.5 + Vector((9, 0, 0))) - 1.1) * .012
                step = p.z * 21 + 1.4 * noise.noise(q * 4); st = (step - math.floor(step)); ledge = (smooth(0, .75, st) - smooth(.8, 1, st)) * .016
                fine = noise.noise(q * 60) * .004; crack = blocks((p.x, p.y, p.z * .7), 9) * .040 + blocks((p.x + 3, p.y, p.z * .8), 22) * .024 + blocks((p.x, p.y + 5, p.z), 46) * .011
                p += (rad + Vector((0, 0, .10))) * ((big + ledge + fine + crack) * f * lerp(.45, 1, tall))
            vs.append(p); pth.append((1 - smooth(.014, .034, on_path(p.x, p.y))) if i <= NP else 0.)
    fs = [(i * NA + j, (i + 1) * NA + j, (i + 1) * NA + (j + 1) % NA, i * NA + (j + 1) % NA) for i in range(NP + NC) for j in range(NA)]
    me = bpy.data.meshes.new('terrain'); me.from_pydata(vs, [], fs); me.materials.append(M['rock']); me.polygons.foreach_set('use_smooth', [True] * len(fs))
    at = me.attributes.new('path', 'FLOAT', 'POINT'); at.data.foreach_set('value', pth)
    # UV a medida: meseta en planta; acantilado del frente desplegado con mucha resolucion, el de atras con poca
    L = me.uv_layers.new(name='UVMap'); fr = lambda a: (a % (2 * PI))
    S0 = 1.72
    for pi_, poly in enumerate(me.polygons):
        i, j = divmod(pi_, NA); top = i < NP; back = (j + .5) / NA < .5
        for li, vi in zip(poly.loop_indices, poly.vertices):
            vi_i, vi_j = divmod(vi, NA)
            if vi_j == 0 and j == NA - 1: vi_j = NA
            if top: v = vs[vi]; u_, v_ = .01 + (v.x - (CX - RX * 1.3)) / S0 * .9, .47 + (v.y - (CY - RY * 1.3)) / S0 * .9 * .78
            else:
                a = vi_j / NA; t = (vi_i - NP) / NC
                if back: u_, v_ = .01 + a * 2 * .98, .345 + (1 - t) * .035
                else: u_, v_ = .01 + (a - .5) * 2 * .98, .01 + (1 - t) * .32
            L.data[li].uv = (u_, v_)
    o = bpy.data.objects.new('terrain', me); sc.collection.objects.link(o); return o

def rock(name, at, s, seed, sub=5, squash=.8):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        q = v.co * 1.0 + Vector((seed * 3.7, seed * 1.3, 0)); d = 1 + .42 * noise.noise(q * .95) + .06 * (ridged(q * 1.5, 4) - 1.1) + .02 * noise.noise(q * 13) + .30 * blocks((q.x, q.y, q.z * 1.4), 1.5) + .13 * blocks((q.x, q.y, q.z * 1.4), 3.6) + .055 * blocks(q, 8)
        v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2])) * d + Vector(at)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(M['stone']); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o

# ───────────────────────────────────────── construcciones
def lighthouse(p):
    z0 = TZ; prof = lambda t: lerp(.074, .049, t ** .85)
    p.lathe('white', [(.0, .012), (.098, .012), (.100, -.02), (.106, -.08)], (TX, TY, z0), 64, False)
    p.lathe('tower', [(prof(i / 40), TH * i / 40) for i in range(41)], (TX, TY, z0), 96)
    for i in range(1, 5): r = prof(i / 5) + .0012; p.lathe('white', [(r - .003, -.003), (r + .001, -.002), (r + .001, .002), (r - .003, .003)], (TX, TY, z0 + TH * i / 5), 72)
    top = z0 + TH; p.lathe('white', [(.049, -.030), (.053, -.018), (.064, -.006), (.075, 0), (.080, .002), (.080, .010), (.0, .010)], (TX, TY, top), 72)
    g = top + .010; R = .077                                         # galeria
    for i in range(28): a = i / 28 * 2 * PI; x, y = TX + R * math.cos(a), TY + R * math.sin(a); p.tube('iron', [(x, y, g), (x, y, g + .036)], .00095, 5)
    for h, r in ((.036, .0015), (.024, .0008), (.012, .0008)): p.tube('iron', [(TX + R * math.cos(i / 48 * 2 * PI), TY + R * math.sin(i / 48 * 2 * PI), g + h) for i in range(49)], r, 6)
    p.lathe('white', [(.041, 0), (.041, .022), (.043, .024), (.043, .028), (.0, .028)], (TX, TY, g), 48)
    l0 = g + .028; LH = .066                                         # linterna
    for i in range(12):
        a, b = i / 12 * 2 * PI, (i + 1) / 12 * 2 * PI; r = .0385; A = lambda q, h: (TX + r * math.cos(q), TY + r * math.sin(q), l0 + h)
        p.tube('iron', [A(a, 0), A(a, LH)], .0013, 6)
        for h0, h1 in ((0, LH / 2), (LH / 2, LH)): p.tube('iron', [A(a, h0), A(b, h1)], .0007, 5)
    for h in (.001, LH / 2, LH): p.tube('iron', [(TX + .0385 * math.cos(i / 36 * 2 * PI), TY + .0385 * math.sin(i / 36 * 2 * PI), l0 + h) for i in range(37)], .0013, 6)
    lens = [(.004, .004)] + [(.016 + .008 * math.sin(PI * k / 26) + (.0016 if k % 2 else 0), .010 + .046 * k / 26) for k in range(27)] + [(.004, .062)]
    p.lathe('lens', lens, (TX, TY, l0), 32); p.lathe('iron', [(.010, 0), (.010, .006), (0, .006)], (TX, TY, l0), 20)
    d0 = l0 + LH; p.lathe('dome', [(.0, -.001), (.046, -.001), (.0475, .003), (.045, .006)] + [(.044 * math.cos(t * PI / 2) ** .9 + .003, .006 + .036 * math.sin(t * PI / 2)) for t in (k / 14 for k in range(15))] + [(.004, .046), (.0, .047)], (TX, TY, d0), 48)
    for i in range(12): a = i / 12 * 2 * PI; p.tube('dome', [(TX + (.0445 * math.cos(t * PI / 2) ** .9 + .003) * math.cos(a), TY + (.0445 * math.cos(t * PI / 2) ** .9 + .003) * math.sin(a), d0 + .0065 + .036 * math.sin(t * PI / 2)) for t in (k / 8 for k in range(9))], .0009, 5)
    p.lathe('iron', [(.0, 0), (.006, .002), (.009, .008), (.006, .014), (.0, .016)], (TX, TY, d0 + .045), 20); p.tube('iron', [(TX, TY, d0 + .055), (TX, TY, d0 + .095)], .0011, 6, .0005)
    # ventanas y puerta, orientadas al espectador
    from mathutils import Euler
    for t, a in ((.30, -.30), (.50, .28), (.70, -.22), (.90, .20), (.52, -1.5), (.76, 1.3)):
        r = prof(t); p.x = Matrix.Translation((TX, TY, z0 + TH * t)) @ Matrix.Rotation(a, 4, 'Z'); y = -r
        p.box('glow', (.013, .004, .024), (0, y + .0006, 0)); p.box('frame', (.019, .006, .003), (0, y, .0135)); p.box('white', (.022, .009, .003), (0, y - .001, -.0140))
        for sx in (-1, 1): p.box('frame', (.003, .006, .027), (sx * .008, y, 0))
        p.box('iron', (.0010, .005, .024), (0, y - .0005, 0)); p.box('iron', (.013, .005, .0010), (0, y - .0005, .002)); p.x = Matrix()
    p.x = Matrix.Translation((TX, TY, z0)) @ Matrix.Rotation(-.35, 4, 'Z'); y = -.0745
    p.box('door', (.030, .008, .056), (0, y, .040)); p.box('frame', (.040, .011, .006), (0, y, .071)); p.box('frame', (.005, .011, .062), (-.0175, y, .040)); p.box('frame', (.005, .011, .062), (.0175, y, .040))
    for sx in (-1, 1): p.box('dark', (.0095, .001, .020), (sx * .006, y - .0043, .052)); p.box('dark', (.0095, .001, .018), (sx * .006, y - .0043, .028))
    for k in range(4): p.box('white', (.052 - .0 * k, .012, .008), (0, y - .012 - .011 * (3 - k) * .9 + .004, -.016 + .0085 * k), bev=.001)
    p.x = Matrix()

def cottage(p):
    W, D, H, RF = .250, .130, .085, .070; z = HZ; p.x = Matrix.Translation((HX, HY, z)) @ Matrix.Rotation(HA, 4, 'Z')
    vs = [(-W / 2, -D / 2, -.05), (W / 2, -D / 2, -.05), (W / 2, D / 2, -.05), (-W / 2, D / 2, -.05), (-W / 2, -D / 2, H), (W / 2, -D / 2, H), (W / 2, D / 2, H), (-W / 2, D / 2, H), (-W / 2, 0, H + RF), (W / 2, 0, H + RF)]
    p.put(vs, [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 9, 5), (3, 0, 4, 8, 7)], 'white')
    ang = math.atan2(RF, D / 2); SL = math.hypot(RF, D / 2) + .016; rows, cols = 13, 30
    for s in (-1, 1):
        for r in range(rows):
            for c in range(cols + 1):
                d = SL * (r + .5) / rows; x = -W / 2 - .008 + (W + .016) * (c + (.5 if r % 2 else 0)) / cols; w = (W + .016) / cols * .93
                if x > W / 2 + .010: continue
                y0, z1 = s * d * math.cos(ang), H + RF + .004 - d * math.sin(ang)
                p.box('slate', (w, SL / rows * 1.5, .0022), (x, y0, z1 + random.uniform(-.0006, .0006)), (s * -ang + s * .05 + random.uniform(-.02, .02), random.uniform(-.02, .02), random.uniform(-.015, .015)))
    p.box('slate', (W + .02, .010, .006), (0, 0, H + RF + .007), bev=.002)
    for x in (-.095, .100):
        p.box('white', (.026, .026, .060), (x, .004, H + RF + .012), bev=.001); p.box('white', (.031, .031, .006), (x, .004, H + RF + .043), bev=.001)
        for k in (-1, 1): p.lathe('trim', [(.0048, 0), (.0040, .013), (.0030, .013), (.0030, .002)], (x + k * .006, .004, H + RF + .046), 12)
    y = -D / 2
    for x in (-.082, .040, .094):
        p.box('glow', (.028, .003, .034), (x, y - .0002, .046)); p.box('frame', (.036, .007, .004), (x, y, .065)); p.box('white', (.040, .011, .004), (x, y - .001, .0265))
        for k in (-1, 1): p.box('frame', (.004, .007, .038), (x + k * .016, y, .046)); p.box('door', (.013, .003, .038), (x + k * .0255, y - .001, .046))
        p.box('frame', (.0018, .006, .034), (x, y, .046)); p.box('frame', (.028, .006, .0018), (x, y, .048))
    p.box('trim', (.030, .005, .060), (-.022, y, .031)); p.box('frame', (.040, .008, .005), (-.022, y, .063)); [p.box('frame', (.005, .008, .064), (-.022 + k * .0175, y, .031)) for k in (-1, 1)]; p.box('white', (.044, .022, .008), (-.022, y - .010, -.002), bev=.001)
    p.box('glow', (.003, .024, .030), (-W / 2 - .0002, 0, .055)); p.box('frame', (.007, .032, .004), (-W / 2, 0, .072)); p.box('frame', (.007, .032, .004), (-W / 2, 0, .038)); [p.box('frame', (.007, .004, .034), (-W / 2, k * .014, .055)) for k in (-1, 1)]; p.box('frame', (.006, .0018, .030), (-W / 2, 0, .055))
    # lena apilada, barriles
    for i in range(22): p.x = Matrix.Translation((HX, HY, z)) @ Matrix.Rotation(HA, 4, 'Z'); r = .0048; k = i % 8; j = i // 8; p.tube('post', [(.137 + .001 * j, -.045 + k * .0098 + (j % 2) * .005, .002 + j * .0085), (.166, -.045 + k * .0098 + (j % 2) * .005, .002 + j * .0085)], r, 8)
    p.x = Matrix()

def walls_and_steps(p):
    # pirca de piedra que sigue el borde
    def wall(pts, h):
        for a, b in zip(pts, pts[1:]):
            a, b = Vector(a), Vector(b); L = (b - a).length; n_ = max(1, int(L / .0125)); an = math.atan2((b - a).y, (b - a).x)
            for i in range(n_):
                q = a.lerp(b, (i + .5) / n_); z = ground(q.x, q.y)
                for k in range(h): p.box('stone', (.0125 * random.uniform(.8, 1.25), .013 * random.uniform(.8, 1.2), .0098 * random.uniform(.85, 1.15)), (q.x + random.uniform(-.0015, .0015) + (k % 2) * .005, q.y + random.uniform(-.0015, .0015), z + .003 + k * .009), (random.uniform(-.12, .12), random.uniform(-.12, .12), an + random.uniform(-.15, .15)), bev=.0022)
    wall([(-.27, 1.165), (-.20, 1.150), (-.10, 1.155), (.0, 1.175), (.075, 1.215)], 3); wall([(.42, 1.36), (.50, 1.42), (.54, 1.52)], 3); wall([(.12, 1.235), (.20, 1.265), (.30, 1.29), (.42, 1.36)], 3)
    # escalones del embarcadero a la casa
    L = [(b - a).length for a, b in zip(PATH, PATH[1:])]
    for si in range(0, 4):
        a, b = PATH[si], PATH[si + 1]; n_ = int(L[si] / .0125); an = math.atan2((b - a).y, (b - a).x)
        for i in range(n_): q = a.lerp(b, i / n_); p.box('stone', (.015, .044 + random.uniform(-.005, .005), .010), (q.x, q.y, ground(q.x, q.y) + .003), (0, 0, an + random.uniform(-.08, .08)), bev=.002)
    # mastil con bandera se anima en la web; aca queda el poste
    x, y = .035, 1.255; z = ground(x, y); p.tube('frame', [(x, y, z - .02), (x, y, z + .20)], .0022, 8, .0014); p.lathe('buoy', [(0, 0), (.0032, .0032), (0, .0064)], (x, y, z + .199), 10)

def jetty(p):
    a, b = Vector((LX + .01, LY + .02)), Vector((-.330, .70)); d = b - a; L = d.length; an = math.atan2(d.y, d.x); z = SEA + .052; W = .070; n_ = int(L / .0118); side = Vector((-math.sin(an), math.cos(an)))
    for i in range(n_):
        q = a.lerp(b, (i + .5) / n_); p.box('plank', (.0106, W * random.uniform(.96, 1.05), .0045), (q.x, q.y, z + random.uniform(-.0008, .0008)), (random.uniform(-.015, .015), random.uniform(-.03, .03), an + random.uniform(-.025, .025)))
    for k in (-1, 1): q0, q1 = a + side * k * W * .36, b + side * k * W * .36; p.tube('post', [(q0.x, q0.y, z - .006), (q1.x, q1.y, z - .006)], .0036, 6)
    for i in range(6):
        for k in (-1, 1):
            q = a.lerp(b, .10 + .88 * i / 5) + side * k * (W * .5 + .001); h = .030 + random.uniform(-.004, .008); p.tube('post', [(q.x, q.y, SEA - .09), (q.x + random.uniform(-.002, .002), q.y, z + h)], .0050, 10, .0046); p.lathe('rope', [(.0052, -.004), (.0064, -.002), (.0064, .003), (.0050, .005)], (q.x, q.y, z + .012), 12)
        q0, q1 = a.lerp(b, .10 + .88 * i / 5) - side * W * .5, a.lerp(b, .10 + .88 * i / 5) + side * W * .5; p.tube('post', [(q0.x, q0.y, z - .012), (q1.x, q1.y, z - .012)], .0036, 6); p.tube('post', [(q0.x, q0.y, z - .012), (q1.x, q1.y, SEA - .02)], .0024, 6)
    # farolito, cajones, tambores
    q = a.lerp(b, .98) + side * W * .5; p.tube('iron', [(q.x, q.y, z + .02), (q.x, q.y, z + .105), (q.x + .004, q.y - .004, z + .114), (q.x + .014, q.y - .012, z + .116)], .0017, 8); p.box('glow', (.0085, .0085, .012), (q.x + .015, q.y - .013, z + .106)); p.lathe('iron', [(0, .009), (.0085, .0), (0, .0)], (q.x + .015, q.y - .013, z + .112), 8)
    for t, k, s, r in ((.30, .26, .020, .2), (.36, .22, .017, .5), (.335, .25, .015, -.2)): q = a.lerp(b, t) + side * W * k; zz = z + .003 + s / 2 + (.018 if s == .015 else 0); p.box('plank', (s, s, s), (q.x, q.y, zz), (0, 0, an + r), bev=.0008); [p.box('post', (s * 1.03, s * 1.03, .0020), (q.x, q.y, zz + e * s * .36), (0, 0, an + r)) for e in (-1, 1)]
    for t, k in ((.62, -.30), (.67, -.24)): q = a.lerp(b, t) + side * W * k; p.lathe('plank', [(0, 0), (.0075, 0), (.0092, .011), (.0075, .022), (0, .022)], (q.x, q.y, z + .002), 16); [p.lathe('iron', [(.0088, -.001), (.0095, 0), (.0088, .001)], (q.x, q.y, z + .002 + h), 16) for h in (.005, .017)]

BOAT = (-.185, .66, SEA + .006, 2.62)     # x, y, z, rumbo
def boat():
    """Pesquero chico, proa en +x local. Origen en la linea de agua, para poder hamacarlo."""
    p = Part(); L = .255; ns, nk = 28, 12; hw = lambda t: .043 * (1 - max(0, (t - .48) / .52) ** 2.3) * (.80 + .20 * smooth(0, .35, t)); sheer = lambda t: .036 + .028 * max(0, (t - .30) / .70) ** 2 + .007 * (1 - t) ** 2
    def sect(t, k, inn=0.):
        a = k / nk * PI; u = -math.cos(a); d = math.sin(a) ** .62; b = max(.0004, hw(t) - inn); top = sheer(t); keel = -.026 * (1 - .75 * smooth(.72, 1, t)); x = (t - .5) * L + .018 * smooth(.6, 1, t) * (1 - d)
        return (x, u * b * (1 - .10 * d), lerp(top, keel + inn, d))
    vs = [sect(i / ns, k) for i in range(ns + 1) for k in range(nk + 1)]; K = nk + 1
    p.put(vs, [(i * K + k, i * K + k + 1, (i + 1) * K + k + 1, (i + 1) * K + k) for i in range(ns) for k in range(nk)] + [tuple(range(K))], 'hullA', True)
    deck = [((i / ns - .5) * L + .012 * smooth(.6, 1, i / ns), s * max(.0003, hw(i / ns) - .003), sheer(i / ns) - .012) for i in range(ns + 1) for s in (-1, 1)]
    p.put(deck, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(ns)], 'plank')
    vs = [sect(i / ns, 0 if s < 0 else nk) for i in range(ns + 1) for s in (-1, 1)]
    for s in (0, 1): p.tube('plank', [(v[0], v[1], v[2] + .001) for v in vs[s::2]], .0026, 6)
    for s in (-1, 1): p.put([(( i / ns - .5) * L + .012 * smooth(.6, 1, i / ns), s * max(.0002, hw(i / ns) - .002), sheer(i / ns) - (.012 if e else 0)) for i in range(ns + 1) for e in (0, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(ns)], 'cabin')
    # cabina
    z = .026; cx = .020; p.box('cabin', (.058, .046, .044), (cx, 0, z + .022), bev=.002); p.box('trim', (.070, .056, .004), (cx, 0, z + .046), bev=.0015)
    for s in (-1, 1): [p.box('glow', (.013, .001, .014), (cx + k * .017, s * .0233, z + .029)) for k in (-1, 0, 1)]; p.tube('buoy', [(cx - .043 + .008 * math.cos(q), s * .0405, .024 + .008 * math.sin(q)) for q in (i / 14 * 2 * PI for i in range(15))], .0026, 7); p.tube('dark', [(cx + .03 + .007 * math.cos(q), s * .0420, .024 + .007 * math.sin(q)) for q in (i / 14 * 2 * PI for i in range(15))], .0026, 7)
    for s in (-1, 0, 1): p.box('glow', (.001, .0115, .014), (cx + .0293, s * .0145, z + .029))
    p.box('door', (.001, .015, .032), (cx - .0293, .006, z + .018))
    p.tube('post', [(cx - .012, 0, z + .046), (cx - .012, 0, z + .135)], .0021, 8, .0014); p.tube('post', [(cx - .012, 0, z + .062), (cx - .105, 0, z + .098)], .0016, 8); p.tube('iron', [(cx - .012, 0, z + .130), (cx - .105, 0, z + .098)], .00045, 4); p.tube('iron', [(cx - .012, 0, z + .132), (.138, 0, .066)], .00045, 4); p.tube('iron', [(cx - .012, 0, z + .132), (-.125, 0, .046)], .00045, 4)
    p.lathe('lens', [(0, 0), (.003, .003), (0, .006)], (cx - .012, 0, z + .134), 10); p.box('plank', (.030, .034, .012), (-.070, 0, .035), bev=.001)
    for i in range(9): p.tube('rope', [(-.070 + (.011 - .0003 * i) * math.cos(q) , (.011 - .0003 * i) * math.sin(q), .042 + .0011 * i) for q in (k / 16 * 2 * PI for k in range(17))], .0010, 4)
    o = p.obj('boat'); o.location = BOAT[:3]; o.rotation_euler = (0, 0, BOAT[3]); return o

# ───────────────────────────────────────── vegetacion (color por vertice)
def leaf(p, at, size, dirn, tint, wd=.32):
    d = Vector(dirn).normalized(); u = d.cross(Vector((random.random() - .5, random.random() - .5, random.random() - .5))).normalized(); at = Vector(at); p.tint = tint
    p.put([at - u * size * wd, at + u * size * wd, at + d * size], [(0, 1, 2)], 'veg')
def tone(c, k=.25): f = 1 + random.uniform(-k, k); return tuple(clamp(x * f * (1 + random.uniform(-.08, .08))) for x in c)
def vegetation():
    p = Part(); GREEN, OLIVE, DRY, HEATH = (.050, .085, .020), (.115, .125, .034), (.27, .215, .085), (.24, .075, .14)
    free = lambda x, y: math.hypot(x - TX, y - TY) > .115 and not (abs(x - HX) < .16 and abs(y - HY) < .095) and on_path(x, y) > .028
    def inside(x, y, m=.95): a = math.atan2((y - CY) / RY, (x - CX) / RX); return math.hypot((x - CX) / RX, (y - CY) / RY) < outline(a) * m
    n_ = 0
    while n_ < 4600:                                                   # matas de pasto
        x, y = random.uniform(CX - RX * 1.2, CX + RX * 1.2), random.uniform(CY - RY * 1.2, CY + .22)
        if not inside(x, y, .97) or not free(x, y) or fbm((x * 6, y * 6, 3)) < -.18: continue
        z = ground(x, y) - .002; n_ += 1; c = DRY if random.random() < .38 else (OLIVE if random.random() < .6 else GREEN)
        for k in range(4): a = random.random() * 2 * PI; leaf(p, (x + math.cos(a) * .003, y + math.sin(a) * .003, z), random.uniform(.007, .016), (math.cos(a) * .45 + .25, math.sin(a) * .45, 1), tone(c), .13)
    def bush(x, y, r, c, n_, sq=.75):
        z = ground(x, y); f = Vector((random.random() * 9, 0, 0)); p.tint = tuple(k * .35 for k in c)
        for _ in range(n_):
            d = Vector((random.gauss(0, 1), random.gauss(0, 1), abs(random.gauss(0, 1)))).normalized(); q = r * (1 + .45 * noise.noise(d * 2.2 + f)) * random.uniform(.72, 1); k = tone(c, .35); e = (q / r) * (.55 + .45 * d.z); leaf(p, (x + d.x * q, y + d.y * q, z + d.z * q * sq), r * .30, d + Vector((random.uniform(-.7, .7), random.uniform(-.7, .7), .35)), tuple(v * e for v in k))
    for x, y, r, c in ((-.285, 1.335, .030, GREEN), (-.300, 1.40, .040, GREEN), (.060, 1.395, .024, OLIVE), (.075, 1.46, .035, GREEN), (.12, 1.50, .026, HEATH), (.45, 1.47, .030, GREEN), (.41, 1.55, .042, OLIVE), (.17, 1.60, .045, GREEN), (.02, 1.60, .05, GREEN), (-.17, 1.55, .05, GREEN), (.155, 1.305, .017, HEATH), (.36, 1.375, .020, HEATH), (.40, 1.42, .018, OLIVE), (.59, 1.42, .024, HEATH), (.62, 1.50, .030, OLIVE), (-.05, 1.195, .015, HEATH), (-.36, 1.30, .024, OLIVE), (-.34, 1.24, .015, HEATH), (-.245, 1.185, .012, GREEN)): bush(x, y, r, c, int(300 + r * 9000))
    # pinos doblados por el viento
    for x, y, h, lean in ((-.262, 1.475, .205, .30), (-.335, 1.50, .150, .34), (.485, 1.545, .165, .36)):
        z = ground(x, y) - .01; pt = lambda t: Vector((x + lean * h * t ** 1.7, y + .012 * math.sin(t * 5), z + h * t)); p.tint = (.085, .055, .035); p.tube('veg', [pt(i / 10 * .97) for i in range(11)], .0050, 7, .0014)
        for i in range(30):
            t = .30 + .70 * (i / 29); a = i * 2.4; ln = h * .34 * (1.12 - t) * random.uniform(.8, 1.25) + .010; d = Vector((math.cos(a) + .75, math.sin(a) * .8, .12)).normalized(); b0 = pt(t); b1 = b0 + d * ln; p.tint = (.085, .055, .035); p.tube('veg', [b0, b0.lerp(b1, .5) + Vector((0, 0, .003)), b1], .0014, 4, .0005)
            for _ in range(95): s = random.uniform(.25, 1.05); q = b0.lerp(b1, s) + Vector((random.gauss(0, .0062), random.gauss(0, .0062), random.gauss(.001, .0040))); leaf(p, q, random.uniform(.008, .014), d + Vector((random.uniform(-.8, .8), random.uniform(-.8, .8), random.uniform(-.1, .9))), tone((.040, .085, .030) if random.random() < .75 else (.10, .13, .035), .35))
    return p.obj('veg')

def gull():
    """Gaviota en tres piezas; las alas giran en el hombro. Mira a +x."""
    p = Part(); W, G, K, O = (.86, .85, .82), (.40, .43, .47), (.03, .03, .035), (.85, .45, .05)
    prof = [(.0002, -.034), (.0030, -.028), (.0058, -.014), (.0068, 0), (.0060, .012), (.0044, .019), (.0043, .024), (.0030, .029), (.0004, .031)]
    vs = [(z, r * math.cos(a) * .95, r * math.sin(a) + .002 * smooth(.012, .026, z)) for r, z in prof for a in (i / 12 * 2 * PI for i in range(12))]; p.tint = W; p.put(vs, [(k * 12 + i, k * 12 + (i + 1) % 12, (k + 1) * 12 + (i + 1) % 12, (k + 1) * 12 + i) for k in range(8) for i in range(12)], 'veg', True)
    p.put([(-.026, -.0025, .001), (-.026, .0025, .001), (-.046, .0085, .001), (-.048, 0, .001), (-.046, -.0085, .001)], [(0, 1, 2, 3, 4)], 'veg'); p.tint = O; p.tube('veg', [(.029, 0, .0025), (.038, 0, .0012)], .0014, 6, .0003)
    p.tint = K; [p.lathe('veg', [(0, -.0007), (.0007, 0), (0, .0007)], (.0265, s * .0026, .0042), 6) for s in (-1, 1)]; body = p.obj('gull_body')
    p = Part(); st = [(0, .013, -.010), (.018, .017, -.009), (.036, .017, -.006), (.056, .008, -.010), (.074, -.006, -.016), (.084, -.018, -.020)]; vs = []; z = [0, .0035, .0045, .0020, -.0010, -.0025]; cols = [G, G, G, G, K, K]
    for (y, a, b), h in zip(st, z): vs += [(a, y, h), ((a + b) / 2, y, h + .0018), (b, y, h - .0004)]
    for i in range(5):
        p.tint = cols[i + 1]; q = i * 3; p.put([vs[q], vs[q + 1], vs[q + 2], vs[q + 3], vs[q + 4], vs[q + 5]], [(0, 1, 4, 3), (1, 2, 5, 4)], 'veg', True); p.tint = W if i < 4 else K; p.put([(v[0], v[1], v[2] - .0012) for v in (vs[q], vs[q + 1], vs[q + 2], vs[q + 3], vs[q + 4], vs[q + 5])], [(3, 4, 1, 0), (4, 5, 2, 1)], 'veg', True)
    wing = p.obj('gull_wing'); return [body, wing]

# ───────────────────────────────────────── armado
TZ = ground0(TX, TY) + .004; HZ = ground0(HX, HY) + .004
materials()
T = terrain()
ROCKS = [((.44, .33, SEA + .000), (.105, .080, .085), 1), ((.30, .24, SEA - .010), (.050, .045, .040), 2), ((.53, .47, SEA - .005), (.070, .060, .125), 3), ((-.50, .30, SEA - .015), (.060, .050, .040), 4), ((-.42, .22, SEA - .012), (.030, .028, .024), 12),
         ((.40, .84, SEA - .01), (.060, .050, .050), 5), ((.62, .93, SEA), (.075, .070, .11), 6), ((.10, .90, SEA - .012), (.038, .032, .028), 7), ((.86, 1.25, SEA), (.085, .080, .20), 8), ((.97, 1.42, SEA), (.055, .05, .11), 9), ((-.74, 1.32, SEA - .01), (.080, .065, .055), 10), ((.22, .80, SEA - .012), (.024, .02, .018), 11)]
props = [rock(f'rk{i}', a, s, k, 5 if max(s) > .055 else 4) for i, (a, s, k) in enumerate(ROCKS)]
P = Part(); lighthouse(P); cottage(P); walls_and_steps(P); jetty(P); B = P.obj('build')
BO = boat(); V = vegetation(); G = gull()
# costa lejana
def coast():
    NX, NY = 220, 26; vs = []
    for j in range(NY + 1):
        for i in range(NX + 1): x = lerp(-6.4, -1.15, i / NX); t = j / NY; q = Vector((x * 1.3, 0, 4)); h = (.30 + .30 * noise.noise(q) + .14 * noise.noise(q * 2.7)) * smooth(-1.15, -2.3, x) ** .8 + .012; y = 5.6 + t * .9; h *= math.sin(min(1, t * 1.5) * PI / 2) ** .7; vs.append((x, y, SEA - .02 + h * (1 + .22 * fbm((x * 3, t * 3, 0))) + .015 * noise.noise(Vector((x * 14, t * 9, 0)))))
    me = bpy.data.meshes.new('coast'); me.from_pydata(vs, [], [(j * (NX + 1) + i, j * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i) for j in range(NY) for i in range(NX)]); me.materials.append(M['rock']); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); at = me.attributes.new('path', 'FLOAT', 'POINT'); L = me.uv_layers.new(name='UVMap'); [setattr(L.data[k], 'uv', (.01 + .98 * (l.vertex_index % (NX + 1)) / NX, .392 + .066 * (l.vertex_index // (NX + 1)) / NY)) for k, l in enumerate(me.loops)]
    o = bpy.data.objects.new('coast', me); sc.collection.objects.link(o); return o
CO = coast()
bpy.ops.object.select_all(action='DESELECT')
for r in props: r.select_set(True)
bpy.context.view_layer.objects.active = props[0]; bpy.ops.object.join(); RK = bpy.context.object; RK.name = 'rocks'
for o in G: o.hide_render = True

# ───────────────────────────────────────── luz
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(WORK, 'env_tarde.exr'))
# el centro de un equirect en Cycles mira a +X; se gira para que coincida con la camara de sky.py (+Y)
mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, -PI / 2); tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], env.inputs[0])
nt.links.new(env.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = 1.25; ENV, BG = env, nt.nodes['Background']
l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4.6; l.color = (1, .60, .34); l.angle = math.radians(1.2); lo = bpy.data.objects.new('sun', l); lo.rotation_euler = Vector(SUN).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(lo)
# el mar rebota un poco de luz: en el horneado es un plano mate, en el preview tambien
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 5, SEA)); sea = bpy.context.object; sea.name = 'sea'; ms = mat('sea', (.012, .045, .060), .12); n = N(ms); n.bump(n.noise(1, 5, .55, n.pos((16, 26, 1))), .35, .02); sea.data.materials.append(ms)

sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type != 'CPU'
sc.cycles.device = 'GPU'; sc.cycles.use_denoising = True
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
co.location = EYE; co.rotation_euler = (PI / 2, 0, 0); cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36; cam.lens = 36 * -EYE[1] / PW; cam.shift_y = -EYE[2] / PW; cam.clip_start = 2.3; cam.clip_end = 200
# cupula del cielo, igual a la de la web: centro en el nivel del mar, asi el horizonte cae justo en el borde del agua
DOME = 16.0
def dome():
    NA, NE = 96, 32; AZ, LO, HI = map(math.radians, (100, -4, 60)); vs = []; uv = []
    for j in range(NE + 1):
        for i in range(NA + 1): a, e = lerp(-AZ, AZ, i / NA), lerp(0, HI, j / NE); vs.append((DOME * math.sin(a) * math.cos(e), DOME * math.cos(a) * math.cos(e), SEA + DOME * math.sin(e))); uv.append((i / NA, (e - LO) / (HI - LO)))
    me = bpy.data.meshes.new('dome'); me.from_pydata(vs, [], [(j * (NA + 1) + i, j * (NA + 1) + i + 1, (j + 1) * (NA + 1) + i + 1, (j + 1) * (NA + 1) + i) for j in range(NE) for i in range(NA)]); L = me.uv_layers.new(); [setattr(L.data[k], 'uv', uv[l.vertex_index]) for k, l in enumerate(me.loops)]
    m = bpy.data.materials.new('dome_sky'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); im = t.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mundos', 'faro', 'cielo_tarde.jpg')); e = t.nodes.new('ShaderNodeEmission'); u = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(im.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], u.inputs[0]); e.inputs[1].default_value = 1.15
    me.materials.append(m); o = bpy.data.objects.new('dome', me); sc.collection.objects.link(o); o.visible_diffuse = o.visible_shadow = o.visible_transmission = False; return o
DM = dome()
tri = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
print('TRIS', {o.name: tri(o) for o in (T, RK, B, BO, V, CO, *G)})
# luces del pueblo: solo de noche
LAMPS = []
def lamp(at, e, col=(1, .58, .24), r=.008): q = bpy.data.lights.new('lamp', 'POINT'); q.energy = e; q.color = col; q.shadow_soft_size = r; k = bpy.data.objects.new('lamp', q); k.location = at; sc.collection.objects.link(k); LAMPS.append((q, e)); return k
hc, hs = math.cos(HA), math.sin(HA); house = lambda u, v, z: (HX + u * hc - v * hs, HY + u * hs + v * hc, HZ + z)
for u in (-.082, -.022, .067): lamp(house(u, -.105, .050), .010)
lamp((-.330 + .046, .700 - .010, SEA + .150), .020); lamp((TX - .05, TY - .125, TZ + .085), .012); lamp((TX, TY - .11, TZ + TH + .075), .016, (1, .78, .45)); lamp((BOAT[0] + .0, BOAT[1] - .06, SEA + .10), .004)
def light(state):
    d, e, c, env_, glow, lens, on = {'dia': ((-.58, -.50, .72), 4.4, (1, .95, .87), 1.15, 0, .3, 0), 'tarde': (SUN, 4.6, (1, .60, .34), 1.25, .85, 1.3, 0), 'noche': ((-.45, -.45, .70), .16, (.62, .78, 1), 1.0, .30, .9, 1)}[state]
    lo.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); l.energy = e; l.color = c; BG.inputs[1].default_value = env_; ENV.image = bpy.data.images.load(os.path.join(WORK, f'env_{state}.exr'), check_existing=True)
    M['glow'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = glow; M['lens'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = lens
    for q, k in LAMPS: q.energy = k * on * 2.0
    for t in bpy.data.materials['dome_sky'].node_tree.nodes:
        if t.type == 'TEX_IMAGE': t.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mundos', 'faro', f'cielo_{state}.jpg'), check_existing=True)
light('tarde')
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stages.py'), encoding='utf8').read(), 'stages.py', 'exec'))
