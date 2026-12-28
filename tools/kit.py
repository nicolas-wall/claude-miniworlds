# Piezas comunes para construir mundos en Blender: atajos de nodos, materiales y acumulador de geometria.
# Unidades: el ancho del target = 1. Blender: x derecha, z arriba, y hacia ADENTRO del portal (y=0 es el papel).
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix, Euler, noise
PI = math.pi; M = {}
def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def smooth(a, b, x): t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)
def fbm(p, o=4): return noise.fractal(Vector(p), 0.55, 2.1, o)
def ridged(p, o=5): return noise.ridged_multi_fractal(Vector(p), 0.9, 2.1, o, 1.0, 2.0)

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

class Part:
    """Acumula geometria con material por cara; al final hace un solo objeto."""
    def __init__(s): s.v = []; s.f = []; s.m = []; s.sm = []; s.mats = []; s.x = Matrix(); s.col = []; s.tint = (1, 1, 1)
    def put(s, vs, fs, m, sm=False):
        o = len(s.v); s.v += [tuple(s.x @ Vector(v)) for v in vs]; s.col += [s.tint] * len(vs)
        if m not in s.mats: s.mats.append(m)
        i = s.mats.index(m)
        for f in fs: s.f.append(tuple(o + k for k in f)); s.m.append(i); s.sm.append(sm)
    def box(s, m, size, at=(0, 0, 0), rot=(0, 0, 0), bev=0.):
        a, b, c = (k / 2 for k in size); R = Euler(rot).to_matrix(); at = Vector(at)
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
        o = bpy.data.objects.new(name, me); o.location = o0; bpy.context.scene.collection.objects.link(o); return o
