# El lugar: capas de selva horneadas (de frente, con transparencia) y las plantas sueltas del primer plano. Todo sale de los escaneos de Poly Haven (CC0) en ref/dinos/ph.
# Uso: blender -b --factory-startup -P tools/dinos/selva.py -- [capas] [plantas]
import bpy, sys, os, math, random
from mathutils import Vector, Matrix
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..')); PH = os.path.join(RAIZ, 'ref', 'dinos', 'ph'); TMP = os.path.join(RAIZ, 'ref', 'dinos', 'capas'); SAL = os.path.join(RAIZ, 'mundos', 'dinos'); os.makedirs(TMP, exist_ok=True)
que = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['capas', 'plantas']
def limpiar(): bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
def variantes(a):
    b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(PH, a, a + '.gltf')); bpy.context.view_layer.update(); L = []
    for o in [o for o in bpy.data.objects if o not in b]:
        if o.type == 'MESH':
            o.data.transform(o.matrix_world); v = [q.co.copy() for q in list(o.data.vertices)[::max(1, len(o.data.vertices) // 4000)]]; c = Vector(((min(q.x for q in v) + max(q.x for q in v)) / 2, (min(q.y for q in v) + max(q.y for q in v)) / 2, min(q.z for q in v))); o.data.transform(Matrix.Translation(-c)); L.append((o.data, max(q.z for q in v) - c.z))
        bpy.data.objects.remove(o)
    return L
def capas():
    s = limpiar(); C = s.collection; V = {a: variantes(a) for a in ('fern_02', 'pachira_aquatica_01', 'shrub_02', 'shrub_04', 'island_tree_01', 'island_tree_02', 'nettle_plant', 'calathea_orbifolia_01')}
    def pon(col, a, x, y, h, z=0): d, hh = random.choice(V[a]); o = bpy.data.objects.new(a, d); o.scale = (h / hh,) * 3; o.location = (x, y, z); o.rotation_euler = (random.uniform(-.06, .06), random.uniform(-.06, .06), random.uniform(0, 6.28)); col.objects.link(o)
    def nueva(n, sem): random.seed(sem); c = bpy.data.collections.new(n); C.children.link(c); return c
    U = random.uniform; W = 21.5; L = {}
    c = nueva('a', 3); [pon(c, random.choice(('shrub_04', 'shrub_02', 'nettle_plant', 'fern_02', 'calathea_orbifolia_01')), U(-W, W), U(9.2, 11), U(.6, 1.7)) for _ in range(230)]; [pon(c, 'pachira_aquatica_01', U(-W, W), U(9.6, 11.2), U(1.6, 4.2)) for _ in range(46)]; L['a'] = (c, 5, 3072)
    c = nueva('b', 5); [pon(c, 'pachira_aquatica_01', U(-W, W), U(11.5, 14), U(3, 6.2)) for _ in range(90)]; [pon(c, 'shrub_02', U(-W, W), U(11.5, 13), U(1.2, 2.6)) for _ in range(90)]; [pon(c, random.choice(('island_tree_01', 'island_tree_02')), x + U(-1.5, 1.5), U(13, 14.5), U(7, 10.5)) for x in range(-20, 21, 6)]; L['b'] = (c, 12, 2560)
    c = nueva('c', 11); [pon(c, random.choice(('island_tree_01', 'island_tree_02')), x + U(-1.5, 1.5), U(17, 21), U(11, 17)) for x in range(-21, 22, 5)]; [pon(c, 'pachira_aquatica_01', U(-W, W), U(16, 18), U(4, 7)) for _ in range(50)]; L['c'] = (c, 18, 2048)
    luces = nueva('lamparas', 1)
    for x in range(-30, 31, 6): l = bpy.data.lights.new('l', 'POINT'); l.energy = 260; l.shadow_soft_size = .15; o = bpy.data.objects.new('l', l); o.location = (x, 8, 4.3); luces.objects.link(o)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; sol = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); C.objects.link(sol); sol.data.angle = .02; sol.data.color = (1, .95, .87); sol.rotation_euler = (math.radians(46), 0, math.radians(-34))
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); C.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 40; cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.clip_end = 100
    s.render.engine = 'CYCLES'; s.cycles.samples = 48; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 24; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; s.cycles.device = 'GPU'
    s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'; s.view_settings.view_transform = 'Standard'
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 14, 0)); suelo = bpy.context.object; g = bpy.data.materials.new('s'); g.use_nodes = True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.09, .08, .05, 1); suelo.data.materials.append(g); suelo.visible_camera = False
    for n, (c, alto, R) in L.items():
        for m, (k, _, _) in L.items(): k.hide_render = m != n
        cam.location = (0, -20, alto / 2); s.render.resolution_x = R; s.render.resolution_y = round(R * alto / 40 / 2) * 2
        luces.hide_render = True; sol.data.energy = 3.4; bg.inputs[0].default_value = (.55, .68, .85, 1); bg.inputs[1].default_value = .75; s.render.filepath = os.path.join(TMP, f'{n}-dia.png'); bpy.ops.render.render(write_still=True)
        luces.hide_render = False; sol.data.energy = 0; bg.inputs[1].default_value = 0; s.render.filepath = os.path.join(TMP, f'{n}-lampara.png'); bpy.ops.render.render(write_still=True); print('CAPA', n)
def plantas():
    s = limpiar(); QUE = {'helecho0': ('fern_02', 0, 620, 768), 'helecho1': ('fern_02', 3, 620, 768), 'hoja0': ('calathea_orbifolia_01', 3, 1000, 768), 'hoja1': ('calathea_orbifolia_01', 1, 1500, 768), 'pasto0': ('grass_medium_02', 0, 420, 512), 'pasto1': ('grass_medium_02', 2, 520, 512), 'ancha': ('pachira_aquatica_01', 2, 2600, 768), 'piedra0': ('rock_moss_set_01', 2, 700, 768), 'piedra1': ('rock_moss_set_01', 5, 700, 768), 'tronco': ('dead_tree_trunk_02', 0, 3600, 1024)}; hecho = {}
    for n, (a, k, t, R) in QUE.items():
        if a not in hecho: hecho[a] = variantes(a)
        d, h = hecho[a][k]; o = bpy.data.objects.new(n, d.copy()); o.data.name = n; s.collection.objects.link(o); o.data.transform(Matrix.Scale(1 / h, 4)); f = sum(len(p.vertices) - 2 for p in o.data.polygons)
        if f > t: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = t / f; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='d')
        while len(o.data.uv_layers) > 1: o.data.uv_layers.remove(o.data.uv_layers[-1])
        for q in list(o.data.color_attributes): o.data.color_attributes.remove(q)
        for m in o.data.materials:      # solo la imagen de color; el resto lo pone la luz del mundo
            nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED')
            for q in ('Normal', 'Roughness', 'Metallic', 'Emission Color', 'IOR'): [nt.links.remove(l) for l in list(b.inputs[q].links)]
            for x in nt.nodes:
                if x.type == 'TEX_IMAGE' and x.image and max(x.image.size) > R: x.image.scale(R, R)
            print('MAT', n, m.name, bool(b.inputs['Base Color'].links), bool(b.inputs['Alpha'].links), len(o.data.polygons))
    bpy.ops.object.select_all(action='SELECT'); f = os.path.join(SAL, 'plantas.glb')
    bpy.ops.export_scene.gltf(filepath=f, use_selection=True, export_image_format='WEBP', export_image_quality=70, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=11, export_draco_normal_quantization=8, export_draco_texcoord_quantization=11, export_animations=False); print('PLANTAS', os.path.getsize(f))
for q in que: globals()[q]()
