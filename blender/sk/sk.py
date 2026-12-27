"""LookInside Shorts kit: 1080x1920, 30 fps, real HDRI light, clean studio backdrops, exact cutaways, instanced particles."""
import os,sys,math,random,time,argparse
SKD=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,SKD+'/../oxygen'); from parts import *; SKD=os.path.dirname(os.path.abspath(__file__))
import bpy; FPS=30; V3=Vector
def env(hdr,st=1.,rot=0.,top=None,bot=None,cam=None):
    """HDRI lights the scene. top/bot = studio gradient the camera sees; without it the camera sees the HDRI (times cam)"""
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; n=nt.nodes; l=nt.links; n.clear(); o=n.new('ShaderNodeOutputWorld'); tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,rot); e=n.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(f'{SKD}/hdr/{hdr}.hdr',check_existing=True); l.new(tc.outputs['Generated'],mp.inputs[0]); l.new(mp.outputs[0],e.inputs[0]); a=n.new('ShaderNodeBackground'); a.inputs[1].default_value=st; l.new(e.outputs[0],a.inputs[0]); b=n.new('ShaderNodeBackground'); lp=n.new('ShaderNodeLightPath'); mx=n.new('ShaderNodeMixShader'); l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); l.new(a.outputs[0],mx.inputs[1]); l.new(b.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0])
    if top:
        sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Window'],sp.inputs[0]); r=n.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='EASE'; r.color_ramp.elements[0].color=(*bot,1); r.color_ramp.elements[1].color=(*top,1); l.new(sp.outputs[1],r.inputs[0]); l.new(r.outputs[0],b.inputs[0]); b.inputs[1].default_value=1.
    else: l.new(e.outputs[0],b.inputs[0]); b.inputs[1].default_value=cam or st
    return a.inputs[1],mp.inputs['Rotation']
def mix_fade(m):
    """adds a see-through control to any material; returns the socket (1 solid .. 0 gone) with bright edges kept"""
    nt=m.node_tree; n=nt.nodes; l=nt.links; o=[q for q in n if q.type=='OUTPUT_MATERIAL' and q.is_active_output][0]; src=o.inputs[0].links[0].from_socket; tr=n.new('ShaderNodeBsdfTransparent'); mx=n.new('ShaderNodeMixShader'); lw=n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.25; mm=n.new('ShaderNodeMath'); mm.operation='MULTIPLY_ADD'; mm.inputs[0].default_value=0; l.new(lw.outputs[1],mm.inputs[1]); v=n.new('ShaderNodeValue'); v.outputs[0].default_value=1; l.new(v.outputs[0],mm.inputs[2]); su=n.new('ShaderNodeMath'); su.operation='SUBTRACT'; su.inputs[0].default_value=1; l.new(v.outputs[0],su.inputs[1]); sc=n.new('ShaderNodeMath'); sc.operation='MULTIPLY'; sc.inputs[1].default_value=.35; l.new(su.outputs[0],sc.inputs[0]); l.new(sc.outputs[0],mm.inputs[0]); l.new(mm.outputs[0],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(src,mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0]); return v.outputs[0]
# ---------- exact solids
class Sol:
    """closed solids sharing one material list, joined and cut exactly"""
    def __init__(s,mats): s.mats=mats; s.o=None
    def _o(s,p,idx):
        me=p.make('sol',True); me.materials.clear(); [me.materials.append(MT[k]) for k in s.mats]; me.polygons.foreach_set('material_index',[idx]*len(me.polygons)); me.update(); return ob(me)
    def op(s,kind,p,idx=0):
        q=s._o(p,idx)
        if s.o is None: s.o=q; return s
        m=s.o.modifiers.new('b','BOOLEAN'); m.object=q; m.operation=kind; m.solver='MANIFOLD'; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(s.o.evaluated_get(dg)); s.o.modifiers.clear(); s.o.data=me; bpy.data.objects.remove(q); return s
    def add(s,p,idx=0): return s.op('UNION',p,idx)
    def sub(s,p,idx=1): return s.op('DIFFERENCE',p,idx)
    def cut(s,c,d,idx=2): return s.op('DIFFERENCE',P_().rbox(s.mats[0],c,d,0,1),idx)
    def keep(s,c,d,idx=2): return s.op('INTERSECT',P_().rbox(s.mats[0],c,d,0,1),idx)
    def done(s,par=None,ang=.6,bev=0,dup=False):
        o=s.o; me=o.data; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=ang); o.parent=par
        if bev: b=o.modifiers.new('bv','BEVEL'); b.width=bev; b.segments=2; b.limit_method='ANGLE'; b.angle_limit=.9
        return o
