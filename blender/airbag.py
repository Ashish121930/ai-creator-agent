SCENE = "none"
import os, math
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "b3d_common.py")).read()
exec(_src.split("# ================= SCENES")[0])

sc.frame_end = 360
# ---------------- materials ----------------
M_WHEEL = cast_steel("wheel", (0.03, 0.03, 0.032), (0.3, 0.5, 0.75), 0.0)
M_COVER = cast_steel("cover", (0.025, 0.025, 0.028), (0.3, 0.5, 0.75), 0.0)
M_STEEL = cast_steel("steel", (0.30, 0.30, 0.31), (1.0, 0.75, 0.4), 0.05)
M_PEL = glow("pel", (1.0, 0.42, 0.06), 14.0)
M_SENS = glow("sens", (1.0, 0.12, 0.05), 12.0)
M_PULSE = glow("pulse", (1.0, 0.3, 0.08), 30.0)
M_GAS = glow("gas", (0.65, 0.85, 1.0), 10.0)
M_WIRE = simple("wire", (0.05, 0.04, 0.035), 0.5, 0.3)
M_DASH = simple("dash", (0.012, 0.012, 0.014), 0.8)
M_DUMMY = simple("dummy", (0.85, 0.62, 0.12), 0.45, 0.1)
M_DK = simple("dk", (0.03, 0.03, 0.03), 0.4)
M_BAG = bpy.data.materials.new("bag"); M_BAG.use_nodes = True
_pb = M_BAG.node_tree.nodes["Principled BSDF"]; _pb.inputs["Base Color"].default_value = (0.36, 0.36, 0.35, 1)
_pb.inputs["Roughness"].default_value = 0.75; _pb.inputs["Sheen Weight"].default_value = 0.6
_pb.inputs["Subsurface Weight"].default_value = 0.08

grid_floor(40, 0.0, 0.010, 0.035)
Z0 = 1.0
# ---------------- steering wheel group (local +Z faces the driver) ----------------
wg = bpy.data.objects.new("wheelgrp", None); sc.collection.objects.link(wg)
wg.location = (0, 0, Z0); wg.rotation_euler = (math.radians(70), 0, 0)
def G(o): o.parent = wg; return o
bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.019, major_segments=64, minor_segments=16, location=(0, 0, 0))
rim = G(bpy.context.object); rim.data.materials.append(M_WHEEL); bpy.ops.object.shade_smooth()
for ang in (90, 210, 330):
    a = math.radians(ang)
    sp = box("spoke", (0.12 * math.cos(a), 0.12 * math.sin(a), -0.01), (0.12, 0.035, 0.018), M_WHEEL, None, 0.006)
    sp.rotation_euler = (0, 0, a); G(sp)
G(cyl("hubcup", (0, 0, -0.02), 0.085, 0.05, M_WHEEL))
G(cyl("column", (0, 0, -0.25), 0.03, 0.42, M_WHEEL))
# inflator + pellets
G(cyl("inflator", (0, 0, 0.0), 0.04, 0.032, M_STEEL))
pels = []
for i in range(9):
    a = 2 * math.pi * i / 9; r = 0.022 if i else 0.0
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.006, location=(r * math.cos(a), r * math.sin(a), 0.018))
    o = G(bpy.context.object); o.data.materials.append(M_PEL); pels.append(o)
# cover flaps (hinge top & bottom), shapely half-discs
flaps = []
for side in (1, -1):
    hp = bpy.data.objects.new("hinge", None); sc.collection.objects.link(hp); G(hp); hp.location = (0, side * 0.075, 0.028)
    half = Point(0, 0).buffer(0.078).intersection(sbox(-1, -1 if side < 0 else 0, 1, 1 if side < 0 else 0)) if False else None
    poly = Point(0, -side * 0.075).buffer(0.078).intersection(sbox(-0.2, -0.075 if side > 0 else 0.0, 0.2, 0.0 if side > 0 else 0.075))
    fl = prism("flap", affinity.translate(poly, 0, 0), 0.0, 0.012, M_COVER, 0.002, 2); fl.parent = hp
    flaps.append((hp, side))
