"""計程車招呼站燈箱海報的車輛照片：直接用本專案的車輛模型渲染，輸出 build/poster_cars.png (透明底)
先跑 5_build_vehicles.py，再跑這支，最後 6_street_textures.py 會把它貼進海報"""
import bpy, json, os
from math import radians
from mathutils import Vector
H = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=H + '/build/vehicles.glb')
J = json.load(open(H + '/../web/public/models/vehicles.json', encoding='utf8')); pal, names = J['palette'], J['paletteNames']; n = len(names)
def image(name, rows):
    im = bpy.data.images.new(name, 64, 1, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels = [v for r in rows + [(0, 0, 0)] * (64 - n) for v in (*r, 1)]; return im
YEL = (.80, .42, .015); col = [YEL if k == 'paint' else p[:3] for k, p in zip(names, pal)]
mt = bpy.data.materials.new('poster'); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes['Principled BSDF']; uv = nt.nodes.new('ShaderNodeUVMap')
for im, socks in ((image('c', col), ('Base Color',)), (image('r', [(p[3], p[4] if len(p) > 4 else 0, 0) for p in pal]), ('Roughness', 'Metallic'))):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Closest'; nt.links.new(uv.outputs[0], t.inputs[0])
    if len(socks) == 1: nt.links.new(t.outputs[0], bs.inputs[socks[0]])
    else:
        s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0], s.inputs[0])
        for i, k in enumerate(socks): nt.links.new(s.outputs[i], bs.inputs[k])
src = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}; print('NAMES', sorted(src)); C = bpy.context.scene.collection
for o in src.values(): o.hide_render = True
def pick(k): return src[f'I_{k}__L0']
def add(o, T):
    c = o.copy(); c.data = o.data.copy(); c.parent = None; c.hide_render = False; c.data.materials.clear(); c.data.materials.append(mt); c.matrix_world = T; C.objects.link(c)
from mathutils import Matrix
def car(kind, x, y, r):
    T = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(r, 4, 'Z'); add(pick('Veh_' + kind), T); m = J['models'][kind]; wr = J['wheelRadius']; k = m['radius'] / (wr[m['wheel']] if isinstance(wr, dict) else wr)
    for wx, wy in m['wheels']: add(pick(m['wheel']), T @ Matrix.Translation((wx, wy, m['radius'])) @ Matrix.Rotation(0 if wy > 0 else radians(180), 4, 'Z') @ Matrix.Diagonal((k, 1, k, 1)))
car('sienta', 0, 0, radians(-118)); car('taxi', -3.4, 3.4, radians(-105))
S = bpy.context.scene; w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .74, .90, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
L = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); L.data.energy = 3.2; L.data.angle = .05; L.rotation_euler = (radians(48), 0, radians(-30)); C.objects.link(L)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); C.objects.link(cam); cam.location = (-1.2, -9.2, 1.75); d = Vector((-1.35, 1.0, .70)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 44; S.camera = cam
S.render.engine = 'CYCLES'; S.cycles.samples = 48; S.cycles.use_denoising = True; S.render.film_transparent = True; S.render.resolution_x, S.render.resolution_y = 900, 480; S.view_settings.view_transform = 'Standard'; S.render.filepath = H + '/build/poster_cars.png'; bpy.ops.render.render(write_still=True)
