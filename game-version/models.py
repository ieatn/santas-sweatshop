"""Builds santa.glb and a sad elf.glb, reusing the elf's helpers. Run: blender -b -P santa/models.py"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, '..', 'elf.py')).read()

# the sad elf: frown, worried brows, no render
sad = src[:src.index('# preview render')]
for a, b in [("(-0.07, 0.955), (-0.035, 0.928), (0, 0.92), (0.035, 0.928), (0.07, 0.955)",
              "(-0.07, 0.915), (-0.035, 0.94), (0, 0.948), (0.035, 0.94), (0.07, 0.915)"),
             ("(0.12, 1.285), (0.19, 1.315), (0.26, 1.29)", "(0.11, 1.335), (0.19, 1.3), (0.27, 1.265)"),
             ("OUT, 'elf.glb'", "OUT, 'elf.glb'")]:
    assert a in sad, a
    sad = sad.replace(a, b)
exec(compile(sad, 'elf', 'exec'), {'__file__': os.path.join(HERE, 'elf.py')})

santa = src[:src.index('root = empty')] + '''
root = empty('Santa', (0, 0, 0))
SUIT = mat('suit', 0xc8142c, 0.6); BEARD = mat('beard', 0xfffaf0, 0.85); BLACK = mat('black', 0x1c1412, 0.35, coat=0.5)
for s in (-1, 1):
    ball(root, BLACK, (s * 0.2, -0.08, 0.1), (0.17, 0.24, 0.11))
    tube(root, SUIT, [(s * 0.2, 0, 0.45), (s * 0.2, -0.02, 0.18)], [0.17, 0.14])
    tube(root, SUIT, [(s * 0.42, 0, 1.05), (s * 0.68, -0.08, 0.86), (s * 0.66, -0.25, 0.66)], [0.17, 0.14, 0.11])
    ring(root, BEARD, (s * 0.66, -0.25, 0.68), 0.09, 0.055, rot=(0.4, 0, 0))
    ball(root, GREEN, (s * 0.66, -0.3, 0.57), (0.11, 0.11, 0.12))
ball(root, SUIT, (0, 0, 0.74), (0.6, 0.54, 0.54))
ring(root, BLACK, (0, 0, 0.64), 0.575, 0.06, scale=(1, 0.91, 1))
ball(root, GOLD, (0, -0.57, 0.64), (0.13, 0.05, 0.11))
for z in (0.9, 1.04): ball(root, BEARD, (0, -0.5, z), (0.05, 0.04, 0.05))
ball(root, SKIN, (0, 0, 1.55), (0.38, 0.35, 0.34))
for s in (-1, 1):
    ball(root, EYE, (s * 0.13, -0.335, 1.62), (0.045, 0.02, 0.03))
    ball(root, BLUSH, (s * 0.24, -0.29, 1.52), (0.09, 0.05, 0.065))
    tube(root, BEARD, [(s * 0.05, -0.355, 1.7), (s * 0.13, -0.36, 1.73), (s * 0.22, -0.31, 1.69)], [0.03, 0.035, 0.015])
    tube(root, BEARD, [(0, -0.4, 1.46), (s * 0.14, -0.41, 1.45), (s * 0.3, -0.31, 1.49)], [0.07, 0.065, 0.015])
ball(root, BLUSH, (0, -0.39, 1.53), (0.07, 0.07, 0.065))
import random; random.seed(4)
for i in range(90):
    u = random.uniform(-1, 1); v = random.random()
    w = 0.36 * (1 - v * 0.65)
    ball(root, BEARD, (u * w, -0.34 - 0.2 * v * (1 - u * u * 0.6), 1.38 - v * 0.42 - abs(u) * 0.02), (0.085 - v * 0.02,) * 3, seg=14)
tube(root, SUIT, [(0, 0.02, 1.82), (0.02, 0.06, 2.02), (0.22, 0.08, 2.12), (0.45, 0.04, 1.93)], [0.31, 0.2, 0.11, 0.05])
ring(root, BEARD, (0, 0.01, 1.83), 0.31, 0.075)
ball(root, BEARD, (0.47, 0.03, 1.87), (0.1,) * 3)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'santa.glb'), export_format='GLB', export_yup=True, export_apply=True)
'''
exec(compile(santa, 'santa', 'exec'), {'__file__': os.path.join(HERE, 'santa.py')})

kid = src[:src.index('root = empty')] + '''
root = empty('Kid', (0, 0, 0))
COAT = mat('coat', 0x2f66b0, 0.6); SCARF = mat('scarf', 0xd5203a, 0.7); JEANS = mat('jeans', 0x34405e, 0.8)
for s, n in ((-1, 'LegL'), (1, 'LegR')):
    leg = empty(n, (s * 0.14, 0, 0.45), root)
    tube(leg, JEANS, [(s * 0.14, 0, 0.45), (s * 0.14, 0, 0.16)], [0.11, 0.09])
    ball(leg, BOOT, (s * 0.14, -0.05, 0.09), (0.13, 0.18, 0.1)); ring(leg, WHITE, (s * 0.14, 0, 0.18), 0.09, 0.035)
tube(root, COAT, [(0, 0, 0.5), (0, 0, 0.68), (0, 0, 0.92)], [0.3, 0.27, 0.18])
ring(root, WHITE, (0, 0, 0.48), 0.27, 0.05)
for z in (0.62, 0.76): ball(root, GOLD, (0, -0.29, z), (0.04, 0.025, 0.04))
for s, n in ((-1, 'ArmL'), (1, 'ArmR')):
    arm = empty(n, (s * 0.22, 0, 0.86), root)
    tube(arm, COAT, [(s * 0.22, 0, 0.86), (s * 0.38, -0.01, 0.7), (s * 0.42, -0.02, 0.56)], [0.095, 0.085, 0.07])
    ball(arm, SCARF, (s * 0.43, -0.02, 0.5), (0.09, 0.085, 0.1))
ring(root, SCARF, (0, 0, 0.98), 0.17, 0.085)
tube(root, SCARF, [(0.1, -0.2, 0.96), (0.16, -0.3, 0.8), (0.17, -0.31, 0.62)], [0.075, 0.07, 0.065])
ball(root, SKIN, (0, 0, 1.36), (0.37, 0.34, 0.34))
for s in (-1, 1):
    ball(root, EYE, (s * 0.13, -0.32, 1.36), (0.05, 0.03, 0.065)); ball(root, SHINE, (s * 0.115, -0.35, 1.385), (0.016, 0.01, 0.018))
    ball(root, BLUSH, (s * 0.22, -0.27, 1.27), (0.065, 0.035, 0.04)); ball(root, SKIN, (s * 0.36, 0, 1.35), (0.06, 0.05, 0.08))
tube(root, MOUTH, [(-0.06, -0.335, 1.23), (0, -0.345, 1.205), (0.06, -0.335, 1.23)], [0.01, 0.015, 0.01])
ball(root, HAIR, (0, 0.05, 1.42), (0.385, 0.35, 0.32))
for x in (-0.18, -0.06, 0.07, 0.19): ball(root, HAIR, (x, -0.27, 1.55), (0.09, 0.07, 0.07))
ball(root, GREEN, (0, 0.02, 1.6), (0.36, 0.34, 0.22)); ring(root, WHITE, (0, 0.02, 1.57), 0.33, 0.065); ball(root, WHITE, (0, 0.04, 1.85), (0.11,) * 3)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'kid.glb'), export_format='GLB', export_yup=True, export_apply=True)
'''
exec(compile(kid, 'kid', 'exec'), {'__file__': os.path.join(HERE, 'kid.py')})
