# "What happens if an elevator's cables snap?" — vertical 3D reel (1080x1920, 24 fps, ~46 s). Cycles CPU, headless.
# Usage: blender -b -P elev_reel.py -- START END OUTDIR [SAMPLES]
import bpy, sys, math, random
from mathutils import Vector, Euler
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1", "1", "/tmp/out"]
FS, FE, OUT = int(argv[0]), int(argv[1]), argv[2]
SAMPLES = int(argv[3]) if len(argv) > 3 else 40
FPS = 24
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAMPLES
S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 5; S.cycles.glossy_bounces = 3; S.cycles.transparent_max_bounces = 4
S.render.resolution_x, S.render.resolution_y = 1080, 1920; S.render.fps = FPS; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 93
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Punchy'; S.render.film_transparent = False
S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .02
COL = bpy.context.collection
def lerp(a, b, u): return a + (b - a) * u
def cl(x, a=0., b=1.): return max(a, min(b, x))
def k(t, a, b): return cl((t - a) / (b - a))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ei(x): x = cl(x); return x ** 3
# ---------------- materials ----------------
def mat(name, col, metal=0., rough=.5, emit=None, es=0., noise=None, clear=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    if clear: b.inputs["Coat Weight"].default_value = clear
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = es
    if noise:
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = noise[0]
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = noise[1]; nz.inputs["Detail"].default_value = 10
        cr = nt.nodes.new("ShaderNodeMapRange"); cr.inputs["To Min"].default_value = rough * .55; cr.inputs["To Max"].default_value = min(1, rough * 1.6)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], cr.inputs["Value"]); nt.links.new(cr.outputs["Result"], b.inputs["Roughness"])
        if noise[2]:
            mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.inputs[6].default_value = (*col, 1); mix.inputs[7].default_value = (*[c * noise[2] for c in col], 1)
            nt.links.new(nz.outputs["Fac"], mix.inputs[0]); nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m
CONC = mat("conc", (.30, .29, .28), 0, .9, noise=((1, 1, 1), 7, .55)); CONC_L = mat("concL", (.42, .40, .38), 0, .85, noise=((1, 1, 1), 5, .6))
STEEL = mat("steel", (.80, .81, .83), 1, .22, noise=((1, 1, 60), 40, 0)); BRUSH = mat("brush", (.72, .73, .75), 1, .3, noise=((60, 1, 1), 60, 0))
DARK = mat("dark", (.035, .037, .04), .7, .4); RUBBER = mat("rub", (.02, .02, .02), 0, .7)
ROPE = mat("rope", (.55, .56, .58), 1, .32, noise=((1, 1, 400), 30, .7)); GOLD = mat("gold", (1., .72, .2), 1, .18, emit=(1, .6, .1), es=1.2)
RED = mat("red", (.62, .04, .03), .3, .32, clear=.6); YEL = mat("yel", (.95, .62, .02), .2, .38, clear=.4); ORANGE = mat("org", (.9, .35, .02), .6, .3)
IRON = mat("iron", (.11, .10, .095), .8, .5, noise=((1, 1, 1), 14, .6)); LAMP = mat("lamp", (1, .9, .7), 0, .5, emit=(1, .78, .5), es=25)
COOL = mat("cool", (.6, .8, 1), 0, .5, emit=(.55, .75, 1), es=12); WARN = mat("warn", (1, .1, .05), 0, .5, emit=(1, .08, .03), es=0)
SPARK = mat("spark", (1, .7, .3), 0, .5, emit=(1, .55, .15), es=60); WOOD = mat("wood", (.36, .22, .11), 0, .6, noise=((1, 10, 1), 25, .55))
WOODD = mat("woodd", (.2, .12, .06), 0, .7, noise=((1, 10, 1), 25, .6)); HEMP = mat("hemp", (.55, .45, .3), 0, .8, noise=((1, 1, 200), 40, .7))
SIL = mat("sil", (.015, .012, .01), 0, .6); GASL = mat("gas", (1, .8, .5), 0, .5, emit=(1, .62, .3), es=30)
def box(name, size, loc, m, bevel=.015, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = size; bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    if bevel: md = o.modifiers.new("b", 'BEVEL'); md.width = bevel; md.segments = 2; md.limit_method = 'ANGLE'
    if parent: o.parent = parent
    return o
def cyl(name, r, d, loc, m, rot=(0, 0, 0), v=40, parent=None, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=v); o = bpy.context.object; o.name = name; o.data.materials.append(m)
    if smooth: bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o
def sph(name, r, loc, m, parent=None, seg=16):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2); o = bpy.context.object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); COL.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e
def light(name, kind, loc, energy, col, size=1., rot=(0, 0, 0), spot=None):
    bpy.ops.object.light_add(type=kind, location=loc, rotation=rot); l = bpy.context.object; l.name = name; l.data.energy = energy; l.data.color = col
    if kind == 'AREA': l.data.size = size
    if kind in ('POINT', 'SPOT'): l.data.shadow_soft_size = size
    if spot: l.data.spot_size = spot
    return l
