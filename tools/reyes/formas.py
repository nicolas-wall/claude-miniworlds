# Formas suaves con color por vertice, para personajes sin texturas. Lo importa build.py.
import math, random
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree
from kit import *

OUT = []
# Un color puede llevar material y parametro: (r, g, b, material, parametro). El material lo dibuja el shader de reyes.js.
LISO, PIEL, ORO, PELO, TERCIO, TRAMA, BORDADO, PELAJE, LANA, MADERA, BRILLO, PAJA, KILIM, HOJA, ADOBE, ROCA = range(16)


def T(x=0, y=0, z=0, rx=0, ry=0, rz=0): return Matrix.Translation((x, y, z)) @ Euler((rx, ry, rz)).to_matrix().to_4x4()
def of(c, m, k=0.): return (*c[:3], m, k)
def mul(c, k): return tuple(min(1, v * k) for v in c[:3]) + tuple(c[3:])
def mixc(a, b, t): return tuple(lerp(x, y, t) for x, y in zip(a[:3], b[:3])) + tuple(a[3:])


class Part(Part):
    """ademas de color guarda una coordenada de tela por vertice"""
    def __init__(s): super().__init__(); s.uv = []
    def put(s, vs, fs, m, sm=False, uv=None): super().put(vs, fs, m, sm); s.uv += uv or [(0, 0)] * len(vs)
    def box(s, m, size, at=(0, 0, 0), rot=(0, 0, 0), bev=0.):      # la veta corre a lo largo
        o = len(s.v); super().box(m, size, at, rot, bev); L = max(range(3), key=lambda i: size[i]); R = Euler(rot).to_matrix().transposed(); inv = s.x.inverted(); g = (at[0] * 7.3 + at[1] * 3.1) % 3
        for i in range(o, len(s.v)): q = R @ (inv @ Vector(s.v[i]) - Vector(at)); s.uv[i] = (g + sum(q[j] for j in range(3) if j != L), 1 + q[L])


def spline(pts, k=6):
    """Catmull-Rom por los puntos dados"""
    P = [Vector(q) for q in pts]; L = len(P); g = lambda i: P[max(0, min(L - 1, i))]; out = []
    for i in range(L - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(k): t = j / k; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]


def sheet(p, P, cell, uv, closed=False):
    """grilla de puntos P[i][j]; cell(i, j) da el color de cada cuadro, con bordes netos entre colores"""
    vs = []; fs = []; cs = []; us = []; key = {}; n = len(P[0])
    def at(i, j, c):
        k = (i, j, c)
        if k not in key: key[k] = len(vs); vs.append(P[i][j % n]); cs.append(c); us.append(uv(i, j))
        return key[k]
    for i in range(len(P) - 1):
        for j in range(n if closed else n - 1): c = tuple(cell(i, j)); fs.append((at(i, j, c), at(i, j + 1, c), at(i + 1, j + 1, c), at(i + 1, j, c)))
    o = len(p.v); p.put(vs, fs, 'm', True, us); p.col[o:] = cs


def painted(p, vs, fs, cs, uv=None):
    """malla con un color por vertice"""
    o = len(p.v); p.put(vs, fs, 'm', True, uv); p.col[o:] = cs


def taper(p, pts, rs, seg=12, wr=0, caps=True):
    """tubo; wr arruga la tela a lo largo"""
    pts = [Vector(q) for q in pts]; L = len(pts); vs = []; us = []; u = None; s = 0; R = sum(rs) / L; m = seg + 1; ph = pts[0].x * 31 + pts[0].y * 17
    for i, q in enumerate(pts):
        d = (pts[min(i + 1, L - 1)] - pts[max(i - 1, 0)]).normalized(); s += (q - pts[i - 1]).length if i else 0
        u = (u - d * u.dot(d)).normalized() if u else d.cross(Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((1, 0, 0))).normalized(); w = d.cross(u)
        for k in range(m):
            a = (k % seg) / seg * 2 * PI; g = 1 + wr * (abs(math.sin(s * 34 + 1.4 * math.sin(a + ph) + ph)) ** .7 - .6) * (.6 + .4 * math.sin(a * 2 + ph + s * 9)) if wr else 1
            vs.append(q + (u * math.cos(a) + w * math.sin(a)) * rs[i] * g); us.append((k / seg * 2 * PI * R + (ph % 1), s))
    p.put(vs, [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(L - 1) for k in range(seg)] + ([tuple(reversed(range(seg))), tuple(range((L - 1) * m, L * m - 1))] if caps else []), 'm', True, us)


