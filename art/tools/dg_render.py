# DG 3D sample render (owner 29 Nov 19:14: DG as a 3D model, pixel view on). Renders DG beside one champion suit, on the red hall floor,
# through the game's camera (FOV 50, pitch 40, distance m) into a low-resolution buffer (the pixel view: 640 x 360), no filtering,
# then enlarged 3x by whole pixels. Blender (bpy) only; textures from the game's PNG sources.
# Run: <bpy python> dg_render.py -- DG_GLB SUIT_GLB OUT_PNG [distance] [clip] [frame]
import bpy, sys, os, math
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]
DG, SUIT, OUT = A[0], A[1], A[2]
DIST = float(A[3]) if len(A) > 3 else 10.5
CLIP = A[4] if len(A) > 4 else 'idle'
FRAME = int(A[5]) if len(A) > 5 else 1
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
TEX = {'sLam': 'assets/tex/suit_lamellar_qin.png', 'sBronze': 'assets/tex/suit_bronze.png', 'sCloth': 'assets/tex/suit_cloth.png', 'sDG': 'assets/tex/dg_sheet.png'}
W, H, K = 640, 360, 3

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def load(p, x):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=p)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.parent is None: o.location.x += x
        # only LOD0 is drawn (the game shows LOD0 at the close framing)
        if o.type == 'MESH' and ('lod1' in o.name or 'lod2' in o.name): o.hide_render = True
        if o.type == 'ARMATURE' and o.animation_data:
            act = next((a for a in bpy.data.actions if a.name.startswith(CLIP) and a in [t.strips[0].action for t in o.animation_data.nla_tracks if t.strips]), None)
            for t in o.animation_data.nla_tracks: t.mute = not (t.strips and t.strips[0].action and t.strips[0].action.name.startswith(CLIP))
    return new

def texmat(m):
    key = next((k for k in TEX if m.name.startswith(k)), None)
    if not key or not m.use_nodes: return
    nt = m.node_tree; bsdf = nt.nodes.get('Principled BSDF')
    if not bsdf: return
    img = bpy.data.images.load(os.path.join(ROOT, TEX[key]), check_existing=True)
    tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = img; tn.interpolation = 'Closest'
    if key == 'sCloth':   # cloth: sheet x the suit's own tint (as the game does)
        mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1.0
        mix.inputs[2].default_value = bsdf.inputs['Base Color'].default_value[:]
        nt.links.new(tn.outputs['Color'], mix.inputs[1]); nt.links.new(mix.outputs['Color'], bsdf.inputs['Base Color'])
    else:
        nt.links.new(tn.outputs['Color'], bsdf.inputs['Base Color'])

load(DG, -0.9); load(SUIT, 0.9)
for m in bpy.data.materials: texmat(m)
# floor: the red hall floor texture at 24 texels per metre (4 m per 96 px image), nearest
bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0)); fl = bpy.context.object
fm = bpy.data.materials.new('floor'); fm.use_nodes = True; nt = fm.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.9
tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = bpy.data.images.load(os.path.join(ROOT, 'assets/px/tex/floor_red.png')); tn.interpolation = 'Closest'
tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (3, 3, 1)
nt.links.new(tc.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], tn.inputs['Vector']); nt.links.new(tn.outputs['Color'], b.inputs['Base Color'])
fl.data.materials.append(fm)
# camera: the game's view (looks from the south, +Z in three.js = -Y in Blender after glTF import), pitch 40 deg down, FOV 50 vertical
cam = bpy.data.cameras.new('cam'); cam.sensor_fit = 'VERTICAL'; cam.angle_y = math.radians(50)
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
look = Vector((0, 0, 1.0)); p = math.radians(40)
co.location = look + Vector((0, -DIST * math.cos(p), DIST * math.sin(p)))
co.rotation_euler = (math.radians(90 - 40), 0, 0)
# light: one sun from the upper left (the style's light), soft fill from the world
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.2; so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(50), math.radians(-30), math.radians(-35))
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.device = 'CPU'; sc.render.filter_size = 0.01
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'Standard'
sc.frame_set(FRAME)
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
