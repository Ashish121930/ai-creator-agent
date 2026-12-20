import bpy, bmesh, math, sys, json, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
F0 = int(argv[0]) if len(argv) > 0 else 1
F1 = int(argv[1]) if len(argv) > 1 else F0
OUT = argv[2] if len(argv) > 2 else "/home/claude/b3d/out"
SAMPLES = int(argv[3]) if len(argv) > 3 else 24
RES = argv[4] if len(argv) > 4 else "1920x1080"
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 216
sc.render.fps = 24
W, H = map(int, RES.split("x"))
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "Medium High Contrast"

# ---------- world ----------
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
bg = wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.012, 0.011, 0.010, 1); bg.inputs[1].default_value = 1.0

# ---------- materials ----------
def steel(name, base=(0.11, 0.115, 0.12), rim=(0.45, 0.75, 1.0)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial")
    pb = N.new("ShaderNodeBsdfPrincipled")
    pb.inputs["Base Color"].default_value = (*base, 1)
    pb.inputs["Metallic"].default_value = 0.85
    pb.inputs["Roughness"].default_value = 0.42
    tr = N.new("ShaderNodeBsdfTransparent")
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.12
    em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (*rim, 1); em.inputs[1].default_value = 1.6
    mixg = N.new("ShaderNodeMixShader")  # ghost body: transparent + rim emission
    L.new(lw.outputs["Facing"], mixg.inputs[0]); L.new(tr.outputs[0], mixg.inputs[1]); L.new(em.outputs[0], mixg.inputs[2])
    mix = N.new("ShaderNodeMixShader"); mix.name = "XRAY"; mix.inputs[0].default_value = 0.0
    L.new(pb.outputs[0], mix.inputs[1]); L.new(mixg.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs[0])
    return m

def glow(name, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); pb = N.new("ShaderNodeBsdfPrincipled")
    pb.inputs["Base Color"].default_value = (*col, 1)
    pb.inputs["Emission Color"].default_value = (*col, 1)
    pb.inputs["Emission Strength"].default_value = 0.0
    pb.inputs["Roughness"].default_value = 0.4
    pb.name = "PB"
    L.new(pb.outputs[0], out.inputs[0]); m["strength"] = strength
    return m

M_HEAD = steel("head"); M_KN = steel("knuckle", (0.30, 0.20, 0.10), (1.0, 0.55, 0.15))
M_LOCK = glow("lock", (0.9, 0.06, 0.03), 1.6)
M_PIN = glow("pin", (0.85, 0.85, 0.85), 1.2)
M_CAR = bpy.data.materials.new("car"); M_CAR.use_nodes = True
pc = M_CAR.node_tree.nodes["Principled BSDF"]; pc.inputs["Base Color"].default_value = (0.16, 0.08, 0.05, 1); pc.inputs["Roughness"].default_value = 0.8

# floor with grid
M_FL = bpy.data.materials.new("floor"); M_FL.use_nodes = True
N = M_FL.node_tree.nodes; L = M_FL.node_tree.links
pf = N["Principled BSDF"]; pf.inputs["Roughness"].default_value = 0.9
tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4, 4, 4)
bk = N.new("ShaderNodeTexBrick")
L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], bk.inputs[0])
bk.inputs["Color1"].default_value = (0.012, 0.011, 0.010, 1); bk.inputs["Color2"].default_value = (0.012, 0.011, 0.010, 1)
bk.inputs["Mortar"].default_value = (0.05, 0.048, 0.045, 1); bk.inputs["Mortar Size"].default_value = 0.012
bk.offset = 0.0; bk.squash = 1.0
bk.inputs["Brick Width"].default_value = 0.5; bk.inputs["Row Height"].default_value = 0.5
L.new(bk.outputs["Color"], pf.inputs["Base Color"])

# ---------- geometry helpers ----------
def prism(name, pts, z0, z1, mat):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bot = [bm.verts.new((x, y, z0)) for x, y in pts]
    top = [bm.verts.new((x, y, z1)) for x, y in pts]
    bm.faces.new(bot[::-1]); bm.faces.new(top)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    ob.data.materials.append(mat)
    bev = ob.modifiers.new("bev", "BEVEL"); bev.width = 0.008; bev.segments = 2; bev.limit_method = "ANGLE"
    return ob

def box(name, c, s, mat, parent=None):
    bpy.ops.mesh.primitive_cube_add(location=c); ob = bpy.context.object; ob.name = name
    ob.scale = (s[0] / 2, s[1] / 2, s[2] / 2); ob.data.materials.append(mat)
    if parent: ob.parent = parent
    return ob

def cyl(name, c, r, h, mat, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=c, vertices=24); ob = bpy.context.object; ob.name = name
    ob.data.materials.append(mat); bpy.ops.object.shade_smooth()
    if parent: ob.parent = parent
    return ob

from shapely.geometry import box as sbox
from shapely.ops import unary_union
def rnd(g, r=0.03): return g.buffer(r, join_style=1).buffer(-2 * r, join_style=1).buffer(r, join_style=1)
KN = list(rnd(unary_union([sbox(-0.10, 0.09, 0.20, 0.25), sbox(0.12, -0.04, 0.22, 0.25)])).simplify(0.002).exterior.coords)[:-1]
HEAD = list(rnd(sbox(-0.42, -0.27, 0.0, 0.27).difference(sbox(-0.115, 0.075, 0.01, 0.265)), 0.025).simplify(0.002).exterior.coords)[:-1]
PIV = (-0.03, 0.17)

