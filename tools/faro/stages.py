# Etapas que corre build.py: preview, close, marker, bake, export. Comparte sus variables.
STATES = ('dia', 'tarde', 'noche')
def shoot(path, w_, h_, spp, fmt='PNG'):
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w_, h_, 100; sc.cycles.samples = spp
    sc.render.image_settings.file_format = fmt; sc.render.image_settings.color_depth = '16' if fmt == 'OPEN_EXR' else '8'; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
def grab(path):
    im = bpy.data.images.load(path); w_, h_ = im.size; a = np.empty(w_ * h_ * im.channels, np.float32); im.pixels.foreach_get(a); np.save(path.replace('.exr', '.npy'), a.reshape(h_, w_, im.channels)[::-1, :, :3])
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; J = lambda f: os.path.join(WORK, f)

if 'preview' in STAGES:
    for st, ex in zip(STATES, (0, 0, 2.2)): light(st); sc.view_settings.exposure = ex; shoot(J(f'preview_{st}.png'), 640, 800, 48)
    sc.view_settings.exposure = 0

if 'marker' in STAGES:
    # materia prima del grabado: luz de tarde sin cielo, normales, profundidad e indice de objeto
    light('tarde'); DM.hide_render = True; sea.hide_render = False; shoot(J('mk_luz.exr'), 1600, 2000, 128, 'OPEN_EXR'); grab(J('mk_luz.exr'))
    for i, o in enumerate((sea, T, RK, B, BO, V, CO)): o.pass_index = i + 1
    def over(name, make):
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); u = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], u.inputs[0]); make(t, e); bpy.context.view_layer.material_override = m
        old = BG.inputs[1].default_value; BG.inputs[1].default_value = 0; sc.cycles.use_denoising = False; shoot(J(f'mk_{name}.exr'), 1600, 2000, 16, 'OPEN_EXR'); grab(J(f'mk_{name}.exr')); bpy.context.view_layer.material_override = None; BG.inputs[1].default_value = old; sc.cycles.use_denoising = True
    def nrm(t, e): g = t.nodes.new('ShaderNodeNewGeometry'); k = t.nodes.new('ShaderNodeVectorMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = (.5,) * 3; k.inputs[2].default_value = (.5,) * 3; t.links.new(g.outputs['Normal'], k.inputs[0]); t.links.new(k.outputs[0], e.inputs[0])
    def ids(t, e): g = t.nodes.new('ShaderNodeObjectInfo'); t.links.new(g.outputs['Object Index'], e.inputs[0])
    def dep(t, e): g = t.nodes.new('ShaderNodeCameraData'); t.links.new(g.outputs['View Z Depth'], e.inputs[0])
    over('normal', nrm); over('id', ids); over('z', dep); DM.hide_render = False

if 'bake' in STAGES or 'export' in STAGES:
    # solo se despliega y exporta lo que se puede llegar a ver a traves del portal, directo o reflejado en el agua
    CORN = [Vector((x, 0, z)) for x in (-.5, .5) for z in (-PH / 2, PH / 2)]; CORN += [Vector((c.x, 0, 2 * SEA - c.z)) for c in CORN]
    seen = lambda f: f.calc_center_median().z > SEA - .035 and any(f.normal.dot(c - f.calc_center_median()) > 0 for c in CORN)
    def visible(o):
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); r = [seen(f) for f in bm.faces]; bm.free(); return r
    bpy.ops.object.select_all(action='DESELECT'); RK.select_set(True); B.select_set(True); bpy.context.view_layer.objects.active = B; bpy.ops.object.join(); PR = B; PR.name = 'props'
    VIS = {o.name: visible(o) for o in (T, PR, CO)}; VIS['boat'] = [True] * len(BO.data.polygons)
    for o in (PR, BO):
        if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
    bpy.ops.object.select_all(action='DESELECT'); PR.select_set(True); BO.select_set(True); bpy.context.view_layer.objects.active = PR
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
    for o in (PR, BO): o.data.polygons.foreach_set('select', VIS[o.name]); o.data.uv_layers[0].data.foreach_set('uv', np.zeros(len(o.data.loops) * 2, np.float32))
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.0012, area_weight=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')

