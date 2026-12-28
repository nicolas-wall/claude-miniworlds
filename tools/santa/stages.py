# Etapas que corre build.py: preview, close, marker, bake, export. Comparte sus variables.
STATES = ('dia', 'tarde', 'noche'); EXPO = {'dia': .85, 'tarde': 1.0, 'noche': 3.5}; J = lambda f: os.path.join(WORK, f)
def shoot(path_, w_, h_, spp, fmt='PNG'):
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w_, h_, 100; sc.cycles.samples = spp
    sc.render.image_settings.file_format = fmt; sc.render.image_settings.color_depth = '16' if fmt == 'OPEN_EXR' else '8'; sc.render.filepath = path_; bpy.ops.render.render(write_still=True)
def grab(path_):
    im = bpy.data.images.load(path_); w_, h_ = im.size; a = np.empty(w_ * h_ * im.channels, np.float32); im.pixels.foreach_get(a); np.save(path_.replace('.exr', '.npy'), a.reshape(h_, w_, im.channels)[::-1, :, :3])
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'

if 'preview' in STAGES:
    for st in STATES: light(st); SKYIM.image = bpy.data.images.load(os.path.join(HERE, '..', '..', 'mundos', 'faro', f'cielo_{st}.jpg'), check_existing=True); sc.view_settings.exposure = math.log2(EXPO[st]); shoot(J(f'santa_{st}.png'), 800, 1000, 96)
    sc.view_settings.exposure = 0
if 'close' in STAGES:
    light('dia'); k = (cam.lens, cam.shift_x, cam.shift_y)
    for i, (x, z, zoom) in enumerate(((-.14, .02, 2.8), (.14, -.10, 2.8), (0, -.34, 1.9))): cam.lens = k[0] * zoom; cam.shift_x = x * zoom; cam.shift_y = (z - EYE[2]) * zoom; shoot(J(f'santa_c{i}.png'), 760, 760, 96)
    cam.lens, cam.shift_x, cam.shift_y = k