def coupler(tag, x, rotz):
    root = bpy.data.objects.new("root" + tag, None); sc.collection.objects.link(root)
    root.location = (x, 0, 0.45); root.rotation_euler = (0, 0, rotz)
    head = prism("head" + tag, HEAD, -0.18, 0.18, M_HEAD); head.parent = root
    sh = box("shank" + tag, (-0.75, 0, 0), (0.95, 0.2, 0.18), M_HEAD, root)
    piv = bpy.data.objects.new("piv" + tag, None); sc.collection.objects.link(piv); piv.parent = root
    piv.location = (PIV[0], PIV[1], 0)
    kn = prism("kn" + tag, [(px - PIV[0], py - PIV[1]) for px, py in KN], -0.15, 0.15, M_KN); kn.parent = piv
    pin = cyl("pin" + tag, (0, 0, 0), 0.022, 0.44, M_PIN, piv)
    lock = box("lock" + tag, (-0.145, 0.16, 0.0), (0.05, 0.10, 0.26), M_LOCK, root)
    return root, piv, lock, (head, sh, kn)

# floor
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); fl = bpy.context.object; fl.data.materials.append(M_FL)

A, pivA, lockA, partsA = coupler("A", 0.0, 0.0)
B, pivB, lockB, partsB = coupler("B", 0.24, math.pi)
B.location.y = 0.0

def key(ob, path, f, val, idx=None):
    if idx is None: setattr(ob, path, val); ob.keyframe_insert(path, frame=f)
    else:
        getattr(ob, path)[idx] = val; ob.keyframe_insert(path, index=idx, frame=f)

# B approaches
key(B, "location", 1, 1.70, 0); key(B, "location", 62, 0.24, 0)
key(B, "location", 150, 0.24, 0); key(B, "location", 168, 0.262, 0); key(B, "location", 186, 0.245, 0)
# A knuckle open -> closed on impact
key(pivA, "rotation_euler", 1, math.radians(62), 2); key(pivA, "rotation_euler", 56, math.radians(62), 2)
key(pivA, "rotation_euler", 70, 0.0, 2)
# lock lifted -> drops
for lk in (lockA,):
    key(lk, "location", 1, 0.17, 2); key(lk, "location", 70, 0.17, 2); key(lk, "location", 80, 0.0, 2)
key(lockB, "location", 1, 0.0, 2)

# x-ray fade + glow
def keynode(mat, f, val):
    n = mat.node_tree.nodes["XRAY"]; n.inputs[0].default_value = val; n.inputs[0].keyframe_insert("default_value", frame=f)
for m in (M_HEAD, M_KN):
    keynode(m, 1, 0.0); keynode(m, 84, 0.0); keynode(m, 104, 0.86)
for m in (M_LOCK, M_PIN):
    pb = m.node_tree.nodes["PB"]; s = m["strength"]
    pb.inputs["Emission Strength"].default_value = 0.0; pb.inputs["Emission Strength"].keyframe_insert("default_value", frame=84)
    pb.inputs["Emission Strength"].default_value = s; pb.inputs["Emission Strength"].keyframe_insert("default_value", frame=104)

# easing
for ob in bpy.data.objects:
    if ob.animation_data and ob.animation_data.action:
        for fc in getattr(ob.animation_data.action, "fcurves", []):
            for kp in fc.keyframe_points: kp.interpolation = "BEZIER"

# ---------- lights ----------
def area(loc, energy, size, col=(1, 1, 1)):
    bpy.ops.object.light_add(type="AREA", location=loc); l = bpy.context.object
    l.data.energy = energy; l.data.size = size; l.data.color = col
    d = Vector((0.13, 0, 0.45)) - l.location; l.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
area((1.2, -1.6, 2.0), 300, 1.2, (1.0, 0.92, 0.82))
area((-2.0, 1.5, 1.8), 160, 2.0, (0.6, 0.75, 1.0))
area((0.2, 0.5, 3.2), 120, 1.5)

# ---------- camera (orbit) ----------
cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 38
cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
tgt = bpy.data.objects.new("tgt", None); sc.collection.objects.link(tgt)
tc_ = cam.constraints.new("TRACK_TO"); tc_.target = tgt; tc_.track_axis = "TRACK_NEGATIVE_Z"; tc_.up_axis = "UP_Y"
def campos(f, ang, r, z, tx):
    cam.location = (0.12 + r * math.sin(ang), -r * math.cos(ang), z); cam.keyframe_insert("location", frame=f)
    tgt.location = (tx, 0, 0.42); tgt.keyframe_insert("location", frame=f)
campos(1, math.radians(-18), 3.4, 1.5, 0.45)
campos(62, math.radians(-8), 2.3, 1.2, 0.13)
campos(110, math.radians(15), 1.7, 1.25, 0.13)
campos(160, math.radians(30), 1.3, 1.9, 0.12)
campos(216, math.radians(5), 0.25, 2.3, 0.12)

# ---------- render ----------
labels = {}
for f in range(F0, F1 + 1):
    sc.frame_set(f)
    sc.render.filepath = f"{OUT}/f_{f:04d}.png"
    bpy.ops.render.render(write_still=True)
    pts = {}
    for nm, ob in (("knuckle", partsA[2]), ("lock", lockA), ("pin", bpy.data.objects["pinA"])):
        p = world_to_camera_view(sc, cam, ob.matrix_world.translation)
        pts[nm] = [p.x, 1 - p.y]
    labels[f] = pts
    print("rendered", f, flush=True)
json.dump(labels, open(f"{OUT}/labels_{F0}_{F1}.json", "w"))