def limb(p, tint, pts, rs, seg=12, k=4, wr=0):
    """tubo suave de puntas redondas"""
    p.tint = tint; c = spline(pts, k); rr = [v.x for v in spline([(r, 0, 0) for r in rs], k)]; d0, d1 = (c[0] - c[1]).normalized(), (c[-1] - c[-2]).normalized(); cap = [(.95, .31), (.75, .66), (.40, .92)] if seg > 6 else [(.6, .8)]
    taper(p, [c[0] + d0 * rr[0] * b for a, b in reversed(cap)] + c + [c[-1] + d1 * rr[-1] * b for a, b in cap], [rr[0] * a for a, b in reversed(cap)] + rr + [rr[-1] * a for a, b in cap], seg, wr)


def lock(p, tint, pts, r, seg=5, k=2):
    """mechon: arranca fino, engorda y termina en punta"""
    p.tint = tint; c = spline(pts, k); L = len(c) - 1; taper(p, c, [r * (.55 + 1.6 * t * (1 - t)) * (1 - t ** 3) + .0012 for t in (i / L for i in range(L + 1))], min(seg, 5), 0, False)


def blob(p, tint, c, r, seg=18, rot=(0, 0, 0), f=None):
    """elipsoide; f(direccion) devuelve un factor de radio"""
    p.tint = tint; R = Euler(rot).to_matrix(); r = r if isinstance(r, tuple) else (r,) * 3; rows = seg // 2; vs = []; us = []; q = (r[0] + r[1]) / 2; m = seg + 1
    for j in range(rows + 1):
        e = -PI / 2 + PI * j / rows
        for i in range(m):
            a = (i % seg) / seg * 2 * PI; ce = 0. if j in (0, rows) else math.cos(e); d = Vector((math.cos(a) * ce, math.sin(a) * ce, math.sin(e)))
            vs.append(Vector(c) + R @ Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * (f(d) if f else 1)); us.append((i / seg * 2 * PI * q, (e + 2) * r[2]))
    p.put(vs, [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(rows) for i in range(seg)], 'm', True, us)


def circle(c, rx, ry, k=30): return [Vector(c) + Vector((rx * math.cos(a), ry * math.sin(a), 0)) for a in (i / k * 2 * PI for i in range(k))]


def loop(p, tint, pts, r, seg=8, twist=0):
    """tubo cerrado; twist lo hace cordon trenzado"""
    p.tint = tint; pts = [Vector(q) for q in pts]; L = len(pts); c = sum(pts, Vector()) / L; vs = []; us = []; s = 0; m = seg + 1
    for i in range(L + 1):
        q = pts[i % L]; s += (q - pts[i - 1]).length if i else 0; d = (pts[(i + 1) % L] - pts[i % L - 1]).normalized(); u = q - c; u = (u - d * u.dot(d)).normalized(); w = d.cross(u)
        for k in range(m): a = (k % seg) / seg * 2 * PI; g = 1 + (.20 * abs(math.sin(a * 1.0 + (i % L) / L * PI * twist)) if twist else 0); vs.append(q + (u * math.cos(a) + w * math.sin(a)) * r * g); us.append((k / seg * 2 * PI * r, s))
    p.put(vs, [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(L) for k in range(seg)], 'm', True, us)


def folds(a, t, n=9, g=0.):
    """pliegues de una tela que cuelga: lomos anchos y valles angostos que se abren hacia abajo"""
    x = a * n + 1.3 * math.sin(a * 2 + g) + .7 * math.sin(a * 3 + t * 1.6 + g * 2); y = a * (2 * n + 1) + 1.1 * math.sin(a + g + t * 2.2)
    return (abs(math.cos(x / 2 if n % 2 == 0 else x)) ** .75 - .62) * smooth(.02, .75, t) + .30 * (abs(math.cos(y)) - .6) * smooth(.30, 1, t)


