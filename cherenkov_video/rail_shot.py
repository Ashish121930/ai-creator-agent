"""Snap-Study-style 3D world: why railway tracks sit on stones. Args: -- START END OUTDIR SPP W H [STEP]
Writes PNG frames + anchors.json (2D label anchor positions per frame). 12 fps timeline."""
import bpy, bmesh, math, sys, os, time, json, random
from mathutils import Vector, noise
from bpy_extras.object_utils import world_to_camera_view
A = sys.argv[sys.argv.index('--') + 1:]
S0, S1, OUT, SPP, W, H = int(A[0]), int(A[1]), A[2], int(A[3]), int(A[4]), int(A[5])
STEP = int(A[6]) if len(A) > 6 else 1
FPS = 12
SH = [8.6, 7.8, 10.8, 9.8, 9.1, 7.7]            # seconds per shot
SHF = [round(s * FPS) for s in SH]
TOTAL = sum(SHF)
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = W; sc.render.resolution_y = H
sc.eevee.taa_render_samples = SPP
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -1.0


def mat(name, col, rough=0.8, metal=0.0, noise_s=0.0, var=0.25):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if noise_s:
        gp = nt.nodes.new('ShaderNodeNewGeometry'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = noise_s
        nz.inputs['Detail'].default_value = 8
        nt.links.new(gp.outputs['Position'], nz.inputs['Vector'])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        mx.inputs[6].default_value = (*[c * (1 - var) for c in col], 1); mx.inputs[7].default_value = (*[min(1, c * (1 + var)) for c in col], 1)
        nt.links.new(nz.outputs['Fac'], mx.inputs['Factor']); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
        bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.4
        nt.links.new(nz.outputs['Fac'], bm.inputs['Height']); nt.links.new(bm.outputs['Normal'], b.inputs['Normal'])
    else:
        b.inputs['Base Color'].default_value = (*col, 1)
    return m


def emit(name, col, strength, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1); em.inputs['Strength'].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    if alpha < 1:
        m.surface_render_method = 'BLENDED'
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs['Surface'])
    else:
        nt.links.new(em.outputs[0], o.inputs['Surface'])
    return m


def obj_from_bm(name, bm, m):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.data.materials.append(m); return o


def box(name, c, s, m):
    bpy.ops.mesh.primitive_cube_add(location=c); o = bpy.context.object; o.name = name
    o.scale = (s[0] / 2, s[1] / 2, s[2] / 2); o.data.materials.append(m); return o


def cyl(name, c, r, d, m, axis='Y'):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r, depth=d, location=c); o = bpy.context.object; o.name = name
    if axis == 'Y': o.rotation_euler = (math.radians(90), 0, 0)
    elif axis == 'X': o.rotation_euler = (0, math.radians(90), 0)
    o.data.materials.append(m); return o


# ---- sky / sun ----
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'SINGLE_SCATTERING'; sky.sun_elevation = math.radians(32); sky.sun_rotation = math.radians(200); sky.air_density = 1.0; sky.sun_disc = False
bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = 0.55
wo = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(sky.outputs['Color'], bg.inputs['Color']); nt.links.new(bg.outputs[0], wo.inputs[0])
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(55), math.radians(10), math.radians(-20))); sun = bpy.context.object
sun.data.energy = 2.2; sun.data.color = (1.0, 0.95, 0.85); sun.data.angle = math.radians(2)