if 'marker' in STAGES:
    # materia prima del grabado: luz de dia, normales, profundidad e indice de objeto
    light('dia'); DM.hide_render = True; shoot(J('smk_luz.exr'), 1600, 2000, 128, 'OPEN_EXR'); grab(J('smk_luz.exr'))
    for i, g_ in enumerate(((NEAR, FAR, SB, CUT, DS), (V, VO), (SH, ST, SI, BT, *MV.values()), DEMO)):
        for o in g_: o.pass_index = i + 1
    def over(name, make):
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); u = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], u.inputs[0]); make(t, e); bpy.context.view_layer.material_override = m
        BG.inputs[1].default_value = 0; sc.cycles.use_denoising = False; shoot(J(f'smk_{name}.exr'), 1600, 2000, 16, 'OPEN_EXR'); grab(J(f'smk_{name}.exr')); bpy.context.view_layer.material_override = None; sc.cycles.use_denoising = True
    def nrm(t, e): g = t.nodes.new('ShaderNodeNewGeometry'); k = t.nodes.new('ShaderNodeVectorMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = (.5,) * 3; k.inputs[2].default_value = (.5,) * 3; t.links.new(g.outputs['Normal'], k.inputs[0]); t.links.new(k.outputs[0], e.inputs[0])
    def ids(t, e): g = t.nodes.new('ShaderNodeObjectInfo'); t.links.new(g.outputs['Object Index'], e.inputs[0])
    def dep(t, e): g = t.nodes.new('ShaderNodeCameraData'); t.links.new(g.outputs['View Z Depth'], e.inputs[0])
    over('normal', nrm); over('id', ids); over('z', dep); DM.hide_render = False

if 'bake' in STAGES or 'export' in STAGES:
    import json, time
    from mathutils.bvhtree import BVHTree
    for o in DEMO: bpy.data.objects.remove(o)
    DEMO.clear(); bpy.context.view_layer.update()
    # solo se despliega y exporta lo que de verdad se puede llegar a ver por el hueco: rayos desde muchos puntos de vista
    OW, OH = .4638, .5888; EYES = [Vector((d * math.sin(a) * math.cos(e), -d * math.cos(a) * math.cos(e), d * math.sin(e))) for d in (1.1, 2.6) for a in map(math.radians, (-62, -45, -30, -16, -5, 5, 16, 30, 45, 62)) for e in map(math.radians, (-25, 0, 18, 38, 58))]
    vs, fs = [], []; bpy.context.view_layer.update()
    for o in (SH, ST, SI, NEAR, FAR, SB, CUT, DS, *MV.values()): k = len(vs); vs += [o.matrix_world @ v.co for v in o.data.vertices]; fs += [tuple(k + i for i in p.vertices) for p in o.data.polygons]
    WALL = BVHTree.FromPolygons(vs, fs)
    def seen(ps, eps):
        """primer ojo que ve alguno de los puntos; eps: cuanto puede quedar el punto por debajo de su propia superficie"""
        for e in EYES:
            for p in ps:
                d = p - e; t = -e.y / d.y
                if p.y > 0 and (abs(e.x + d.x * t) > OW or abs(e.z + d.z * t) > OH): continue
                L_ = d.length; h = WALL.ray_cast(e, d / L_, L_ - eps)
                if h[0] is None: return e
    def back(ps, c, n):
        """True si la cara se ve de atras desde algun ojo y de frente desde ninguno (sin tolerancia: lo tapado no cuenta)"""
        r = False
        for e in EYES:
            f_ = n.dot(e - c) > 0
            if r and not f_: continue
            for p in ps:
                d = p - e; t = -e.y / d.y
                if p.y > 0 and (abs(e.x + d.x * t) > OW or abs(e.z + d.z * t) > OH): continue
                L_ = d.length
                if WALL.ray_cast(e, d / L_, L_ - 2e-5)[0] is None:
                    if f_: return False
                    r = True; break
        return r
    t0 = time.time(); CULL = (SH, ST, SI, NEAR, FAR, V)
    for o in (*CULL, SB, CUT, DS, *MV.values()):
        mw = o.matrix_world; co_ = [mw @ v.co for v in o.data.vertices]; bad, flip = [], []; eps = {FAR: .16, NEAR: .012}.get(o, 4e-4)
        for p in o.data.polygons:
            q = [co_[i] for i in p.vertices]; c = sum(q, Vector()) / len(q); big = max((a - c).length for a in q)
            ps = [c] if o is V else [c, *(c.lerp(a, .9) for a in q)] + ([c.lerp(a.lerp(b, .5), k) for a, b in zip(q, q[1:] + q[:1]) for k in (.3, .6, .9, .985, .996)] + [c.lerp(a, k) for a in q for k in (.985, .996)] if big > .05 else []); e = seen(ps, eps)
            if e is None: bad.append(p.index) if o in CULL else None
            elif o in (NEAR, FAR): flip.append(p.index) if p.normal.z < 0 else None      # el terreno siempre mira para arriba
            elif o not in (V, SB) and 'snow' not in (o.data.materials[p.material_index].name if o.data.materials else '') and back(ps, c, mw.to_3x3() @ p.normal): flip.append(p.index)      # se hornea el lado que se mira
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in flip]); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in bad], context='FACES'); bm.to_mesh(o.data); bm.free(); print('CULL', o.name, 'ocultas', len(bad), 'dadas vuelta', len(flip), 'quedan', len(o.data.polygons), round(time.time() - t0), 's', flush=True)
    if 'prueba' in STAGES:      # control rapido antes de hornear: rojo = cara al reves (saldria negra), magenta = hueco
        m = bpy.data.materials.new('prueba'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); g = t.nodes.new('ShaderNodeNewGeometry'); mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.6, .6, .6, 1); mx.inputs[7].default_value = (1, 0, 0, 1); em = t.nodes.new('ShaderNodeEmission'); ou = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(g.outputs['Backfacing'], mx.inputs[0]); t.links.new(mx.outputs[2], em.inputs[0]); t.links.new(em.outputs[0], ou.inputs[0]); bpy.context.view_layer.material_override = m
        DM.hide_render = V.hide_render = VO.hide_render = True; bt = BG.id_data; [bt.links.remove(l) for l in list(BG.inputs[0].links)]; BG.inputs[0].default_value = (1, 0, 1, 1); BG.inputs[1].default_value = 1; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.cycles.use_denoising = False;
        q_ = Part(); [q_.put([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], [(0, 1, 2, 3)], 'grey') for x0, x1, z0, z1 in ((-9, -OW, -9, 9), (OW, 9, -9, 9), (-OW, OW, OH, 9), (-OW, OW, -9, -OH))]; q_.obj('marco')      # solo cuenta lo que asoma por el hueco
        co = sc.camera; co.data.shift_x = co.data.shift_y = 0; co.data.lens = 50; co.data.clip_start = .01
        for i, (x, z, d) in enumerate(((0, 0, 1.7), (.5, .25, 2.0), (-.6, .3, 2.0), (.8, .5, 1.6), (-.9, .1, 1.6))): co.location = Vector((x, -1, z)).normalized() * d; co.rotation_euler = (-co.location).to_track_quat('-Z', 'Y').to_euler(); shoot(J(f'prueba_{i}.png'), 800, 900, 4)
        raise SystemExit
    BAKED = [SH, ST, SI, DS, *MV.values()]
    for o in BAKED:
        if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
        for l in list(o.data.uv_layers)[1:]: o.data.uv_layers.remove(l)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in BAKED]; bpy.context.view_layer.objects.active = ST
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.0010, area_weight=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    PU = [0, 1.5, 3, 4.5, 5.5, 6.5, 8, 9.5, 11, 12.5, 14]; NR = 10      # sondas de luz: a lo largo de la linea y de la calle, y donde estan Santa y los duendes