def cloth(p, prof, tint, seg=84, k=6, deep=.13, n=8, g=0.):
    """tela de revolucion, de abajo hacia arriba: prof = [(z, rx, ry, corrimiento en x)]; tint(angulo, t) con t=1 en el ruedo"""
    pr = spline([(q[1], q[2], q[0]) for q in prof], k); bx = spline([(q[3], 0, 0) for q in prof], k); L = len(pr) - 1; P = []; H = prof[-1][0] - prof[0][0]
    for j, v in enumerate(pr):
        t = 1 - (v.z - prof[0][0]) / H; row = []
        for i in range(seg): a = i / seg * 2 * PI; w = 1 + deep * folds(a, t, n, g); row.append(Vector((bx[j].x + v.x * w * math.cos(a), v.y * w * math.sin(a), v.z + .012 * math.sin(a * 5 + g) * smooth(.8, 1, t) * (prof[0][0] < -.01))))
        P.append(row)
    ts = [1 - (v.z - prof[0][0]) / H for v in pr]; sheet(p, P, lambda i, j: tint((j + .5) / seg * 2 * PI, (ts[i] + ts[i + 1]) / 2), lambda i, j: (j / seg * 1.6, pr[i].z + 1), True)
    m = len(p.v); p.tint = tint(PI, .0); p.put(P[-1], [tuple(range(seg))], 'm', True)


