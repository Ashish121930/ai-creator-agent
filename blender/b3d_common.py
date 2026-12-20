# Shared scene builder for documentary 3D shots. Set SCENE before exec.
import bpy, bmesh, math, sys, json, os, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from shapely.geometry import box as sbox, Point
from shapely.ops import unary_union
from shapely import affinity

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
F0 = int(argv[0]) if len(argv) > 0 else 1
F1 = int(argv[1]) if len(argv) > 1 else F0
OUT = argv[2] if len(argv) > 2 else "/home/claude/b3d/out"
SAMPLES = int(argv[3]) if len(argv) > 3 else 24
RES = argv[4] if len(argv) > 4 else "1920x1080"
os.makedirs(OUT, exist_ok=True)
SCENE = globals().get("SCENE", "coupler")

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 216
sc.render.fps = 24
W, H = map(int, RES.split("x"))
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "Medium High Contrast"
sc.render.film_transparent = False

wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True
bg = wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.010, 0.009, 0.008, 1); bg.inputs[1].default_value = 1.0

# ---------------- materials ----------------
def nodes(m):
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    return nt.nodes, nt.links

def cast_steel(name, base=(0.10, 0.10, 0.105), rim=(0.45, 0.75, 1.0), rust=0.25):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = nodes(m)
    out = N.new("ShaderNodeOutputMaterial"); pb = N.new("ShaderNodeBsdfPrincipled")
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18; nz.inputs["Detail"].default_value = 8
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*base, 1)
    cr.color_ramp.elements[1].color = (base[0] * 1.6 + rust * 0.25, base[1] * 1.3 + rust * 0.1, base[2] * 1.1, 1)
    L.new(nz.outputs["Fac"], cr.inputs[0]); L.new(cr.outputs[0], pb.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs[3].default_value = 0.28; rr.inputs[4].default_value = 0.6
    L.new(nz.outputs["Fac"], rr.inputs[0]); L.new(rr.outputs[0], pb.inputs["Roughness"])
    pb.inputs["Metallic"].default_value = 0.9
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08; L.new(nz.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs[0], pb.inputs["Normal"])
    tr = N.new("ShaderNodeBsdfTransparent"); lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.12
    em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (*rim, 1); em.inputs[1].default_value = 1.6
    mg = N.new("ShaderNodeMixShader"); L.new(lw.outputs["Facing"], mg.inputs[0]); L.new(tr.outputs[0], mg.inputs[1]); L.new(em.outputs[0], mg.inputs[2])
    mx = N.new("ShaderNodeMixShader"); mx.name = "XRAY"; mx.inputs[0].default_value = 0.0
    L.new(pb.outputs[0], mx.inputs[1]); L.new(mg.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m

def glow(name, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = nodes(m)
    out = N.new("ShaderNodeOutputMaterial"); pb = N.new("ShaderNodeBsdfPrincipled"); pb.name = "PB"
    pb.inputs["Base Color"].default_value = (*col, 1); pb.inputs["Emission Color"].default_value = (*col, 1)
    pb.inputs["Emission Strength"].default_value = 0.0; pb.inputs["Roughness"].default_value = 0.35; pb.inputs["Metallic"].default_value = 0.5
    L.new(pb.outputs[0], out.inputs[0]); m["strength"] = strength
    return m

def simple(name, col, rough=0.7, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    pb = m.node_tree.nodes["Principled BSDF"]; pb.inputs["Base Color"].default_value = (*col, 1)
    pb.inputs["Roughness"].default_value = rough; pb.inputs["Metallic"].default_value = metal
    return m

def wood(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = nodes(m)
    out = N.new("ShaderNodeOutputMaterial"); pb = N.new("ShaderNodeBsdfPrincipled"); pb.inputs["Roughness"].default_value = 0.55
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.5, 1, 1)
    wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 1.6; wv.inputs["Distortion"].default_value = 9; wv.inputs["Detail"].default_value = 4
    L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], wv.inputs[0])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.33, 0.17, 0.07, 1); cr.color_ramp.elements[1].color = (0.62, 0.40, 0.20, 1)
    L.new(wv.outputs["Fac"], cr.inputs[0]); L.new(cr.outputs[0], pb.inputs["Base Color"]); L.new(pb.outputs[0], out.inputs[0])
    return m

def grid_floor(size=40, z=0.0, dark=0.012, line=0.05):
    m = bpy.data.materials.new("floor"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    pf = N["Principled BSDF"]; pf.inputs["Roughness"].default_value = 0.85
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4, 4, 4)
    bk = N.new("ShaderNodeTexBrick"); L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], bk.inputs[0])
    for k in ("Color1", "Color2"): bk.inputs[k].default_value = (dark, dark * 0.92, dark * 0.85, 1)
    bk.inputs["Mortar"].default_value = (line, line * 0.96, line * 0.9, 1); bk.inputs["Mortar Size"].default_value = 0.012
    bk.offset = 0.0; bk.squash = 1.0; bk.inputs["Brick Width"].default_value = 0.5; bk.inputs["Row Height"].default_value = 0.5
    L.new(bk.outputs["Color"], pf.inputs["Base Color"])
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z)); fl = bpy.context.object; fl.data.materials.append(m)
    return fl