if 'bake' in STAGES:
    RES = 2048; imgA, imgB = (bpy.data.images.new(k, RES, RES, float_buffer=True) for k in 'AB')
    for m in bpy.data.materials:
        if m.use_nodes and m.name not in ('dome_sky', 'veg', 'probe'): t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = imgA if m.name in ('ground', 'soil') else imgB; m.node_tree.nodes.active = t; t.select = True
    for m in bpy.data.materials:      # el horneado solo guarda luz difusa: los metales pasan a ser pintura del mismo color
        b = m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
        if b: b.inputs['Metallic'].default_value = 0
    bk = sc.render.bake; bk.use_pass_glossy = bk.use_pass_transmission = False; bk.margin = 5; sc.cycles.use_denoising = False
    p = Part(); at_ = [HALL @ (path(u)[0] + Vector((0, 0, .045))) for u in PU] + [Vector((lerp(-1, 1, i / (NR - 1)), RY, RD + .075)) for i in range(NR)] + [Vector((a[0], a[1], a[2] + .055)) for a in (SANTA, *ELVES)]; NPV = 0; dirs = None
    for i, c in enumerate(at_):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); dirs = np.array([v.co[:] for v in bm.verts]); r = .012 if i < len(PU) else .026 if i < len(PU) + NR else .016; p.put([c + v.co * r for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces], 'probe', True); bm.free()
    PB = p.obj('probes'); PB.hide_render = True; probes = {}
    def verts(o, st, spp):
        at = o.data.color_attributes.new(f'b_{st}', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = at; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; sc.cycles.samples = spp
        bpy.ops.object.bake(type='COMBINED', target='VERTEX_COLORS'); a = np.empty(len(o.data.vertices) * 4, np.float32); at.data.foreach_get('color', a); return a.reshape(-1, 4)[:, :3]
    for st in STATES:
        light(st)
        for key, im, obs, spp in (('A', imgA, (NEAR, FAR, SB, CUT), 256), ('B', imgB, BAKED, 320)):
            bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; sc.cycles.samples = spp
            bpy.ops.object.bake(type='COMBINED', use_clear=True, margin=5); a = np.empty(RES * RES * 4, np.float32); im.pixels.foreach_get(a); np.save(J(f'sbake_{key}_{st}.npy'), a.reshape(RES, RES, 4)[::-1, :, :3]); print('BAKED', key, st, flush=True)
        for o in (V, VO): np.save(J(f'sbake_{o.name}_{st}.npy'), verts(o, st, 96))
        PB.hide_render = False; c = verts(PB, st, 1024).reshape(len(at_), -1, 3) / .8; PB.hide_render = True; A_ = np.concatenate([np.ones((len(dirs), 1)), dirs[:, :1], dirs[:, 2:], -dirs[:, 1:2]], 1)      # luz ~ a + b.n, ya en ejes de la web
        probes[st] = [np.linalg.lstsq(A_, k, rcond=None)[0].round(4).tolist() for k in c]; print('BAKED hojas y sondas', st, flush=True)
    json.dump(probes, open(J('sprobes.json'), 'w'))

if 'export' in STAGES:
    ACES = lambda x: np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1) ** (1 / 2.2)
    # vegetacion: cada hoja apunta a una paleta de 256 colores (3 filas: dia, tarde, noche); los troncos comparten uno
    info = []
    for o in (V, VO):
        f = [tuple(p.vertices) for p in o.data.polygons]; tr = np.array([q for q in f if len(q) == 3 and q[2] - q[0] == 2]); cols = [ACES(np.load(J(f'sbake_{o.name}_{st}.npy')) * EXPO[st]) for st in STATES]; info.append((o, tr, cols))
    leaf_c = np.concatenate([np.concatenate([c[tr].mean(1) for c in cols], 1) for _, tr, cols in info]); rg_ = np.random.default_rng(0); cen = leaf_c[rg_.choice(len(leaf_c), 255, replace=False)].copy(); near_ = lambda q: np.concatenate([((q[i:i + 4000, None] - cen[None]) ** 2).sum(-1).argmin(1) for i in range(0, len(q), 4000)])
    for _ in range(14):
        k = near_(leaf_c)
        for i in range(255):
            if (k == i).any(): cen[i] = leaf_c[k == i].mean(0)
    o, tr, cols = info[0]; stem = np.ones(len(o.data.vertices), bool); stem[tr] = False; pal = np.concatenate([cen, np.concatenate([c[stem].mean(0) for c in cols])[None]]); np.save(J('spaleta.npy'), pal.reshape(256, 3, 3).transpose(1, 0, 2)); k = near_(leaf_c); at0 = 0
    for o, tr, cols in info:
        idx = np.full(len(o.data.vertices), 255); idx[tr] = k[at0:at0 + len(tr), None]; at0 += len(tr); uvl = o.data.uv_layers.new(name='UVMap'); lv = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', lv); uvl.data.foreach_set('uv', np.stack([(idx[lv] + .5) / 256, np.full(len(lv), .5)], 1).astype(np.float32).ravel())
    DYN = (DK, HT, TR, TW, SN, SNA, EL, ELA); STAT = (SH, ST, SI, NEAR, FAR, CUT, V, SB, DS, VO)
    for o, n_ in ((DK, 1100), (HT, 480)):
        bpy.ops.object.select_all(action='DESELECT'); o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active = o; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, n_ / tri(o)); d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
    for o in (*STAT, *MV.values(), *DYN):
        keep = 'Color' if o is DK else 'tint' if o in DYN else None
        for q in [a.name for a in o.data.color_attributes if a.name != keep]: o.data.color_attributes.remove(o.data.color_attributes[q])
        if keep: o.data.color_attributes.active_color_index = 0; o.data.color_attributes.render_color_index = 0
        o.data.materials.clear(); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.update()
    for o in DYN:
        for l in list(o.data.uv_layers): o.data.uv_layers.remove(l)
    LZ = bpy.data.objects.new('luz', None); sc.collection.objects.link(LZ); LZ['luz'] = json.dumps({'pu': PU, 'nr': NR, 'xmas': [[round(q[0], 4), round(q[2], 4), round(-q[1], 4), c] for q, c in XMAS], 'gente': [[round(v, 4) for v in a] for a in (SANTA, *ELVES)], **json.load(open(J('sprobes.json')))}, separators=(',', ':'))
    ALL = (*STAT, *MV.values(), *DYN, LZ); bpy.ops.object.select_all(action='DESELECT'); [o.hide_set(False) or o.select_set(True) for o in ALL]; out = os.path.join(HERE, '..', '..', 'mundos', 'santa', 'santa.glb'); os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_normals=False, export_materials='NONE', export_yup=True, export_animations=False, export_extras=True, export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_active_vertex_color_when_no_material=True,
        export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=14, export_draco_texcoord_quantization=13, export_draco_color_quantization=8, export_draco_generic_quantization=8)
    print('EXPORT', os.path.getsize(out), {o.name: (len(o.data.vertices), tri(o)) for o in ALL[:-1]}); print('INFO', dict(HK=HK, STOP=STOP, RIDGE=RIDGE, luces=len(XMAS), HALL=[round(q, 4) for q in HALL.translation]))
