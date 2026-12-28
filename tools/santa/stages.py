# Etapas que corre build.py: preview, close, marker, bake, export. Comparte sus variables.
STATES = ('dia', 'tarde', 'noche'); EXPO = {'dia': .85, 'tarde': 1.0, 'noche': 3.5}; J = lambda f: os.path.join(WORK, f)
def shoot(path_, w_, h_, spp, fmt='PNG'):
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w_, h_, 100; sc.cycles.samples = spp
    sc.render.image_settings.file_format = fmt; sc.render.image_settings.color_depth = '16' if fmt == 'OPEN_EXR' else '8'; sc.render.filepath = path_; bpy.ops.render.render(write_still=True)
def grab(path_):
    im = bpy.data.images.load(path_); w_, h_ = im.size; a = np.empty(w_ * h_ * im.channels, np.float32); im.pixels.foreach_get(a); np.save(path_.replace('.exr', '.npy'), a.reshape(h_, w_, im.channels)[::-1, :, :3])
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'

def sky(st):
    for q in SKYIM.id_data.nodes:
        if q.type == 'EMISSION': q.inputs[1].default_value = {'noche': .20}.get(st, 1.15)      # de noche el cielo queda mas oscuro que la nieve
if 'lupa' in STAGES:      # recortes ampliados de los personajes
    sc.render.use_border = sc.render.use_crop_to_border = True
    for i, (st, x0, y0, x1, y1) in enumerate((('dia', .40, .81, .86, 1.), ('tarde', .47, .10, .72, .29), ('tarde', .22, .19, .32, .27), ('dia', .60, .55, 1., .68), ('noche', 0, .40, 1., 1.))):
        r = sc.render; light(st); vis(st); sky(st); SKYIM.image = bpy.data.images.load(os.path.join(HERE, '..', '..', 'mundos', 'faro', f'cielo_{st}.jpg'), check_existing=True); sc.view_settings.exposure = math.log2(EXPO[st]); r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = x0, y0, x1, y1; k = 900 / ((x1 - x0) * 1600); shoot(J(f'lupa_{i}.png'), int(1600 * k), int(2000 * k), 48)
    r.use_border = False; sc.view_settings.exposure = 0
if 'preview' in STAGES:
    for st in STATES: light(st); vis(st); sky(st); SKYIM.image = bpy.data.images.load(os.path.join(HERE, '..', '..', 'mundos', 'faro', f'cielo_{st}.jpg'), check_existing=True); sc.view_settings.exposure = math.log2(EXPO[st]); shoot(J(f'santa_{st}.png'), 1600, 2000, 160)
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