# ================= WORLD A: modern shaft (origin) =================
H = 40.0
box("back", (5.6, .5, H), (0, 1.95, H / 2), CONC); box("wl", (.5, 4.4, H), (-2.95, 0, H / 2), CONC); box("wr", (.5, 4.4, H), (2.95, 0, H / 2), CONC)
box("pit", (5.6, 4.4, .5), (0, 0, -.25), CONC_L)
for i in range(10):  # floor landings: thick slab edges on the cut + back-wall light strips + anchor bolts
    z = 1.5 + i * 4.0
    box(f"edgeL{i}", (1.2, 4.4, .55), (-3.8, 0, z), CONC_L); box(f"edgeR{i}", (1.2, 4.4, .55), (3.8, 0, z), CONC_L)
    box(f"strip{i}", (3.0, .06, .07), (0, 1.68, z + 2.0), COOL if i % 2 else LAMP, 0)
    for x in (-1.6, 1.6): cyl(f"bolt{i}{x}", .05, .06, (x, 1.69, z + 1.1), STEEL, rot=(math.radians(90), 0, 0), v=12)
# guide rails (T profile) with brackets
for x in (-2.45, 2.45):
    box(f"railW{x}", (.07, .3, H), (x, 0, H / 2), STEEL, .004); box(f"railF{x}", (.25, .05, H), (x + (.13 if x < 0 else -.13), 0, H / 2), STEEL, .004)
    for i in range(16): box(f"brk{x}{i}", (.42, .14, .1), (x + (-.25 if x < 0 else .25), .0, .8 + i * 2.5), DARK, .006)
# ---- car ----
CAR = empty("CAR")
for nm, sz, loc, m in [("cL", (.07, 2.2, 2.7), (-1.15, 0, 1.35), BRUSH), ("cR", (.07, 2.2, 2.7), (1.15, 0, 1.35), BRUSH), ("cB", (2.37, .07, 2.7), (0, 1.1, 1.35), BRUSH),
                       ("cFl", (2.4, 2.3, .16), (0, 0, 0), DARK), ("cTp", (2.4, 2.3, .16), (0, 0, 2.78), BRUSH), ("door1", (1.15, .05, 2.5), (-.585, -1.13, 1.3), STEEL), ("door2", (1.15, .05, 2.5), (.585, -1.13, 1.3), STEEL),
                       ("sling", (3.1, .26, .26), (0, 0, 3.4), RED), ("slL", (.18, .26, 3.9), (-1.5, 0, 1.6), RED), ("slR", (.18, .26, 3.9), (1.5, 0, 1.6), RED), ("plank", (3.1, .3, .26), (0, 0, -.25), RED),
                       ("hitch", (1.0, .35, .3), (0, 0, 3.67), DARK)]:
    box(nm, sz, loc, m, .02, parent=CAR)
