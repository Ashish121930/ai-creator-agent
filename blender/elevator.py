# Elevator shaft cutaway — Blender (Cycles CPU, headless). Usage: blender -b -P elevator.py -- START END OUTDIR
import bpy, sys, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1", "144", "/tmp/frames"]
FS, FE, OUT = int(argv[0]), int(argv[1]), argv[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'
S.cycles.samples = int(argv[3]) if len(argv) > 3 else 64; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'
S.cycles.max_bounces = 6; S.render.resolution_x, S.render.resolution_y = 1920, 1080; S.render.fps = 24
S.frame_start, S.frame_end = 1, 144; S.render.image_settings.file_format = 'PNG'; S.render.filepath = OUT + "/f_####"
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
# ---------- materials ----------
def mat(name, col, metal=0.0, rough=0.5, emit=None, es=0.0, noise=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = es
    if noise:  # brushed / speckle roughness + color variation
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = noise[0]
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = noise[1]; nz.inputs["Detail"].default_value = 8
        cr = nt.nodes.new("ShaderNodeMapRange"); cr.inputs["To Min"].default_value = rough * .6; cr.inputs["To Max"].default_value = min(1, rough * 1.5)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], cr.inputs["Value"]); nt.links.new(cr.outputs["Result"], b.inputs["Roughness"])
        if noise[2]:
            mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.inputs[6].default_value = (*col, 1); mix.inputs[7].default_value = (*[c * .7 for c in col], 1)
            nt.links.new(nz.outputs["Fac"], mix.inputs[0]); nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m
