"""Builds the elf in Blender, exports elf.glb and renders elf-preview.png.
Run: blender -b -P elf.py"""
import bpy, math, os
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def srgb(h):
    def lin(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(lin(((h >> s) & 255) / 255) for s in (16, 8, 0)) + (1,)

def mat(name, color, rough=0.5, metal=0.0, coat=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(color)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    if emit:
        b.inputs['Emission Color'].default_value = srgb(color)
        b.inputs['Emission Strength'].default_value = emit
    return m

SKIN = mat('skin', 0xffd3b5, 0.55)
BLUSH = mat('blush', 0xff9a9a, 0.7)
HAIR = mat('hair', 0xb4602c, 0.45)
EYE = mat('eye', 0x2a150e, 0.08, coat=1)
IRIS = mat('iris', 0x7a3f22, 0.15, coat=1)
WHITE = mat('white', 0xfffaf2, 0.75)
SHINE = mat('shine', 0xffffff, 0.2, emit=1.5)
MOUTH = mat('mouth', 0x8c2f36, 0.5)
RED = mat('red', 0xd92b45, 0.6)
GREEN = mat('green', 0x1f9e63, 0.6)
GOLD = mat('gold', 0xf2bb45, 0.25, metal=0.9)
BOOT = mat('boot', 0x5a2a22, 0.35, coat=0.4)

def empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None); scene.collection.objects.link(e)
    e.location = Vector(loc) - (world_pos(parent) if parent else Vector())
    e.parent = parent
    return e

def world_pos(o):
    p = Vector()
    while o:
        p += o.location; o = o.parent
    return p

def finish(o, m, parent, smooth=True):
    o.data.materials.clear(); o.data.materials.append(m)
    if smooth:
        for poly in o.data.polygons: poly.use_smooth = True
    bpy.context.view_layer.update()
    o.parent = parent
    o.matrix_parent_inverse.identity()
    o.location = o.location - world_pos(parent)
    return o

def ball(parent, m, loc, scale, rot=(0, 0, 0), seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, m, parent)

def tube(parent, m, pts, radii, res=20):
    """A soft tapered tube through pts, with rounded ends."""
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = 1.0; cu.bevel_resolution = 8; cu.resolution_u = res; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for p, co, r in zip(sp.bezier_points, pts, radii):
        p.co = co; p.radius = r; p.handle_left_type = p.handle_right_type = 'AUTO'
    o = bpy.data.objects.new('t', cu); scene.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.object
    finish(o, m, parent)
    for co, r in ((pts[0], radii[0]), (pts[-1], radii[-1])):
        if r > 0.01: ball(parent, m, co, (r * 0.99,) * 3, seg=24)
    return o

def ring(parent, m, loc, R, r, scale=(1, 1, 1), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(location=loc, rotation=rot, major_radius=R, minor_radius=r,
                                     major_segments=64, minor_segments=20)
    o = bpy.context.object; o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, m, parent)

root = empty('Elf', (0, 0, 0))

# legs: striped tights and curly boots
for side, name in ((-1, 'LegL'), (1, 'LegR')):
    leg = empty(name, (side * 0.13, 0, 0.36), root)
    for i in range(5):
        z = 0.36 - i * 0.055
        ball(leg, RED if i % 2 else WHITE, (side * 0.13, 0, z), (0.088, 0.088, 0.042))
    ball(leg, BOOT, (side * 0.135, -0.05, 0.085), (0.12, 0.17, 0.085))
    tube(leg, BOOT, [(side * 0.135, -0.15, 0.08), (side * 0.14, -0.25, 0.09), (side * 0.14, -0.27, 0.17)],
         [0.07, 0.04, 0.018])
    ball(leg, GOLD, (side * 0.14, -0.26, 0.19), (0.032,) * 3)
    ring(leg, GOLD, (side * 0.133, 0, 0.14), 0.085, 0.022)

# body: pear-shaped tunic
body = empty('Body', (0, 0, 0.35), root)
tube(body, RED, [(0, 0, 0.36), (0, 0, 0.47), (0, 0, 0.62), (0, 0, 0.74)], [0.25, 0.235, 0.17, 0.12])
for i in range(12):  # scalloped hem
    a = i / 12 * math.tau
    ball(body, RED, (math.cos(a) * 0.228, math.sin(a) * 0.228, 0.355), (0.06, 0.06, 0.042), seg=24)
ring(body, BOOT, (0, 0, 0.46), 0.232, 0.028)
ball(body, GOLD, (0, -0.262, 0.46), (0.055, 0.025, 0.048))
for i in range(9):  # petal collar
    a = i / 9 * math.tau
    ball(body, GREEN, (math.cos(a) * 0.15, math.sin(a) * 0.15, 0.68), (0.095, 0.095, 0.035),
         rot=(math.sin(a) * 0.45, -math.cos(a) * 0.45, 0), seg=24)
ball(body, GOLD, (0, -0.215, 0.63), (0.04,) * 3)

# arms with puffy cuffs and mittens
for side, name in ((-1, 'ArmL'), (1, 'ArmR')):
    arm = empty(name, (side * 0.17, 0, 0.66), root)
    tube(arm, RED, [(side * 0.15, 0, 0.66), (side * 0.27, -0.01, 0.57), (side * 0.32, -0.02, 0.46)],
         [0.075, 0.068, 0.062])
    ring(arm, WHITE, (side * 0.322, -0.02, 0.45), 0.055, 0.032, rot=(0, -side * 0.45, 0))
    ball(arm, GREEN, (side * 0.345, -0.025, 0.385), (0.08, 0.075, 0.09))
    ball(arm, GREEN, (side * 0.3, -0.085, 0.405), (0.038, 0.038, 0.048))

# head
HC = Vector((0, 0, 1.17))
head = empty('Head', (0, 0, 0.76), root)
skull = ball(head, SKIN, HC, (0.5, 0.46, 0.44), seg=80)
for v in skull.data.vertices:  # chubby cheeks, soft chin
    z = v.co.z / 0.44
    if z < 0.1:
        k = math.sin(min(1, (0.1 - z) / 1.1) * math.pi)
        v.co.x *= 1 + 0.07 * k
        if v.co.y < 0: v.co.y *= 1 + 0.05 * k
skull.data.update()

def face(x, z, lift=0.0):
    """Point on the front of the head at x, z, plus its outward normal."""
    local_o = Vector((x, -2, z - HC.z))
    hit, loc, nor, _ = skull.ray_cast(local_o, Vector((0, 1, 0)))
    return loc + HC + nor * lift, nor

def decal(m, x, z, w, h, depth, lift=0.0):
    p, n = face(x, z, lift)
    q = Vector((0, -1, 0)).rotation_difference(n)
    return ball(head, m, p, (w, depth, h), rot=q.to_euler(), seg=32)

for side in (-1, 1):
    x = side * 0.19
    decal(EYE, x, 1.12, 0.088, 0.112, 0.04, -0.008)
    decal(IRIS, x, 1.085, 0.058, 0.058, 0.012, 0.028)
    decal(EYE, x, 1.095, 0.036, 0.042, 0.01, 0.038)
    p, n = face(x - 0.03, 1.165, 0.052); ball(head, SHINE, p, (0.029, 0.012, 0.033), seg=16)
    p, n = face(x + 0.033, 1.075, 0.05); ball(head, SHINE, p, (0.013, 0.008, 0.013), seg=12)
    decal(BLUSH, side * 0.32, 0.99, 0.075, 0.042, 0.008, 0.0)
    pts = [face(side * a, b, 0.012)[0] for a, b in ((0.12, 1.285), (0.19, 1.315), (0.26, 1.29))]
    tube(head, HAIR, pts, [0.012, 0.017, 0.01])
    # ears
    tube(head, SKIN, [(side * 0.45, 0.02, 1.1), (side * 0.62, 0.03, 1.15), (side * 0.76, 0.05, 1.27)],
         [0.11, 0.075, 0.012])
    tube(head, BLUSH, [(side * 0.49, -0.045, 1.11), (side * 0.6, -0.04, 1.15), (side * 0.69, -0.005, 1.22)],
         [0.05, 0.036, 0.008])
decal(SKIN, 0, 1.035, 0.038, 0.032, 0.035, 0.004)
pts = [face(a, b, 0.008)[0] for a, b in ((-0.07, 0.955), (-0.035, 0.928), (0, 0.92), (0.035, 0.928), (0.07, 0.955))]
tube(head, MOUTH, pts, [0.009, 0.015, 0.017, 0.015, 0.009])

# hair: back of head and swept tufts
ball(head, HAIR, (0, 0.07, 1.22), (0.515, 0.455, 0.43))
for x0, x1, z1 in ((-0.16, -0.36, 1.30), (-0.05, -0.19, 1.34), (0.07, -0.02, 1.36), (0.18, 0.34, 1.33)):
    top, _ = face(x0, 1.50, 0.0); mid, _ = face((x0 + x1) / 2, 1.43, 0.035); tip, _ = face(x1, z1, 0.03)
    tube(head, HAIR, [top, mid, tip], [0.085, 0.072, 0.008])
for side in (-1, 1):
    tube(head, HAIR, [(side * 0.40, -0.14, 1.42), (side * 0.49, -0.13, 1.22), (side * 0.45, -0.17, 1.03)],
         [0.075, 0.055, 0.008])

# floppy hat
tube(head, GREEN, [(0, 0.04, 1.47), (0.01, 0.07, 1.72), (0.12, 0.1, 1.95), (0.36, 0.09, 1.96), (0.55, 0.04, 1.73)],
     [0.4, 0.27, 0.16, 0.085, 0.035])
ring(head, WHITE, (0, 0.03, 1.49), 0.405, 0.078, scale=(1, 0.95, 1), rot=(-0.16, 0, 0))
for i in range(36):  # fluffy trim
    a = i / 36 * math.tau
    y = math.sin(a) * 0.405 * 0.95
    ball(head, WHITE, (math.cos(a) * 0.405, 0.03 + y, 1.49 - y * 0.16 + 0.012 * (i % 3)), (0.066,) * 3, seg=12)
ball(head, GOLD, (0.57, 0.035, 1.66), (0.082,) * 3)
ring(head, BOOT, (0.57, 0.035, 1.66), 0.082, 0.007)

bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'elf.glb'), export_format='GLB', export_yup=True,
                          export_apply=True)

# preview render
scene.render.engine = 'CYCLES'
scene.cycles.samples = 48
scene.render.resolution_x = 900; scene.render.resolution_y = 700
w = bpy.data.worlds.new('w'); scene.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = srgb(0x31406b); bg.inputs['Strength'].default_value = 0.8
def light(loc, energy, color, size=2):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = energy; l.size = size; l.color = color
    o = bpy.data.objects.new('l', l); scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 1)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
light((-2.5, -3, 3), 130, (1, 0.93, 0.85)); light((3, -2, 1.5), 45, (0.8, 0.87, 1)); light((1.5, 2.5, 2.8), 110, (1, 0.75, 0.5))
cam = bpy.data.cameras.new('c'); cam.lens = 75
c = bpy.data.objects.new('c', cam); scene.collection.objects.link(c); scene.camera = c
c.location = (1.5, -5.4, 1.75)
c.rotation_euler = (Vector((0.03, 0, 1.03)) - c.location).to_track_quat('-Z', 'Y').to_euler()
scene.render.filepath = os.path.join(OUT, 'elf-preview.png')
bpy.ops.render.render(write_still=True)