M_stone = mat('stone', (0.42, 0.40, 0.38), 0.95, 0, 14, 0.4)
M_ground = mat('ground', (0.36, 0.40, 0.2), 1.0, 0, 3.0, 0.35)
M_dirt = mat('dirt', (0.30, 0.2, 0.12), 1.0, 0, 6, 0.3)
M_sub = mat('sub', (0.55, 0.53, 0.5), 1.0, 0, 20, 0.2)
M_conc = mat('conc', (0.62, 0.62, 0.6), 0.9, 0, 8, 0.1)
M_rail = mat('rail', (0.38, 0.33, 0.3), 0.45, 0.9)
M_dark = mat('dark', (0.06, 0.06, 0.07), 0.6, 0.3)
M_loco = mat('loco', (0.1, 0.25, 0.55), 0.4, 0.3)
M_wag = mat('wag', (0.55, 0.18, 0.12), 0.5, 0.2)
M_yel = mat('yel', (0.9, 0.7, 0.1), 0.5)
M_wheel = mat('wheel', (0.18, 0.18, 0.2), 0.4, 0.8)
M_tree = mat('tree', (0.1, 0.3, 0.1), 0.9, 0, 5, 0.3)
M_trunk = mat('trunk', (0.2, 0.12, 0.06), 1)
M_ball = mat('ball', (0.75, 0.72, 0.65), 0.3)
M_plank = mat('plank', (0.4, 0.28, 0.16), 0.8)
M_water = mat('water', (0.2, 0.55, 1.0), 0.1, 0.0)
M_water.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (0.1, 0.4, 1, 1)
M_water.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.5
M_load = emit('load', (1.0, 0.45, 0.05), 2.2, 0.42)
M_cut = mat('cutface', (0.12, 0.1, 0.09), 1.0)


# ---- stones ----
def stone_variants(n=8):
    vs = []
    for i in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        sx, sy, sz = random.uniform(0.8, 1.25), random.uniform(0.7, 1.15), random.uniform(0.55, 0.9)
        for v in bm.verts:
            j = random.uniform(0.78, 1.18)
            v.co = Vector((v.co.x * sx * j, v.co.y * sy * j, v.co.z * sz * j))
        vs.append(bm)
    return vs
VAR = stone_variants()


def add_stone(dst, var, loc, size, rot):
    from mathutils import Matrix, Euler
    mtx = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Scale(size, 4)
    vm = {}
    for v in var.verts:
        vm[v] = dst.verts.new(mtx @ v.co)
    for f in var.faces:
        try: dst.faces.new([vm[v] for v in f.verts])
        except ValueError: pass


def stones_region(name, x0, x1, ybot_fn, ytop_fn, zr, step, size, m, spacing_jit=0.5, extra_cut=None):
    bm = bmesh.new()
    x = x0
    n = 0
    while x < x1:
        y = -4.0
        while y < 4.0:
            hh = ytop_fn(y)
            if hh is not None:
                z = zr(y)
                if extra_cut is None or extra_cut(x, y):
                    add_stone(bm, random.choice(VAR), Vector((x + random.uniform(-1, 1) * step * spacing_jit, y + random.uniform(-1, 1) * step * spacing_jit, z + random.uniform(0, 0.04))),
                              size * random.uniform(0.75, 1.15), (random.uniform(0, 6.28), random.uniform(0, 6.28), random.uniform(0, 6.28)))
                    n += 1
            y += step
        x += step
    return obj_from_bm(name, bm, m)


# =============== WORLD A: railway landscape ===============
# embankment half-width top 1.9, base 3.8 : height 0.55
def emb_z(y):
    ay = abs(y)
    if ay <= 1.9: return 0.0
    if ay <= 3.7: return -(ay - 1.9) * 0.3
    return None
# ground: big displaced grid with hills
def terrain():
    bm = bmesh.new(); N = 120; L = 220
    grid = {}
    for i in range(N + 1):
        for j in range(N + 1):
            x = -L / 2 + L * i / N; y = -L / 2 + L * j / N
            d = abs(y)
            h = 0.0
            h -= 0.0
            hill = noise.fractal(Vector((x * 0.012, y * 0.012, 3.1)), 0.5, 2.0, 5) * 1.0
            far = max(0.0, (d - 22) / 30.0)
            h += far * (hill + 0.35) * 14.0
            h += noise.noise(Vector((x * 0.4, y * 0.4, 1.0))) * 0.08
            if d < 5.5: h = min(h, 0.0)
            if d < 5.5: h = -0.55 + 0.0 * x + noise.noise(Vector((x * 0.5, y * 0.5, 2.0))) * 0.02 if d > 3.8 else h
            grid[(i, j)] = bm.verts.new((x, y, h))
    for i in range(N):
        for j in range(N):
            bm.faces.new([grid[(i, j)], grid[(i + 1, j)], grid[(i + 1, j + 1)], grid[(i, j + 1)]])
    return obj_from_bm('terrain', bm, M_ground)
