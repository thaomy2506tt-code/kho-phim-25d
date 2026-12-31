# -*- coding: utf-8 -*-
"""voi_chop_tree.py — Bản Blender thử: Vối đi bộ ra rừng thông rồi chặt cây (6 giây, 180 frame @30fps).
Chạy headless: blender -b --python voi_chop_tree.py -- <outdir>
Render: Eevee (Next nếu có), 540x960 dọc. Camera bám theo Vối như phim 2D.
"""
import bpy
import math
import os
import sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "blender_frames"
os.makedirs(OUT, exist_ok=True)

# ---------- dọn cảnh mặc định ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderEngine.__subclasses__()] or True else "BLENDER_EEVEE"
try:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
except Exception:
    scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 180
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.join(OUT, "frame_")

world = bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.45, 0.62, 0.78, 1.0)
bg.inputs[1].default_value = 0.55


def mat(name, rgb, rough=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    return m


M_GRASS = mat("grass", (0.32, 0.52, 0.24))
M_DIRT = mat("dirt", (0.76, 0.64, 0.42))
M_BARK = mat("bark", (0.38, 0.24, 0.13))
M_PINE = mat("pine", (0.16, 0.34, 0.18))
M_PINE2 = mat("pine2", (0.22, 0.42, 0.20))
M_SKIN = mat("skin", (0.96, 0.82, 0.62))
M_HAIR = mat("hair", (0.05, 0.04, 0.05))
M_COAT = mat("coat", (0.45, 0.30, 0.16))
M_PANTS = mat("pants", (0.30, 0.22, 0.14))
M_AXE_WOOD = mat("axewood", (0.55, 0.36, 0.18))
M_STEEL = mat("steel", (0.65, 0.68, 0.72), rough=0.35)
M_ROCK = mat("rock", (0.55, 0.53, 0.48), rough=1.0)


def box(name, loc, scale, material, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o


def cyl(name, loc, radius, depth, material, parent=None, rot=(0, 0, 0), verts=14):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if material:
        o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o


def sph(name, loc, radius, material, parent=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    if material:
        o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o


def cone(name, loc, r1, depth, material, parent=None, verts=12):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=0.0, depth=depth, location=loc)
    o = bpy.context.active_object
    o.name = name
    if material:
        o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o


def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o


def key(obj, frame, loc=None, rot=None, scale=None):
    if loc is not None:
        obj.location = loc
        obj.keyframe_insert("location", frame=frame)
    if rot is not None:
        obj.rotation_euler = rot
        obj.keyframe_insert("rotation_euler", frame=frame)
    if scale is not None:
        obj.scale = scale
        obj.keyframe_insert("scale", frame=frame)


# ---------- mặt đất + đường mòn + bãi trống ----------
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
ground = bpy.context.active_object
ground.name = "Ground"
ground.data.materials.append(M_GRASS)
cyl("Clearing", (0, 0, 0.012), 3.4, 0.024, M_DIRT)
path = box("Path", (0, 0.0, 0.015), (26, 1.1, 0.03), M_DIRT)
path.scale = (1, 1, 1)


def make_pine(x, y, s=1.0, seed=1, hero=False):
    root = empty(f"Pine{seed}", (x, y, 0))
    cyl("Trunk", (0, 0, 0.9 * s), 0.13 * s, 1.8 * s, M_BARK, parent=root)
    for i, (z, r) in enumerate(((1.7, 1.05), (2.5, 0.8), (3.25, 0.52))):
        cone("Canopy", (0, 0, z * s), r * s, 1.5 * s, M_PINE if i % 2 == 0 else M_PINE2, parent=root)
    return root


# rừng nền hai hàng (sau lưng + rìa)
import random
rng = random.Random(7)
for i in range(16):
    make_pine(-9 + i * 1.25 + rng.uniform(-0.3, 0.3), rng.uniform(2.2, 4.2), s=rng.uniform(0.85, 1.35), seed=100 + i)
for i in range(7):
    make_pine(-8 + i * 2.6 + rng.uniform(-0.4, 0.4), rng.uniform(-3.4, -2.2), s=rng.uniform(0.9, 1.4), seed=140 + i)
for i in range(10):
    sph("Bush", (rng.uniform(-8, 8), rng.uniform(-2.4, 2.4), 0.32), rng.uniform(0.28, 0.5), M_PINE2, scale=(1, 1, 0.65))
for i in range(8):
    sph("Rock", (rng.uniform(-8, 8), rng.uniform(-2.8, 2.8), 0.16), rng.uniform(0.14, 0.34), M_ROCK, scale=(1.2, 1, 0.7))

# cây bị đốn (hero) tại x=2.3 với pivot gốc để ngã
hero_root = empty("HeroTreePivot", (2.3, 0.55, 0))
cyl("HeroTrunk", (0, 0, 1.05), 0.17, 2.1, M_BARK, parent=hero_root)
for i, (z, r) in enumerate(((2.0, 1.25), (2.95, 0.95), (3.8, 0.6))):
    cone("HeroCanopy", (0, 0, z), r, 1.8, M_PINE if i % 2 == 0 else M_PINE2, parent=hero_root)
# khúc gỗ rơi sau khi cây ngã (scale 0 -> hiện)
logs = []
for i in range(3):
    lg = cyl(f"Log{i}", (3.1 + i * 0.75, 0.55, 0.18), 0.16, 1.15, M_BARK, rot=(0, math.radians(90), 0))
    logs.append(lg)
stump = cyl("Stump", (2.3, 0.55, 0.22), 0.2, 0.44, M_BARK)
for lg in logs:
    key(lg, 165, scale=(0.01, 0.01, 0.01))
    key(lg, 172, scale=(1, 1, 1))

# ---------- Vối ----------
voi = empty("VoiRoot", (-2.4, 0.0, 0))
torso = cyl("Torso", (0, 0, 1.12), 0.34, 0.95, M_COAT, parent=voi)
torso.scale = (1, 0.78, 1)
head = sph("Head", (0.02, 0, 1.95), 0.36, M_SKIN, parent=voi, scale=(1, 0.92, 1.05))
for i in range(6):
    cone("Hair", (-0.2 + (i % 3) * 0.18, -0.16 + (i // 3) * 0.3, 2.28), 0.09, 0.34, M_HAIR, parent=voi)
for sgn in (-1, 1):
    sph("Eye", (0.3, sgn * 0.15, 2.02), 0.055, M_HAIR, parent=voi)

leg_pivots = []
for sgn, nm in ((-1, "LegNear"), (1, "LegFar")):
    piv = empty(nm + "Pivot", (0, sgn * 0.17, 0.82), parent=voi)
    cyl(nm, (0, 0, -0.42), 0.11, 0.84, M_PANTS, parent=piv)
    box(nm + "Foot", (0.1, 0, -0.82), (0.3, 0.16, 0.09), M_HAIR, parent=piv)
    leg_pivots.append(piv)

arm_pivots = []
for sgn, nm in ((-1, "ArmNear"), (1, "ArmFar")):
    piv = empty(nm + "Pivot", (0.02, sgn * 0.43, 1.48), parent=voi)
    cyl(nm, (0, 0, -0.38), 0.095, 0.76, M_COAT, parent=piv)
    sph(nm + "Hand", (0, 0, -0.78), 0.11, M_SKIN, parent=piv)
    arm_pivots.append(piv)

# rìu gắn tay gần (phải, hướng camera -Y là tay gần)
arm_near = arm_pivots[0]
axe_root = empty("AxeRoot", (0, 0, -0.78), parent=arm_near)
cyl("AxeHandle", (0.1, 0, -0.28), 0.045, 0.85, M_AXE_WOOD, parent=axe_root, rot=(0, math.radians(18), 0))
box("AxeHead", (0.22, 0, -0.62), (0.34, 0.05, 0.22), M_STEEL, parent=axe_root, rot=(0, math.radians(18), 0))

# ---------- ánh sáng + camera ----------
sun_data = bpy.data.lights.new("Sun", type="SUN")
sun_data.energy = 3.2
sun_data.angle = 0.25
sun = bpy.data.objects.new("Sun", sun_data)
bpy.context.collection.objects.link(sun)
sun.rotation_euler = (math.radians(52), 0, math.radians(-35))

cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 38
cam = bpy.data.objects.new("Cam", cam_data)
bpy.context.collection.objects.link(cam)
scene.camera = cam


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


# ---------- animation ----------
# Vối đi từ x-2.4 tới x0.85 (cách cây 2.3 khoảng 1.45) trong 55 frame, chân đánh nhịp theo tốc độ
key(voi, 1, loc=(-2.4, 0, 0))
key(voi, 55, loc=(0.85, 0, 0))
key(voi, 180, loc=(0.85, 0, 0))
for f in range(1, 56, 3):
    ph = (f - 1) / 54.0
    x = -2.4 + (0.85 + 2.4) * ph
    key(voi, f, loc=(x, 0, 0.05 * abs(math.sin(f * 0.85))))
    sw = 0.55 * math.sin(f * 0.85)
    key(leg_pivots[0], f, rot=(0, sw, 0))
    key(leg_pivots[1], f, rot=(0, -sw, 0))
    key(arm_pivots[1], f, rot=(0, -sw * 0.7, 0))  # tay xa đánh theo chân
for piv in leg_pivots:
    key(piv, 60, rot=(0, 0, 0))
    key(piv, 180, rot=(0, 0, 0))
# tay gần cầm rìu: giữ thấp lúc đi, giơ lên rồi bổ xuống 5 nhát (65..145)
key(arm_near, 1, rot=(0, 0.25, 0))
key(arm_near, 55, rot=(0, 0.25, 0))
chop_frames = [68, 84, 100, 116, 132]
for cf in chop_frames:
    key(arm_near, cf - 6, rot=(0, -2.15, 0))   # giơ rìu lên sau
    key(arm_near, cf, rot=(0, 0.85, 0))        # bổ xuống thân cây
    key(arm_near, cf + 4, rot=(0, 0.55, 0))    # giật nhẹ lại
key(arm_near, 150, rot=(0, 0.3, 0))
key(arm_near, 180, rot=(0, 0.3, 0))
# tay xa giữ thăng bằng theo nhịp bổ
for cf in chop_frames:
    key(arm_pivots[1], cf - 6, rot=(0, 0.5, 0))
    key(arm_pivots[1], cf, rot=(0, -0.7, 0))
key(arm_pivots[1], 180, rot=(0, 0.1, 0))
# cây rung mỗi nhát rồi ngã ở 150->178
for cf in chop_frames:
    key(hero_root, cf, rot=(0, 0.035, 0))
    key(hero_root, cf + 3, rot=(0, -0.02, 0))
key(hero_root, 1, rot=(0, 0, 0))
key(hero_root, 148, rot=(0, 0, 0))
key(hero_root, 178, rot=(0, -1.48, 0))
key(hero_root, 180, rot=(0, -1.48, 0))
# camera bám theo Vối: các mốc khóa tay tính từ vị trí Vối tại thời điểm đó
for fr, vx in ((1, -2.4), (55, 0.85), (110, 0.85), (180, 0.85)):
    cam.location = (vx - 0.6, -8.6, 2.5)
    look_at(cam, (vx + 1.1, 0.3, 1.25))
    cam.keyframe_insert("location", frame=fr)
    cam.keyframe_insert("rotation_euler", frame=fr)

scene.frame_set(1)
bpy.ops.render.render(animation=True)
print("RENDER DONE ->", OUT)
