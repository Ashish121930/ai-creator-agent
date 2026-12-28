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
            if m.name.startswith('Paint 1'): b=[q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0]; [m.node_tree.links.remove(k) for k in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value=(*paint,1); [m.node_tree.links.remove(k) for k in list(b.inputs['Normal'].links)]
    return e,new
def hide(objs,v=True): 
    v=bool(v)
    for o in objs:
        if o is None: continue
        o.hide_render=v
        for c in o.children_recursive: c.hide_render=v
def orbit(c,r,az,el): return V3(c)+V3((r*math.cos(el)*math.sin(az),-r*math.cos(el)*math.cos(az),r*math.sin(el)))
def bump(t,t0,k=9.,d=6.): x=t-t0; return 0. if x<0 else 1-math.exp(-d*x)*math.cos(k*x)      # springy arrive
def args():
    ap=argparse.ArgumentParser(); ap.add_argument('--jobs',required=True); ap.add_argument('--w',type=int,default=540); ap.add_argument('--spp',type=int,default=16); ap.add_argument('--out',default='prev'); return ap.parse_args()
def run(A,SH,JOBS,ANIM,expo=0.,look=None,bounce=(5,3,3,5)):
    r=S.render; r.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.samples=A.spp; c.use_adaptive_sampling=True; c.adaptive_threshold=float(os.environ.get('THR','.08')); c.adaptive_min_samples=int(os.environ.get('MINS','4')); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces,c.diffuse_bounces,c.glossy_bounces,c.transmission_bounces=bounce; c.transparent_max_bounces=int(os.environ.get("TMB","14")); c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False; c.use_light_tree=False; r.use_persistent_data=os.environ.get('PDS','0')=='1'
    r.resolution_x=A.w; r.resolution_y=(A.w*9//16//2*2 if globals().get('WIDE') or getattr(sys.modules['__main__'],'WIDE',False) else A.w*16//9); r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; S.view_settings.view_transform='Khronos PBR Neutral'; os.makedirs(A.out,exist_ok=True); print('built',flush=True)
    for sh,fl in JOBS:
        _,t0,t1=SH[sh]; f0,f1=round(t0*FPS),round(t1*FPS); fr=[]
        for p in fl.split(','):
            if '-' in p: a,b=p.split('-'); fr+=range(int(a),min(int(b),f1-f0-1)+1)
            else: fr.append(int(float(p)*(f1-f0-1)) if '.' in p else int(p))
        for f in fr:
            T0=time.time(); t=(f0+f)/FPS; S.view_settings.exposure=expo; ANIM[sh](t,t-t0,(t-t0)/(t1-t0)); bpy.context.view_layer.update(); r.filepath=os.path.abspath(f'{A.out}/'+(f'{f0+f:05d}.png' if '-' in fl else f'{sh}_{f:03d}.png')); bpy.ops.render.render(write_still=True); print('frame',sh,f,round(time.time()-T0,1),'s',flush=True)
class Streaks:
    """rain and spray: thin drops stretched along their speed"""
    def __init__(s,mt,n,w=.004,par=None):
        s.n=n; s.w=w; F=[]
        for i in range(n): b=6*i; F+=[(b,b+1+k,b+1+(k+1)%4) for k in range(4)]+[(b+5,b+1+(k+1)%4,b+1+k) for k in range(4)]
        me=bpy.data.meshes.new('streak'); me.from_pydata([(0,0,-99)]*(6*n),[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.materials.append(MT[mt]); s.o=ob(me,par=par)
    def set(s,P,V,L=.02,ok=None):
        """P points, V velocities, L seconds of travel shown"""
        P=np.asarray(P,float); V=np.asarray(V,float); sp=np.linalg.norm(V,axis=1)[:,None]+1e-6; d=V/sp; a=np.cross(d,[.31,.77,.55]); a/=np.linalg.norm(a,axis=1)[:,None]+1e-9; b=np.cross(d,a); h=np.maximum(sp*L/2,s.w*1.1)*d; Q=np.stack([P-h,P+a*s.w,P+b*s.w,P-a*s.w,P-b*s.w,P+h],1)
        if ok is not None: Q[~ok]=(0,0,-99)
        s.o.data.vertices.foreach_set('co',Q.astype(np.float32).ravel()); s.o.data.update()
    def off(s): s.o.hide_render=True
def flamemat(nm,st=6.,blue=True):
    m=bpy.data.materials.new(nm); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); n=nt.nodes; l=nt.links; tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'],sp.inputs[0]); r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.05,.18,1,1) if blue else (1,.30,.02,1); e[1].position=1; e[1].color=(1,.20,.01,1); k=e.new(.16); k.color=(1,.42,.05,1); k=e.new(.45); k.color=(1,.62,.16,1); k=e.new(.75); k.color=(1,.42,.05,1); l.new(sp.outputs[2],r.inputs[0]); em_=n.new('ShaderNodeEmission'); em_.inputs[1].default_value=st; l.new(r.outputs[0],em_.inputs[0]); tr=n.new('ShaderNodeBsdfTransparent'); mx=n.new('ShaderNodeMixShader'); lw=n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; mr=n.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs[1].default_value=.15; mr.inputs[2].default_value=.85; mr.inputs[3].default_value=.95; mr.inputs[4].default_value=0; l.new(lw.outputs[1],mr.inputs[0]); a2=n.new('ShaderNodeMapRange'); a2.inputs[1].default_value=0; a2.inputs[2].default_value=.22; a2.inputs[3].default_value=.35 if blue else .1; l.new(sp.outputs[2],a2.inputs[0]); mm=n.new('ShaderNodeMath'); mm.operation='MULTIPLY'; l.new(mr.outputs[0],mm.inputs[0]); l.new(a2.outputs[0],mm.inputs[1]); l.new(mm.outputs[0],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(em_.outputs[0],mx.inputs[2]); o=n.new('ShaderNodeOutputMaterial'); l.new(mx.outputs[0],o.inputs[0]); MT[nm]=m; return m
class Flame:
    """one licking tongue of fire, base at 0, height h, radius r"""
    def __init__(s,mt,h,r,ph=0.,par=None,wild=1.):
        s.h,s.r,s.ph,s.wd=h,r,ph,wild; s.nz,s.na=22,22; s.u=np.linspace(0,1,s.nz); F=[(i*s.na+k,i*s.na+(k+1)%s.na,(i+1)*s.na+(k+1)%s.na,(i+1)*s.na+k) for i in range(s.nz-1) for k in range(s.na)]; me=bpy.data.meshes.new('flame'); me.from_pydata([(0,0,0)]*(s.nz*s.na),[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.materials.append(MT[mt]); s.o=ob(me,par=par); s.o.visible_shadow=False; s.set(0)
    def set(s,t,k=1.,lean=(0,0)):
        u=s.u; w=s.wd; H=s.h*k*(1+.13*w*math.sin(t*13+s.ph)+.09*w*math.sin(t*21.7+s.ph*2)); prof=np.sin(np.pi*np.minimum(1,u*.98+.02)**.55)**.9*(1-u**2.2)+.05*(1-u); R=s.r*prof*(1+.10*w*np.sin(t*17+u*7+s.ph)); x=s.r*w*.75*u**1.4*np.sin(t*9.5-u*4.5+s.ph)+lean[0]*u**1.5*H; y=s.r*w*.6*u**1.4*np.sin(t*8.1-u*4+s.ph*1.7)+lean[1]*u**1.5*H; a=2*np.pi*np.arange(s.na)/s.na
        P=np.stack([x[:,None]+R[:,None]*np.cos(a),y[:,None]+R[:,None]*np.sin(a),(u*H)[:,None]*np.ones(s.na)],2); s.o.data.vertices.foreach_set('co',P.astype(np.float32).ravel()); s.o.data.update()

class Car:
    """the driving car: faces -y, wheels roll with the distance"""
    def __init__(s,paint=None): s.e,s.o=car((0,0,0),0.,paint); s.w=[(bpy.data.objects['WheelFrontL'],1),(bpy.data.objects['WheelFrontR'],1),(bpy.data.objects['WheelRearL'],0),(bpy.data.objects['WheelRearR'],0)]; [setattr(o,'rotation_mode','XYZ') for o,_ in s.w]; s.base={o.name:o.matrix_world.translation.copy() for o,_ in s.w}
    def set(s,y,x=0.,z=0.,rz=0.,steer=0.,pitch=0.,d=None):
        s.e.location=(x,y,z); s.e.rotation_euler=(pitch,0,rz); a=(y if d is None else d)/.38
        for i,(o,f) in enumerate(s.w): o.rotation_euler=(a+i,0,steer*f)
    def emis(s,name,v):
        for m in bpy.data.materials:
            if m.name.startswith(name): b=[q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0]; b.inputs['Emission Strength'].default_value=v
def softtex():
    """a soft puff picture, made once"""
    f='/tmp/sk_puff.png'
    if not os.path.exists(f):
        import cv2; r=np.random.default_rng(3); n=256; y,x=np.mgrid[0:n,0:n]/(n-1)*2-1; a=np.clip(1-np.hypot(x,y),0,1); q=np.zeros((n,n),np.float32)
        for k,w in((4,1.),(8,.6),(16,.35),(32,.18)): q+=w*cv2.resize(r.uniform(-1,1,(k,k)).astype(np.float32),(n,n),interpolation=cv2.INTER_CUBIC)
        a=np.clip(a*1.5+q*.35*(a>0)-.12,0,1)**1.4*np.clip((1-np.hypot(x,y))*3,0,1); im=np.zeros((n,n,4),np.uint8); im[...,:3]=255; im[...,3]=(a*255).astype(np.uint8); cv2.imwrite(f,im)
    return f
class Puffs:
    """soft smoke: camera-facing puffs. set(P,size,alpha)"""
    def __init__(s,n,col=(.45,.47,.50),lit=.35,par=None):
        s.n=n; r=np.random.default_rng(n); s.rot=r.uniform(0,6.28,n); s.sp=r.uniform(-.5,.5,n); me=bpy.data.meshes.new('puffs'); me.from_pydata([(0,0,-99)]*(4*n),[],[(4*i,4*i+1,4*i+2,4*i+3) for i in range(n)]); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.tile(np.array([0,0,1,0,1,1,0,1],np.float32),n)); s.ca=me.color_attributes.new('al','FLOAT_COLOR','POINT')
        m=bpy.data.materials.new('puff'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes; l=nt.links; t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(softtex(),check_existing=True); at=N.new('ShaderNodeAttribute'); at.attribute_name='al'; mm=N.new('ShaderNodeMath'); mm.operation='MULTIPLY'; l.new(t.outputs[1],mm.inputs[0]); l.new(at.outputs['Fac'],mm.inputs[1]); d=N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(*col,1); tl=N.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=(*col,1); ad=N.new('ShaderNodeMixShader'); l.new(d.outputs[0],ad.inputs[1]); l.new(tl.outputs[0],ad.inputs[2]); e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=lit; a2=N.new('ShaderNodeAddShader'); l.new(ad.outputs[0],a2.inputs[0]); l.new(e.outputs[0],a2.inputs[1]); tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); l.new(mm.outputs[0],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(a2.outputs[0],mx.inputs[2]); o=N.new('ShaderNodeOutputMaterial'); l.new(mx.outputs[0],o.inputs[0]); me.materials.append(m); s.o=ob(me,par=par); s.o.visible_shadow=False
    def set(s,P,size,alpha,t=0.):
        """call after the camera is placed"""
        s.o.hide_render=False; bpy.context.view_layer.update(); Q=np.array(cam.rotation_quaternion.to_matrix() if cam.rotation_mode=='QUATERNION' else cam.matrix_world.to_3x3()); P=np.asarray(P,float); a=s.rot+s.sp*t; c,q=np.cos(a),np.sin(a); z=np.broadcast_to(np.asarray(size,float),(s.n,)); V=[]
        for x,y in((-1,-1),(1,-1),(1,1),(-1,1)): X=(x*c-y*q)*z; Y=(x*q+y*c)*z; V.append(P+X[:,None]*Q[:,0]+Y[:,None]*Q[:,1])
        s.o.data.vertices.foreach_set('co',np.stack(V,1).astype(np.float32).ravel()); al=np.repeat(np.broadcast_to(np.asarray(alpha,np.float32),(s.n,)),4); s.ca.data.foreach_set('color',np.repeat(al[:,None],4,1).astype(np.float32).ravel()); s.o.data.update()
    def off(s): s.o.hide_render=True
def text3(txt,mt,size=.01,ext=.0004,par=None,loc=(0,0,0),rot=(0,0,0),align='CENTER'):
    c=bpy.data.curves.new('t','FONT'); c.body=txt; c.size=size; c.extrude=ext; c.align_x=align; c.align_y='CENTER'; c.font=bpy.data.fonts.load(SKD+'/Montserrat-Bold.ttf',check_existing=True); c.materials.append(MT[mt]); return ob(c,loc,rot,par)

def fogify(names,d0,d1,col,mx=1.):
    """far things fade into the air colour (cheap haze)"""
    for k in names:
        m=MT[k]; nt=m.node_tree; n=nt.nodes; l=nt.links; o=[q for q in n if q.type=='OUTPUT_MATERIAL' and q.is_active_output][0]; src=o.inputs[0].links[0].from_socket; cd=n.new('ShaderNodeCameraData'); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=d0; mr.inputs[2].default_value=d1; mr.inputs[4].default_value=mx; l.new(cd.outputs['View Distance'],mr.inputs[0]); e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); x=n.new('ShaderNodeMixShader'); l.new(mr.outputs[0],x.inputs[0]); l.new(src,x.inputs[1]); l.new(e.outputs[0],x.inputs[2]); l.new(x.outputs[0],o.inputs[0])
def act(a,t,loc,rz,L=None,R=None,lean=0.,crouch=0.,feet=((.11,-.02),(-.11,.03)),lk=(0,0),lp=(.8,.6,-.7),rp=(-.8,.6,-.7),mor={},gz=(0,0),seed=0,shift=(0,0),twist_=0.,hipx=0.,lift=(0,0),fist=0.):
    """a standing performance: feet planted, body leaning, wrists at world points"""
    k=a.k; G=a.rest(); r=np.random.default_rng(seed); ph=r.uniform(0,6.28,4); br=math.sin(2*pi*t/3.4+ph[0]); root=a.h('Hips').copy(); root[2]+=-a.floor-.012*k-crouch; root[0]+=shift[0]; root[1]+=shift[1]
    G['Hips']=Rx(hipx+lean*.35)@Rz(twist_*.3); G['LHipJoint']=G['RHipJoint']=G['Hips']; G['LowerBack']=Rz(twist_*.5)@Rx(hipx+lean*.6); G['Spine']=Rz(twist_*.8)@Rx(hipx+lean*.85+.004*br); G['Spine1']=Rz(twist_)@Rx(hipx+lean-.010*br)
    for b in a.bones:
        if b.startswith(('LeftSh','RightSh','Neck','Head')): G[b]=G['Spine1'].copy()
    for i,(sd,l,s) in enumerate((('Left','LL',1),('Right','RL',-1))): tg=np.array([feet[i][0]*k,feet[i][1]*k+a.h(sd+'Foot')[1],a.h(sd+'Foot')[2]-a.floor+lift[i]]); a.ik(G,root,l,tg,(s*.25,-1,0)); G[sd+'Foot']=Rz(s*.18); G[sd+'ToeBase']=G[sd+'Foot']
    P=a.fk(G,root); Q=Rz(-rz)
    for sd,l,W,po,s in(('Left','LA',L,lp,1),('Right','RA',R,rp,-1)):
        if W is None: sh=P[a.I[sd+'Arm']]; a.ik(G,root,l,sh+np.array([s*.085*k,-.05*k,-.51*k]),(s*.6,1,0)); a.hand(G,sd[0],G[sd+'ForeArm'])
        else: a.ik(G,root,l,Q@(np.asarray(W,float)-np.asarray(loc,float)),po); a.hand(G,sd[0],G[sd+'ForeArm'])
    if fist: grip_(G,'Left',fist); grip_(G,'Right',fist)
    look(G,*lk); a.zfloor=float(loc[2]) if a.skirt and not a.skirt.hide_render else -99; a.apply(G,root,loc,rz,{'blink':blinkf(t,seed+3),**mor},gz); return a.Pw
def rot_(ax,an): ax=np.asarray(ax,float); return np.array(Matrix.Rotation(an,3,Vector(ax/np.linalg.norm(ax))))
def grip_(G,sd,f,palm=(0,0,-1)):
    """turn the palm toward a direction and close the fingers"""
    s=1 if sd=='Left' else -1; F=G[sd+'ForeArm'].copy(); d=F@np.array([s*.507,-.712,-.483]); N=F@np.array([-s*.84,.35,.21]); q=lambda v:(lambda u:u/(np.linalg.norm(u)+1e-9))(v-d*(v@d)); N=q(N); T=q(np.asarray(palm,float)); an=math.atan2(np.cross(N,T)@d,N@T)*min(1,f*1.0); G[sd+'ForeArm']=rot_(d,an*.45)@F; H=rot_(d,an)@F; W=np.array([-.33,-s*.16,-s*.93]); G[sd+'Hand']=H; G[sd+'FingerBase']=H@rot_(W,f*.30); G[sd+'HandFinger1']=H@rot_(W,f*1.35); G[sd[0]+'Thumb']=H