# bag
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=64, ring_count=32, location=(0, 0, 0))
bag = G(bpy.context.object); bag.data.materials.append(M_BAG); bpy.ops.object.shade_smooth()
tex = bpy.data.textures.new("wr", "CLOUDS"); tex.noise_scale = 0.35
dm = bag.modifiers.new("disp", "DISPLACE"); dm.texture = tex; dm.strength = 0.12; dm.mid_level = 0.5
# gas particles
gas = []
for i in range(14):
    random.seed(i + 3); a = random.uniform(0, 6.28); r = random.uniform(0.05, 0.16)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.008, location=(0, 0, 0.02))
    o = G(bpy.context.object); o.data.materials.append(M_GAS); gas.append((o, (r * math.cos(a), r * math.sin(a), random.uniform(0.08, 0.2))))

# ---------------- car context ----------------
box("dash", (0, 0.42, Z0 - 0.12), (1.8, 0.35, 0.12), M_DASH, None, 0.03)
box("firewall", (0, 0.62, Z0 - 0.35), (1.8, 0.06, 0.6), M_DASH, None, 0.02)
sens = box("sensor", (0, 1.45, 0.55), (0.06, 0.05, 0.04), M_SENS, None, 0.005)
box("bumper", (0, 1.6, 0.5), (1.4, 0.12, 0.16), M_WHEEL, None, 0.02)
# wire path (sensor -> under dash -> column)
WP = [(0, 1.45, 0.55), (0, 1.0, 0.55), (0, 0.55, 0.7), (0, 0.25, 0.83), (0, 0.06, Z0 - 0.16)]
for (a, b) in zip(WP, WP[1:]):
    va, vb = Vector(a), Vector(b); mid = (va + vb) / 2; d = vb - va
    o = cyl("wire", tuple(mid), 0.006, d.length, M_WIRE)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.022, location=WP[0]); pulse = bpy.context.object; pulse.data.materials.append(M_PULSE)

# ---------------- crash dummy (driver) ----------------
dg = bpy.data.objects.new("dummy", None); sc.collection.objects.link(dg); dg.location = (0, -0.62, Z0 + 0.12)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.095, location=(0, 0, 0)); hd = bpy.context.object; hd.parent = dg; hd.scale = (0.9, 1.0, 1.12); hd.data.materials.append(M_DUMMY); bpy.ops.object.shade_smooth()
for sx in (-1, 1):  # dummy target markers
    bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=0.004, location=(sx * 0.084, 0.0, 0.02), rotation=(0, math.radians(90), 0)); m = bpy.context.object; m.parent = dg; m.data.materials.append(M_DK)
cyl("neck", (0, 0.03, -0.14), 0.035, 0.1, M_DK, dg)
torso = cyl("torso", (0, 0.07, -0.42), 0.17, 0.46, M_DUMMY, dg); torso.scale = (1.0, 0.62, 1.0)
for sx in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, location=(sx * 0.17, 0.07, -0.2)); o = bpy.context.object; o.parent = dg; o.data.materials.append(M_DUMMY); bpy.ops.object.shade_smooth()
box("seat", (0, -0.86, Z0 - 0.42), (0.6, 0.12, 0.9), M_DK, None, 0.04)

# ---------------- animation ----------------
def kv(ob, path, f, val, idx=None): key(ob, path, f, val, idx)
# x-ray reveal of wheel hub (A shot)
for m in (M_COVER, M_WHEEL): keynode(m, 1, 0.0); keynode(m, 40, 0.0); keynode(m, 80, 0.75)
keyglow(M_PEL, 60, 100)
for m in (M_PEL,):
    pb = m.node_tree.nodes["PB"]
    for f, s in ((100, 3.0), (120, 1.5), (164, 1.5), (166, 40.0), (180, 6.0), (220, 0.0)):
        pb.inputs["Emission Strength"].default_value = s; pb.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
# sensor + pulse
keyglow(M_SENS, 150, 152)
pb = M_PULSE.node_tree.nodes["PB"]
for f, s in ((1, 0), (150, 0), (151, 30), (164, 30), (166, 0)):
    pb.inputs["Emission Strength"].default_value = s; pb.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
segf = [150, 153, 157, 161, 164]
for f, p_ in zip(segf, WP):
    pulse.location = p_; pulse.keyframe_insert("location", frame=f)