if 'bake' in STAGES:
    RES = 2048; imgA, imgB = (bpy.data.images.new(k, RES, RES, float_buffer=True) for k in 'AB')
    for m in bpy.data.materials:
        if m.use_nodes and m.name not in ('sea', 'dome_sky', 'veg'): t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = imgA if m.name == 'rock' else imgB; m.node_tree.nodes.active = t; t.select = True
    bk = sc.render.bake; bk.use_pass_glossy = bk.use_pass_transmission = False; bk.margin = 5; sc.cycles.use_denoising = False; sc.render.use_bake_multires = False
    for st in STATES:
        light(st)
        for key, im, obs, spp in (('A', imgA, (T, CO), 320), ('B', imgB, (PR, BO), 320)):
            bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; sc.cycles.samples = spp
            bpy.ops.object.bake(type='COMBINED', use_clear=True, margin=5); a = np.empty(RES * RES * 4, np.float32); im.pixels.foreach_get(a); np.save(J(f'bake_{key}_{st}.npy'), a.reshape(RES, RES, 4)[::-1, :, :3]); print('BAKED', key, st, flush=True)
        at = V.data.color_attributes.new(f'b_{st}', 'FLOAT_COLOR', 'POINT'); V.data.color_attributes.active_color = at; bpy.ops.object.select_all(action='DESELECT'); V.select_set(True); bpy.context.view_layer.objects.active = V; sc.cycles.samples = 96
        bpy.ops.object.bake(type='COMBINED', target='VERTEX_COLORS'); a = np.empty(len(V.data.vertices) * 4, np.float32); at.data.foreach_get('color', a); np.save(J(f'bake_V_{st}.npy'), a.reshape(-1, 4)[:, :3]); print('BAKED veg', st, flush=True)
    # mapa de costa para la espuma: 1 = tierra a la altura del agua
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); trees = [BVHTree.FromObject(o, dg) for o in (T, PR)]; NS = 512; sh = np.zeros((NS, NS), np.uint8)
    for j in range(NS):
        for i in range(NS): o_ = Vector((lerp(-1.2, 1.2, (i + .5) / NS), lerp(-.1, 2.3, (j + .5) / NS), SEA + .002)); sh[j, i] = any(t.ray_cast(o_, Vector((0, 0, 1)), .06 if k else 9)[0] is not None for k, t in enumerate(trees))
    np.save(J('shore.npy'), sh)

if 'export' in STAGES:
    ACES = lambda x: np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1) ** (1 / 2.2)
    # vegetacion: un color por hoja y por luz
    EXPO = {'dia': .80, 'tarde': 1.0, 'noche': 3.5}; nv = len(V.data.vertices); faces = [tuple(p.vertices) for p in V.data.polygons]; tris = np.array([f for f in faces if len(f) == 3 and f[2] - f[0] == 2])
    for k in [a.name for a in V.data.attributes if a.name in ('tint',) or a.name.startswith('b_')]: V.data.attributes.remove(V.data.attributes[k])
    # una hoja = un indice en una paleta de 256 colores (3 filas: dia, tarde, noche); los troncos comparten un solo color
    cols = [ACES(np.load(J(f'bake_V_{st}.npy')) * EXPO[st]) for st in STATES]; leaf_c = np.concatenate([c[tris].mean(1) for c in cols], 1); stem = np.ones(nv, bool); stem[tris] = False
    rg = np.random.default_rng(0); cen = leaf_c[rg.choice(len(leaf_c), 255, replace=False)].copy(); near = lambda q: np.concatenate([((q[i:i + 4000, None] - cen[None]) ** 2).sum(-1).argmin(1) for i in range(0, len(q), 4000)])
    for _ in range(14):
        k = near(leaf_c)
        for i in range(255):
            if (k == i).any(): cen[i] = leaf_c[k == i].mean(0)
    k = near(leaf_c); pal = np.concatenate([cen, np.concatenate([c[stem].mean(0) for c in cols])[None]]); np.save(J('paleta.npy'), pal.reshape(256, 3, 3).transpose(1, 0, 2)); idx = np.full(nv, 255); idx[tris] = k[:, None]
    uvl = V.data.uv_layers.new(name='UVMap'); lv = np.empty(len(V.data.loops), np.int32); V.data.loops.foreach_get('vertex_index', lv); uvl.data.foreach_set('uv', np.stack([(idx[lv] + .5) / 256, np.full(len(lv), .5)], 1).astype(np.float32).ravel())
    for o in (T, PR, CO):
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f, v in zip(bm.faces, VIS[o.name]) if not v], context='FACES'); bm.to_mesh(o.data); bm.free()
    for o in (T, PR, CO, BO):
        for k in [a.name for a in o.data.attributes if a.name in ('tint', 'path')]: o.data.attributes.remove(o.data.attributes[k])
    for o in (T, PR, CO, BO, V, *G): o.data.materials.clear(); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.update()
    bpy.ops.object.select_all(action='DESELECT'); [o.hide_set(False) or o.select_set(True) for o in (T, PR, CO, BO, V, *G)]
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mundos', 'faro', 'faro.glb')
    bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_normals=False, export_materials='NONE', export_yup=True, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_active_vertex_color_when_no_material=True,
        export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=14, export_draco_texcoord_quantization=13, export_draco_color_quantization=8, export_draco_generic_quantization=8)
    print('EXPORT', os.path.getsize(out), {o.name: (len(o.data.vertices), sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in (T, PR, CO, BO, V, *G)})
    print('INFO', dict(SEA=SEA, TX=TX, TY=TY, lamp=TZ + TH + .010 + .028 + .033, BOAT=BOAT, flag=(.035, 1.255, ground(.035, 1.255) + .19), chim=house(-.095, .004, .085 + .070 + .065), TZ=TZ))
