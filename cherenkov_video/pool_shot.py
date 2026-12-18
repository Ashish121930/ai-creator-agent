import bpy, bmesh, math, sys, random
from mathutils import Vector
random.seed(7)
A=sys.argv[sys.argv.index('--')+1:]; S0,S1,OUT,SPP,W,H=int(A[0]),int(A[1]),A[2],int(A[3]),int(A[4]),int(A[5]); STEP=int(A[6]) if len(A)>6 else 1
import os
HERE=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE'
sc.render.resolution_x=W; sc.render.resolution_y=H
sc.eevee.taa_render_samples=SPP
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
def mat(name,col,rough=0.5,metal=0,emis=None,es=0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emis: b.inputs['Emission Color'].default_value=(*emis,1); b.inputs['Emission Strength'].default_value=es
    return m
def box(name,loc,sz,m):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object; o.name=name; o.scale=(sz[0]/2,sz[1]/2,sz[2]/2); o.data.materials.append(m); return o
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs['Color'].default_value=(0.002,0.003,0.006,1)
T=HERE+'/tex/'
def tmat(name,base,scale,tint=(1,1,1)):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; bs=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,scale,scale)
    nt.links.new(tc.outputs['Object'],mp.inputs['Vector'])
    def img(suffix,cs):
        n=nt.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(T+base+suffix+'_1k.jpg'); n.image.colorspace_settings.name=cs
        n.projection='BOX'; n.projection_blend=0.2; nt.links.new(mp.outputs['Vector'],n.inputs['Vector']); return n
    d=img('_diff','sRGB'); a=img('_arm','Non-Color'); nr=img('_nor_gl','Non-Color')
    mix=nt.nodes.new('ShaderNodeMix'); mix.data_type='RGBA'; mix.blend_type='MULTIPLY'; mix.inputs['Factor'].default_value=1; mix.inputs[7].default_value=(*tint,1)
    nt.links.new(d.outputs['Color'],mix.inputs[6]); nt.links.new(mix.outputs[2],bs.inputs['Base Color'])
    sp=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(a.outputs['Color'],sp.inputs['Color'])
    nt.links.new(sp.outputs['Green'],bs.inputs['Roughness']); nt.links.new(sp.outputs['Blue'],bs.inputs['Metallic'])
    nm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(nr.outputs['Color'],nm.inputs['Color']); nt.links.new(nm.outputs['Normal'],bs.inputs['Normal'])
    return m