box("doorgap", (.012, .052, 2.5), (0, -1.16, 1.3), DARK, 0, parent=CAR); box("carlamp", (1.8, .04, .05), (0, -1.16, 2.62), LAMP, 0, parent=CAR)
WARN_L = box("warnlamp", (.25, .1, .12), (1.2, -1.17, 2.62), WARN, 0, parent=CAR)
# safety gear housings + wedges (both sides) + lever + governor rope link
WEDGE = []
for s in (-1, 1):
    x = s * 2.2
    box(f"sgH{s}", (.36, .5, .55), (x, 0, -.25), YEL, .03, parent=CAR)
    w = box(f"wedge{s}", (.1, .22, .34), (x - s * .02, -.0, -.25), ORANGE, .01, parent=CAR); WEDGE.append(w)
LEVP = empty("levpivot", (1.95, -.3, -.05), parent=CAR); LEV = box("lever", (1.0, .1, .12), (-.45, 0, 0), YEL, .01, parent=LEVP)
box("linkrod", (3.6, .06, .06), (0, -.25, -.05), DARK, .005, parent=CAR)
ROPES = []; ROPE_N = 6
for i in range(ROPE_N): ROPES.append(cyl(f"rope{i}", .035, 1, (0, 0, 0), ROPE, v=10))
GOLDR = cyl("ropeGold", .045, 1, (0, 0, 0), GOLD, v=12)
STUB_U = [cyl(f"stubU{i}", .035, 1, (0, 0, 0), ROPE, v=10) for i in range(ROPE_N)]   # snapped upper pieces
STUB_L = [cyl(f"stubL{i}", .035, 1, (0, 0, 0), ROPE, v=10) for i in range(ROPE_N)]   # snapped lower pieces
GOVROPE = [cyl("govrope1", .02, 1, (0, 0, 0), ROPE, v=8), cyl("govrope2", .02, 1, (0, 0, 0), ROPE, v=8)]
# counterweight
CW = empty("CW")
for i in range(9): box(f"cwb{i}", (1.7, .36, .3), (0, 0, i * .32), IRON, .02, parent=CW)
box("cwfL", (.12, .4, 3.2), (-.92, 0, 1.3), RED, .01, parent=CW); box("cwfR", (.12, .4, 3.2), (.92, 0, 1.3), RED, .01, parent=CW)
# ---- machine room on top ----
TOP = H + .2
box("mrfloor", (5.6, 4.4, .4), (0, 0, TOP), CONC_L); box("mrback", (5.6, .5, 6), (0, 1.95, TOP + 3), CONC)
MACH = empty("MACH", (0, .1, TOP + 1.25))
box("motor", (1.6, 1.4, 1.3), (1.55, 0, 0), RED, .08, parent=MACH); cyl("motorcap", .58, .25, (2.45, 0, 0), DARK, rot=(0, math.radians(90), 0), parent=MACH)
box("mbase", (3.8, 1.5, .5), (.3, 0, -.95), DARK, .03, parent=MACH)
DS = empty("drivesheave", (0, 0, 0), parent=MACH)
cyl("dsh", .85, .7, (0, 0, 0), STEEL, rot=(0, math.radians(90), 0), v=64, parent=DS)
for g in range(6): cyl(f"groove{g}", .80, .05, (-.3 + g * .12, 0, 0), DARK, rot=(0, math.radians(90), 0), v=48, parent=DS)
for k2 in range(3): box(f"dspk{k2}", (.72, 1.5, .16), (0, 0, 0), RED, .01, rot=(math.radians(k2 * 60), 0, 0), parent=DS)
# governor
GOVB = empty("GOVBASE", (-1.95, -.6, TOP + .2))
box("gstand", (.3, .4, .8), (.35, 0, .4), YEL, .03, parent=GOVB); cyl("gaxle", .06, .6, (.15, 0, 1.55), STEEL, rot=(0, math.radians(90), 0), parent=GOVB)
GOV = empty("GOV", (0, 0, 1.55), parent=GOVB)
cyl("gsheave", .62, .18, (0, 0, 0), STEEL, rot=(0, math.radians(90), 0), v=64, parent=GOV)
bpy.ops.mesh.primitive_torus_add(major_radius=.86, minor_radius=.045, location=(0, 0, 0), rotation=(0, math.radians(90), 0)); _r = bpy.context.object; _r.data.materials.append(IRON); _r.parent = GOVB; _r.location = (.25, 0, 1.55)
GLIGHT = light('govKey', 'AREA', (-3.6, -3.4, TOP + 3.4), 900, (1, .86, .7), 1.6, rot=(math.radians(50), 0, math.radians(-45)))
RATCH = []
for i in range(16):
    a = i / 16 * 2 * math.pi; t_ = box(f"tooth{i}", (.1, .1, .14), (.25, math.cos(a) * .8, 1.55 + math.sin(a) * .8), DARK, .005, rot=(a, 0, 0), parent=GOVB); t_.data.materials[0] = IRON; RATCH.append(t_)
