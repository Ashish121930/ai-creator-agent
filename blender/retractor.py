SCENE = "none"
import os, math
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "b3d_common.py")).read()
exec(_src.split("# ================= SCENES")[0])
from shapely.geometry import Polygon as SP
def prism2(name, poly, z0, z1, mat):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"
    cu.extrude = (z1 - z0) / 2; cu.bevel_depth = 0.003; cu.bevel_resolution = 1
    rings = [poly.exterior] + list(poly.interiors)
    for r in rings:
        c = list(r.coords)[:-1]; sp = cu.splines.new("POLY"); sp.points.add(len(c) - 1)
        for i, (x, y) in enumerate(c): sp.points[i].co = (x, y, 0, 1)
        sp.use_cyclic_u = True
    ob = bpy.data.objects.new(name, cu); sc.collection.objects.link(ob); ob.data.materials.append(mat)
    ob.location = (0, 0, (z0 + z1) / 2)
    return ob

sc.frame_end = 384
TOT = 384
# ---------- materials ----------
M_FRAME = cast_steel("frame", (0.09, 0.09, 0.095), rust=0.1)
M_GEAR = cast_steel("gear", (0.32, 0.31, 0.29), (1.0, 0.8, 0.4), 0.05)
M_SPOOL = cast_steel("spool", (0.16, 0.16, 0.17), rust=0.0)
M_NEAR = cast_steel("near", (0.09, 0.09, 0.095), (0.3, 0.45, 0.6), 0.1)
M_CASE = cast_steel("case", (0.018, 0.018, 0.02), (0.10, 0.16, 0.24), 0.0)
M_PAWL = glow("pawl", (0.9, 0.08, 0.03), 4.0)
M_FLY = glow("fly", (1.0, 0.55, 0.08), 3.0)
M_PEND = glow("pend", (0.25, 0.65, 1.0), 3.0)
M_TOOTH = glow("tooth", (1.0, 0.25, 0.05), 6.0)
# webbing fabric with moving weave stripes
M_WEB = bpy.data.materials.new("web"); M_WEB.use_nodes = True
_N = M_WEB.node_tree.nodes; _L = M_WEB.node_tree.links; _pb = _N["Principled BSDF"]; _pb.inputs["Roughness"].default_value = 0.9
_tc = _N.new("ShaderNodeTexCoord"); _mp = _N.new("ShaderNodeMapping"); _mp.name = "MAP"
_wv = _N.new("ShaderNodeTexWave"); _wv.wave_type = "BANDS"; _wv.bands_direction = "Y"; _wv.inputs["Scale"].default_value = 30
_L.new(_tc.outputs["Object"], _mp.inputs[0]); _L.new(_mp.outputs[0], _wv.inputs[0])
_cr = _N.new("ShaderNodeValToRGB"); _cr.color_ramp.elements[0].color = (0.035, 0.04, 0.05, 1); _cr.color_ramp.elements[1].color = (0.07, 0.075, 0.085, 1)
_L.new(_wv.outputs["Fac"], _cr.inputs[0]); _L.new(_cr.outputs[0], _pb.inputs["Base Color"])
def keyweb(f, y):
    m = M_WEB.node_tree.nodes["MAP"]; m.inputs["Location"].default_value[1] = y; m.inputs["Location"].keyframe_insert("default_value", index=1, frame=f)

grid_floor(40, 0.0, 0.010, 0.035)

# ---------- mechanism (built in local XY, spool axis = local Z; root rotated so local Z -> world -Y) ----------
root = bpy.data.objects.new("root", None); sc.collection.objects.link(root)
root.location = (0, 0, 1.15); root.rotation_euler = (math.radians(90), 0, 0)
def P(o): o.parent = root; return o

# side plates (U-frame)
plate = rnd(sbox(-0.46, -0.86, 0.46, 0.44), 0.06).difference(Point(0, 0).buffer(0.07))
P(prism("plateFar", plate, -0.34, -0.31, M_FRAME, 0.006, 2))
P(prism("plateNear", plate, 0.30, 0.33, M_NEAR, 0.006, 2))
P(prism("plateBack", sbox(-0.46, -0.86, -0.42, 0.44), -0.31, 0.30, M_FRAME, 0.006, 2))
P(cyl("axle", (0, 0, 0), 0.05, 0.86, M_FRAME))