tile=tmat('tile','square_tiles',1.1,(0.6,0.8,1.0))
concrete=tmat('conc','plastered_wall_04',0.12,(0.5,0.53,0.58))
steel=mat('steel',(0.75,0.77,0.8),0.22,1)
P=(9,6.5,7)
box('floor',(0,0,-0.2),(P[0]+3,P[1]+3,0.4),tile)
for sx in (-1,1): box('wx',(sx*(P[0]/2+0.6),0,P[2]/2-0.2),(1.2,P[1]+3,P[2]+0.4),concrete)
box('wyb',(0,P[1]/2+0.6,P[2]/2-0.2),(P[0],1.2,P[2]+0.4),concrete)
# near wall low so camera sees in
box('wyn',(0,-(P[1]/2+0.6),1.2),(P[0],1.2,2.8),concrete)
# walls inner tiles
for sx in (-1,1): box('tw',(sx*(P[0]/2-0.02),0,P[2]/2),(0.04,P[1],P[2]),tile)
box('tb',(0,P[1]/2-0.02,P[2]/2),(P[0],0.04,P[2]),tile)
# water volume
WH=5.6
water=box('water',(0,0,WH/2),(P[0],P[1],WH),mat('vol',(1,1,1)))
n=water.data.materials[0].node_tree; n.nodes.clear()
vs=n.nodes.new('ShaderNodeVolumePrincipled'); vs.inputs['Color'].default_value=(0.3,0.6,1,1); vs.inputs['Density'].default_value=0.02; vs.inputs['Anisotropy'].default_value=0.35
o=n.nodes.new('ShaderNodeOutputMaterial'); n.links.new(vs.outputs['Volume'],o.inputs['Volume'])
# water surface with ripples
bpy.ops.mesh.primitive_grid_add(x_subdivisions=1,y_subdivisions=1,size=1,location=(0,0,WH)); sf=bpy.context.object; sf.scale=(P[0],P[1],1)
sm=bpy.data.materials.new('surf'); sm.use_nodes=True; sm.surface_render_method='BLENDED'; sn=sm.node_tree; sb=sn.nodes['Principled BSDF']
sn.nodes.clear()
tr=sn.nodes.new('ShaderNodeBsdfTransparent'); gl_=sn.nodes.new('ShaderNodeBsdfGlossy'); gl_.inputs['Roughness'].default_value=0.05
mx=sn.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value=0.12
oo=sn.nodes.new('ShaderNodeOutputMaterial')
sn.links.new(tr.outputs[0],mx.inputs[1]); sn.links.new(gl_.outputs[0],mx.inputs[2]); sn.links.new(mx.outputs[0],oo.inputs['Surface'])
sb=None
nz=sn.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3.5; nz.inputs['Detail'].default_value=6; nz.inputs['Roughness'].default_value=0.6
tcs=sn.nodes.new('ShaderNodeTexCoord'); sn.links.new(tcs.outputs['Object'],nz.inputs['Vector'])
bu=sn.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=0.12; bu.inputs['Distance'].default_value=0.05
sn.links.new(nz.outputs['Fac'],bu.inputs['Height']); sn.links.new(bu.outputs['Normal'],gl_.inputs['Normal'])
sf.data.materials.append(sm)
# fuel assembly: merged rod grid
GLOW=mat('gl',(0.02,0.1,0.5),0.4,0,(0.05,0.3,1.0),0.9)
HZ=bpy.data.materials.new('hzv'); HZ.use_nodes=True; _hn=HZ.node_tree; _hn.nodes.clear()
EMV=_hn.nodes.new('ShaderNodeVolumePrincipled'); _o=_hn.nodes.new('ShaderNodeOutputMaterial'); _hn.links.new(EMV.outputs['Volume'],_o.inputs['Volume'])
EMV.inputs['Density'].default_value=0.8; EMV.inputs['Color'].default_value=(0.05,0.2,0.8,1); EMV.inputs['Emission Color'].default_value=(0.06,0.3,1,1); EMV.inputs['Emission Strength'].default_value=0.5
def assembly(x,y,h=3.0):
    bm=bmesh.new()
    N=8; pitch=0.085
    for i in range(N):
        for j in range(N):
            cx=(i-(N-1)/2)*pitch; cy=(j-(N-1)/2)*pitch
            bmesh.ops.create_cone(bm,cap_ends=True,segments=6,radius1=0.03,radius2=0.03,depth=h,matrix=__import__('mathutils').Matrix.Translation((cx,cy,h/2)))
    me=bpy.data.meshes.new('rods'); bm.to_mesh(me); bm.free()
    ob=bpy.data.objects.new('rods',me); sc.collection.objects.link(ob); ob.location=(x,y,0.35); ob.data.materials.append(steel)
    # frame top/bottom plates + corner guide tubes
    box('plate',(x,y,0.35+h),(0.76,0.76,0.06),steel)
    box('plate',(x,y,0.35),(0.76,0.76,0.06),steel)
    # blue haze: emissive volume around assembly
    hz=box('hz',(x,y,0.35+h/2+0.1),(0.95,0.95,h+0.5),HZ)
    # glowing top
    glow=GLOW
    bm2=bmesh.new()
    for i in range(N):
        for j in range(N):
            cx=(i-(N-1)/2)*pitch; cy=(j-(N-1)/2)*pitch
            bmesh.ops.create_cone(bm2,cap_ends=True,segments=8,radius1=0.026,radius2=0.026,depth=0.03,matrix=__import__('mathutils').Matrix.Translation((cx,cy,0.0)))
    me2=bpy.data.meshes.new('dots'); bm2.to_mesh(me2); bm2.free()
    d=bpy.data.objects.new('dots',me2); sc.collection.objects.link(d); d.location=(x,y,0.35+h+0.05); d.data.materials.append(glow)
    box('cap',(x,y,0.35+h+0.03),(0.7,0.7,0.02),steel)