FLY = []
for s in (1, -1):
    pv = empty(f"flypiv{s}", (-.12, 0, s * .22), parent=GOV)
    arm = box(f"flyarm{s}", (.06, .06, .38), (0, 0, s * .16), STEEL, .005, parent=pv); wt = box(f"flywt{s}", (.14, .3, .2), (0, 0, s * .36), RED, .02, parent=pv)
    FLY.append(pv)
TENS = cyl("tension", .45, .1, (-1.95, -.6, .6), YEL, rot=(0, math.radians(90), 0))
# ---- lights A ----
L_KEY = light("keyA", 'AREA', (-7, -11, 18), 9000, (1, .78, .55), 5, rot=(math.radians(68), 0, math.radians(-32)))
L_RIM = light("rimA", 'AREA', (6, -2, 30), 6000, (.45, .65, 1), 4, rot=(math.radians(-25), math.radians(40), 0))
L_CAR = light("carSpot", 'SPOT', (0, -9, 14), 6000, (1, .85, .65), .6, rot=(math.radians(60), 0, 0), spot=math.radians(28))
L_MR = light("mrLamp", 'POINT', (-.5, -1.6, TOP + 4.2), 900, (1, .75, .45), .5)
L_UND = light('under', 'AREA', (0, 0, 0), 700, (1, .85, .7), 1.5, rot=(math.radians(-60), 0, 0))
L_WARN = light("warnL", 'POINT', (0, 0, 0), 0, (1, .08, .03), .3)
L_SPK = light("sparkL", 'POINT', (0, 0, 0), 0, (1, .55, .15), .2)
# sparks (reused everywhere)
SPK = [sph(f"spk{i}", .025, (0, 0, -100), SPARK, seg=8) for i in range(46)]
SR_ = random.Random(5); SPK_V = [(SR_.uniform(-1, 1), SR_.uniform(-1.2, 1.2), SR_.uniform(.2, 1.6), SR_.uniform(.5, 1.0)) for _ in SPK]
# ================= WORLD B: 1854 Crystal Palace demo (far away) =================
OX = 300.0
box("floorB", (30, 30, .2), (OX, 0, -.1), WOODD, 0)
for x in (-1.6, 1.6):
    box(f"post{x}", (.35, .35, 12), (OX + x, 0, 6), WOOD, .03)
    for i in range(70): box(f"teeth{x}{i}", (.12, .3, .12), (OX + x - (.2 if x > 0 else -.2), 0, .5 + i * .16), DARK, 0, rot=(0, math.radians(35 if x > 0 else -35), 0))