def drape(p, N_, K, at, tint, lining):
    """pano abierto con forro: at(i/K, j/N) punto, tint(t, u) color"""
    P = [[Vector(at(i / K, j / N_)) for j in range(N_ + 1)] for i in range(K + 1)]; W = sum((a - b).length for a, b in zip(P[K // 2], P[K // 2][1:])); H = sum((P[i + 1][N_ // 2] - P[i][N_ // 2]).length for i in range(K)); uv = lambda i, j: (j / N_ * W, i / K * H)
    sheet(p, P, lambda i, j: tint((i + .5) / K, (j + .5) / N_), uv); c = [sum(r, Vector()) / (N_ + 1) for r in P]
    def back(i, j):                                                      # el forro va pegado por dentro, siguiendo la normal de la tela
        v = P[i][j]
        if j in (0, N_) or i == K: return v
        n = (P[i][j + 1] - P[i][j - 1]).cross(P[min(i + 1, K)][j] - P[max(i - 1, 0)][j]).normalized(); return v + n * (.006 if n.dot(c[i] - v) > 0 else -.006)
    sheet(p, [[back(i, j) for j in range(N_ + 1)] for i in range(K + 1)], lambda i, j: lining, uv)


def fuse(chains, vox, tris, smooth_=5):
    """une cadenas de bolas [(punto, radio), ...] en una sola piel"""
    bm = bmesh.new()
    for pts in chains:
        for (a, ra), (b, rb) in zip(pts, pts[1:]):
            a, b = Vector(a), Vector(b); k = max(1, int((b - a).length / (min(ra, rb) * .40)))
            for i in range(k + 1): bmesh.ops.create_icosphere(bm, subdivisions=2, radius=lerp(ra, rb, i / k), matrix=Matrix.Translation(a.lerp(b, i / k)))
    me = bpy.data.meshes.new('f'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('f', me); bpy.context.scene.collection.objects.link(o)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox; s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = smooth_
    ev = lambda: o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    n = sum(len(f.vertices) - 2 for f in ev().polygons); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / max(1, n)); me = ev()
    out = [tuple(v.co) for v in me.vertices], [tuple(f.vertices) for f in me.polygons]; bpy.data.objects.remove(o); return out


def eye(p, c, r, look, tall=1.2, lash=None, lid=None):
    """ojo: blanco, iris, pupila y brillo; con parpado si se le da la piel"""
    c, d = Vector(c), Vector(look).normalized(); up = Vector((0, 0, 1)); s = d.cross(up).normalized(); a = (0, 0, math.atan2(d.y, d.x)); g = lambda q: of(q, BRILLO)
    blob(p, g((.80, .78, .74)), c, (r * .75, r, r * tall), 20, a); blob(p, g((.16, .070, .025)), c + d * r * .36, (r * .50, r * .70, r * .84), 18, a); blob(p, g((.012, .008, .006)), c + d * r * .50, (r * .42, r * .46, r * .58), 16, a); blob(p, g((.95, .95, .95)), c + d * r * .88 + up * r * .32 + s * r * .22, r * .15, 8)
    if lid: blob(p, mul(lid, .90), c + up * r * .60 - d * r * .08, (r * .90, r * 1.14, r * .88), 20, a); blob(p, mul(lid, .94), c - up * r * .80 - d * r * .12, (r * .80, r * 1.06, r * .62), 16, a)
    if lash:
        for k in range(-3, 4): b = c + d * r * (.92 - .05 * k * k) + s * r * .30 * k + up * r * (.50 - .035 * k * k); lock(p, lash, [b, b + d * r * .30 + up * r * .10 + s * k * r * .05, b + d * r * .46 + up * r * .34 + s * k * r * .10], r * .10, 4, 2)


def done(p, name, rays=32, ao=.72, reach=.8, floor=True):
    """orienta las caras, hornea la sombra de contacto por vertice y deja el objeto listo para exportar"""
    ids = {}; un = []; mp = []
    for v in p.v:
        k = tuple(round(x, 6) for x in v)
        if k not in ids: ids[k] = len(un); un.append(Vector(v))
        mp.append(ids[k])
    bm = bmesh.new(); bv = [bm.verts.new(v) for v in un]; faces = [None] * len(p.f); back = {}
    for i, f in enumerate(p.f):
        q = [j for n, j in enumerate(k for k in (mp[x] for x in f))]; q = [j for n, j in enumerate(q) if j != q[n - 1]]
        if len(set(q)) < 3 or len(set(q)) != len(q): continue
        try: b = bm.faces.new([bv[j] for j in q])
        except ValueError: continue
        b.normal_update(); faces[i] = (b, b.normal.copy(), q)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); F = []; UF = []; ns = [Vector() for _ in un]
    for f, r in zip(p.f, faces):
        if not r: continue
        b, n0, q = r; b.normal_update(); flip = b.normal.dot(n0) < 0; g = [k for i, k in enumerate(f) if mp[k] != mp[f[i - 1]]]; F.append(tuple(reversed(g)) if flip else tuple(g)); UF.append(tuple(reversed(q)) if flip else tuple(q)); a = b.normal * b.calc_area()
        for j in q: ns[j] += a
    bm.free(); bvh = BVHTree.FromPolygons(un, UF); rg = random.Random(3); ds = [Vector((rg.gauss(0, 1), rg.gauss(0, 1), rg.gauss(0, 1))).normalized() for _ in range(rays)]; occ = np.zeros(len(un))
    for i, (v, n) in enumerate(zip(un, ns)):
        if n.length_squared < 1e-20: continue
        n = n.normalized(); s = 0; w = 1e-6; q = v + n * .008
        for d in ds:
            k = d.dot(n)
            if k < 0: d = -d; k = -k
            w += k; h = bvh.ray_cast(q, d, reach)
            if h[0] is not None: s += k * (1 - h[3] / reach) ** .6
            elif floor and d.z < 0 and q.z / -d.z < reach: s += k * .45
        occ[i] = s / w
    c = np.array([(*k[:3], 1) for k in p.col], np.float32); c[:, :3] = np.clip(c[:, :3] * (1 - ao * occ[mp])[:, None], 0, 1) ** (1 / 2.2)      # se guarda en valores de pantalla, que gastan mejor los 8 bits
    me = bpy.data.meshes.new(name); me.from_pydata(p.v, [], F); at = me.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', c.ravel())
    li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); uv = np.array(p.uv, np.float32); mt = np.array([(k[3] / 16, k[4]) if len(k) > 3 else (0, 0) for k in p.col], np.float32)
    for nm, d in (('uv', uv), ('mat', mt)): d = d[li]; d[:, 1] = 1 - d[:, 1]; me.uv_layers.new(name=nm).data.foreach_set('uv', d.ravel())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); OUT.append(o); print(name, len(p.v), flush=True); return o