# ---------------- geometry ----------------
def prism(name, poly, z0, z1, mat, bevel=0.012, seg=3):
    pts = [(x, y) for x, y in list(poly.exterior.coords)[:-1]]
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bot = [bm.verts.new((x, y, z0)) for x, y in pts]; top = [bm.verts.new((x, y, z1)) for x, y in pts]
    bm.faces.new(bot[::-1]); bm.faces.new(top); n = len(pts)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.data.materials.append(mat)
    if bevel:
        b = ob.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = seg; b.limit_method = "ANGLE"
    for pg in me.polygons: pg.use_smooth = True
    ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    return ob

def box(name, c, s, mat, parent=None, bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(location=c); ob = bpy.context.object; ob.name = name
    ob.scale = (s[0] / 2, s[1] / 2, s[2] / 2); bpy.ops.object.transform_apply(scale=True); ob.data.materials.append(mat)
    if bevel:
        b = ob.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 2
    if parent: ob.parent = parent
    return ob

def cyl(name, c, r, h, mat, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=c, rotation=rot, vertices=32); ob = bpy.context.object; ob.name = name
    ob.data.materials.append(mat); bpy.ops.object.shade_smooth()
    b = ob.modifiers.new("bev", "BEVEL"); b.width = min(r, h) * 0.15; b.segments = 2
    if parent: ob.parent = parent
    return ob

def rnd(g, r=0.03): return g.buffer(r, join_style=1).buffer(-2 * r, join_style=1).buffer(r, join_style=1)

# Knuckle coupler profiles (top view). Contact plane between mated couplers ~x=0.12.
KN_POLY = rnd(unary_union([sbox(-0.10, 0.09, 0.19, 0.25), sbox(0.115, -0.035, 0.215, 0.25),
                            Point(0.165, -0.035).buffer(0.05)]).intersection(sbox(-1, -0.08, 1, 1)), 0.035)
from shapely.geometry import Polygon as SPoly
HEAD_POLY = rnd(unary_union([sbox(-0.36, -0.27, 0.0, 0.27).difference(sbox(-0.115, 0.075, 0.02, 0.27)),
                             SPoly([(-0.35, -0.27), (-0.35, 0.27), (-0.66, 0.12), (-0.66, -0.12)])]), 0.035)
PIV = (-0.03, 0.17)

def key(ob, path, f, val, idx=None):
    if idx is None: setattr(ob, path, val); ob.keyframe_insert(path, frame=f)
    else: getattr(ob, path)[idx] = val; ob.keyframe_insert(path, index=idx, frame=f)

def keynode(mat, f, val):
    n = mat.node_tree.nodes["XRAY"]; n.inputs[0].default_value = val; n.inputs[0].keyframe_insert("default_value", frame=f)

def keyglow(mat, f0, f1):
    pb = mat.node_tree.nodes["PB"]; s = mat["strength"]
    pb.inputs["Emission Strength"].default_value = 0.0; pb.inputs["Emission Strength"].keyframe_insert("default_value", frame=f0)
    pb.inputs["Emission Strength"].default_value = s; pb.inputs["Emission Strength"].keyframe_insert("default_value", frame=f1)

def area(loc, energy, size, col=(1, 1, 1), tgt=(0.12, 0, 0.88)):
    bpy.ops.object.light_add(type="AREA", location=loc); l = bpy.context.object
    l.data.energy = energy; l.data.size = size; l.data.color = col
    d = Vector(tgt) - l.location; l.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return l

def camera(lens=38, dof=None):
    cd = bpy.data.cameras.new("cam"); cd.lens = lens
    cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    tgt = bpy.data.objects.new("tgt", None); sc.collection.objects.link(tgt)
    t = cam.constraints.new("TRACK_TO"); t.target = tgt; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    if dof:
        cd.dof.use_dof = True; cd.dof.focus_object = tgt; cd.dof.aperture_fstop = dof
    return cam, tgt

def rails(z=0.0, x0=-6, x1=6, gauge=0.72):
    mr = simple("rail", (0.12, 0.115, 0.11), 0.4, 0.9); mt = simple("tie", (0.03, 0.022, 0.016), 0.95)
    for y in (-gauge, gauge):
        box("rail", ((x0 + x1) / 2, y, z + 0.09), (x1 - x0, 0.07, 0.15), mr, bevel=0.01)
    x = x0
    while x < x1:
        box("tie", (x, 0, z + 0.03), (0.22, 2.4, 0.12), mt, bevel=0.01); x += 0.6

def boxcar(x_face, side, mat, z=0.0):
    # dark boxcar end with ribs; side=-1 car extends to -x from x_face
    L_ = 6.0; cx = x_face + side * L_ / 2
    box("car", (cx, 0, z + 2.05), (L_, 2.9, 3.4), mat, bevel=0.03)
    mrib = simple("rib", (0.12, 0.06, 0.04), 0.6)
    for k in range(4):
        box("rib", (x_face + side * 0.02, -1.2 + k * 0.8, z + 2.05), (0.06, 0.08, 3.3), mrib, bevel=0.005)
    box("sill", (x_face - side * 0.25, 0, z + 0.88), (0.5, 0.5, 0.3), mat, bevel=0.02)

def coupler(tag, x, rotz, M_HEAD, M_KN, M_LOCK, M_PIN, z=0.88):
    root = bpy.data.objects.new("root" + tag, None); sc.collection.objects.link(root)
    root.location = (x, 0, z); root.rotation_euler = (0, 0, rotz)
    head = prism("head" + tag, HEAD_POLY, -0.18, 0.18, M_HEAD, 0.02, 4); head.parent = root
    sh = box("shank" + tag, (-0.95, 0, 0), (0.75, 0.2, 0.17), M_HEAD, root, 0.02)
    for zz in (0.2, -0.2):  # pin lugs
        cyl("lug" + tag, (PIV[0], PIV[1], zz), 0.075, 0.05, M_HEAD, root)
    piv = bpy.data.objects.new("piv" + tag, None); sc.collection.objects.link(piv); piv.parent = root
    piv.location = (PIV[0], PIV[1], 0)
    kn = prism("kn" + tag, affinity.translate(KN_POLY, -PIV[0], -PIV[1]), -0.15, 0.15, M_KN, 0.02, 4); kn.parent = piv
    pin = cyl("pin" + tag, (0, 0, 0), 0.022, 0.5, M_PIN, piv)
    cyl("pincap" + tag, (0, 0, 0.255), 0.035, 0.02, M_PIN, piv)
    lock = box("lock" + tag, (-0.145, 0.16, 0.0), (0.05, 0.10, 0.26), M_LOCK, root, 0.006)
    return root, piv, lock, kn

def render(points):
    labels = {}
    for f in range(F0, F1 + 1):
        sc.frame_set(f); sc.render.filepath = f"{OUT}/f_{f:04d}.png"
        bpy.ops.render.render(write_still=True)
        labels[f] = {nm: [world_to_camera_view(sc, sc.camera, ob.matrix_world.translation).x,
                          1 - world_to_camera_view(sc, sc.camera, ob.matrix_world.translation).y] for nm, ob in points.items()}
        print("rendered", f, flush=True)
    json.dump(labels, open(f"{OUT}/labels_{F0}_{F1}.json", "w"))

# ================= SCENES =================
if SCENE == "coupler":
    M_HEAD = cast_steel("head"); M_KN = cast_steel("kn", (0.20, 0.12, 0.06), (1.0, 0.55, 0.15), 0.6)
    M_LOCK = glow("lock", (0.9, 0.06, 0.03), 1.6); M_PIN = glow("pin", (0.80, 0.80, 0.78), 0.8)
    grid_floor(60, 0.0); rails()
    M_CAR = simple("car", (0.045, 0.02, 0.012), 0.8)
    A, pivA, lockA, knA = coupler("A", 0.0, 0.0, M_HEAD, M_KN, M_LOCK, M_PIN)
    B, pivB, lockB, knB = coupler("B", 0.24, math.pi, M_HEAD, M_KN, M_LOCK, M_PIN)
    boxcar(-1.25, -1, M_CAR)
    carB = bpy.data.objects.new("carB", None); sc.collection.objects.link(carB)
    before = set(bpy.data.objects); boxcar(1.49, 1, M_CAR)
    for o in [o for o in bpy.data.objects if o not in before and o.parent is None]: o.parent = carB
    def setB(f, x):
        key(B, "location", f, x, 0); key(carB, "location", f, x - 0.24, 0)
    setB(1, 1.70); setB(62, 0.24); setB(150, 0.24); setB(168, 0.262); setB(186, 0.245)
    key(pivA, "rotation_euler", 1, math.radians(62), 2); key(pivA, "rotation_euler", 56, math.radians(62), 2); key(pivA, "rotation_euler", 70, 0.0, 2)
    key(lockA, "location", 1, 0.17, 2); key(lockA, "location", 70, 0.17, 2); key(lockA, "location", 80, 0.0, 2)
    for m in (M_HEAD, M_KN): keynode(m, 1, 0.0); keynode(m, 84, 0.0); keynode(m, 104, 0.86)
    keyglow(M_LOCK, 84, 104); keyglow(M_PIN, 84, 104)
    # cars fade out of the way during x-ray by hiding render after frame 100 is not animatable simply; keep them (dark)
    area((1.2, -1.8, 2.6), 300, 1.4, (1.0, 0.92, 0.82)); area((-2.0, 1.5, 2.2), 140, 2.0, (0.6, 0.75, 1.0)); area((0.2, 0.4, 3.6), 110, 1.5)
    area((0.12, -4.0, 1.2), 60, 4.0, (1.0, 0.85, 0.7))
    cam, tgt = camera(38, 2.8)
    def campos(f, ang, r, z, tx):
        cam.location = (0.12 + r * math.sin(ang), -r * math.cos(ang), z); cam.keyframe_insert("location", frame=f)
        tgt.location = (tx, 0, 0.86); tgt.keyframe_insert("location", frame=f)
    campos(1, math.radians(-18), 3.6, 1.75, 0.45); campos(62, math.radians(-8), 2.4, 1.55, 0.12)
    campos(110, math.radians(15), 1.75, 1.6, 0.12); campos(160, math.radians(30), 1.35, 2.3, 0.12); campos(216, math.radians(5), 0.25, 2.75, 0.12)
    render({"knuckle": knA, "lock": lockA, "pin": bpy.data.objects["pinA"]})

elif SCENE == "linkpin":
    M_IRON = cast_steel("iron", (0.07, 0.065, 0.06), rust=0.9); M_LINK = cast_steel("link", (0.09, 0.07, 0.05), rust=1.2)
    M_DANGER = glow("danger", (0.9, 0.05, 0.02), 3.0)
    grid_floor(60, 0.0); rails(); M_CAR = simple("car", (0.045, 0.02, 0.012), 0.8)
    z = 0.88
    def drawhead(tag, x, side):
        root = bpy.data.objects.new("r" + tag, None); sc.collection.objects.link(root); root.location = (x, 0, z)
        # drawbar with open pocket (made from 4 plates)
        for (cx, cy, cz, sx, sy, sz) in ((side * 0.35, 0, 0, 0.5, 0.26, 0.24), (-side * 0.05, 0, 0.09, 0.3, 0.26, 0.06),
                                          (-side * 0.05, 0, -0.09, 0.3, 0.26, 0.06), (-side * 0.05, 0.1, 0, 0.3, 0.06, 0.24), (-side * 0.05, -0.1, 0, 0.3, 0.06, 0.24)):
            box("dh" + tag, (cx, cy, cz), (sx, sy, sz), M_IRON, root, 0.01)
        bpy.context.view_layer.update()
        before = set(bpy.data.objects); boxcar(x + side * 0.55, side, M_CAR)
        for o in [o for o in bpy.data.objects if o not in before and o.parent is None]:
            o.parent = root; o.matrix_parent_inverse = root.matrix_world.inverted()
        return root
    A = drawhead("A", -0.45, -1); B = drawhead("B", 1.9, 1)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.03, location=(-0.02, 0, z), rotation=(0, 0, 0))
    lk = bpy.context.object; lk.scale = (1.6, 0.55, 1.0); lk.data.materials.append(M_LINK); bpy.ops.object.shade_smooth()
    pinB = cyl("pin", (0, 0, 0), 0.022, 0.38, M_IRON); cap = cyl("pincap", (0, 0, 0.2), 0.04, 0.03, M_IRON); cap.parent = pinB
    pinB.parent = B; pinB.location = (-0.06, 0, 0.55)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0.03, 0, 0.17)); dz = bpy.context.object; dz.scale = (0.3, 1.5, 1); dz.data.materials.append(M_DANGER)
    key(B, "location", 1, 1.9, 0); key(B, "location", 90, 0.55, 0); key(B, "location", 120, 0.32, 0); key(B, "location", 128, 0.34, 0)
    key(pinB, "location", 1, 0.55, 2); key(pinB, "location", 100, 0.55, 2); key(pinB, "location", 116, 0.04, 2)
    keyglow(M_DANGER, 20, 60)
    area((0.4, -2.2, 2.8), 320, 1.6, (1.0, 0.9, 0.8), (0.2, 0, z)); area((-2.0, 2.0, 2.0), 120, 2.0, (0.6, 0.75, 1.0), (0.2, 0, z))
    cam, tgt = camera(50, 4.0)
    def cp(f, x, y, zz, tx):
        cam.location = (x, y, zz); cam.keyframe_insert("location", frame=f); tgt.location = (tx, 0, z); tgt.keyframe_insert("location", frame=f)
    cp(1, 1.0, -5.0, 3.2, 0.4); cp(120, 0.4, -3.4, 2.5, 0.05); cp(216, 0.1, -2.6, 2.7, 0.0)
    render({"link": lk, "pin": pinB, "gap": dz})