box("topbeam", (4.2, .45, .45), (OX, 0, 12.2), WOOD, .03); cyl("pulleyB", .45, .3, (OX, 0, 12.8), IRON, rot=(0, math.radians(90), 0))
PLAT = empty("PLAT", (OX, 0, 6.5))
box("pdeck", (3.0, 2.4, .18), (0, 0, 0), WOOD, .02, parent=PLAT); box("prail", (3.0, .06, .06), (0, 1.15, .9), WOODD, .01, parent=PLAT)
for x in (-1.45, 1.45): box(f"pr{x}", (.06, 2.4, .06), (x, 0, .9), WOODD, .01, parent=PLAT); box(f"pawl{x}", (.3, .2, .12), (x * 1.0, 0, .05), IRON, .01, parent=PLAT)
box("spring", (2.6, .12, .08), (0, 0, .9), IRON, .01, parent=PLAT)
for x in (-1.3, 1.3): box(f"barrel{x}", (.5, .5, .65), (x * .55, .5, .42), WOODD, .05, parent=PLAT)
# Otis silhouette (top hat)
MAN = empty("MAN", (0, -.3, .09), parent=PLAT)
for nm, sz, loc in [("legs", (.38, .22, .85), (0, 0, .43)), ("coat", (.55, .3, .85), (0, 0, 1.25)), ("brim", (.5, .5, .04), (0, 0, 2.03))]: box(nm, sz, loc, SIL, .03, parent=MAN)
sph("head", .17, (0, 0, 1.86), SIL, parent=MAN); cyl("hat", .15, .36, (0, 0, 2.23), SIL, parent=MAN);
ARM = empty("arm", (.3, 0, 1.55), parent=MAN); box("armm", (.12, .12, .6), (0, 0, -.28), SIL, .03, parent=ARM)
ROPEB_U = cyl("ropeBu", .05, 1, (0, 0, 0), HEMP, v=10); ROPEB_L = cyl("ropeBl", .05, 1, (0, 0, 0), HEMP, v=10)
for i, x in enumerate([-9, -6, -3.5, 3.6, 6.2, 8.8]):   # gas lamps + crowd silhouettes far back
    cyl(f"glp{i}", .06, 4, (OX + x, 5 + (i % 2), 2), IRON); sph(f"gl{i}", .25, (OX + x, 5 + (i % 2), 4.1), GASL)
for i in range(14):
    xx = OX - 7 + i * 1.05 + (i % 3) * .2; hh = 1.6 + (i % 4) * .08
    box(f"cr{i}", (.45, .3, hh * .55), (xx, -6.5 - (i % 2) * .7, hh * .28), SIL, .04); sph(f"crh{i}", .14, (xx, -6.5 - (i % 2) * .7, hh * .62), SIL)
    if i % 3 == 0: cyl(f"crhat{i}", .11, .3, (xx, -6.5 - (i % 2) * .7, hh * .78), SIL)
box("glassback", (40, .3, 20), (OX, 12, 10), mat("gb", (.25, .3, .32), .2, .15, emit=(.9, .7, .45), es=.6), 0)
for i in range(12): box(f"arch{i}", (.25, .35, 20), (OX - 18 + i * 3.3, 11.7, 10), IRON, 0)
L_B1 = light("keyB", 'AREA', (OX - 6, -8, 12), 9000, (1, .7, .42), 6, rot=(math.radians(60), 0, math.radians(-35)))
L_B3 = light('platB', 'SPOT', (OX + 2.5, -5, 11), 3500, (1, .82, .55), .4, rot=(math.radians(50), 0, math.radians(25)), spot=math.radians(35))
L_B2 = light("rimB", 'AREA', (OX + 5, 6, 14), 3000, (1, .55, .3), 4, rot=(math.radians(-50), math.radians(25), 0))
# ---------------- world ----------------
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.02, .025, .035, 1); bg.inputs[1].default_value = 1
# ---------------- camera ----------------
bpy.ops.object.camera_add(); CAM = bpy.context.object; S.camera = CAM; CAM.data.sensor_width = 36
TGT = empty("tgt"); tc = CAM.constraints.new('TRACK_TO'); tc.target = TGT; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
CAM.data.dof.use_dof = True; CAM.data.dof.focus_object = TGT
# ================= per-frame state =================
def set_rope(o, a, b, r=None):
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    if L < 1e-3: o.location = (0, 0, -200); return
    o.location = (a + b) / 2; o.scale = (1, 1, L); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