def cyl_(x,y,z0,z1,r,seg=56,ch=0.):
    pr=[(0,z0),(r-ch,z0),(r,z0+ch),(r,z1-ch),(r-ch,z1),(0,z1)] if ch else [(0,z0),(r,z0),(r,z1),(0,z1)]; return P_().lathe('steel',pr,seg,Matrix.Translation((x,y,0)))
def resample(P,R,n):
    """smooth path through points with radii"""
    P=np.array(P,float); R=np.array(R,float); m=len(P); t=np.arange(m); u=np.linspace(0,m-1,n); T=np.gradient(P,axis=0)
    i=np.clip(u.astype(int),0,m-2); f=(u-i)[:,None]; h=lambda A,D:(2*f**3-3*f**2+1)*A[i]+(f**3-2*f**2+f)*D[i]+(-2*f**3+3*f**2)*A[i+1]+(f**3-f**2)*D[i+1]
    k=(u-i); r=R[i]+(R[i+1]-R[i])*(k*k*(3-2*k)); return h(P,T),r
def tube_(P,R,n=60,seg=40): a,r=resample(P,R,n); return P_().tube('steel',a,r,seg)
class Dots:
    """thousands of small balls, moved by setting their points"""
    def __init__(s,mt,r,n,seg=2,par=None):
        s.n=n; me=bpy.data.meshes.new('dots'); me.from_pydata([(0,0,-99)]*n,[],[]); s.o=ob(me,par=par); s.o.instance_type='VERTS'; s.o.show_instancer_for_render=False; bm=BM.new(); BM.ops.create_icosphere(bm,subdivisions=seg,radius=r); b=bpy.data.meshes.new('dot'); bm.to_mesh(b); bm.free(); b.polygons.foreach_set('use_smooth',[True]*len(b.polygons)); b.materials.append(MT[mt]); s.b=ob(b,par=s.o)
    def set(s,P): P=np.asarray(P,np.float32); s.o.data.vertices.foreach_set('co',P.ravel()); s.o.data.update()
class Flow:
    """particles along a pipe: speed goes up where the pipe is narrow"""
    def __init__(s,P,R,n,seed=0,fill=.78,half=True,vexp=1.6):
        s.P,s.R=resample(P,R,400); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.P,axis=0),axis=1))]; s.L=d; T=np.gradient(s.P,axis=0); s.T=T/np.linalg.norm(T,axis=1)[:,None]; r=np.random.default_rng(seed); s.ph=r.uniform(0,1,n); a=r.uniform(0,pi,n) if half else r.uniform(0,2*pi,n); q=np.sqrt(r.uniform(0,1,n))*fill; s.a=a; s.q=q; w=(s.R/s.R.max())**vexp; s.tt=np.r_[0,np.cumsum(np.diff(d)*(w[1:]+w[:-1])/2)]; s.T0=s.tt[-1]; s.w=r.uniform(.85,1.15,n)
    def at(s,x,lo=0.,hi=1.):
        """x = how far the flow has run (1 = one full pass)"""
        u=(s.ph+x)%1.; tt=u*s.T0; i=np.interp(tt,s.tt,np.arange(400)); f=lambda A:np.stack([np.interp(i,np.arange(400),A[:,k]) for k in range(3)],1); p=f(s.P); T=f(s.T); r=np.interp(i,np.arange(400),s.R)*s.q; yv=np.array([0,1.,0]); N=np.cross(T,yv); N/=np.linalg.norm(N,axis=1)[:,None]; o=p+N*(r*np.cos(s.a))[:,None]+yv*(r*np.sin(s.a))[:,None]; o[(u<lo)|(u>hi)]=(0,0,-99); return o