terrain()
# embankment mesh (smooth cheap base so no gaps) full length
bm = bmesh.new()
pts = [(-3.8, -0.55), (-1.9, 0.0), (1.9, 0.0), (3.8, -0.55)]
for X0, X1 in [(-110, 110)]:
    vs0 = [bm.verts.new((X0, p[0], p[1] - 0.02)) for p in pts]; vs1 = [bm.verts.new((X1, p[0], p[1] - 0.02)) for p in pts]
    for k in range(3): bm.faces.new([vs0[k], vs0[k + 1], vs1[k + 1], vs1[k]])
obj_from_bm('emb', bm, M_stone)
# real stones near the camera zone
SX0, SX1 = -9.0, 9.0
stones_region('ballastA', SX0, SX1, None, lambda y: emb_z(y), emb_z, 0.17, 0.115, M_stone, 0.55,
              extra_cut=lambda x, y: not (abs(((x + 0.3) % 0.6)) < 0.14 and abs(y) < 1.4) or abs(y) > 1.45)
# sleepers + rails
bm = bmesh.new()
for k in range(-180, 181):
    x = k * 0.6
    bmesh.ops.create_cube(bm, size=1.0, matrix=__import__('mathutils').Matrix.LocRotScale((x, 0, 0.04), None, (0.26, 2.6, 0.2)))
obj_from_bm('sleepers', bm, M_conc)
bm = bmesh.new()
for yy in (-0.7175, 0.7175):
    bmesh.ops.create_cube(bm, size=1.0, matrix=__import__('mathutils').Matrix.LocRotScale((0, yy, 0.30), None, (220, 0.07, 0.16)))   # head
    bmesh.ops.create_cube(bm, size=1.0, matrix=__import__('mathutils').Matrix.LocRotScale((0, yy, 0.21), None, (220, 0.035, 0.1)))     # web
    bmesh.ops.create_cube(bm, size=1.0, matrix=__import__('mathutils').Matrix.LocRotScale((0, yy, 0.155), None, (220, 0.15, 0.03)))    # foot
obj_from_bm('rails', bm, M_rail)
# trees
bm = bmesh.new(); bt = bmesh.new()
for i in range(160):
    x = random.uniform(-100, 100); y = random.choice([-1, 1]) * random.uniform(9, 60)
    h = random.uniform(2.5, 4.5)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=h * 0.32, radius2=0.0, depth=h, matrix=__import__('mathutils').Matrix.Translation((x, y, h / 2 + 1.0)))
    bmesh.ops.create_cone(bt, cap_ends=True, segments=6, radius1=0.12, radius2=0.1, depth=1.0, matrix=__import__('mathutils').Matrix.Translation((x, y, 0.5)))
obj_from_bm('trees', bm, M_tree); obj_from_bm('trunks', bt, M_trunk)
# weeds (green blobs) away from the track, shown near embankment foot
bm = bmesh.new()
for i in range(500):
    x = random.uniform(-60, 60); y = random.choice([-1, 1]) * random.uniform(3.9, 7)
    add_stone(bm, VAR[0], Vector((x, y, -0.55 + 0.06)), random.uniform(0.08, 0.18), (0, 0, random.uniform(0, 6)))
obj_from_bm('weeds', bm, mat('weed', (0.2, 0.45, 0.12), 1, 0, 9, 0.3))