if {'bake', 'hojas', 'export', 'medir'} & set(STAGES):
    import json, time
    from mathutils.bvhtree import BVHTree
    [bpy.data.objects.remove(o) for o in (PUFF, *DEMO) if o not in HOME]; join([CB], SI)      # HOME (trineo estacionado y renos en el establo) queda para que haga sombra de tarde y de noche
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
    def capas(o):
        """mantos de nieve que quedaron mirando para abajo (se hornearian negros): se dan vuelta enteros"""
        names = [m.name for m in o.data.materials]; bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); R3 = o.matrix_world.to_3x3(); done, out = set(), []
        for f0 in bm.faces:
            if names[f0.material_index] != 'snow' or f0.index in done: continue
            todo, isl = [f0], []; done.add(f0.index)
            while todo:
                f = todo.pop(); isl.append(f)
                for e in f.edges:
                    for g in e.link_faces:
                        if g.index not in done and names[g.material_index] == 'snow': done.add(g.index); todo.append(g)
            A_ = sum(f.calc_area() for f in isl)
            if sum((R3 @ f.normal).normalized().z * f.calc_area() for f in isl) < -.3 * A_: out += [f.index for f in isl]
        bm.free(); print('CAPAS', o.name, len(out), flush=True); return out
    t0 = time.time(); CULL = (SH, ST, SI, NEAR, FAR, V)
    for o in (*CULL, SB, CUT, DS, *MV.values()):
        mw = o.matrix_world; co_ = [mw @ v.co for v in o.data.vertices]; bad, flip = [], []; eps = {FAR: .16, NEAR: .012}.get(o, 4e-4)
        for p in o.data.polygons:
            q = [co_[i] for i in p.vertices]; c = sum(q, Vector()) / len(q); big = max((a - c).length for a in q)
            ps = [c] if o is V else [c, *(c.lerp(a, .9) for a in q)] + ([c.lerp(a.lerp(b, .5), k) for a, b in zip(q, q[1:] + q[:1]) for k in (.3, .6, .9, .985, .996)] + [c.lerp(a, k) for a in q for k in (.985, .996)] if big > .05 else []); e = seen(ps, eps)
            if e is None: bad.append(p.index) if o in CULL else None
            elif o in (NEAR, FAR): flip.append(p.index) if p.normal.z < 0 else None      # el terreno siempre mira para arriba
            elif o not in (V, SB) and 'snow' not in (o.data.materials[p.material_index].name if o.data.materials else '') and back(ps, c, mw.to_3x3() @ p.normal): flip.append(p.index)      # se hornea el lado que se mira
        if o not in (V, SB, NEAR, FAR): flip += [i for i in capas(o) if i not in set(flip)]
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in flip]); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in bad], context='FACES'); bm.to_mesh(o.data); bm.free(); print('CULL', o.name, 'ocultas', len(bad), 'dadas vuelta', len(flip), 'quedan', len(o.data.polygons), round(time.time() - t0), 's', flush=True)
    if 'prueba' in STAGES:      # control rapido antes de hornear: rojo = cara al reves (saldria negra), magenta = hueco
        m = bpy.data.materials.new('prueba'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); g = t.nodes.new('ShaderNodeNewGeometry'); mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.6, .6, .6, 1); mx.inputs[7].default_value = (1, 0, 0, 1); em = t.nodes.new('ShaderNodeEmission'); ou = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(g.outputs['Backfacing'], mx.inputs[0]); t.links.new(mx.outputs[2], em.inputs[0]); t.links.new(em.outputs[0], ou.inputs[0]); bpy.context.view_layer.material_override = m
        DM.hide_render = V.hide_render = VO.hide_render = True; bt = BG.id_data; [bt.links.remove(l) for l in list(BG.inputs[0].links)]; BG.inputs[0].default_value = (1, 0, 1, 1); BG.inputs[1].default_value = 1; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.cycles.use_denoising = False;
        q_ = Part(); [q_.put([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], [(0, 1, 2, 3)], 'grey') for x0, x1, z0, z1 in ((-9, -OW, -9, 9), (OW, 9, -9, 9), (-OW, OW, OH, 9), (-OW, OW, -9, -OH))]; q_.obj('marco')      # solo cuenta lo que asoma por el hueco
        co = sc.camera; co.data.shift_x = co.data.shift_y = 0; co.data.lens = 50; co.data.clip_start = .01
        for i, (x, z, d) in enumerate(((0, 0, 1.7), (.5, .25, 2.0), (-.6, .3, 2.0), (.8, .5, 1.6), (-.9, .1, 1.6))): co.location = Vector((x, -1, z)).normalized() * d; co.rotation_euler = (-co.location).to_track_quat('-Z', 'Y').to_euler(); shoot(J(f'prueba_{i}.png'), 800, 900, 4)
        raise SystemExit
    BAKED, SITE = [ST, *MV.values()], [SI, DS, SH]
    for o in BAKED + SITE:
        if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
        for l in list(o.data.uv_layers)[1:]: o.data.uv_layers.remove(l)
    SHAPE = 'CONCAVE'; MAIN = [Vector((2.4 * math.sin(a), -2.4 * math.cos(a) * math.cos(e), 2.4 * math.sin(e))) for a, e in ((0, 0), (-.5, 0), (.5, 0), (0, .4), (-.4, .3), (.4, .3))]
    def weigh(o):
        """agranda en la textura lo que se ve de frente y de cerca, y achica lo que se ve de costado o a lo lejos"""
        me = o.data; u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2); up = list(range(len(me.polygons))); key = {}; mw = o.matrix_world; R3 = mw.to_3x3()
        def find(i):
            while up[i] != i: up[i] = up[up[i]]; i = up[i]
            return i
        for p in me.polygons:
            for l, v in zip(p.loop_indices, p.vertices):
                j = key.setdefault((v, round(float(u[l][0]), 5), round(float(u[l][1]), 5)), p.index); a, b = find(j), find(p.index)
                if a != b: up[a] = b
        W_, L_ = {}, {}
        for p in me.polygons:
            c = mw @ p.center; n_ = (R3 @ p.normal).normalized(); f = max((clamp(n_.dot((e - c).normalized()), .06, 1) ** .5) * 2.6 / (e - c).length for e in MAIN); g = find(p.index); q = W_.setdefault(g, [0, 0]); q[0] += f * p.area; q[1] += p.area; L_.setdefault(g, []).extend(p.loop_indices)
        for g, ls in L_.items(): c = u[ls].mean(0); u[ls] = c + (u[ls] - c) * (W_[g][0] / max(W_[g][1], 1e-12))
        me.uv_layers[0].data.foreach_set('uv', u.ravel()); print('ISLAS', o.name, len(L_), flush=True)
    for g_ in (BAKED, SITE):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in g_]; bpy.context.view_layer.objects.active = g_[0]
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.0010, area_weight=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
        for o in g_: weigh(o)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0010, shape_method=SHAPE); bpy.ops.object.mode_set(mode='OBJECT'); print('PACK', round(time.time() - t0), 's', flush=True)
        for o in g_:
            u = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2); ua = sum(abs(sum(u[a][0] * u[b][1] - u[b][0] * u[a][1] for a, b in zip(p.loop_indices, [*p.loop_indices[1:], p.loop_indices[0]]))) / 2 for p in o.data.polygons); wa = sum(p.area for p in o.data.polygons) * o.matrix_world.to_scale().x ** 2
            print('UV', o.name, 'ocupa', round(float(ua), 3), 'pixeles por unidad', round(2048 * math.sqrt(ua / wa)), flush=True)
    if 'medir' in STAGES: print('TRIS2', {o.name: tri(o) for o in (SH, ST, SI, DS, NEAR, FAR, V, VO, SS, RF, RR, RQ, SL, CR)}); raise SystemExit
    PU = [0, 1.5, 3, 4.5, 5.5, 6.5, 8, 9.5, 11, 12.5, 14]; NR = 10      # sondas de luz: a lo largo de la linea y de la calle, y donde estan Santa y los duendes