CONC = mat("conc", (.62, .6, .57), 0, .85, noise=((1, 1, 1), 6, True)); CONC2 = mat("conc2", (.45, .44, .42), 0, .9, noise=((1, 1, 1), 9, True))
STEEL = mat("steel", (.78, .79, .8), 1, .28, noise=((1, 1, 40), 30, False)); DARK = mat("dark", (.08, .085, .09), .8, .35)
CABLE = mat("cable", (.55, .55, .56), 1, .35); IRON = mat("iron", (.18, .17, .16), .7, .55, noise=((1, 1, 1), 12, True))
RED = mat("red", (.75, .06, .05), .2, .35); YEL = mat("yel", (.95, .7, .05), .1, .45); WOOD = mat("wood", (.42, .25, .13), 0, .45, noise=((1, 8, 1), 20, True))
LAMP = mat("lamp", (1, .9, .7), 0, .5, emit=(1, .82, .55), es=18); CAB = mat("cabglow", (1, .95, .85), 0, .5, emit=(1, .93, .8), es=6)
def box(name, size, loc, m, bevel=.02, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = size; bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    if bevel: md = o.modifiers.new("b", 'BEVEL'); md.width = bevel; md.segments = 3; md.limit_method = 'ANGLE'
    bpy.ops.object.shade_smooth_by_angle() if hasattr(bpy.ops.object, "shade_smooth_by_angle") else None
    return o
def cyl(name, r, d, loc, m, rot=(0, 0, 0), v=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=v); o = bpy.context.object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
H = 34.0
# ---------- shaft (front wall cut away) ----------
box("back", (6.4, .4, H), (0, 2.0, H / 2), CONC); box("left", (.4, 4.4, H), (-3.0, 0, H / 2), CONC); box("right", (.4, 4.4, H), (3.0, 0, H / 2), CONC)
box("pit", (6.4, 4.4, .4), (0, 0, -.2), CONC2)
for i in range(1, 8):  # floor slabs cut at front + door frames on left wall side
    z = i * 4.2
    for sx in (-5.6, 5.6): box(f"slab{i}{sx}", (4.8, 5.0, .45), (sx, -.2, z), CONC2); box(f"door{i}{sx}", (.15, 1.4, 2.4), (sx * .56, -.2, z + 1.45), DARK, .01)
    box(f"lampb{i}", (1.2, .08, .12), (0, 1.75, z + 3.2), LAMP, 0)
    [box(f"stripe{i}{sx}", (4.8, .05, .12), (sx, -2.72, z - .05), YEL, 0) for sx in (-5.6, 5.6)]
# guide rails
for x in (-2.55, 2.55):
    box(f"rail{x}", (.12, .22, H), (x, 0, H / 2), STEEL, .005)
    for i in range(12): box(f"bracket{x}{i}", (.35, .1, .08), (x + (.2 if x > 0 else -.2), 0, 1.5 + i * 2.8), DARK, .005)
# machine room at top: sheave + motor + governor
top = H - .6
box("beam", (6.0, 1.0, .5), (0, .6, top - 1.3), DARK)
SP = bpy.data.objects.new("SP", None); bpy.context.collection.objects.link(SP); SP.location = (0, .6, top)
SHEAVE = cyl("sheave", .9, .5, (0, 0, 0), STEEL, rot=(0, math.radians(90), 0)); SHEAVE.parent = SP
rimx = cyl("sheaverim", .95, .1, (.2, 0, 0), RED, rot=(0, math.radians(90), 0)); rimx.parent = SP
for k in range(4): sp = box(f"spoke{k}", (.6, 1.7, .14), (0, 0, 0), DARK, .01, rot=(math.radians(k * 45), 0, 0)); sp.parent = SP
box("motor", (1.6, 1.3, 1.3), (1.7, .6, top), RED, .06); cyl("motorcap", .55, .2, (2.6, .6, top), DARK, rot=(0, math.radians(90), 0))
GP = bpy.data.objects.new("GP", None); bpy.context.collection.objects.link(GP); GP.location = (-2.1, .9, top + .2)
GOV = cyl("governor", .45, .14, (0, 0, 0), YEL, rot=(0, math.radians(90), 0)); GOV.parent = GP
for k in range(3): sp = box(f"gsp{k}", (.2, .85, .08), (0, 0, 0), DARK, 0, rot=(math.radians(k * 60), 0, 0)); sp.parent = GP
# ---------- car ----------
CAR = bpy.data.objects.new("CAR", None); bpy.context.collection.objects.link(CAR)
parts = [box("carL", (.08, 2.2, 2.6), (-1.1, 0, 1.3), STEEL, .01), box("carR", (.08, 2.2, 2.6), (1.1, 0, 1.3), STEEL, .01), box("carB", (2.28, .08, 2.6), (0, 1.1, 1.3), WOOD, .01),
         box("carF", (2.28, 2.28, .12), (0, 0, 0), DARK, .02), box("carT", (2.28, 2.28, .14), (0, 0, 2.65), STEEL, .02), box("carLight", (1.6, 1.6, .03), (0, 0, 2.56), CAB, 0),
         box("sling", (2.9, .2, .18), (0, 0, 3.2), RED, .01), box("slingL", (.15, .2, 3.4), (-1.42, 0, 1.6), RED, .01), box("slingR", (.15, .2, 3.4), (1.42, 0, 1.6), RED, .01),
         box("safetyL", (.3, .35, .3), (-2.25, 0, .1), YEL, .02), box("safetyR", (.3, .35, .3), (2.25, 0, .1), YEL, .02), box("handrail", (2.0, .06, .06), (0, 1.0, 1.0), STEEL, .01)]
for p in parts: p.parent = CAR
CW = bpy.data.objects.new("CW", None); bpy.context.collection.objects.link(CW)
for i in range(10): b = box(f"cw{i}", (1.6, .4, .28), (0, 0, i * .3), IRON, .02); b.parent = CW
fr = box("cwframe", (1.8, .45, 3.3), (0, 0, 1.4), DARK, .01); fr.modifiers.new("w", 'WIREFRAME').thickness = .08; fr.parent = CW
CW.location = (0, 1.45, 0)
# cables: 4 from car sling to sheave, 4 from sheave to counterweight (scaled cylinders driven each frame)
CAB_C = [cyl(f"c{i}", .025, 1, (0, 0, 0), CABLE, v=12) for i in range(4)]; CAB_W = [cyl(f"w{i}", .025, 1, (0, 0, 0), CABLE, v=12) for i in range(4)]
GOVR = [cyl(f"g{i}", .015, H, (-2.1 + (i * .1), .9, H / 2), CABLE, v=8) for i in range(2)]
# ---------- lights + world ----------
def area(name, loc, rot, size, power, col):
    bpy.ops.object.light_add(type='AREA', location=loc, rotation=rot); l = bpy.context.object; l.data.size = size; l.data.energy = power; l.data.color = col; return l
area("key", (-6, -9, 20), (math.radians(70), 0, math.radians(-30)), 6, 9000, (1, .85, .7))
area("rim", (6, 4, 26), (math.radians(-60), math.radians(30), 0), 4, 5000, (.55, .7, 1))
area("fill", (0, -12, 6), (math.radians(90), 0, 0), 10, 1500, (.6, .7, .9))
area("toplamp", (0, .6, H + 1.2), (0, 0, 0), 3, 2500, (1, .8, .55))
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]; sk = nt.nodes.new("ShaderNodeTexSky"); sk.sky_type = "NISHITA"; sk.sun_elevation = math.radians(6); sk.sun_rotation = math.radians(200); sk.air_density = 1.4; sk.dust_density = 2.5
nt.links.new(sk.outputs["Color"], bg.inputs["Color"]); bg.inputs[1].default_value = .35
box("ground", (200, 200, .2), (0, 0, -.5), mat("gnd", (.22, .21, .2), 0, .8), 0)
# ---------- camera ----------
bpy.ops.object.camera_add(); CAM = bpy.context.object; S.camera = CAM; CAM.data.lens = 35; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = 2.8
TGT = bpy.data.objects.new("tgt", None); bpy.context.collection.objects.link(TGT); tc = CAM.constraints.new('TRACK_TO'); tc.target = TGT; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'; CAM.data.dof.focus_object = TGT
def ease(x): return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def setframe(f):
    u = ease((f - 1) / 143); t = (f - 1) / 24
    cz = lerp(5.0, 21.0, u); CAR.location = (0, 0, cz); wz = (cz + 3.3); CW.location.z = (H - 1.2) - (cz - 5.0) - 7.5
    st = top
    for i, c in enumerate(CAB_C):
        x = -.24 + i * .16; z0 = cz + 3.3; c.location = (x, -.3 + .0, (z0 + st) / 2); c.scale = (1, 1, st - z0); c.rotation_euler = (0, 0, 0)
    for i, c in enumerate(CAB_W):
        x = -.24 + i * .16; z0 = CW.location.z + 3.05; c.location = (x, 1.45, (z0 + st) / 2); c.scale = (1, 1, max(.1, st - z0))
    SP.rotation_euler = ((cz - 5.0) / .9, 0, 0); GP.rotation_euler = ((cz - 5.0) / .45, 0, 0)
    a = lerp(-.42, .32, u); r = lerp(17, 14, u)
    CAM.location = (math.sin(a) * r, -math.cos(a) * r, lerp(5.5, 30.0, u)); tz = cz + 2.0 if u <= .55 else lerp(cz + 2.0, top - .3, ease((u - .55) / .45)); TGT.location = (0, .6, tz)
for f in range(FS, FE + 1):
    S.frame_set(f); setframe(f); S.render.filepath = f"{OUT}/f_{f:04d}"; bpy.ops.render.render(write_still=True); print("rendered", f, flush=True)