# train
train_parts = []
def build_train():
    parts = []
    def car(x0, length, m, h=2.2, z0=0.9):
        b = box('car', (x0, 0, z0 + h / 2), (length, 2.4, h), m); parts.append(b)
        for bx in (-length * 0.33, length * 0.33):
            for yy in (-0.7175, 0.7175):
                for ax in (-0.9, 0.9):
                    wl = cyl('wh', (x0 + bx + ax * 0.5 * 0.0 + ax * 0.5, yy, 0.62), 0.45, 0.1, M_wheel); parts.append(wl)
        return b
    car(0, 8.0, M_loco, 2.8); box_n = box('nose', (-4.4, 0, 1.9), (1.2, 2.3, 1.4), M_yel); parts.append(box_n)
    for k in range(1, 5):
        car(k * 8.6, 8.0, M_wag, 2.4)
    return parts
TR = build_train()
TR_BASE = [(o, o.location.copy()) for o in TR]

# =============== WORLD C: section rig at y=300 ===============
CY = 300.0
bm = bmesh.new()
def prism(bm, poly, x0, x1):
    v0 = [bm.verts.new((x0, p[0], p[1])) for p in poly]; v1 = [bm.verts.new((x1, p[0], p[1])) for p in poly]
    bm.faces.new(v0[::-1]); bm.faces.new(v1)
    for k in range(len(poly)):
        bm.faces.new([v0[k], v0[(k + 1) % len(poly)], v1[(k + 1) % len(poly)], v1[k]])
XS0, XS1 = 0.0, 2.6
b1 = bmesh.new(); prism(b1, [(-3.2, -1.5), (3.2, -1.5), (3.2, -0.62), (-3.2, -0.62)], XS0, XS1); soil = obj_from_bm('soil', b1, M_dirt)
b2 = bmesh.new(); prism(b2, [(-3.2, -0.62), (3.2, -0.62), (3.2, -0.38), (-3.2, -0.38)], XS0, XS1); subb = obj_from_bm('subb', b2, M_sub)
b3 = bmesh.new(); prism(b3, [(-3.2, -0.38), (3.2, -0.38), (2.0, 0.12), (-2.0, 0.12)], XS0, XS1); ball = obj_from_bm('ball_core', b3, M_cut)
for o in (soil, subb, ball): o.location = (0, CY, 0)
# stones in ballast layer (front face)
bm = bmesh.new()
for xx in [0.1 + 0.19 * i for i in range(14)]:
    for k in range(40):
        z = -0.36 + random.uniform(0, 0.46)
        half = 3.2 - (z + 0.38) * 2.4
        yy = random.uniform(-half, half)
        if abs(yy) < 1.4 and z > 0.0 and False: continue
        add_stone(bm, random.choice(VAR), Vector((xx + random.uniform(-0.05, 0.05), yy, z)), random.uniform(0.09, 0.14), (random.uniform(0, 6), random.uniform(0, 6), random.uniform(0, 6)))
# dense front row so the face reads as stones
for yy in [(-3.1 + 0.17 * i) for i in range(38)]:
    for zz in (-0.31, -0.19, -0.07, 0.05):
        half = 3.2 - (zz + 0.38) * 2.4
        if abs(yy) > half - 0.1: continue
        add_stone(bm, random.choice(VAR), Vector((0.06 + random.uniform(-0.03, 0.03), yy + random.uniform(-0.05, 0.05), zz + random.uniform(-0.02, 0.02))), random.uniform(0.085, 0.115), (random.uniform(0, 6), random.uniform(0, 6), random.uniform(0, 6)))
bs = obj_from_bm('ballast_cut', bm, M_stone); bs.location = (0, CY, 0)
# sleeper + rails + wheel
sl = box('sleeper_c', (0.65, CY, 0.18 + 0.12), (0.5, 2.6, 0.22), M_conc)
bm = bmesh.new()
for yy in (-0.7175, 0.7175):
    for (zc, sx, sz) in ((0.57, 0.07, 0.16), (0.48, 0.035, 0.1), (0.42, 0.15, 0.03)):
        bmesh.ops.create_cube(bm, size=1.0, matrix=__import__('mathutils').Matrix.LocRotScale((1.3, yy, zc), None, (2.6, sx if zc > 0.5 else (0.035 if zc > 0.45 else 0.15), sz)))