if {'bake', 'hojas', 'export'} & set(STAGES):
    # ramas: cada par de vertices de rama lleva su luz (color por luz, sin la textura); troncos: por vertice
    def leaf_data(o):
        me = o.data; k = len(me.vertices); row = np.empty(k, np.int32); me.attributes['fila'].data.foreach_get('value', row); co_ = np.empty(k * 3, np.float32); me.vertices.foreach_get('co', co_); ti = np.empty(k * 4, np.float32); me.attributes['tint'].data.foreach_get('color', ti)
        ids = np.unique(row[row >= 0]); pair = np.searchsorted(ids, row); nr = np.zeros((len(ids), 3), np.float32); solid = []
        for p in me.polygons:
            q = p.vertices
            if row[q[0]] < 0: solid.append(tuple(q)); continue
            for v in {int(pair[v]) for v in q}: nr[v] = p.normal
        return row, pair, len(ids), co_.reshape(-1, 3), ti.reshape(-1, 4)[:, :3], nr, solid
if {'bake', 'hojas'} & set(STAGES):      # 'hojas' rehace solo la luz de los pinos
    RES = 2048; imgA, imgB = (bpy.data.images.new(k, RES, RES, float_buffer=True) for k in 'AB')
    for m in bpy.data.materials:
        if m.use_nodes and m.name not in ('dome_sky', 'veg', 'probe', 'sprig', 'humo', 'duck', 'hat'): t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = imgA if m.name in ('ground', 'soil') else imgB; m.node_tree.nodes.active = t; t.select = True
    for m in bpy.data.materials:      # el horneado solo guarda luz difusa: los metales pasan a ser pintura del mismo color
        b = m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
        if b: b.inputs['Metallic'].default_value = 0
    bk = sc.render.bake; bk.use_pass_glossy = bk.use_pass_transmission = False; bk.margin = 5; sc.cycles.use_denoising = False
    at_ = [HALL @ (path(u)[0] + Vector((0, 0, .045))) for u in PU] + [Vector((lerp(-1, 1, i / (NR - 1)), RY, RD + .075)) for i in range(NR)] + [Vector((a[0], a[1], a[2] + .055)) for a in (SANTA, *ELVES)]
    at_ += [HOME[0].matrix_world @ Vector((0, 0, .5)), *(m @ Vector((0, 0, .75)) for m in HERD), Vector((CAR[0], CAR[1], RD + .06)), Vector((0, .74, .62))]; dirs = None; p = Part()      # trineo estacionado, los tres renos, calesita y cielo
    for i, c in enumerate(at_):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); dirs = np.array([v.co[:] for v in bm.verts]); r = .012 if i < len(PU) else .026 if i < len(PU) + NR else .016; p.put([c + v.co * r for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces], 'probe', True); bm.free()
    PB = p.obj('probes'); PB.hide_render = True; probes = {}
    def verts(o, st, spp):
        at = o.data.color_attributes.new(f'b_{st}', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = at; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; sc.cycles.samples = spp
        bpy.ops.object.bake(type='COMBINED', target='VERTEX_COLORS'); a = np.empty(len(o.data.vertices) * 4, np.float32); at.data.foreach_get('color', a); return a.reshape(-1, 4)[:, :3]
    LEAF = []
    for o in (V, VO):      # triangulitos sobre cada rama mirando al espectador, y una copia de los troncos: invisibles para el resto
        row, pair, nr_, co_, ti, nr, solid = leaf_data(o); vs, fs, cs = [], [], []; first = np.full(nr_, -1); w_ = np.zeros(nr_)
        for i in np.nonzero(row >= 0)[0]:
            k = pair[i]
            if first[k] < 0: first[k] = i
            else: a, b = Vector(co_[first[k]]), Vector(co_[i]); c = (a + b) / 2; n_ = Vector(nr[k]); n_ = -n_ if n_.dot(Vector(EYE) - c) < 0 else n_; u = (b - a).normalized(); e = min(.003, (b - a).length * .12); q = n_.cross(u); c = c + n_ * .0012; j = len(vs); vs += [c - u * e - q * e, c + u * e - q * e, c + q * e]; fs.append((j, j + 1, j + 2)); cs += [ti[i]] * 3; w_[k] = j
        me = bpy.data.meshes.new('hojas'); used = sorted({v for f in solid for v in f}); idx = {v: len(vs) + i for i, v in enumerate(used)}; vs += [Vector(co_[v]) + o.data.vertices[v].normal * .0006 for v in used]; fs += [tuple(idx[v] for v in f) for f in solid]; cs += [ti[v] for v in used]
        me.from_pydata([tuple(v) for v in vs], [], fs); me.materials.append(M['veg']); me.polygons.foreach_set('use_smooth', [True] * len(fs)); me.attributes.new('tint', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.array([(*c, 1) for c in cs], np.float32).ravel()); q = bpy.data.objects.new('hojas', me); sc.collection.objects.link(q)
        for k in ('diffuse', 'glossy', 'transmission', 'volume_scatter', 'shadow'): setattr(q, f'visible_{k}', False)      # si ningun rayo lo ve, Cycles lo descarta y sale negro: queda la camara, que al hornear no se usa
        q.hide_render = True; LEAF.append((o, q, w_.astype(int), np.array(used), len(co_), pair, row))
    nodes_ = [m.node_tree.nodes.active for m in bpy.data.materials if m.use_nodes and m.node_tree.nodes.active and m.node_tree.nodes.active.type == 'TEX_IMAGE' and m.node_tree.nodes.active.image == imgB]
    for st in STATES:
        light(st); [setattr(o, 'hide_render', st == 'dia') for o in HOME]
        for key, im, obs, spp in () if 'bake' not in STAGES else (('A', imgA, (NEAR, FAR, SB, CUT), 256), ('B', imgB, BAKED, 320), ('C', imgB, SITE, 256)):
            bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; sc.cycles.samples = spp
            bpy.ops.object.bake(type='COMBINED', use_clear=True, margin=5); a = np.empty(RES * RES * 4, np.float32); im.pixels.foreach_get(a); np.save(J(f'sbake_{key}_{st}.npy'), a.reshape(RES, RES, 4)[::-1, :, :3]); print('BAKED', key, st, flush=True)
        for o, q, w_, used, k, pair, row in LEAF:
            q.hide_render = False; c = verts(q, st, 128); q.hide_render = True; full = np.zeros((k, 3), np.float32); m_ = row >= 0; full[m_] = np.stack([c[w_ + i] for i in range(3)]).mean(0)[pair[m_]]; full[used] = c[len(c) - len(used):]; np.save(J(f'sbake_{o.name}_{st}.npy'), full)
        [setattr(o, 'hide_render', True) for o in (*HOME, CR)]; PB.hide_render = False; c = verts(PB, st, 1024).reshape(len(at_), -1, 3) / .8; PB.hide_render = True; CR.hide_render = False; A_ = np.concatenate([np.ones((len(dirs), 1)), dirs[:, :1], dirs[:, 2:], -dirs[:, 1:2]], 1)      # luz ~ a + b.n, ya en ejes de la web
        probes[st] = [np.linalg.lstsq(A_, k, rcond=None)[0].round(4).tolist() for k in c]; print('BAKED hojas y sondas', st, flush=True)
    json.dump(probes, open(J('sprobes.json'), 'w')); [bpy.data.objects.remove(q[1]) for q in LEAF]; bpy.data.objects.remove(PB)

if 'export' in STAGES:
    [bpy.data.objects.remove(o) for o in HOME]
    # vegetacion: cada vertice apunta a una paleta de 512 luces (3 filas: dia, tarde, noche; guardadas como raiz de la mitad). La textura de la rama va aparte
    NC_ = 512; info = []
    for o in (V, VO): info.append((o, np.concatenate([np.sqrt(np.clip(np.load(J(f'sbake_{o.name}_{st}.npy')) * EXPO[st] / 2, 0, 1)) for st in STATES], 1)))
    allc = np.concatenate([c for _, c in info]); rg_ = np.random.default_rng(0); smp = allc[rg_.choice(len(allc), min(len(allc), 40000), replace=False)]; cen = smp[rg_.choice(len(smp), NC_, replace=False)].copy(); near_ = lambda q: np.concatenate([((q[i:i + 4000, None] - cen[None]) ** 2).sum(-1).argmin(1) for i in range(0, len(q), 4000)])
    for _ in range(12):
        k = near_(smp)
        for i in range(NC_):
            if (k == i).any(): cen[i] = smp[k == i].mean(0)
    np.save(J('spaleta.npy'), cen.reshape(NC_, 3, 3).transpose(1, 0, 2))
    for o, c in info:
        idx = near_(c); row = np.empty(len(c), np.int32); o.data.attributes['fila'].data.foreach_get('value', row); o.data.attributes.remove(o.data.attributes['fila']); uvl = o.data.uv_layers.new(name='luz', do_init=False); lv = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', lv); uvl.data.foreach_set('uv', np.stack([(idx[lv] + .5) / NC_, np.where(row[lv] < 0, .9, .1)], 1).astype(np.float32).ravel())
    # calesita: el color de cada material pasa a los vertices, y los bastones se cortan para que se vean las rayas
    bm = bmesh.new(); bm.from_mesh(CR.data); names = [m.name for m in CR.data.materials]; bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.link_faces and all(names[f.material_index] == 'candy' for f in e.link_faces) and abs(e.verts[0].co.z - e.verts[1].co.z) > .05], cuts=22); bm.to_mesh(CR.data); bm.free(); ti = CR.data.attributes['tint'].data; HUE = {'bow': (.62, .018, .016), 'gold': (.85, .50, .10), 'white': (.80, .78, .72), 'bulb': (1, .86, .62)}; foco = {}
    for p in CR.data.polygons:
        n_ = names[p.material_index]
        for v in p.vertices:
            c = CR.data.vertices[v].co
            if n_ == 'candy': k = smooth(.225, .275, abs((c.z + c.x + c.y) * 15 % 1 - .5)); ti[v].color = (*(lerp(a, b, k) for a, b in zip((.62, .018, .016), (.84, .82, .78))), 1)
            elif n_ != 'veg': ti[v].color = (*HUE[n_], 1)
            if n_ == 'bulb': foco[v] = c.copy()
    fk = sorted(foco); foco = [sum((foco[v] for v in fk[i:i + 24 + 6]), Vector()) / len(fk[i:i + 30]) for i in range(0, len(fk), 30)]
    def slim(o, n_, keep=None):
        """menos triangulos, salvo en las caras que keep protege (los logos)"""
        rest = None
        if keep:
            rest = o.copy(); rest.data = o.data.copy(); sc.collection.objects.link(rest)
            for q, inv in ((o, False), (rest, True)): bm = bmesh.new(); bm.from_mesh(q.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if keep(q.data.polygons[f.index], q.data) != inv], context='FACES'); bm.to_mesh(q.data); bm.free()
        k = tri(o)
        if k > n_: bpy.ops.object.select_all(action='DESELECT'); o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active = o; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = n_ / k; d.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
        if rest: join([rest], o)
        print('SLIM', o.name, k, '->', tri(o), flush=True)
    logo_ = lambda c: lambda p, me: all(abs(me.attributes['tint'].data[p.vertices[0]].color[i] - c[i]) < .004 for i in range(3)); inveg = names.index('veg')
    DYN = (DK, HT, TR, TW, SN, SNA, SS, SSA, EL, ELA, RF, RR, RQ, SL, CR); STAT = (SH, ST, SI, NEAR, FAR, CUT, V, SB, DS, VO)
    for o in DYN: o.hide_render = True
    for o, n_, k in ((DK, 640, None), (HT, 300, None), (TR, 4200, logo_((.86, .84, .80))), (TW, 260, None), (SN, 8500, None), (SNA, 800, None), (SS, 6500, None), (SSA, 700, None), (EL, 5200, None), (ELA, 600, None), (RF, 3800, None), (RR, 3800, None), (RQ, 3000, None), (SL, 5200, logo_((.84, .82, .78))), (CR, 7800, lambda p, me: p.material_index != inveg)): slim(o, n_, k)
    # sombra propia de cada figura (cuanto cielo ve cada vertice), multiplicada en su color
    for o in sc.objects: o.hide_render = True
    [bpy.data.materials.new('liso') if 'liso' not in bpy.data.materials else 0]; sc.cycles.use_denoising = False; sc.cycles.samples = 96; sc.world.light_settings.distance = 10
    for o in DYN:
        if o in (DK, HT): continue
        o.hide_render = False; a = o.data.color_attributes.new('ao', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = a; bpy.ops.object.select_all(action='DESELECT'); o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); k = len(o.data.vertices); x = np.empty(k * 4, np.float32); o.data.color_attributes['ao'].data.foreach_get('color', x); t = np.empty(k * 4, np.float32); o.data.attributes['tint'].data.foreach_get('color', t); x = x.reshape(-1, 4); t = t.reshape(-1, 4); t[:, :3] = np.clip(t[:, :3] * (.38 + .62 * np.clip(x[:, :1], 0, 1)), 0, 1); o.data.attributes['tint'].data.foreach_set('color', t.ravel()); o.hide_render = True; print('AO', o.name, round(float(x[:, 0].mean()), 2), flush=True)
    for o in (*STAT, *MV.values(), *DYN):
        keep = 'Color' if o is DK else 'tint' if o in DYN else None
        for q in [a.name for a in o.data.color_attributes if a.name != keep]: o.data.color_attributes.remove(o.data.color_attributes[q])
        if keep: o.data.color_attributes.active_color_index = 0; o.data.color_attributes.render_color_index = 0
        o.data.materials.clear(); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.update()
    for o in DYN:
        for l in list(o.data.uv_layers): o.data.uv_layers.remove(l)
    CW = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))); web = lambda m: [round(v, 5) for c in (CW @ m @ CW.inverted()).col for v in c]; pt = lambda q: [round(q[0], 4), round(q[2], 4), round(-q[1], 4)]
    luces = [[*pt(q), c] for q, c in XMAS] + [[*pt((CAR[0] + CAR[2] * 1.065 * math.cos(a), CAR[1] + CAR[2] * 1.065 * math.sin(a), RD + .008)), 5] for a in (i / 44 * 2 * PI for i in range(44))]
    LZ = bpy.data.objects.new('luz', None); sc.collection.objects.link(LZ); LZ['luz'] = json.dumps({'pu': PU, 'nr': NR, 'xmas': luces, 'gente': [[round(v, 4) for v in a] for a in (SANTA, *ELVES)], 'hombro': {k: [round(v, 5) for v in a] for k, a in ARM.items()}, 'trineo': web(T(.085, -.125, RD + .004, 0, 0, .35) @ Matrix.Scale(.135, 4)), 'renos': [web(m) for m in HERD], 'asiento': web(T(.04, 0, .235, 0, 0, -.55) @ Matrix.Scale(4.7, 4)), 'cal': pt((CAR[0], CAR[1], RD + .002)), 'focos': [pt(q) for q in foco], 'humo': pt(CHIM[0]), 'postes': [[*pt((x + d * .042, y, RD + .196))] for x, y, d in POSTS], 'farol': pt(T(*EST, 0, 0, -.12) @ Vector((0, -.09, .139))), 'botella': pt((*BOT, RD + .056)), **json.load(open(J('sprobes.json')))}, separators=(',', ':'))
    ALL = (*STAT, *MV.values(), *DYN, LZ); bpy.ops.object.select_all(action='DESELECT'); [o.hide_set(False) or o.select_set(True) for o in ALL]; out = os.path.join(HERE, '..', '..', 'mundos', 'santa', 'santa.glb'); os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_normals=False, export_materials='NONE', export_yup=True, export_animations=False, export_extras=True, export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_active_vertex_color_when_no_material=True,
        export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=14, export_draco_texcoord_quantization=13, export_draco_color_quantization=8, export_draco_generic_quantization=8)
    print('EXPORT', os.path.getsize(out), {o.name: (len(o.data.vertices), tri(o)) for o in ALL[:-1]}); print('INFO', dict(HK=HK, STOP=STOP, RIDGE=RIDGE, luces=len(luces), focos=len(foco), ARM=ARM, HALL=[round(q, 4) for q in HALL.translation]))