def hide(o, h): o.hide_render = h
ROPE_X = [-.35 + i * .14 for i in range(ROPE_N)]
def sheave_point(i): return Vector((MACH.location.x - .3 + i * .12, MACH.location.y - .85, MACH.location.z))
def sparks(origin, t, t0, dur=1.0, spread=1.0, n=46):
    on = 0 <= t - t0 < dur
    for i, s in enumerate(SPK):
        if not on or i >= n: s.location = (0, 0, -100); continue
        vx, vy, vz, sp = SPK_V[i]; u = (t - t0) * sp * 2.2
        s.location = (origin[0] + vx * u * spread, origin[1] + vy * u * spread * .6, origin[2] + vz * u * spread * 1.4 - 4.5 * u * u)
        sc = max(.05, 1 - (t - t0) / dur); s.scale = (sc, sc, sc)
    L_SPK.data.energy = 600 * max(0, 1 - (t - t0) / dur) if on else 0
    if on: L_SPK.location = origin
def state(t):
    f_world_A = t < 31.6 or t >= 42.3
    # ---------- car motion ----------
    if t < 13.6: cz = 12.0 + .02 * math.sin(t * 2) - (.05 * math.sin(t * 40) if t > 12.45 else 0)
    elif t < 14.35: cz = 12.0 - 6.0 * (t - 13.6) ** 2   # free fall
    elif t < 25.0: cz = 12.0 - 6.0 * (14.35 - 13.6) ** 2
    elif t < 31.6:
        u = t - 25.0; v0 = 9.0
        if t < 27.6: cz = 22.0 - v0 * u - 2.0 * u * u
        else:
            u1 = 2.6; z1 = 22.0 - v0 * u1 - 2.0 * u1 * u1; v1 = v0 + 4.0 * u1; dd = min(t - 27.6, 3.0); cz = z1 - (v1 * dd - .5 * (v1 / 3.0) * dd * dd)
    else: cz = 6.0 + 6.0 * ease(k(t, 42.3, 46))
    CAR.location = (0, 0, cz); CW.location = (0, 1.45, max(1.0, H - 8 - cz * .55))
    # wedges: slide up into rails 27.5–27.8
    wu = ease(k(t, 27.45, 27.75)) if 25 <= t < 31.6 else (1 if 31.6 > t >= 27.75 else 0)
    for s_, wdg in zip((-1, 1), WEDGE): wdg.location = (s_ * 2.2 + s_ * .12 * wu, 0, -.25 + .22 * wu)
    LEVP.rotation_euler = (0, -math.radians(28) * ease(k(t, 25.3, 25.7)) if 25 <= t < 31.6 else 0, 0)
    # ---------- ropes ----------
    hitch = Vector((0, 0, cz + 3.8))
    snapped_all = t >= 13.6 and t < 42.3; one_snapped = t >= 2.9 and t < 42.3
    for i, r in enumerate(ROPES):
        top = sheave_point(i); bot = Vector((ROPE_X[i], 0, cz + 3.82))
        broken = snapped_all or (one_snapped and i == 1) or (9.9 <= t < 12.45 and i != 3)
        if broken or (12.45 <= t < 42.3 and i != 3):
            set_rope(r, (0, 0, 0), (0, 0, 0))
            tb = 2.9 if i == 1 else (9.9 if t < 12.45 else 12.45) if i != 3 else 13.6
            if snapped_all and i == 3: tb = 13.6
            el = t - tb
            if 9.9 <= t < 12.45 and i != 1 and i != 3:   # "any one can hold it": others fade out (not snapped)
                set_rope(STUB_U[i], (0, 0, 0), (0, 0, 0)); set_rope(STUB_L[i], (0, 0, 0), (0, 0, 0)); continue
            mid = bot + (top - bot) * .55
            up_len = (top - mid).length; recoil = min(up_len * .9, 9 * el * el + 4 * el)
            set_rope(STUB_U[i], mid + (top - mid).normalized() * recoil, top)
            whip = Vector((math.sin(el * 9 + i) * .4 * math.exp(-el * 1.5), -.6 * min(1, el * 2), 0))
            set_rope(STUB_L[i], bot, mid + whip - Vector((0, 0, min(4.0, 6 * el * el))))
        else:
            set_rope(r, bot, top); set_rope(STUB_U[i], (0, 0, 0), (0, 0, 0)); set_rope(STUB_L[i], (0, 0, 0), (0, 0, 0))
    # gold highlight on the one rope that holds the car alone (9.9–12.45)
    if 9.9 <= t < 12.45: set_rope(GOLDR, Vector((ROPE_X[3], 0, cz + 3.82)), sheave_point(3)); hide(ROPES[3], True)
    else: set_rope(GOLDR, (0, 0, 0), (0, 0, 0)); hide(ROPES[3], False)
    # governor rope: loop from governor sheave down to tension sheave; attached to lever on car
    gtop = Vector((GOVB.location.x, GOVB.location.y + .62, GOVB.location.z + 1.55)); gbot = Vector((-1.95, -.6 + .45, .6))
    set_rope(GOVROPE[0], gtop, gbot); set_rope(GOVROPE[1], gtop - Vector((0, 1.24, 0)), gbot - Vector((0, .9, 0)))
    # ---------- governor spin / flyweights / lock ----------
    if t < 18.8: spin = 1.2 * t
    elif t < 24.1: spin = 1.2 * 18.8 + (t - 18.8) * (2.0 + (t - 18.8) * 2.2)
    else: spin = 1.2 * 18.8 + 5.3 * (2.0 + 5.3 * 2.2) - .05 * math.exp(-(t - 24.1) * 9) * math.sin((t - 24.1) * 60)
    GOV.rotation_euler = (spin, 0, 0); DS.rotation_euler = (-spin * .7 if t < 13.6 else -spin * .7, 0, 0)
    fly = ease(k(t, 20.9, 22.0));
    for s_, pv in zip((1, -1), FLY): pv.rotation_euler = (s_ * math.radians(55) * fly, 0, 0)
    # warning light
    wl = 1 if (13.6 <= t < 31.6 and int(t * 4) % 2 == 0) else 0
    WARN.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 40 * wl
    L_WARN.location = (1.2, -1.6, cz + 2.6); L_WARN.data.energy = 250 * wl
    # ---------- 1854 platform ----------
    drop = 0 if t < 36.5 else min(.09, (t - 36.5) * .6)
    PLAT.location = (OX, 0, 6.5 - drop); ARM.rotation_euler = (0, math.radians(-150) * ease(k(t, 39.8, 40.3)) * (1 - ease(k(t, 41.5, 42.2))), 0)
    MAN.rotation_euler = (0, 0, math.radians(15) * math.sin(t * .8) * .2)
    if t < 36.5: set_rope(ROPEB_U, (OX, 0, 6.6 + 1.1), (OX, 0, 12.4)); set_rope(ROPEB_L, (0, 0, 0), (0, 0, 0))
    else:
        el = t - 36.5; set_rope(ROPEB_U, (OX, 0, 9.0 + min(3.2, 10 * el * el + 3 * el)), (OX, 0, 12.4)); set_rope(ROPEB_L, (OX, 0, 6.6 + 1.1 - drop), (OX + .3 * math.sin(el * 7) * math.exp(-el), -.2, 9.0 - min(2.2, 8 * el * el)))
    # ---------- sparks ----------
    if 2.9 <= t < 4.0: sparks(Vector((ROPE_X[1], 0, cz + 6.0)), t, 2.9, 1.0, .9)
    elif 13.6 <= t < 14.6: sparks(Vector((0, 0, cz + 6.5)), t, 13.6, 1.0, 1.2)
    elif 24.1 <= t < 25.0: sparks(Vector((GOVB.location.x - .1, GOVB.location.y - .1, GOVB.location.z + 2.35)), t, 24.1, .9, .6)
    elif 27.5 <= t < 31.0: sparks(Vector((2.35, -.15, cz - .25)), t, 27.5 + ((t - 27.5) // .45) * .45, .45, .8)
    elif 36.5 <= t < 37.2: sparks(Vector((OX + 1.4, -.1, 6.5)), t, 36.5, .7, .5, 20)
    else: sparks(Vector((0, 0, 0)), -1, 0)
    return cz
def camera(t, cz):
    def put(p, look, lens, fstop=4.0): CAM.location = p; TGT.location = look; CAM.data.lens = lens; CAM.data.dof.aperture_fstop = fstop
    def shake(a=.03, f=31): return Vector((math.sin(t * f) * a, 0, math.cos(t * f * 1.3) * a))
    if t < 3.6:   # HOOK: low, close on the hitch & ropes, slow push in
        u = ease(k(t, 0, 3.6)); put(Vector((lerp(2.6, 1.6, u), lerp(-5.5, -3.8, u), cz + lerp(2.4, 3.4, u))) + (shake(.04) if t > 2.9 else Vector()), Vector((0, 0, cz + lerp(4.6, 5.4, u))), 24, 2.8)
    elif t < 12.4:   # REVEAL: crane up along ropes, wide
        u = ease(k(t, 3.6, 12.4)); put(Vector((lerp(4.8, 3.2, u), lerp(-9.5, -12.5, u), cz + lerp(1.0, 10.0, u))), Vector((0, 0, cz + lerp(3.5, 9.0, u))), 22, 8)
    elif t < 14.35:   # ALL FAIL: dramatic low angle looking up as the car drops toward camera
        u = k(t, 12.4, 14.35); put(Vector((2.2, -6.0, 2.0)) + shake(.06 * u, 40), Vector((0, 0, cz + 2.5)), 18, 6)
    elif t < 25.0:   # GOVERNOR: machine room, orbit + push in on the governor
        u = ease(k(t, 14.35, 25.0)); g = Vector((GOVB.location.x, GOVB.location.y, GOVB.location.z + 1.55)); a = lerp(-1.25, -1.05, u); r = lerp(6.0, 3.6, u)
        put(Vector((g.x - math.cos(a) * r * .0 - abs(math.sin(a)) * r, g.y - abs(math.cos(a)) * r, g.z + lerp(1.6, .5, u))) + (shake(.05, 45) * math.exp(-(t - 24.1) * 4) if t >= 24.1 else Vector()), g, lerp(26, 34, u), 2.4)
    elif t < 31.6:   # WEDGES: tracking beside the car's safety gear, then settle
        u = ease(k(t, 25.0, 31.6)); put(Vector((lerp(1.4, 1.9, u), lerp(-4.4, -3.4, u), cz - lerp(1.7, 1.2, u))) + (shake(.035, 50) if 27.5 <= t < 30.8 else Vector()), Vector((lerp(1.6, 2.1, u), 0, cz - .15)), lerp(22, 28, u), 3.2)
    elif t < 42.3:   # 1854: wide → push toward platform
        u = ease(k(t, 31.6, 42.3)); put(Vector((OX + lerp(-5.0, -1.6, u), lerp(-12, -6.2, u), lerp(5.0, 7.6, u))) + (shake(.04, 38) if 36.5 <= t < 37.1 else Vector()), Vector((OX, 0, lerp(8.0, 7.6, u))), lerp(24, 30, u), 6.5)
    else:   # OUTRO: full cutaway, car rides up safely
        u = ease(k(t, 42.3, 46)); put(Vector((lerp(9, 7, u), lerp(-26, -22, u), lerp(9, 16, u))), Vector((0, 0, lerp(10, 15, u))), 20, 11)
for f in range(FS, FE + 1):
    t = (f - 1) / FPS; S.frame_set(f); cz = state(t); camera(t, cz)
    # light balance per world
    inA = not (31.6 <= t < 42.3)
    for l in (L_KEY, L_RIM, L_CAR, L_MR): l.hide_render = not inA
    for l in (L_B1, L_B2, L_B3): l.hide_render = inA
    L_CAR.location = (0, -9, cz + 6); L_CAR.rotation_euler = (math.radians(62), 0, 0)
    L_UND.location = (2.2, -2.6, cz - 1.8); L_UND.data.energy = 1400; L_UND.hide_render = not (25 <= t < 31.6); GLIGHT.hide_render = not (14.35 <= t < 25.0)
    S.render.filepath = f"{OUT}/f_{f:04d}"; bpy.ops.render.render(write_still=True); print("rendered", f, flush=True)