rl = obj_from_bm('rails_c', bm, M_rail); rl.location = (0, CY, -0.12 + 0.0)
wheelA = cyl('wheelA', (0.65, CY - 0.7175, 0.0), 0.46, 0.1, M_wheel); wheelB = cyl('wheelB', (0.65, CY + 0.7175, 0.0), 0.46, 0.1, M_wheel)
axle = cyl('axle', (0.65, CY, 0.0), 0.06, 1.55, M_wheel)
body = box('trainbody', (0.65, CY, 1.9), (1.4, 2.0, 1.1), M_loco)
SEC_TRAIN = [wheelA, wheelB, axle, body]
for o in SEC_TRAIN: o.location.z += 0.9
# load wedge (orange translucent, front of cut face)
bm = bmesh.new()
poly = [(-1.3, 0.12), (1.3, 0.12), (3.0, -1.5), (-3.0, -1.5)]
v0 = [bm.verts.new((-0.03, CY + p[0], p[1])) for p in poly]; v1 = [bm.verts.new((-0.0, CY + p[0], p[1])) for p in poly]
bm.faces.new(v0[::-1])
wedge = obj_from_bm('wedge', bm, M_load)
# ground plane around section
gp = box('secground', (1.3, CY, -1.62), (60, 60, 0.2), mat('sg', (0.18, 0.2, 0.12), 1))
bg2 = box('secback', (9.0, CY, 1.5), (0.3, 40, 14), mat('sb', (0.55, 0.66, 0.78), 1))
bpy.ops.object.light_add(type='AREA', location=(-5, CY, 6)); la = bpy.context.object; la.data.energy = 500; la.data.size = 8; la.rotation_euler = (0, math.radians(35), 0)
la.data.color = (1, 0.96, 0.9)

# water drops
DROPS = []
for i in range(38):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, segments=14, ring_count=8); d = bpy.context.object; d.data.materials.append(M_water)
    DROPS.append((d, random.uniform(-2.4, 2.4), random.uniform(0, 1.0), random.uniform(0.0, 5.0)))

# =============== WORLD D: slope rig at y=600 ===============
DY = 600.0
plank = box('plank', (0, DY, 0), (10.0, 5.0, 0.2), M_plank)
plank.rotation_euler = (0, math.radians(17), 0)
bm = bmesh.new()
bpy.ops.object.empty_add(location=(0, DY, 0)); pivot = bpy.context.object
tilt = math.radians(17)
def slope_pos(s, yy, lift):   # s: distance along slope from center (positive = uphill = -x side?), downhill -> +x
    return Vector((s * math.cos(tilt) - lift * math.sin(tilt) * -1 * 0, yy, 0))
# slope frame: down-slope direction (cos t, 0, -sin t) pointing +x downward
dsl = Vector((math.cos(tilt), 0, -math.sin(tilt))); nrm = Vector((math.sin(tilt), 0, math.cos(tilt)))
def on_plank(s, yy, lift): return Vector((0, DY, 0)) + dsl * s + Vector((0, yy, 0)) + nrm * (0.1 + lift)
ROUND = []; SHARP = []
for k in range(46):
    s = random.uniform(-3.8, 2.6); yy = random.uniform(-2.2, -0.35)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, segments=20, ring_count=12); b = bpy.context.object; b.data.materials.append(M_ball)
    ROUND.append((b, s, yy, random.uniform(0, 6)))
bm = bmesh.new(); SH_ST = []
for k in range(46):
    s = random.uniform(-3.8, 2.6); yy = random.uniform(0.35, 2.2)
    add_stone(bm, random.choice(VAR), on_plank(s, yy, 0.1), 0.2, (random.uniform(0, 6), random.uniform(0, 6), random.uniform(0, 6)))
