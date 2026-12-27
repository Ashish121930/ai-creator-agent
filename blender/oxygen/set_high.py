# high above the clouds, daylight
_src=open(HERE_+'/set_sky.py').read(); exec(_src[_src.index("W_=world"):_src.index("def city")]); setem(MT['win'],.5)
W_=S.world; nt=W_.node_tree; b=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); rp=nt.nodes.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=0; e[0].color=(.62,.72,.84,1); e[1].position=.55; e[1].color=(.030,.10,.34,1); k=e.new(.06); k.color=(.42,.60,.84,1); k=e.new(.22); k.color=(.10,.26,.60,1); nt.links.new(sp.outputs[2],rp.inputs[0]); nt.links.new(rp.outputs[0],b.inputs[0]); b.inputs[1].default_value=.85
import cv2
def fbm(n,f,seed,o=6):
    r=np.random.default_rng(seed); a=np.zeros((n,n),np.float32); w=1
    for k in range(o): m=int(f*2**k)+2; q=cv2.resize(r.random((m,m)).astype(np.float32),(n,n),interpolation=cv2.INTER_CUBIC); a+=w*(1-abs(2*q-1) if k>1 else q); w*=.5
    return (a-a.min())/(a.max()-a.min())
N_=620; h=fbm(N_,7,3); g_=np.linspace(-1,1,N_); g_=np.sign(g_)*np.abs(g_)**1.7*26000; X,Y=np.meshgrid(g_,g_); Z=900*(np.clip(h,.28,1)-.28)**1.25; i=np.arange(N_*N_).reshape(N_,N_); F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); me=bpy.data.meshes.new('cloud'); me.vertices.add(N_*N_); me.vertices.foreach_set('co',np.stack([X,Y,Z],-1).astype(np.float32).ravel()); me.loops.add(len(F)*4); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,len(F)*4,4,dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
m=bpy.data.materials.new('cl'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); n=nt.nodes; l=nt.links; d=n.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.93,.94,.96,1); em_=n.new('ShaderNodeEmission'); em_.inputs[0].default_value=(.40,.56,.82,1); em_.inputs[1].default_value=.18; ad=n.new('ShaderNodeAddShader'); l.new(d.outputs[0],ad.inputs[0]); l.new(em_.outputs[0],ad.inputs[1]); fz=n.new('ShaderNodeEmission'); fz.inputs[0].default_value=(.60,.71,.84,1); fz.inputs[1].default_value=.85; cd=n.new('ShaderNodeCameraData'); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=1500; mr.inputs[2].default_value=24000; l.new(cd.outputs['View Distance'],mr.inputs[0]); pw=n.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=.7; l.new(mr.outputs[0],pw.inputs[0]); mx=n.new('ShaderNodeMixShader'); l.new(pw.outputs[0],mx.inputs[0]); l.new(ad.outputs[0],mx.inputs[1]); l.new(fz.outputs[0],mx.inputs[2]); o=n.new('ShaderNodeOutputMaterial'); l.new(mx.outputs[0],o.inputs[0]); me.materials.append(m); CLD=ob(me); CLD.visible_diffuse=False
SUN=bpy.data.lights.new('sun','SUN'); SUN.energy=3.4; SUN.color=(1,.90,.76); SUN.angle=.01; so=ob(SUN); so.rotation_euler=(1.02,.0,2.2); cf=area((0,0,-60),(0,0,0),120,20000,(.75,.85,1)); cf.parent=J
def put(p,pitch=0,roll=0): J.location=p; J.rotation_euler=(-pitch,roll,0)
def g2(t,x,u):
    p=Vector((0,3000-210*x,1500)); put(p,.02,.02*math.sin(x)); view(p+Vector((58-10*u,-40+26*u,13-3*u)),p+Vector((0,3,-1.5)),33,None)
def k4(t,x,u):
    p=Vector((400,5200-210*x,1500)); put(p); view(p+Vector((62+14*u,74,120+22*u)),p+Vector((-14,-16,0)),32,None)
def k6(t,x,u):
    a=smooth(u); p=Vector((-900,1200-190*x,1150-150*x-10*x*x)); put(p,-.20,.10*a); view(p+Vector((34-8*u,58,20+5*u)),p+Vector((-2,-22,-7)),30,None)
ANIM.update(g2=g2,k4=k4,k6=k6); EXPO=-.35
