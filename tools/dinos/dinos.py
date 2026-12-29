# De la malla pesada al dinosaurio del telefono: malla liviana, color y relieve horneados en dos texturas, y esqueleto. Escribe mundos/dinos/<nombre>.glb
# Uso: blender -b --factory-startup -P tools/dinos/dinos.py -- [pesos] [nombres]      (pesos: rehace solo como se mueve la piel, sin hornear)
import bpy, sys, os, math
from mathutils import Vector
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); from esqueletos import E
RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..')); REF = os.path.join(RAIZ, 'ref', 'dinos', 'listos'); SAL = os.path.join(RAIZ, 'mundos', 'dinos'); os.makedirs(SAL, exist_ok=True)
TINTE = {'trex': (.42, .33, .23), 'triceratops': (1.05, .95, .82), 'stegosaurus': (1.25, 1.1, .85), 'cuellolargo': (1.15, 1.1, 1.), 'troodon': (.95, .92, .85), 'dilophosaurus': (.9, .95, .85), 'pachy': (.85, .8, .74)}
MANCHA = {'trex': ((.24, .21, .17), (.55, 1.7, .5), .95), 'triceratops': ((.58, .53, .47), (.55, .8, .5), .8), 'stegosaurus': ((.45, .42, .34), (1.4, 2.2, 1.2), .8)}      # color, tamano del dibujo y fuerza del camuflaje del lomo
ESCAMA = {'trex': 13, 'triceratops': 15, 'stegosaurus': 20, 'cuellolargo': 9, 'dilophosaurus': 30}      # escamas por metro, donde el modelo no las trae
CERCA = {'trex': .0004, 'pachy': .0015, 'cuellolargo': .0015}      # desde donde se hornea, sobre el largo: mas que el error de la malla liviana y nada mas, porque desde lejos el muslo copia la piel de la panza que lo toca
def solo(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def dentadura(m): return bool(m) and any(k in m.name.lower() for k in ('teeth', 'dient', 'garra', 'eye'))
def piel(n, o, alto):
    for sl in o.material_slots:
        m = sl.material
        if not m or not m.use_nodes: continue
        t = m.node_tree; b = next((x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'), None)
        if not b: b = t.nodes.new('ShaderNodeBsdfPrincipled')
        k = b.inputs['Base Color']; src = k.links[0].from_socket if k.links else None
        if not src:      # modelos con el material viejo de sketchfab: toma la imagen de color
            im = [x for x in t.nodes if x.type == 'TEX_IMAGE']; src = im[0].outputs[0] if im else None
        nor = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None
        if not src: r = t.nodes.new('ShaderNodeRGB'); r.outputs[0].default_value = k.default_value; src = r.outputs[0]
        if not dentadura(m):
            g = t.nodes.new('ShaderNodeMixRGB'); g.blend_type = 'MULTIPLY'; g.inputs[0].default_value = 1; g.inputs[2].default_value = (*TINTE[n], 1); t.links.new(src, g.inputs[1]); col = g.outputs[0]; tc = t.nodes.new('ShaderNodeTexCoord')
            if n in MANCHA:
                c, esc, fu = MANCHA[n]; mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = esc; no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1; no.inputs['Detail'].default_value = 7; no.inputs['Roughness'].default_value = .62; ra = t.nodes.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position = .40; ra.color_ramp.elements[1].position = .58; ra.color_ramp.elements[0].color = (*c, 1); ra.color_ramp.elements[1].color = (1, .95, .85, 1)
                se = t.nodes.new('ShaderNodeSeparateXYZ'); mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .30 * alto; mr.inputs[2].default_value = .62 * alto; mr.inputs[3].default_value = .15; mr.inputs[4].default_value = fu; g2 = t.nodes.new('ShaderNodeMixRGB'); g2.blend_type = 'MULTIPLY'
                for a, z in ((tc.outputs['Object'], mp.inputs[0]), (mp.outputs[0], no.inputs[0]), (no.outputs[0], ra.inputs[0]), (tc.outputs['Object'], se.inputs[0]), (se.outputs[2], mr.inputs[0]), (mr.outputs[0], g2.inputs[0]), (col, g2.inputs[1]), (ra.outputs[0], g2.inputs[2])): t.links.new(a, z)
                col = g2.outputs[0]
            src = col
            if n in ESCAMA:
                vo = t.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = ESCAMA[n]; pw = t.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6; bu = t.nodes.new('ShaderNodeBump'); bu.invert = True; bu.inputs['Strength'].default_value = .6; bu.inputs['Distance'].default_value = .16 / ESCAMA[n]
                t.links.new(tc.outputs['Object'], vo.inputs['Vector']); t.links.new(vo.outputs[0], pw.inputs[0]); t.links.new(pw.outputs[0], bu.inputs['Height']); nor and t.links.new(nor, bu.inputs['Normal']); nor = bu.outputs[0]
        # para hornear: el color como emision
        em = t.nodes.new('ShaderNodeEmission'); em.name = 'COLOR'; t.links.new(src, em.inputs[0]); d = t.nodes.new('ShaderNodeBsdfDiffuse'); d.name = 'RELIEVE'; nor and t.links.new(nor, d.inputs['Normal'])
def salida(o, cual):
    for sl in o.material_slots:
        if sl.material and sl.material.use_nodes: t = sl.material.node_tree; out = next(x for x in t.nodes if x.type == 'OUTPUT_MATERIAL' and x.is_active_output); t.links.new(t.nodes[cual].outputs[0], out.inputs[0])
def reducir(o, n):
    k = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if k > n: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / k; m.use_collapse_triangulate = True; solo(o); bpy.ops.object.modifier_apply(modifier='d')
def tapada(lo, px, largo):
    """La piel que en la pose original queda apretada contra otra parte (el muslo contra la panza) copia los pesos de esa otra parte y se rasga al caminar: se los pide a sus vecinas de la misma piel."""
    import numpy as np; from mathutils.bvhtree import BVHTree
    me = lo.data; N = len(me.vertices); G = len(lo.vertex_groups); W = np.zeros((N, G)); nom = [g.name for g in lo.vertex_groups]; bv = BVHTree.FromPolygons([v.co for v in px.data.vertices], [q.vertices[:] for q in px.data.polygons]); mal = np.zeros(N, bool)
    for v in me.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
        q, no, _, d = bv.find_nearest(v.co); mal[v.index] = d > largo * .003 or no.dot(v.normal) < .1
    W /= np.maximum(W.sum(1, keepdims=True), 1e-6); boca = W[:, [i for i, x in enumerate(nom) if x in ('cabeza', 'mandibula')]].sum(1) > .3; mal &= ~boca; ar = np.array([e.vertices[:] for e in me.edges]); a, b = np.concatenate([ar, ar[:, ::-1]]).T
    for _ in range(2): m2 = mal.copy(); m2[a[mal[b]]] = True; mal = m2 & ~boca      # un anillo de margen: el pliegue tambien esta mezclado
    vec = np.maximum(np.bincount(a, minlength=N), 1)[:, None]; X = W.copy()
    ok = ~mal; toca = ok.copy()      # las partes sueltas que quedaron enteras tapadas no tienen a quien pedirle: se dejan
    for _ in range(400):
        t2 = toca.copy(); t2[a[toca[b]]] = True
        if (t2 == toca).all(): break
        toca = t2
    mal &= toca
    cual = np.nonzero(mal)[0]; k = mal[a]; o = np.argsort(a[k], kind='stable'); b2 = b[k][o]; ini = np.searchsorted(a[k][o], cual)
    if len(cual):
        for _ in range(3000): X[cual] = np.add.reduceat(X[b2], ini, axis=0) / vec[cual]
    for i in np.nonzero(mal)[0]:
        for g in range(G): lo.vertex_groups[g].add([int(i)], float(X[i, g]), 'REPLACE') if X[i, g] > .003 else lo.vertex_groups[g].remove([int(i)])
    print('TAPADA', int(mal.sum()), 'de', N)
def procesar(n):
    D = E[n]; bpy.ops.wm.open_mainfile(filepath=os.path.join(REF, n + '.blend')); s = bpy.context.scene; s.tool_settings.mesh_select_mode = (False, False, True); hi = bpy.data.objects[n]; alto = max(v.co.z for v in hi.data.vertices); largo = max(v.co.y for v in hi.data.vertices) * 2
    solo(hi); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=largo * 1e-5); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth()
    fuera = [i for i, sl in enumerate(hi.material_slots) if sl.material and any(k in sl.material.name.lower() for k in ('eyeclear', 'cornea'))]
    if fuera:
        for p in hi.data.polygons: p.select = p.material_index in fuera
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT'); [setattr(p, 'select', p.material_index in fuera) for p in hi.data.polygons]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT')
    # malla liviana: el cuerpo y los dientes por separado
    lo = hi.copy(); lo.data = hi.data.copy(); s.collection.objects.link(lo); lo.name = 'liviana'; den = {i for i, sl in enumerate(lo.material_slots) if dentadura(sl.material)}; otro = None
    if 'dientes' in D:
        solo(lo); [setattr(p, 'select', p.material_index in den) for p in lo.data.polygons]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT'); otro = [o for o in bpy.context.selected_objects if o != lo][0]; reducir(otro, D['dientes'])
    reducir(lo, D['tris'] - D.get('dientes', 0))
    if otro: bpy.ops.object.select_all(action='DESELECT'); otro.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo; bpy.ops.object.join()
    solo(lo); bpy.ops.object.shade_smooth(); lo.data.materials.clear(); m = bpy.data.materials.new('piel'); m.use_nodes = True; lo.data.materials.append(m)
    while lo.data.uv_layers: lo.data.uv_layers.remove(lo.data.uv_layers[0])
    lo.data.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0015, area_weight=.6); bpy.ops.object.mode_set(mode='OBJECT')
    # horneado
    piel(n, hi, alto); R = D['tex']; t = m.node_tree; b = t.nodes['Principled BSDF']; s.render.engine = 'CYCLES'; s.cycles.samples = 8; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; s.cycles.device = 'GPU'
    for cual, tipo, esp in (('COLOR', 'EMIT', 'sRGB'), ('RELIEVE', 'NORMAL', 'Non-Color')):
        im = bpy.data.images.new(cual, R, R, float_buffer=False); im.colorspace_settings.name = esp; x = t.nodes.new('ShaderNodeTexImage'); x.image = im; t.nodes.active = x; salida(hi, cual); bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo
        bpy.ops.object.bake(type=tipo, use_selected_to_active=True, cage_extrusion=largo * CERCA.get(n, .0008), max_ray_distance=largo * CERCA.get(n, .0008) * 2.5, margin=8, normal_space='TANGENT')
        if cual == 'COLOR': t.links.new(x.outputs[0], b.inputs['Base Color'])
        else: nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(x.outputs[0], nm.inputs[1]); t.links.new(nm.outputs[0], b.inputs['Normal'])
        im.filepath_raw = os.path.join(REF, f'{n}-{cual.lower()}.png'); im.file_format = 'PNG'; im.save(); im.pack()
    b.inputs['Roughness'].default_value = .62
    # esqueleto
    vs = [v.co for v in lo.data.vertices]; r0 = largo * .035
    def punto(q, lado=0):
        if len(q) == 3: return Vector((q[2], q[0], q[1]))
        r = r0; near = []
        while len(near) < 6: near = [v.x for v in vs if abs(v.y - q[0]) < r and abs(v.z - q[1]) < r * .6 and (not lado or v.x * lado > MED * lado)]; r *= 1.3
        return Vector(((min(near) + max(near)) / 2, q[0], q[1]))
    # el plano medio, para saber cual pata es cual
    xs = [v.x for v in vs if abs(v.y - D['eje'][0][0]) < r0]; MED = D['eje'][0][2] if len(D['eje'][0]) == 3 else (min(xs) + max(xs)) / 2
    A = bpy.data.objects.new('esqueleto', bpy.data.armatures.new('esqueleto')); s.collection.objects.link(A); solo(A); bpy.ops.object.mode_set(mode='EDIT'); H = A.data.edit_bones
    def cadena(nombres, P, padre):
        for k, nom in enumerate(nombres): h = H.new(nom); h.head = P[k]; h.tail = P[k + 1]; h.parent = padre; padre = h
        f = H.new(nombres[-1] + '_fin'); f.head = P[-1]; f.tail = P[-1] + (P[-1] - P[-2]).normalized() * largo * .01; f.parent = padre; f.use_deform = False; return padre
    ej = [punto(q) for q in D['eje']]
    nom = ['cuerpo', 'pecho'] + [f'cuello{i}' for i in range(len(ej) - 4)] + ['cabeza']; cadena(nom, ej, None); co = [punto(q) for q in D['cola']]
    raiz = H.new('cadera'); raiz.head = ej[0]; raiz.tail = co[0]; raiz.parent = H['cuerpo']; cadena([f'cola{i}' for i in range(len(co) - 1)], co, raiz)
    if 'mandibula' in D: cadena(['mandibula'], [punto(q) for q in D['mandibula']], H['cabeza'])
    for l, P in D.get('brazos', {}).items(): cadena([f'brazo{l}{i}' for i in range(len(P) - 1)], [punto(q, 1 if l == 'L' else -1) for q in P], H['pecho'])
    for q, P in D['patas'].items():
        for l in ([q[1]] if len(q) == 2 else ['L', 'R']): cadena([f'pata{q[0]}{l}{i}' for i in range(len(P) - 1)], [punto(x, 1 if l == 'L' else -1) for x in P], H['pecho'] if q[0] == 'F' else raiz)
    bpy.ops.object.mode_set(mode='OBJECT')
    pesar(n, lo, hi, A, largo)