pulse.scale = (0, 0, 0); pulse.keyframe_insert("scale", frame=149); pulse.keyframe_insert("scale", frame=166)
pulse.scale = (1, 1, 1); pulse.keyframe_insert("scale", frame=150); pulse.keyframe_insert("scale", frame=164)
# flaps open
for hp, side in flaps:
    kv(hp, "rotation_euler", 1, 0.0, 0); kv(hp, "rotation_euler", 166, 0.0, 0); kv(hp, "rotation_euler", 171, math.radians(-115 * side), 0)
# bag inflate (local): from tiny to full ellipsoid in front of hub
def bagk(f, s, cz, disp):
    bag.scale = s; bag.keyframe_insert("scale", frame=f)
    bag.location = (0, 0, cz); bag.keyframe_insert("location", frame=f)
    dm.strength = disp; dm.keyframe_insert("strength", frame=f)
bagk(1, (0.001, 0.001, 0.001), 0.02, 0.12); bagk(166, (0.001, 0.001, 0.001), 0.02, 0.12)
bagk(169, (0.12, 0.12, 0.06), 0.07, 0.10); bagk(173, (0.26, 0.26, 0.14), 0.16, 0.05); bagk(177, (0.30, 0.30, 0.17), 0.19, 0.045)
bagk(190, (0.30, 0.30, 0.15), 0.18, 0.05); bagk(196, (0.31, 0.31, 0.12), 0.16, 0.03); bagk(260, (0.22, 0.22, 0.08), 0.12, 0.06)
# gas streams
for o, (x, y, zz) in gas:
    o.scale = (0, 0, 0); o.keyframe_insert("scale", frame=165); o.keyframe_insert("scale", frame=182)
    o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=166); o.keyframe_insert("scale", frame=180)
    o.location = (0, 0, 0.02); o.keyframe_insert("location", frame=166)
    o.location = (x, y, zz); o.keyframe_insert("location", frame=178)
# dummy lurches forward into the bag
kv(dg, "location", 1, -0.62, 1); kv(dg, "location", 152, -0.62, 1); kv(dg, "location", 186, -0.44, 1); kv(dg, "location", 200, -0.47, 1); kv(dg, "location", 240, -0.55, 1)
kv(dg, "rotation_euler", 152, 0.0, 0); kv(dg, "rotation_euler", 186, math.radians(-14), 0); kv(dg, "rotation_euler", 240, math.radians(-4), 0)
# small whole-car jolt at impact
for f, dy in ((149, 0.0), (151, 0.03), (154, -0.01), (158, 0.0)):
    kv(wg, "location", f, dy, 1)

# ---------------- lights + camera ----------------
T = (0, 0, Z0)
area((1.4, -1.6, 2.2), 180, 1.4, (1.0, 0.88, 0.75), T); area((-1.8, -0.4, 1.6), 90, 2.0, (0.5, 0.68, 1.0), T)
area((0.2, 1.2, 2.6), 90, 1.5, (1.0, 1.0, 1.0), T); area((0, -2.6, 0.6), 40, 3.0, (1.0, 0.85, 0.7), T)
cam, tgt = camera(42, 2.4)
def cp(f, loc, tl):
    cam.location = loc; cam.keyframe_insert("location", frame=f); tgt.location = tl; tgt.keyframe_insert("location", frame=f)
cp(1, (0.75, -0.55, 1.45), (0, 0, Z0))              # 3/4 on wheel, dark
cp(60, (0.5, -0.5, 1.35), (0, 0, Z0))            # pushing in, x-ray
cp(120, (0.22, -0.45, 1.22), (0, 0.02, Z0 - 0.02)) # close on glowing charge
cp(140, (2.3, -0.3, 1.35), (0, 0.35, Z0 - 0.1))    # side view: sensor, wire, dummy
cp(162, (2.1, -0.25, 1.3), (0, 0.2, Z0 - 0.05))
cp(175, (1.2, -0.55, 1.2), (0, -0.1, Z0))          # inflate close
cp(200, (1.05, -0.6, 1.18), (0, -0.25, Z0))
cp(360, (1.6, -1.2, 1.5), (0, -0.15, Z0))
render({"charge": pels[0], "sensor": sens, "bag": bag, "head": hd, "pulse": pulse})