elif SCENE == "wood":
    MW = wood("wood"); grid_floor(20, 0.0, 0.02, 0.03)
    desk = box("desk", (0, 0, 0.35), (3.0, 1.8, 0.1), simple("desk", (0.06, 0.035, 0.02), 0.5), None, 0.01)
    root = bpy.data.objects.new("model", None); sc.collection.objects.link(root); root.location = (0, 0, 0.46); root.scale = (0.9, 0.9, 0.9)
    h = prism("wh", HEAD_POLY, -0.09, 0.09, MW, 0.02, 3); h.parent = root
    kn = prism("wk", affinity.translate(KN_POLY, 0, 0), -0.075, 0.075, MW, 0.02, 3); kn.parent = root
    for i in range(14):
        random.seed(i); ang = random.uniform(0, 6.28); r = random.uniform(0.35, 0.8)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.03, minor_radius=0.006, location=(r * math.cos(ang), r * math.sin(ang), 0.41), rotation=(random.uniform(0, 1), 0, ang))
        o = bpy.context.object; o.data.materials.append(MW)
    key(root, "rotation_euler", 1, math.radians(-30), 2); key(root, "rotation_euler", 216, math.radians(40), 2)
    bpy.ops.object.light_add(type="SPOT", location=(0.6, -0.6, 1.8)); sp = bpy.context.object; sp.data.energy = 150; sp.data.spot_size = 0.9; sp.data.color = (1.0, 0.78, 0.5)
    sp.rotation_euler = (Vector((0, 0, 0.45)) - sp.location).to_track_quat("-Z", "Y").to_euler()
    area((-1.5, 1.0, 1.5), 40, 2.0, (0.5, 0.6, 1.0), (0, 0, 0.45))
    cam, tgt = camera(50, 2.0)
    cam.location = (0.9, -1.25, 1.05); cam.keyframe_insert("location", frame=1); tgt.location = (0, 0, 0.47); tgt.keyframe_insert("location", frame=1)
    cam.location = (0.55, -1.0, 0.95); cam.keyframe_insert("location", frame=216)
    render({"model": root})