for i in range(-3,4):
    for j in range(-1,3):
        if not (abs(i)==3 and j==2):
            assembly(i*1.0,j*1.0+0.2)
# gantry crane above pool
beam=mat('beam',(0.8,0.55,0.08),0.4,0.2)
for sx in (-1,1): box('rail',(sx*(P[0]/2+0.6),0,P[2]+0.15),(0.3,P[1]+3,0.3),steel)
box('bridge',(0.0,3.4,P[2]+1.0),(P[0]+1.8,0.5,0.5),beam)
box('bridge2',(0.0,2.6,P[2]+1.0),(P[0]+1.8,0.5,0.5),beam)
box('trolley',(1.0,0,P[2]+0.2),(1.2,1.4,0.6),mat('trol',(0.12,0.12,0.14),0.5,0.6))
box('cable',(1.0,0,P[2]-1.3),(0.05,0.05,3.0),steel)
box('grapple',(1.0,0,P[2]-3.0),(0.5,0.5,0.4),steel)
# rim railing
for k in range(-4,5):
    box('post',(k*1.0,-(P[1]/2+0.6),2.9),(0.05,0.05,0.9),steel)
box('rail1',(0,-(P[1]/2+0.6),3.35),(P[0],0.05,0.05),steel)
box('rail2',(0,-(P[1]/2+0.6),3.0),(P[0],0.04,0.04),steel)
# lights
def light(kind,loc,e,col,size=1,rot=None):
    bpy.ops.object.light_add(type=kind,location=loc); l=bpy.context.object; l.data.energy=e; l.data.color=col
    if kind=='AREA': l.data.size=size
    if rot: l.rotation_euler=rot
    return l
light('AREA',(0,0,2.5),70,(0.15,0.4,1),6)
light('AREA',(0,-6,8),180,(0.5,0.65,0.9),4,(math.radians(40),0,0))
light('AREA',(0,0,12),900,(0.55,0.7,1),9)
light('AREA',(0,-1,P[2]+1.5),400,(1,0.9,0.7),4)
# camera animation
bpy.ops.object.camera_add(location=(0,-14,13)); cam=bpy.context.object
bpy.ops.object.empty_add(location=(0,0.5,2.6)); tgt=bpy.context.object
tcn=cam.constraints.new('TRACK_TO'); tcn.target=tgt; tcn.track_axis='TRACK_NEGATIVE_Z'; tcn.up_axis='UP_Y'
cam.data.lens=30; sc.camera=cam
N=96
def key(ob,prop,f,val):
    setattr(ob,prop,val); ob.keyframe_insert(prop,frame=f)
key(cam,'location',1,(0,-14,13)); key(cam,'location',N,(2.5,-8.0,6.2))
key(tgt,'location',1,(0,0.5,2.6)); key(tgt,'location',N,(0.2,0.4,1.9))
# glow fade-in: first 24 frames
gb=GLOW.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f,v in((1,0.0),(24,0.9),(N,0.9)): gb.default_value=v; gb.keyframe_insert('default_value',frame=f)
for f,v in((1,0.0),(24,0.5),(N,0.5)): EMV.inputs['Emission Strength'].default_value=v; EMV.inputs['Emission Strength'].keyframe_insert('default_value',frame=f)
for f,v in((1,0.0),(24,0.8),(N,0.8)): EMV.inputs['Density'].default_value=v; EMV.inputs['Density'].keyframe_insert('default_value',frame=f)
sc.frame_start=1; sc.frame_end=N
sc.render.image_settings.file_format='PNG'
import time
os.makedirs(OUT,exist_ok=True)
for fr in range(S0,min(S1,N)+1,STEP):
    sc.frame_set(fr); sc.render.filepath=f'{OUT}/f_{fr:04d}.png'
    t=time.time(); bpy.ops.render.render(write_still=True); print('rendered',fr,round(time.time()-t,1),'s',flush=True)