spin = bpy.data.objects.new("spin", None); sc.collection.objects.link(spin); spin.parent = root
def S(o): o.parent = spin; return o
S(cyl("spool", (0, 0, 0), 0.15, 0.58, M_SPOOL))
roll = S(cyl("roll", (0, 0, 0), 0.27, 0.46, M_WEB)); roll.modifiers.clear()
for zz in (-0.26, 0.26): S(cyl("flange", (0, 0, zz), 0.30, 0.025, M_SPOOL))
# ratchet gear: saw teeth
NT = 18; R1, R0 = 0.33, 0.275; pts = []
for i in range(NT):
    a = 2 * math.pi * i / NT; b = a + 2 * math.pi / NT * 0.82
    pts += [(R0 * math.cos(a), R0 * math.sin(a)), (R1 * math.cos(b), R1 * math.sin(b)), (R0 * math.cos(b + 0.02), R0 * math.sin(b + 0.02))]
gear = S(prism2("gear", SP(pts).difference(Point(0, 0).buffer(0.06)), 0.34, 0.38, M_GEAR))
# flyweight lever on gear face (pivot at local (0.10,0.0)), rests inward
flyp = bpy.data.objects.new("flyp", None); sc.collection.objects.link(flyp); flyp.parent = spin; flyp.location = (0.10, 0.0, 0.39)
fpoly = rnd(unary_union([sbox(-0.02, -0.022, 0.12, 0.022), Point(0.12, 0).buffer(0.038)]), 0.008)
fly = prism2("fly", affinity.rotate(fpoly, 90, origin=(0, 0)), 0.0, 0.03, M_FLY); fly.parent = flyp
cyl("flypin", (0, 0, 0.02), 0.014, 0.06, M_FRAME, flyp)
# web strip going up from the roll tangent
web = P(box("web", (0.275, 0.85, 0.0), (0.014, 1.7, 0.44), M_WEB, bevel=0.002))

# main pawl (pivot outside the gear, upper-left); tip swings into a tooth
pawlp = bpy.data.objects.new("pawlp", None); sc.collection.objects.link(pawlp); pawlp.parent = root; pawlp.location = (-0.36, 0.30, 0.36)
ppoly = SP([(-0.02, -0.025), (-0.02, 0.025), (0.17, -0.05), (0.20, -0.10), (0.16, -0.10)]).buffer(0.008)
pawl = prism2("pawl", ppoly, 0.0, 0.03, M_PAWL); pawl.parent = pawlp
cyl("pawlpin", (0, 0, 0.02), 0.016, 0.07, M_FRAME, pawlp)

# pendulum sensor under the reel (hangs from local (0,-0.50))
pendp = bpy.data.objects.new("pendp", None); sc.collection.objects.link(pendp); pendp.parent = root; pendp.location = (0.0, -0.50, 0.36)
rod = cyl("rod", (0, -0.13, 0.015), 0.012, 0.26, M_PEND, pendp, rot=(math.radians(90), 0, 0))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(0, -0.29, 0.015)); bob = bpy.context.object; bob.parent = pendp
bob.data.materials.append(M_PEND); bpy.ops.object.shade_smooth()
cyl("cup", (0, 0.0, 0.015), 0.03, 0.05, M_FRAME, pendp)
# small sensor pawl lifted by pendulum head into lower teeth
s2p = bpy.data.objects.new("s2p", None); sc.collection.objects.link(s2p); s2p.parent = root; s2p.location = (0.20, -0.42, 0.36)
s2 = prism2("s2", SP([(0, -0.02), (0, 0.02), (-0.17, 0.07), (-0.19, 0.05)]).buffer(0.008), 0.0, 0.03, M_PAWL); s2.parent = s2p

# housing shell (black plastic) that goes x-ray
case = P(prism("case", rnd(sbox(-0.54, -0.98, 0.54, 0.56), 0.12), -0.44, 0.50, M_CASE, 0.03, 3))
lab_tooth = bpy.data.objects.new("lt", None); sc.collection.objects.link(lab_tooth); lab_tooth.parent = root; lab_tooth.location = (-0.24, 0.20, 0.4)

