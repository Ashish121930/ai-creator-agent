"""Kidney motion test (shots A: ghost-body push-in, B: cutaway kidney). Works in Blender 4.2 and 5.x.
Usage: blender -b -P kidney_test.py -- START END OUTDIR SAMPLES SCALE   (frames 1..180 at 30 fps, scale 1.0 = 1080x1920)
Env: KIDNEY_ASSETS = folder with the OBJ files, selection.json and context_organs.json"""
import bpy, bmesh, json, os, sys, math, time
from mathutils import Vector, Euler
A=sys.argv[sys.argv.index('--')+1:]; S0,S1,OUT,SAMP,SCALE=int(A[0]),int(A[1]),A[2],int(A[3]),float(A[4])
ROOT=os.environ.get('KIDNEY_ASSETS'); P=f'{ROOT}/isa_BP3D_4.0_obj_99'
sel=json.load(open(f'{ROOT}/selection.json')); ctx=json.load(open(f'{ROOT}/context_organs.json'))
bpy.ops.wm.read_factory_settings(use_empty=True)
def principled(m):
    return m.node_tree.nodes['Principled BSDF']
def setin(b,name,val):
    if name in b.inputs: b.inputs[name].default_value=val
def mat(name,col,rough=0.4,sss=0.0,ghost=None,emit=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=principled(m)
    setin(b,'Base Color',(*col,1)); setin(b,'Roughness',rough); setin(b,'Subsurface Weight',sss); setin(b,'Coat Weight',0.25); setin(b,'Coat Roughness',0.2)
    if emit: setin(b,'Emission Color',(*emit[0],1)); setin(b,'Emission Strength',emit[1])
    if ghost is not None:  # translucent "ghost" look with bright rim
        out=nt.nodes['Material Output']; tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mix=nt.nodes.new('ShaderNodeMixShader')
        lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=0.35
        em=nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value=(*col,1); em.inputs['Strength'].default_value=1.4
        add=nt.nodes.new('ShaderNodeAddShader'); mix2=nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(b.outputs[0],mix.inputs[2]); nt.links.new(tr.outputs[0],mix.inputs[1]); mix.inputs[0].default_value=ghost
        nt.links.new(lw.outputs['Fresnel'],mix2.inputs[0]); nt.links.new(mix.outputs[0],mix2.inputs[1]); nt.links.new(em.outputs[0],mix2.inputs[2])
        nt.links.new(mix2.outputs[0],out.inputs['Surface'])
        m.blend_method='BLEND' if hasattr(m,'blend_method') else None
    return m
M={'kidney':mat('kidney',(0.42,0.07,0.05),0.3,0.35),'artery':mat('artery',(0.8,0.04,0.03),0.3),'vein':mat('vein',(0.1,0.12,0.5),0.3),
   'ureter':mat('ureter',(0.9,0.65,0.2),0.4),'bladder':mat('bladder',(0.85,0.5,0.25),0.4,0.2),
   'cortex':mat('cortex',(0.55,0.10,0.07),0.28,0.5),'medulla':mat('medulla',(0.30,0.03,0.04),0.35,0.4),'pelvis':mat('pelvis',(0.9,0.62,0.30),0.35,0.3),
   'cutcortex':mat('cutcortex',(0.62,0.13,0.09),0.4,0.5),'cutmed':mat('cutmed',(0.36,0.04,0.05),0.45,0.4),'cutpel':mat('cutpel',(0.95,0.7,0.35),0.4,0.3),
   'ghost':mat('ghost',(0.35,0.65,0.95),0.4,0,ghost=0.04),'bone':mat('bone',(0.55,0.7,0.9),0.5,0,ghost=0.06),
   'green':mat('green',(0.2,1.0,0.35),0.3,0,emit=((0.2,1.0,0.35),6.0))}
def key(n):
    n=n.lower()
    for k,v in (('kidney','kidney'),('artery','artery'),('aorta','artery'),('vein','vein'),('vena','vein'),('ureter','ureter'),('bladder','bladder'),('adrenal','x')):
        if k in n: return v
    return 'bone'
def imp(fid,m):
    bpy.ops.wm.obj_import(filepath=f'{P}/{fid}.obj',forward_axis='Y',up_axis='Z')
    o=bpy.context.selected_objects[0]; o.data.materials.clear(); o.data.materials.append(m); o.scale=(0.001,)*3
    bpy.context.view_layer.objects.active=o; bpy.ops.object.transform_apply(scale=True)
    for p in o.data.polygons: p.use_smooth=True
    return o
body=[]; kid={}
for c,n,fs in sel:
    k=key(n)
    if k=='x': continue
    for f in fs:
        o=imp(f,M[k] if k!='bone' else M['bone']); body.append(o)
        if k=='kidney': kid[f]=o
for g,fs in ctx.items():
    if g not in ('liver','spleen','stomach','pancreas'): continue
    for f in fs: body.append(imp(f,M['ghost']))
bpy.context.view_layer.update()
pts=[o.matrix_world@Vector(v) for o in kid.values() for v in o.bound_box]; C=sum(pts,Vector())/len(pts)
# ---- hero cutaway kidney (left kidney FJ3145) placed away from the body
HX=Vector((3.0,0,0))
src=kid['FJ3145']; sp=[src.matrix_world@Vector(v) for v in src.bound_box]; sc=sum(sp,Vector())/8
def clone(scale,mat_,name):
    o=src.copy(); o.data=src.data.copy(); bpy.context.collection.objects.link(o); o.data.materials.clear(); o.data.materials.append(mat_)
    o.location=Vector((0,0,0)); o.data.transform(__import__('mathutils').Matrix.Translation(-sc)); o.data.transform(__import__('mathutils').Matrix.Scale(scale,4))
    o.location=HX; o.name=name; return o
rot=Euler((0,0,math.radians(0)),'XYZ')
cor=clone(1.0,M['cortex'],'cortex'); med=clone(0.80,M['medulla'],'medulla'); pel=clone(0.42,M['pelvis'],'pelvis')
def cutcap(o,cut_mat,off):
    """remove the front half (y<0 in local space), cap the hole, cap faces use material slot 1, shifted by off toward the camera"""
    o.data.materials.append(cut_mat); bm=bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(0,1,0),clear_inner=True)
    bd=[e for e in bm.edges if e.is_boundary]
    r=bmesh.ops.triangle_fill(bm,use_beauty=True,edges=bd)
    for f in r['geom']:
        if isinstance(f,bmesh.types.BMFace): f.material_index=1; f.smooth=False
    for v in bm.verts:
        if abs(v.co.y)<1e-6: v.co.y=-off
    bm.to_mesh(o.data); bm.free()
