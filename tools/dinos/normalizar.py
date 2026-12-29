# Lleva cada modelo descargado a la misma forma: una sola malla, en metros, mirando a -y y apoyada en z=0. Guarda ref/dinos/listos/<nombre>.blend y una lamina con cuadricula para ubicar articulaciones.
# Uso: blender -b --factory-startup -P tools/dinos/normalizar.py -- [nombres]
import bpy, sys, os, math
from mathutils import Matrix, Vector
RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); REF = os.path.join(RAIZ, 'ref', 'dinos')
# nombre: archivo, largo en metros, giro para que mire a -y
LISTA = {'trex': ('ta', 12, 0), 'triceratops': ('05', 8.2, 0), 'stegosaurus': ('02', 7.5, 0), 'cuellolargo': ('10', 17, 0), 'pachy': ('23', 4.6, 0), 'troodon': ('06', 2.4, 0), 'dilophosaurus': ('01', 6.8, 180)}
pedido = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for n in pedido or LISTA:
    arch, largo, giro = LISTA[n]; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=os.path.join(REF, 'glb', arch + '.glb'))

    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); mal = []
    for o in list(s.objects):
        if o.type != 'MESH' or o.name.startswith('Icosphere') or len(o.data.polygons) < 3: continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world); mal.append(bpy.data.objects.new('p', me))
    for o in list(s.objects): bpy.data.objects.remove(o)
    for o in mal: s.collection.objects.link(o); o.select_set(True); [setattr(u, 'name', 'UVMap') for u in o.data.uv_layers[:1]]
    bpy.context.view_layer.objects.active = mal[0]; bpy.ops.object.join() if len(mal) > 1 else None; o = bpy.context.object; o.name = o.data.name = n
    o.data.transform(Matrix.Rotation(math.radians(giro), 4, 'Z')); lo = Vector([min(v.co[k] for v in o.data.vertices) for k in range(3)]); hi = Vector([max(v.co[k] for v in o.data.vertices) for k in range(3)]); f = largo / (hi.y - lo.y)
    o.data.transform(Matrix.Scale(f, 4) @ Matrix.Translation(-Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)))); z = (hi - lo) * f
    print('LISTO', n, [round(q, 2) for q in z], len(o.data.polygons), [(m.name if m else None) for m in o.data.materials], len(o.data.uv_layers))
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(REF, 'listos', n + '.blend'), compress=True)
    # lamina: costado y arriba, con cuadricula
    paso = .1 if largo < 3 else .25 if largo < 6 else .5; g = bpy.data.materials.new('g'); g.use_nodes = True; t = g.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, .1, .1, 1); t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    w = largo / 1400
    def linea(a, b, k):
        c = bpy.data.curves.new('l', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = w * (1.6 if k else .55); p = c.splines.new('POLY'); p.points.add(1); p.points[0].co = (*a, 1); p.points[1].co = (*b, 1); c.materials.append(g); s.collection.objects.link(bpy.data.objects.new('l', c))
    def num(tx, p, r):
        c = bpy.data.curves.new('n', 'FONT'); c.body = tx; c.size = largo / 55; c.materials.append(g); q = bpy.data.objects.new('n', c); q.location = p; q.rotation_euler = r; s.collection.objects.link(q)
    X = z.x / 2 + .3; ny = int(largo / 2 / paso) + 1; nz = int(z.z / paso) + 1; T = z.z + .3; nx = int(z.x / 2 / paso) + 1; lado = (math.pi / 2, 0, math.pi / 2)
    for i in range(-ny, ny + 1): linea((X, i * paso, 0), (X, i * paso, nz * paso), i % 2 == 0); linea((-nx * paso, i * paso, T), (nx * paso, i * paso, T), i % 2 == 0); num(f'{i * paso:g}', (X, i * paso, -largo / 45), lado) if i % 2 == 0 else None
    for i in range(nz + 1): linea((X, -ny * paso, i * paso), (X, ny * paso, i * paso), i % 2 == 0); num(f'{i * paso:g}', (X, -ny * paso - largo / 40, i * paso), lado)
    for i in range(-nx, nx + 1): linea((i * paso, -ny * paso, T), (i * paso, ny * paso, T), i % 2 == 0)
    wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
    l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); l.data.energy = 2; l.rotation_euler = (0, .8, .3); s.collection.objects.link(l)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'; c.data.ortho_scale = largo * 1.1; c.data.clip_end = 500; s.render.engine = 'BLENDER_EEVEE_NEXT'; s.eevee.taa_render_samples = 16
    s.render.resolution_x = 1500
    for v, loc, rot, h in (('lado', (60, 0, z.z / 2), lado, z.z), ('arriba', (0, 0, 60), (0, 0, math.pi / 2), z.x)): c.location = loc; c.rotation_euler = rot; s.render.resolution_y = int(1500 * (h + largo * .1) / (largo * 1.1)); s.render.filepath = os.path.join(REF, 'listos', f'{n}-{v}.png'); bpy.ops.render.render(write_still=True)