obj_from_bm('sharp', bm, M_stone)
# retaining lips so nothing falls off sideways
box('wallL', (0, DY - 2.5, 0.2), (10, 0.1, 0.35), mat('wl', (0.3, 0.3, 0.32), 1)).rotation_euler = (0, tilt, 0)
box('wallR', (0, DY + 2.5, 0.2), (10, 0.1, 0.35), mat('wr', (0.3, 0.3, 0.32), 1)).rotation_euler = (0, tilt, 0)
box('dsplit', (0, DY, 0.2), (10, 0.05, 0.3), mat('wm', (0.8, 0.8, 0.8), 1)).rotation_euler = (0, tilt, 0)
box('dground', (0, DY, -2.2), (60, 60, 0.3), mat('dg', (0.28, 0.3, 0.2), 1))
bpy.ops.object.light_add(type='AREA', location=(-4, DY - 6, 7)); lb = bpy.context.object; lb.data.energy = 600; lb.data.size = 8
lb.rotation_euler = (math.radians(50), 0, math.radians(-30))
box('dback', (0, DY + 14, 3.0), (50, 0.3, 14), mat('dbk', (0.55, 0.66, 0.78), 1))

# ---- camera ----
bpy.ops.object.camera_add(location=(0, 0, 5)); cam = bpy.context.object; cam.data.lens = 28; cam.data.clip_end = 600; sc.camera = cam
bpy.ops.object.empty_add(location=(0, 0, 0)); tgt = bpy.context.object
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'


def lerp(a, b, u): return a + (b - a) * u
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def V(*a): return Vector(a)


def shot_of(f):
    acc = 0
    for i, n in enumerate(SHF):
        if f <= acc + n: return i, (f - acc - 1) / max(1, n - 1), f - acc - 1, n
        acc += n
    return len(SHF) - 1, 1.0, SHF[-1] - 1, SHF[-1]