def spring_(o,p0,p1,r,turns): n=o.n; u=np.linspace(0,1,n); a=2*pi*turns*u; o.set(np.stack([p0[0]+(p1[0]-p0[0])*u+r*np.cos(a),p0[1]+(p1[1]-p0[1])*u+r*np.sin(a),p0[2]+(p1[2]-p0[2])*u],1))
def car(loc=(0,0,0),rz=0.,paint=None):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=SKD+'/mdl/CarConcept.glb'); new=[o for o in bpy.data.objects if o not in old]; e=empty(loc,(0,0,rz)); [setattr(o,'parent',e) for o in new if o.parent is None]
    for k in('License Plate',): 
        for o in new:
            if o.name.startswith(k): o.hide_render=True
    if paint:
        for m in bpy.data.materials:
            if m.name.startswith('Paint 1'): b=[q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0]; [m.node_tree.links.remove(k) for k in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value=(*paint,1)
    return e,new
def hide(objs,v=True): 
    for o in objs:
        if o is None: continue
        o.hide_render=v
        for c in o.children_recursive: c.hide_render=v
def orbit(c,r,az,el): return V3(c)+V3((r*math.cos(el)*math.sin(az),-r*math.cos(el)*math.cos(az),r*math.sin(el)))
def bump(t,t0,k=9.,d=6.): x=t-t0; return 0. if x<0 else 1-math.exp(-d*x)*math.cos(k*x)      # springy arrive
def args():
    ap=argparse.ArgumentParser(); ap.add_argument('--jobs',required=True); ap.add_argument('--w',type=int,default=540); ap.add_argument('--spp',type=int,default=16); ap.add_argument('--out',default='prev'); return ap.parse_args()
def run(A,SH,JOBS,ANIM,expo=0.,look=None,bounce=(5,3,3,5)):
    r=S.render; r.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.samples=A.spp; c.use_adaptive_sampling=True; c.adaptive_threshold=float(os.environ.get('THR','.06')); c.adaptive_min_samples=int(os.environ.get('MINS','6')); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces,c.diffuse_bounces,c.glossy_bounces,c.transmission_bounces=bounce; c.transparent_max_bounces=14; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False; c.use_light_tree=False; r.use_persistent_data=False
    r.resolution_x=A.w; r.resolution_y=A.w*16//9; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; S.view_settings.view_transform='Khronos PBR Neutral'; os.makedirs(A.out,exist_ok=True); print('built',flush=True)
    for sh,fl in JOBS:
        _,t0,t1=SH[sh]; f0,f1=round(t0*FPS),round(t1*FPS); fr=[]
        for p in fl.split(','):
            if '-' in p: a,b=p.split('-'); fr+=range(int(a),min(int(b),f1-f0-1)+1)
            else: fr.append(int(float(p)*(f1-f0-1)) if '.' in p else int(p))
        for f in fr:
            T0=time.time(); t=(f0+f)/FPS; S.view_settings.exposure=expo; ANIM[sh](t,t-t0,(t-t0)/(t1-t0)); bpy.context.view_layer.update(); r.filepath=os.path.abspath(f'{A.out}/'+(f'{f0+f:05d}.png' if '-' in fl else f'{sh}_{f:03d}.png')); bpy.ops.render.render(write_still=True); print('frame',sh,f,round(time.time()-T0,1),'s',flush=True)
