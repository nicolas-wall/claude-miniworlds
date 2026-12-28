# Cielo 360 con nubes volumetricas (Cycles). Uso: blender -b -P sky.py -- <salida.exr> [ancho] [samples] [semilla] [crop] [dia|tarde|noche]
import bpy, math, sys
a = sys.argv[sys.argv.index('--') + 1:]; out, width, spp, seed, crop, STATE = (a + ['2048', '48', '42', '0', 'tarde'][len(a) - 1:])[:6]
width, spp, seed, crop = int(width), int(spp), float(seed), int(crop)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences
pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type != 'CPU'
sc.cycles.device = 'GPU'; sc.cycles.samples = spp; sc.cycles.use_denoising = True
sc.cycles.volume_bounces = 4; sc.cycles.volume_step_rate = 1.0; sc.cycles.volume_max_steps = 256
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = width, width // 2, 100

# sol: a la izquierda y un poco delante de la escena. El mismo vector esta en build.py
SUN = {'dia': (-.58, -.50, .72), 'tarde': (-0.80, -0.36, 0.21), 'noche': (-.45, -.45, .70)}[STATE]
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree
sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_disc = False
sky.sun_elevation = math.radians(38 if STATE == 'dia' else 3.5); sky.sun_rotation = math.atan2(SUN[0], SUN[1])
sky.air_density = 1.3; sky.dust_density = 2.2; sky.ozone_density = 2.5
nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = 0.42

if STATE == 'dia': nt.nodes['Background'].inputs[1].default_value = .13; sky.dust_density = .6; sky.air_density = 1.0
if STATE == 'noche':
    # azul profundo, apenas mas claro en el horizonte
    g = nt.nodes.new('ShaderNodeValToRGB'); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], g.inputs[0])
    g.color_ramp.elements[0].color = (.030, .052, .105, 1); g.color_ramp.elements[1].position = .75; g.color_ramp.elements[1].color = (.0045, .010, .030, 1)
    nt.links.new(g.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = 1
from mathutils import Vector
l = bpy.data.lights.new('sun', 'SUN'); l.energy, l.color = {'dia': (3.4, (1, .95, .88)), 'tarde': (4.2, (1, .50, .27)), 'noche': (.30, (.62, .76, 1))}[STATE]; l.angle = math.radians(1.5)
lo = bpy.data.objects.new('sun', l); lo.rotation_euler = Vector(SUN).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(lo)

def clouds(name, z0, z1, ext, scale, lo_t, hi_t, dens, detail, stretch=(1, 1, 1), seed=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, (z0 + z1) / 2)); o = bpy.context.object
    o.scale = (ext * 2, ext * 2, z1 - z0); o.name = name
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; k = m.node_tree.links; n.clear()
    co = n.new('ShaderNodeNewGeometry'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; mp.inputs['Location'].default_value = (seed, seed * .7, 0)
    k.new(co.outputs['Position'], mp.inputs[0])
    ns = n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = scale; ns.inputs['Detail'].default_value = detail; ns.inputs['Roughness'].default_value = .58; k.new(mp.outputs[0], ns.inputs['Vector'])
    big = n.new('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = scale * .27; big.inputs['Detail'].default_value = 2; k.new(mp.outputs[0], big.inputs['Vector'])
    ad = n.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .6; k.new(big.outputs[0], ad.inputs[0]); k.new(ns.outputs[0], ad.inputs[2])
    # base plana, tope redondeado
    sp = n.new('ShaderNodeSeparateXYZ'); k.new(co.outputs['Position'], sp.inputs[0])
    hg = n.new('ShaderNodeMapRange'); hg.inputs[1].default_value = z0; hg.inputs[2].default_value = z1; hg.inputs[3].default_value = 0.0; hg.inputs[4].default_value = -.30; k.new(sp.outputs[2], hg.inputs[0])
    a2 = n.new('ShaderNodeMath'); k.new(ad.outputs[0], a2.inputs[0]); k.new(hg.outputs[0], a2.inputs[1])
    mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = lo_t; mr.inputs[2].default_value = hi_t; mr.inputs[3].default_value = 0; mr.inputs[4].default_value = dens; k.new(a2.outputs[0], mr.inputs[0])
    v = n.new('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value = (.98, .98, .98, 1); v.inputs['Anisotropy'].default_value = .45; k.new(mr.outputs[0], v.inputs['Density'])
    ot = n.new('ShaderNodeOutputMaterial'); k.new(v.outputs[0], ot.inputs['Volume']); m.cycles.volume_step_rate = 1
    o.data.materials.append(m)
clouds('cumulus', 1.2, 2.3, 26, 1.05, .775, .95, 9.0, 9, seed=seed)
clouds('cirrus', 4.6, 4.9, 40, .30, .80, 1.15, .35, 9, stretch=(1, .35, 1), seed=5.0)

cam = bpy.data.cameras.new('c'); cam.type = 'PANO'; cam.panorama_type = 'EQUIRECTANGULAR'; cam.clip_end = 1000
co = bpy.data.objects.new('c', cam); co.rotation_euler = (math.pi / 2, 0, 0); co.location = (0, 0, .05); sc.collection.objects.link(co); sc.camera = co
# crop=1: solo lo que se ve por el portal (azimut +-100, altura -4..60) a mas resolucion
if crop:
    sc.render.use_border = sc.render.use_crop_to_border = True
    sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = .5 - 100 / 360, .5 + 100 / 360, .5 - 4 / 180, .5 + 60 / 180
sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'; sc.render.filepath = out
bpy.ops.render.render(write_still=True)