# ---------- animation ----------
F = lambda s: int(round(s * 24)) + 1
# x-ray reveal
keynode(M_CASE, 1, 0.0); keynode(M_CASE, F(1.2), 0.0); keynode(M_CASE, F(2.4), 1.0)
keynode(M_NEAR, 1, 0.0); keynode(M_NEAR, F(2.0), 0.0); keynode(M_NEAR, F(3.0), 0.85)
for m in (M_FRAME,): keynode(m, 1, 0.0); keynode(m, F(2.0), 0.0); keynode(m, F(3.0), 0.3)
# spool: slow pull 3.0-6.0 s (gentle), yank 6.6-7.1 (fast) then hard stop
def spinkey(f, deg): key(spin, "rotation_euler", f, math.radians(deg), 2)
spinkey(1, 0); spinkey(F(3.0), 0); spinkey(F(6.0), 70); spinkey(F(6.6), 72)
spinkey(F(7.05), 200); spinkey(F(7.12), 204); spinkey(F(7.25), 203.2)
keyweb(1, 0); keyweb(F(3.0), 0); keyweb(F(6.0), 0.6); keyweb(F(6.6), 0.62); keyweb(F(7.05), 1.7); keyweb(F(7.12), 1.74)
for f in (F(3.0), F(6.0)): pass
# flyweight flings out during yank
def flyk(f, deg): key(flyp, "rotation_euler", f, math.radians(deg), 2)
flyk(1, 0); flyk(F(6.7), 0); flyk(F(6.92), -55)
keyglow(M_FLY, F(6.6), F(6.9))
# pawl drops into tooth
def pawlk(f, deg): key(pawlp, "rotation_euler", f, math.radians(deg), 2)
pawlk(1, 18); pawlk(F(6.92), 18); pawlk(F(7.08), -6)
keyglow(M_PAWL, F(6.95), F(7.15))
# root shake at lock
key(root, "location", F(7.08), 1.15, 2); key(root, "location", F(7.14), 1.135, 2); key(root, "location", F(7.22), 1.15, 2)
# pendulum: car brakes at 11.0 s
def pendk(f, deg): key(pendp, "rotation_euler", f, math.radians(deg), 2)
pendk(1, 0); pendk(F(11.0), 0); pendk(F(11.45), 24); pendk(F(13.5), 22)
def s2k(f, deg): key(s2p, "rotation_euler", f, math.radians(deg), 2)
s2k(1, 0); s2k(F(11.15), 0); s2k(F(11.5), 21)
keyglow(M_PEND, F(10.6), F(11.2))
# pendulum section: pawl resets first (unlock) 8.5-9.0 s
pawlk(F(8.5), -6); pawlk(F(9.0), 18); flyk(F(8.5), -55); flyk(F(9.0), 0)

# ---------- lights + camera ----------
T = (0, 0, 1.1)
area((1.6, -2.4, 2.8), 260, 1.6, (1.0, 0.9, 0.8), T); area((-2.2, -1.0, 1.8), 120, 2.0, (0.55, 0.7, 1.0), T)
area((0.3, 1.5, 3.2), 140, 1.5, (1.0, 1.0, 1.0), T); area((0, -3.5, 0.6), 50, 3.0, (1.0, 0.85, 0.7), T)
cam, tgt = camera(45, 3.2)
def cp(f, x, y, z, tx, tz):
    cam.location = (x, y, z); cam.keyframe_insert("location", frame=f)
    tgt.location = (tx, 0, tz); tgt.keyframe_insert("location", frame=f)
cp(1, 2.2, -3.4, 2.1, 0.0, 1.2)            # 3/4 view, closed case
cp(F(3.0), 1.0, -2.6, 1.65, 0.0, 1.2)       # pushing in, x-ray on
cp(F(6.3), 0.45, -1.75, 1.55, -0.12, 1.3)    # close on gear + pawl
cp(F(7.6), 0.35, -1.6, 1.5, -0.15, 1.32)
cp(F(9.5), 0.6, -2.3, 0.95, 0.0, 0.62)      # tilt down to pendulum
cp(F(12.0), 0.35, -2.0, 0.85, 0.0, 0.6)
cp(TOT, 0.9, -2.6, 1.6, 0.0, 1.0)           # pull back, whole unit
render({"ratchet": lab_tooth, "flyweight": fly, "pawl": pawl, "pendulum": bob, "web": web})