cutcap(cor,M['cutcortex'],0.0); cutcap(med,M['cutmed'],0.0006); cutcap(pel,M['cutpel'],0.0012)
# ---- lights / world / camera
w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.008,0.012,0.025,1); bpy.context.scene.world=w
def light(loc,e,size,tgt):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=size; o=bpy.data.objects.new('l',l); o.location=loc
    o.rotation_euler=(tgt-loc).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o); return o
kl=light(C+Vector((-0.5,0.9,0.8)),300,0.7,C); fl=light(C+Vector((0.8,0.5,0.2)),120,0.9,C); rl=light(C+Vector((0,-0.8,0.6)),200,0.6,C)
hk=light(HX+Vector((0.3,-0.6,0.4)),45,0.4,HX); hf=light(HX+Vector((-0.4,-0.5,0.1)),15,0.5,HX); hr=light(HX+Vector((0,0.5,0.3)),30,0.4,HX)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam); bpy.context.scene.camera=cam
cam.data.lens=50; cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=4.0
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def setcam(f):
    if f<=90:
        t=ease((f-1)/89); pos=Vector((lerp(-0.10,-0.02,t),lerp(1.4,0.62,t),lerp(1.28,1.05,t))); tgt=C+Vector((0,0,lerp(0.06,0.0,t)))
    else:
        t=ease((f-91)/89); a=math.radians(lerp(-20,12,t)); r=lerp(0.34,0.17,t)
        tgt=HX+Vector((0,0,lerp(0.0,-0.005,t))); pos=tgt+Vector((math.sin(a)*r,-math.cos(a)*r,lerp(0.03,0.0,t)))
    cam.location=pos; cam.rotation_euler=(tgt-pos).to_track_quat('-Z','Y').to_euler(); cam.data.dof.focus_distance=(tgt-pos).length
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=SAMP; s.cycles.use_denoising=True; s.cycles.max_bounces=6
s.cycles.transparent_max_bounces=12; s.render.resolution_x=int(1080*SCALE); s.render.resolution_y=int(1920*SCALE); s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'; s.render.image_settings.file_format='PNG'; s.render.fps=30
os.makedirs(OUT,exist_ok=True)
for f in range(S0,S1+1):
    setcam(f)
    # shot A: pulse the kidneys green around frame 40-60; shot B hides body
    inA=f<=90
    for o in body: o.hide_render=not inA
    for o in (cor,med,pel): o.hide_render=inA
    for lt in (kl,fl,rl): lt.hide_render=not inA
    for lt in (hk,hf,hr): lt.hide_render=inA
    pulse=max(0.0,1-abs(f-52)/14.0) if inA else 0
    for o in kid.values(): o.data.materials[0]=M['kidney'] if pulse<0.05 else M['green']
    s.render.filepath=f'{OUT}/f_{f:04d}.png'; t0=time.time(); bpy.ops.render.render(write_still=True); print('rendered',f,round(time.time()-t0,1),flush=True)