def pesar(n, lo, hi, A, largo):
    s = bpy.context.scene
    # pesos: se calculan sobre una version cerrada de la malla y se pasan a la liviana
    px = hi.copy(); px.data = hi.data.copy(); s.collection.objects.link(px); solo(px); px.data.remesh_voxel_size = largo * .0042; bpy.ops.object.voxel_remesh(); reducir(px, 60000); px.vertex_groups.clear()
    bpy.ops.object.select_all(action='DESELECT'); px.select_set(True); A.select_set(True); bpy.context.view_layer.objects.active = A; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    solo(px); bpy.ops.object.mode_set(mode='WEIGHT_PAINT'); bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=.5, repeat=6); bpy.ops.object.mode_set(mode='OBJECT')
    malos = sum(1 for v in px.data.vertices if not v.groups); lo.vertex_groups.clear(); [lo.vertex_groups.new(name=g.name) for g in px.vertex_groups]; dt = lo.modifiers.new('p', 'DATA_TRANSFER'); dt.object = px; dt.use_vert_data = True; dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'; solo(lo); bpy.ops.object.datalayout_transfer(modifier='p'); bpy.ops.object.modifier_apply(modifier='p')
    tapada(lo, px, largo)
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4); bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False); lo.parent = A; q = lo.modifiers.new('e', 'ARMATURE'); q.object = A
    bpy.data.objects.remove(px); bpy.data.objects.remove(hi); lo.name = lo.data.name = 'dino'; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(REF, n + '-liviano.blend'), compress=True)
    bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); A.select_set(True); f = os.path.join(SAL, n + '.glb')
    bpy.ops.export_scene.gltf(filepath=f, use_selection=True, export_image_format='WEBP', export_image_quality=80, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=13, export_draco_normal_quantization=9, export_draco_texcoord_quantization=12, export_animations=False, export_def_bones=False, export_rest_position_armature=True)
    print('DINO', n, len(lo.data.polygons), 'sin peso', malos, round(os.path.getsize(f) / 1e6, 2), 'MB')
def repesar(n):      # solo los pesos, sobre lo ya horneado
    bpy.ops.wm.open_mainfile(filepath=os.path.join(REF, n + '-liviano.blend'))
    with bpy.data.libraries.load(os.path.join(REF, n + '.blend')) as (de, a): a.objects = [n]
    hi = a.objects[0]; bpy.context.scene.collection.objects.link(hi); lo = bpy.data.objects['dino']; A = lo.parent; lo.parent = None; lo.modifiers.clear(); largo = max(v.co.y for v in hi.data.vertices) * 2
    solo(hi); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=largo * 1e-5); bpy.ops.object.mode_set(mode='OBJECT'); pesar(n, lo, hi, A, largo)
import traceback
PIDE = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for n in [x for x in PIDE if x != 'pesos'] or list(E):
    try: (repesar if 'pesos' in PIDE else procesar)(n)
    except Exception: print('FALLA', n); traceback.print_exc()