def set_scene(f):
    s, u, lf, n = shot_of(f)
    t = lf / FPS
    labels = []   # (text, world point, appear_t, side)
    # hide/show helper
    for o, b in TR_BASE: o.location = b + V(-400, 0, 0)
    if s == 0:
        cam.location = lerp(V(-26, -16, 3.6), V(-14, -10.5, 2.6), ease(u)); tgt.location = V(-2 + 4 * u, 0, 0.8)
        dx = lerp(-48, 2, u)
        for o, b in TR_BASE: o.location = b + V(dx, 0, 0)
        labels = [('Railway track', V(-2, 0, 0.35), 1.6, 'up')]
    elif s == 1:
        cam.location = lerp(V(-5.5, -2.6, 0.62), V(-1.2, -2.3, 0.55), ease(u)); tgt.location = V(2.5, 0.2, 0.18)
        labels = [('Ballast', V(1.1, -1.25, 0.16), 1.0, 'up'), ('Sleeper', V(1.5, 1.1, 0.14), 3.8, 'up'), ('Rail', V(3.0, 0.7175, 0.36), 5.4, 'up')]
    elif s == 2:
        cam.location = lerp(V(-8.6, CY - 1.4, 0.55), V(-6.8, CY - 0.4, 0.35), ease(u)); tgt.location = V(0, CY, -0.15)
        grow = ease(min(1, max(0, (t - 3.6) / 2.4)))
        wedge.scale = (1, 1, max(0.001, grow)); wedge.location = (0, 0, 0.12 * (1 - grow)); wedge.location.z = 0.12 * (1 - grow)
        # wedge scale around top: shift so top stays at z=0.12
        wedge.location = V(0, 0, 0.12 * (1 - grow))
        press = 0.04 * math.sin(max(0, t - 2.5) * 5) * (1 if t > 2.5 else 0)
        for o in SEC_TRAIN: o.location.z = (o.location.z if False else o.location.z)
        labels = [('Rail', V(0, CY + 0.72, 0.7), 0.6, 'up'), ('Sleeper (concrete)', V(0.0, CY - 1.0, 0.25), 1.5, 'left'),
                  ('Ballast', V(0, CY - 2.0, -0.18), 2.4, 'left'), ('Soft ground', V(0, CY + 2.0, -1.1), 3.2, 'right'),
                  ('Load spreads out', V(0, CY + 2.2, -0.7), 4.6, 'right')]
    elif s == 3:
        cam.location = lerp(V(-1.5, DY - 8.5, 5.8), V(0.6, DY - 7.0, 4.6), ease(u)); tgt.location = V(0.2, DY, 0.0)
        labels = [('Round pebbles', V(-0.2, DY - 1.4, 0.4), 0.8, 'up'), ('Sharp crushed stones', V(-0.4, DY + 1.4, 0.4), 2.2, 'up')]
    elif s == 4:
        cam.location = lerp(V(-7.6, CY + 0.4, 0.8), V(-6.6, CY - 0.8, 0.5), ease(u)); tgt.location = V(0, CY, -0.4)
        labels = [('Water drains through', V(0, CY - 0.5, 0.1), 1.2, 'left')]
    else:
        cam.location = lerp(V(-14, 12, 3.0), V(-24, 6, 5.4), ease(u)); tgt.location = V(-3, 0, 0.6)
        dx = lerp(-60, -20, u)
        for o, b in TR_BASE: o.location = b + V(dx, 0, 0)
        labels = [('Weeds struggle to grow', V(-6, 4.6, -0.4), 1.0, 'up')]
    # water drops + section train bob
    if s == 4:
        wedge.scale = (1, 1, 0.001); wedge.location = V(0, 0, 0)
        for d, yy, ph, sp in DROPS:
            tt = (t * 0.9 + ph * 3.0) % 3.0
            z0 = 1.8; zfall = 1.8 - 3.2 * (tt / 1.6) ** 2 if tt < 1.6 else None
            if tt < 1.45:
                d.location = V(-0.12, CY + yy, 1.8 - 2.2 * (tt / 1.45) ** 1.7); d.hide_render = False
            else:
                k = (tt - 1.45) / 1.5
                d.location = V(-0.12, CY + yy + math.copysign(k * 2.5, yy), -0.45 - 0.6 * k * 0.3); d.hide_render = (abs(yy) + k * 2.5 > 3.3)
    else:
        for d, *_ in DROPS: d.hide_render = True
    if s != 2 and s != 4:
        pass
    # slope rig animation
    if s == 3:
        for b, sp, yy, ph in ROUND:
            tstart = 1.0 + ph * 0.8
            tt = max(0.0, t - tstart)
            dist = sp + 0.5 * 1.6 * tt * tt * 1.0 + tt * 0.2
            b.location = on_plank(dist, yy, 0.0) + nrm * 0.1
            b.rotation_euler = (dist * 4.5, 0, 0)
            b.hide_render = dist > 6.0
    else:
        for b, *_ in ROUND: b.location = V(0, 0, -50)
    # project label anchors
    pts = []
    sc.frame_set(1)
    bpy.context.view_layer.update()
    for (text, wp, tap, side) in labels:
        co = world_to_camera_view(sc, cam, wp)
        pts.append({'text': text, 'x': co.x, 'y': 1 - co.y, 'z': co.z, 'at': tap, 'side': side, 'shot': s, 't': t})
    return pts


os.makedirs(OUT, exist_ok=True)
sc.render.image_settings.file_format = 'PNG'
meta = {}
for fr in range(S0, min(S1, TOTAL) + 1, STEP):
    meta[fr] = set_scene(fr)
    sc.render.filepath = f'{OUT}/f_{fr:04d}.png'
    t0 = time.time(); bpy.ops.render.render(write_still=True); print('rendered', fr, round(time.time() - t0, 1), flush=True)
    json.dump(meta, open(f'{OUT}/anchors_{S0}.json', 'w'))
print('TOTAL', TOTAL)
