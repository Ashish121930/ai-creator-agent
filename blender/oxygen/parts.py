"""Oxygen mask film: light materials (picture textures only) and all the hardware: cabin, seats, masks, generator, jet."""
import os,sys,math,random
HERE_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE_+'/../beforeac'); sys.path.insert(0,HERE_)
os.environ.setdefault('FOGD','[2000,9000,0]')
from moves import *
import kit,bmesh as BM
pi=math.pi; X3=np.array([1.,0,0]); Z3=np.array([0,0,1.])
def smooth(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def key(x,*K):
    if x<=K[0][0]: return K[0][1]
    for (a,p),(b,q) in zip(K[:-1],K[1:]):
        if x<=b: u=smooth((x-a)/(b-a)); return p+(q-p)*u if not hasattr(p,'__len__') else tuple(m+(n-m)*u for m,n in zip(p,q))
    return K[-1][1]
# ---------- materials
MT={}
def sm(name,col=(.8,.8,.8),rough=.5,metal=0,nor=None,ns=4.,nst=.5,grime=0.,gs=.7,coat=0,trans=0,alpha=1,sss=0,emit=None,spec=.5,img=None,uv=False,ior=1.45,sheen=0):
    if name in MT: return MT[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; n=nt.nodes; l=nt.links; b=[q for q in n if q.type=='BSDF_PRINCIPLED'][0]
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.08; b.inputs['Transmission Weight'].default_value=trans; b.inputs['Alpha'].default_value=alpha; b.inputs['Specular IOR Level'].default_value=spec; b.inputs['IOR'].default_value=ior; b.inputs['Sheen Weight'].default_value=sheen
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(1,.6,.2); b.inputs['Subsurface Scale'].default_value=.004
    if emit: b.inputs['Emission Color'].default_value=(*emit[:3],1); b.inputs['Emission Strength'].default_value=emit[3]
    def tx(f,s,nc=True,box=True):
        t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{HERE_}/tex/{f}.png',check_existing=True)
        if nc: t.image.colorspace_settings.name='Non-Color'
        c=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(s,s,s) if not hasattr(s,'__len__') else s
        if box: t.projection='BOX'; t.projection_blend=.25; l.new(c.outputs['Object'],mp.inputs[0])
        else: l.new(c.outputs['UV'],mp.inputs[0])
        l.new(mp.outputs[0],t.inputs[0]); return t
    base=None
    if img: t=tx(img,1.,False,False); base=t.outputs[0]; l.new(base,b.inputs['Base Color'])
    if nor: t=tx(nor,ns,True,not uv); q=n.new('ShaderNodeNormalMap'); q.inputs[0].default_value=nst; l.new(t.outputs[0],q.inputs[1]); l.new(q.outputs[0],b.inputs['Normal'])
    if grime:
        t=tx('grime',gs); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.45; mr.inputs[2].default_value=1; mr.inputs[3].default_value=1-grime; mr.inputs[4].default_value=1; l.new(t.outputs[0],mr.inputs[0]); mx=n.new('ShaderNodeVectorMath'); mx.operation='SCALE'; mx.inputs[0].default_value=col
        if base: l.new(base,mx.inputs[0])
        l.new(mr.outputs[0],mx.inputs['Scale']); l.new(mx.outputs[0],b.inputs['Base Color'])
        r2=n.new('ShaderNodeMapRange'); r2.inputs[1].default_value=.45; r2.inputs[3].default_value=min(1,rough*1.35); r2.inputs[4].default_value=rough*.85; l.new(t.outputs[0],r2.inputs[0]); l.new(r2.outputs[0],b.inputs['Roughness'])
    MT[name]=m; return m
def em(name,col,st):
    if name in MT: return MT[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=st; o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0],o.inputs[0]); m['e']=1; MT[name]=m; return m
def setem(m,v): [setattr(n.inputs[1],'default_value',v) for n in m.node_tree.nodes if n.type=='EMISSION']
sm('wall',(.74,.735,.71),.52,nor='plastic_n',ns=5,nst=.35,grime=.10); sm('ceil',(.80,.80,.785),.6,nor='plastic_n',ns=4,nst=.25); sm('bin',(.72,.72,.70),.34,nor='plastic_n',ns=5,nst=.25,grime=.08,coat=.15)
sm('psu',(.60,.60,.585),.45,nor='plastic_n',ns=9,nst=.45,grime=.10); sm('psudark',(.05,.05,.052),.6); sm('leather',(.020,.030,.055),.42,nor='leather_n',ns=5.5,nst=.55,grime=.25,gs=1.6); sm('leather2',(.035,.055,.10),.40,nor='leather_n',ns=5.5,nst=.5)
sm('shell',(.33,.34,.35),.45,nor='plastic_n',ns=9,nst=.4,grime=.12); sm('carpet',(.045,.052,.075),.98,nor='carpet_n',ns=5,nst=1.,grime=.3); sm('alu',(.62,.63,.65),.32,1,nor='brushed_n',ns=3,nst=.35,grime=.25,gs=2); sm('steel',(.72,.72,.73),.20,1,nor='brushed_n',ns=5,nst=.45,grime=.30,gs=5); sm('steel2',(.52,.53,.55),.30,1,grime=.35,gs=9)
sm('primer',(.20,.245,.125),.55,nor='plastic_n',ns=6,nst=.4,grime=.35,gs=1.2); sm('insul',(.60,.57,.45),.95,nor='weave_n',ns=3,nst=1,grime=.4); sm('blanket',(.66,.67,.70),.35,.6,nor='carpet_n',ns=1.2,nst=.9,grime=.3)
sm('strapd',(.05,.055,.065),.75,nor='weave_n',ns=30,nst=.8); sm('mask',(.86,.52,.018),.34,sss=.25,nor='plastic_n',ns=30,nst=.12,coat=.2); sm('maskin',(.80,.47,.02),.42,sss=.2); sm('strap',(.80,.80,.77),.8,nor='weave_n',ns=40,nst=.6); sm('tube',(.80,.86,.88),.12,trans=.6,ior=1.15,coat=.3); sm('bag',(.86,.90,.92),.16,alpha=.30,coat=.6,spec=.8); sm('cord',(.80,.78,.70),.8)
sm('label',(1,1,1),.42,img='can_label',uv=True,coat=.15); sm('sodaA',(1,1,1),.28,.55,img='soda_a',coat=.4); sm('sodaB',(1,1,1),.28,.55,img='soda_b',coat=.4); sm('red',(.55,.02,.015),.4); sm('brass',(.75,.52,.20),.28,1,grime=.3,gs=9); sm('pad',(.75,.42,.10),.9); sm('black',(.015,.015,.017),.5); sm('band',(.80,.36,.05),.6)
sm('skinout',(.80,.81,.82),.30,.0,grime=.10,gs=.35,coat=.35); sm('navy',(.016,.035,.085),.28,coat=.4); sm('wing',(.52,.54,.56),.36,.4,grime=.12,gs=.3); sm('dark',(.012,.013,.015),.5); sm('glass',(.02,.025,.03),.06,spec=.9,alpha=.22); sm('table',(.045,.042,.040),.36,grime=.25,gs=2); sm('paper',(.75,.74,.70),.85); sm('magazine',(.35,.16,.10),.4)
# ---------- mesh building
class P_:
    """collects pieces into one mesh"""
    def __init__(s): s.v=[]; s.f=[]; s.m=[]; s.s=[]; s.uv=[]; s.ms=[]
    def add(s,V,F,mt,smooth_=True,uv=None):
        if mt not in s.ms: s.ms.append(mt)
        o=len(s.v); s.v+=[tuple(p) for p in V]; k=s.ms.index(mt)
        for f in F: s.f.append(tuple(i+o for i in f)); s.m.append(k); s.s.append(smooth_); s.uv+=[uv[i] for i in f] if uv is not None else [(0,0)]*len(f)
        return s
    def rbox(s,mt,c,d,r=.01,seg=3,rot=None,fn=None):
        bm=BM.new(); BM.ops.create_cube(bm,size=1); 
        for v in bm.verts: v.co=Vector((v.co.x*d[0],v.co.y*d[1],v.co.z*d[2]))
        r=min(r,min(d)*.499); r>0 and BM.ops.bevel(bm,geom=list(bm.edges),offset=r,segments=seg,profile=.5,affect='EDGES'); bm.verts.index_update(); V=[v.co.copy() for v in bm.verts]
        if fn: V=[Vector(fn(*v)) for v in V]
        V=[(rot@v if rot else v)+Vector(c) for v in V]; F=[[v.index for v in f.verts] for f in bm.faces]; bm.free(); return s.add(V,F,mt,seg>1)
    def cushion(s,mt,c,d,r,rot=None,puff=.02,n=14):
        """soft box: grid cube pushed to a rounded, puffed form"""
        V=[];F=[]; ix={}
        def pt(a,b,e): 
            k=(round(a,5),round(b,5),round(e,5))
            if k not in ix: ix[k]=len(V); V.append(k)
            return ix[k]
        L=[2*i/n-1 for i in range(n+1)]
        for ax in range(3):
            for sg in(-1,1):
                for i in range(n):
                    for j in range(n):
                        q=[]
                        for a,b in((i,j),(i+1,j),(i+1,j+1),(i,j+1)): p=[0,0,0]; p[ax]=sg; p[(ax+1)%3]=L[a]; p[(ax+2)%3]=L[b]; q.append(pt(*p))
                        F.append(q if sg>0 else q[::-1])
        O=[]
        for p in V:
            h=np.array(d)/2; x=np.array(p)*h; q=np.clip(x,-(h-r),h-r); e=x-q; L_=np.linalg.norm(e); x=q+(e/L_*r if L_>1e-9 else 0); a=np.array(p); pf=puff*np.array([(1-a[1]**2)*(1-a[2]**2),(1-a[0]**2)*(1-a[2]**2),(1-a[0]**2)*(1-a[1]**2)])*np.sign(a)*(np.abs(a)>.999); x=x+pf; v=Vector(x); O.append((rot@v if rot else v)+Vector(c))
        return s.add(O,F,mt,True)
    def tube(s,mt,pts,r,seg=10,cap=True):
        pts=[Vector(p) for p in pts]; V=[];F=[]; up=None; nn=len(pts); rs=r if hasattr(r,'__len__') else [r]*nn
        for i,p in enumerate(pts):
            t=(pts[min(i+1,nn-1)]-pts[max(i-1,0)]).normalized()
            if up is None: up=t.orthogonal().normalized()
            up=(up-t*up.dot(t)).normalized(); w=t.cross(up); V+=[p+(up*math.cos(2*pi*k/seg)+w*math.sin(2*pi*k/seg))*rs[i] for k in range(seg)]
        for i in range(nn-1): F+=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for k in range(seg)]
        if cap: F+=[tuple(reversed(range(seg))),tuple(range((nn-1)*seg,nn*seg))]
        return s.add(V,F,mt,True)
    def lathe(s,mt,prof,seg=48,M_=None,a0=0,a1=2*pi,uvs=False,sharp=False):
        """prof: (r,z); axis z, then matrix"""
        V=[];F=[];U=[]; full=abs(a1-a0-2*pi)<1e-6; n=seg+1; zz=[p[1] for p in prof]; z0,z1=min(zz),max(zz)
        for r,z in prof:
            for k in range(n): a=a0+(a1-a0)*k/seg; V.append(Vector((r*math.cos(a),r*math.sin(a),z))); U.append((k/seg,(z-z0)/(z1-z0+1e-9)))
        for i in range(len(prof)-1): F+=[(i*n+k,i*n+k+1,(i+1)*n+k+1,(i+1)*n+k) for k in range(seg)]
        if M_ is not None: V=[M_@v for v in V]
        return s.add(V,F,mt,not sharp,U if uvs else None)
    def make(s,name='part',weld=False):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f); me.polygons.foreach_set('use_smooth',s.s); me.polygons.foreach_set('material_index',s.m); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.array(s.uv,np.float32).ravel()); [me.materials.append(MT[k]) for k in s.ms]
        if weld:
            bm=BM.new(); bm.from_mesh(me); BM.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); BM.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
        me.validate(); me.update(); return me
def ob(me,loc=(0,0,0),rot=(0,0,0),par=None,sc=1,name=None):
    o=bpy.data.objects.new(name or (me.name if me else 'e'),me); o.location=loc; o.rotation_euler=rot; o.scale=(sc,)*3 if not hasattr(sc,'__len__') else sc; o.parent=par; S.collection.objects.link(o); return o
def empty(loc=(0,0,0),rot=(0,0,0),par=None): return ob(None,loc,rot,par)
class Tube:
    """a bendy line redrawn every frame"""
    def __init__(s,mt,r,n=24,par=None):
        c=bpy.data.curves.new('tube','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=3; sp=c.splines.new('POLY'); sp.points.add(n-1); sp.use_smooth=True; c.materials.append(MT[mt]); c.use_fill_caps=True; s.c=c; s.n=n; s.o=ob(c,par=par)
    def set(s,P): P=np.asarray(P,np.float32); s.c.splines[0].points.foreach_set('co',np.c_[P,np.ones(len(P),np.float32)].ravel()); s.c.update_tag()
    def bez(s,a,b,c,d,wob=0,ph=0): u=np.linspace(0,1,s.n)[:,None]; a,b,c,d=[np.asarray(q,float) for q in(a,b,c,d)]; P=(1-u)**3*a+3*(1-u)**2*u*b+3*(1-u)*u*u*c+u**3*d; w=wob*np.sin(u*pi)*np.stack([np.sin(u[:,0]*9+ph),np.cos(u[:,0]*7+ph),0*u[:,0]],1); s.set(P+w)
def area(loc,tgt,size,e,col=(1,1,1),sy=None,vis=False,spread=pi):
    L=bpy.data.lights.new('a','AREA'); L.energy=e; L.color=col; L.size=size; L.spread=spread
    if sy: L.shape='RECTANGLE'; L.size_y=sy
    o=ob(L,loc); o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=vis; return o
def spot(loc,tgt,e,ang=.8,col=(1,1,1),r=.03,blend=.6):
    L=bpy.data.lights.new('s','SPOT'); L.energy=e; L.color=col; L.spot_size=ang; L.spot_blend=blend; L.shadow_soft_size=r; o=ob(L,loc); aim(o,tgt); return o
def aim(o,tgt): o.rotation_euler=(Vector(tgt)-o.location).to_track_quat('-Z','Y').to_euler()
def point(loc,e,col=(1,1,1),r=.05): L=bpy.data.lights.new('p','POINT'); L.energy=e; L.color=col; L.shadow_soft_size=r; return ob(L,loc)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera=cam; cam.data.clip_start=.004; cam.data.clip_end=20000; cam.data.sensor_width=36
def view(loc,tgt,lens=35,fs=None,fd=None,roll=0.):
    cam.location=loc; q=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y'); cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=q@Euler((0,0,roll)).to_quaternion(); cam.data.lens=lens; cam.data.dof.use_dof=bool(fs)
    if fs: cam.data.dof.aperture_fstop=fs; cam.data.dof.focus_distance=fd or (Vector(tgt)-Vector(loc)).length
def hand(t,a=1.,s=0): return Vector((math.sin(t*1.3+s)*.6+math.sin(t*2.9+s*2)*.3,math.sin(t*1.1+1+s)*.6+math.sin(t*2.3+s)*.3,math.sin(t*1.7+2+s)*.6+math.sin(t*3.1+s)*.25))*.004*a
def world(col,st): w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=st; return b
# ---------- the oxygen generator (axis x, centre 0, firing end +x, metres)
GL,GR=.235,.0345; RX=Matrix.Rotation(pi/2,4,'Y')
def gen_mesh():
    p=P_(); h=GL/2; r=GR; M_=RX
    p.lathe('steel',[(0,-h-.004),(r*.55,-h-.004),(r*.62,-h-.001),(r*.80,-h),(r*.93,-h+.003),(r,-h+.009),(r,-h+.020),(r*1.03,-h+.022),(r*1.03,-h+.026),(r,-h+.028),(r,h-.028),(r*1.03,h-.026),(r*1.03,h-.022),(r,h-.020),(r,h-.009),(r*.93,h-.003),(r*.80,h),(r*.4,h+.0015),(0,h+.0015)],64,M_)
    p.lathe('label',[(r+.0004,-.050),(r+.0004,.052)],64,M_@Matrix.Rotation(2.2,4,'Z'),uvs=True); p.lathe('band',[(r+.0006,.062),(r+.0006,.076)],64,M_)
    p.lathe('steel2',[(0,-h-.022),(.0075,-h-.022),(.0075,-h-.010),(.011,-h-.010),(.011,-h-.003)],24,M_)            # relief valve
    for i in range(4): a=.5+i*.62; c=Vector((-h+.045,0,0)); d=Vector((0,math.sin(a),math.cos(a))); p.tube('brass',[c+d*(r-.002),c+d*(r+.012)],.0032,12); p.tube('brass',[c+d*(r+.005),c+d*(r+.007)],.0045,6)
    return p.make('generator')
def strap_mesh():
    p=P_(); r=GR+.0012
    for x in(-.078,.040):
        p.lathe('pad',[(r,x-.011),(r+.002,x-.011),(r+.002,x+.011),(r,x+.011)],40,RX); p.lathe('alu',[(r+.002,x-.0085),(r+.0034,x-.0085),(r+.0034,x+.0085),(r+.002,x+.0085)],40,RX); p.rbox('alu',(x,0,-r-.010),(.017,.012,.018),.001,2); p.tube('steel2',[(x,-.012,-r-.012),(x,.012,-r-.012)],.0022,8); p.rbox('alu',(x,0,r+.007),(.019,.05,.003),.001,2); p.rbox('alu',(x,0,r+.013),(.004,.03,.012),.001,2)
    return p.make('straps')
class Gen:
    """can + firing mechanism; pull 0..1 slides the pin, fire 0..1 throws the hammer, heat 0..1"""
    me=None
    def __init__(s,loc=(0,0,0),rot=(0,0,0),par=None,straps=True,mech=True,hot=False):
        if Gen.me is None: Gen.me=gen_mesh(); Gen.st=strap_mesh()
        s.e=empty(loc,rot,par); s.can=ob(Gen.me,par=s.e); s.st=ob(Gen.st,par=s.e) if straps else None; h=GL/2; s.heat=None
        if not mech: return
        p=P_(); q=RX; w=.0135   # housing: lower-back shell left open to the camera (-y)
        p.lathe('alu',[(w,h+.002),(w,h+.060),(w-.002,h+.060),(w-.002,h+.002)],24,q,a0=pi*.08,a1=pi*.92); p.lathe('alu',[(0,h+.058),(w,h+.058),(w,h+.063),(0,h+.063)],24,q); p.lathe('alu',[(.004,h+.001),(w+.004,h+.001),(w+.004,h+.005),(.004,h+.005)],24,q); p.lathe('brass',[(0,h+.0075),(.0042,h+.0075),(.0052,h+.006),(.0052,h+.001)],20,q); s.ho=ob(p.make('housing'),par=s.e)
        p=P_(); p.lathe('steel2',[(0,-.003),(.0022,-.003),(.0030,.001),(.0085,.002),(.0085,.012),(.004,.0125),(.004,.030),(0,.030)],24,q); s.ham=ob(p.make('hammer'),par=s.e); s.spr=Tube('steel',.00085,120,s.e)
        p=P_(); p.tube('steel',[(0,0,-.020),(0,0,.020)],.0017,12); R_=.009; p.tube('steel',[(0,R_*math.sin(a),-.020-R_+R_*math.cos(a)) for a in np.linspace(0,2*pi,26)],.0011,8); p.rbox('red',(0,0,-.047),(.0012,.014,.034),.0004,1); s.pin=ob(p.make('pin'),par=s.e); s.cord=Tube('cord',.0011,20,s.e); s.set(0,0)
        if hot:   # heat view of the can, spreading from the firing end
            m=bpy.data.materials.new('hot'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); n=nt.nodes; l=nt.links; tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'],sp.inputs[0]); mr=n.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; l.new(sp.outputs[0],mr.inputs[0]); s.h0,s.h1=mr.inputs[1],mr.inputs[2]; rp=n.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=0; e[0].color=(.16,.004,.02,1); e[1].position=1; e[1].color=(1,.30,.035,1); k=e.new(.35); k.color=(.55,.012,.008,1); k=e.new(.7); k.color=(1,.12,.006,1); l.new(mr.outputs[0],rp.inputs[0]); em_=n.new('ShaderNodeEmission'); l.new(rp.outputs[0],em_.inputs[0]); lw=n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.4; f2=n.new('ShaderNodeMapRange'); f2.inputs[3].default_value=1.25; f2.inputs[4].default_value=.18; l.new(lw.outputs[1],f2.inputs[0]); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(f2.outputs[0],mu.inputs[0]); s.hs=mu.inputs[1]; l.new(mu.outputs[0],em_.inputs[1]); tr=n.new('ShaderNodeBsdfTransparent'); mx=n.new('ShaderNodeMixShader'); mm=n.new('ShaderNodeMath'); mm.operation='MULTIPLY'; l.new(mr.outputs[0],mm.inputs[0]); s.ha=mm.inputs[1]; l.new(mm.outputs[0],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(em_.outputs[0],mx.inputs[2]); o=n.new('ShaderNodeOutputMaterial'); l.new(mx.outputs[0],o.inputs[0]); MT['hot']=m
            p=P_(); r=GR+.0011; p.lathe('hot',[(r*.45,-h-.0048),(r*.80,-h-.0014),(r*.97,-h+.003),(r+.001,-h+.010),(r+.0012,-h+.021),(r+.0012,h-.021),(r+.001,h-.010),(r*.97,h-.003),(r*.80,h+.0014),(r*.45,h+.003)],64,q); s.heat=ob(p.make('heat'),par=s.e); s.setheat(0)
    def setheat(s,u,st=1.2): h=GL/2; s.heat.hide_render=u<=0; c=h+.03-(GL+.20)*u; s.h0.default_value=c-.13; s.h1.default_value=c+.05; s.ha.default_value=min(.80,u*3); s.hs.default_value=st
    def set(s,pull,fire,cordto=None,wob=0):
        h=GL/2; x=h+.0365-.0275*fire; s.ham.location=(x,0,0); n=120; u=np.linspace(0,1,n); a=2*pi*9*u; xa=x+.0125; xb=h+.0575; s.spr.set(np.stack([xa+(xb-xa)*u,.0075*np.cos(a),.0075*np.sin(a)],1)); s.pin.location=(h+.0345,0,-.002-.034*pull if pull<=1 else -.036-(pull-1)*.12); z=s.pin.location[2]; P0=np.array([h+.0345,0,z-.036]); c=np.array(cordto if cordto is not None else (h+.03,0,-.30)); s.cord.bez(P0,P0+[0,0,-.03+.02*wob],c+[.0,.01*wob,.05],c,.004*wob)
# ---------- mask
def mask_mesh(worn=False):
    p=P_(); r=.0425; out=[(.0085,.060),(.014,.060),(.020,.057),(.031,.050),(.039,.038),(.0425,.022),(.0435,.006),(.0465,.001),(.0475,-.002),(.0465,-.005),(.0435,-.0045)]; inn=[(.0435,-.0045),(.0415,.002),(.0405,.018),(.0365,.035),(.028,.047),(.012,.054),(0,.055)]
    p.lathe('mask',out,56); p.lathe('maskin',inn,56); p.lathe('mask',[(0,.074),(.0075,.074),(.0085,.071),(.0085,.060)],24)
    for a in(0,2*pi/3,4*pi/3): c=Vector((.0265*math.cos(a+.5),.0265*math.sin(a+.5),.0525)); n_=Vector((math.cos(a+.5)*.55,math.sin(a+.5)*.55,.83)).normalized(); q=n_.to_track_quat('Z','Y').to_matrix().to_4x4(); p.lathe('strap',[(0,.004),(.0055,.004),(.0068,.0025),(.0068,-.002)],20,Matrix.Translation(c)@q)
    P=[]
    for k in range(41): a=pi*k/40; P.append((.046*math.cos(a)*(1+.5*math.sin(a)),.016+.105*math.sin(a),.012-.030*math.sin(a)**2))
    if worn:   # band goes over the ears and around the back of the head
        P=[]
        for k in range(41): a=pi*k/40; c_=math.cos(a); s_=math.sin(a); P.append(((.046 if abs(c_)>.995 else .046+.036*min(1,s_*2.2))*math.copysign(min(1,abs(c_)*1.6)**.6,c_),.012+.045*s_,.004-.175*min(1,s_*1.15)**.9))
    V=[];F=[]
    for i,q in enumerate(P): V+=[Vector(q)+Vector((0,0,.0035)),Vector(q)-Vector((0,0,.0035))]
    F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(40)]; p.add(V,F,'strap'); return p.make('mask')
def bag_mesh():
    """soft clear bag: hangs along -z from its neck at 0"""
    nu,nv=22,26; V=[];F=[]; rn=random.Random(4)
    for sd in(1,-1):
        for j in range(nv+1):
            for i in range(nu+1): u=2*i/nu-1; v=j/nv; w=.046*min(1,(.18+v*5))*(1-.12*max(0,v-.9)*10*u*u); e=max(0,(1-u**4))*max(0,1-(2*v-1)**6); V.append((u*w,sd*(.0105*e*(1+.35*math.sin(6*u+9*v)+.25*math.sin(13*v+3*u))+.0002),-v*.165))
    n=(nu+1)*(nv+1)
    for k in(0,1):
        for j in range(nv):
            for i in range(nu): a=k*n+j*(nu+1)+i; f=(a,a+1,a+nu+2,a+nu+1); F.append(f if k else f[::-1])
    p=P_().add(V,F,'bag'); p.tube('strap',[(0,0,.006),(0,0,-.006)],.006,14); return p.make('bag')
class Mask:
    me=bg=None
    def __init__(s,top,L=.42,ph=0.,tw=0.,cord=False):
        if Mask.me is None: Mask.me=mask_mesh(); Mask.mw=mask_mesh(True); Mask.bg=bag_mesh()
        s.top=np.array(top,float); s.L=L; s.ph=ph; s.tw=tw; s.wz=0.; s.e=empty(); s.m=ob(Mask.me,par=s.e); s.m.rotation_euler=(0,0,tw); s.b=ob(Mask.bg,(0,.012,.066),(0,0,tw),s.e); s.t=Tube('tube',.0031,26); s.e.rotation_mode='QUATERNION'; s.all=[s.m,s.b,s.t.o]
    def show(s,v): [setattr(o,'hide_render',not v) for o in s.all]
    def hang(s,t,t0=-9.,amp=1.,drift=(0,0),L=None):
        """dropped at t0, bounces on its hose, then swings"""
        L=L or s.L; x=t-t0; s.show(x>0); s.band(False)
        if x<=0: return
        fall=.5*9.8*x*x*.75; tl=math.sqrt(2*(L)/(9.8*.75)); y=x-tl; z=fall if x<tl else L+.085*math.exp(-2.6*y)*math.sin(15*y)*min(1,amp); d=math.exp(-.55*max(0,y))*amp; a=(.30*math.sin(4.9*x+s.ph)*d+.035*math.sin(1.3*t+s.ph))*min(1,x/.25)+drift[0]; b=(.24*math.sin(4.6*x+s.ph*1.7+1)*d+.03*math.sin(1.1*t+2*s.ph))*min(1,x/.25)+drift[1]; tw=.8*math.sin(2.1*x+s.ph)*math.exp(-.35*x)
        p=s.top+z*np.array([math.sin(a),math.sin(b),-math.cos(a)*math.cos(b)]); s.at(p,Euler((-b*1.6+.10*math.sin(6*x+s.ph)*d,a*1.6+.12*math.sin(7*x)*d,tw)).to_quaternion(),slack=max(0,1-z/L),t=t,bagsw=(.35*math.sin(5*x-.8+s.ph)*d,.3*math.sin(4.4*x-1)*d)); return p
    def band(s,w): s.m.data=Mask.mw if w else Mask.me; s.m.rotation_euler=(0,0,s.wz if w else s.tw)
    def at(s,p,q,slack=0.,t=0,bagsw=(0,0),stretch=1.):
        s.e.location=p; s.e.rotation_quaternion=q; s.b.rotation_euler=(pi*.055+bagsw[0],bagsw[1],s.tw); up=np.array(q@Vector((0,0,1))); a=np.asarray(p,float)+up*.073; D=np.linalg.norm(s.top-a); s.t.bez(s.top,s.top-[0,0,D*.35],a+up*D*.30,a,.012+.05*slack,s.ph)
# ---------- cabin: x across, passengers face -y, left side of the plane is +x
RI,ZC,RO=1.80,1.00,1.92; PIT=.80; WP=.508
xi=lambda z,R_=RI:math.sqrt(max(0,R_*R_-(z-ZC)**2))
def rr_ring(w,h,r,n=48):
    o=[]
    for k in range(n):
        a=2*pi*(k+.5)/n; c,s_=math.cos(a),math.sin(a); e=5.5 if r<.5 else 2; o.append((w/2*math.copysign(abs(c)**(2/e*1.),c),h/2*math.copysign(abs(s_)**(2/e*1.),s_)))
    return o
def panel(p,sd,y0,y1,z0,z1,hole,mt,R_,flip=False,nr=7,bow=0.):
    """curved wall piece between y0..y1, z0..z1 with a rounded window hole (yc,zc,w,h)"""
    n=72; yc,zc,w,h=hole; ring=rr_ring(w,h,.3,n); V=[];F=[]
    for k,(a,b) in enumerate(ring):
        dy,dz=a,b; ty=((y1-yc) if dy>0 else (yc-y0))/max(abs(dy),1e-6); tz=((z1-zc) if dz>0 else (zc-z0))/max(abs(dz),1e-6); m=min(ty,tz); ox,oz=yc+dy*m,zc+dz*m
        for j in range(nr+1): u=(j/nr)**1.4; y,z=yc+dy+(ox-yc-dy)*u,zc+dz+(oz-zc-dz)*u; V.append((sd*(xi(z,R_)-bow*math.sin(pi*(y-y0)/(y1-y0))*0),y,z))
    C_=[(y0,z0),(y1,z0),(y1,z1),(y0,z1)]; o=len(V)
    for k in range(n):
        k2=(k+1)%n
        for j in range(nr): f=(k*(nr+1)+j,k2*(nr+1)+j,k2*(nr+1)+j+1,k*(nr+1)+j+1); F.append(f)
        a,b=V[k*(nr+1)+nr],V[k2*(nr+1)+nr]
        if abs(a[1]-b[1])>1e-6 and abs(a[2]-b[2])>1e-6:
            c=min(C_,key=lambda c:abs(c[0]-(a[1]+b[1])/2)+abs(c[1]-(a[2]+b[2])/2)); V.append((sd*xi(c[1],R_),*c)); F.append((k*(nr+1)+nr,k2*(nr+1)+nr,len(V)-1))
    p.add(V,F,mt,True); return ring
def reveal(p,sd,yc,zc,w,h,xa,xb,mt,shr=.82,n=72):
    ring=rr_ring(w,h,.3,n); V=[]; m=5
    for j in range(m+1): u=j/m; q=1-(1-shr)*smooth(u); V+=[(sd*(xa(zc+b*q)+(xb-xa(zc))*u),yc+a*q,zc+b*q) for a,b in ring]
    p.add(V,[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for j in range(m) for k in range(n)],mt)
WZ=1.10; WW,WH=.27,.37
def side_mesh(blind=False):
    p=P_(); g_=.0025; panel(p,1,-WP/2+g_,WP/2-g_,.10,1.625,(0,WZ,WW+.05,WH+.05),'wall',RI); reveal(p,1,0,WZ,WW+.05,WH+.05,lambda z:xi(z),RI+.055,'wall',.80)
    n=40; r=rr_ring(WW*.9,WH*.9,.3,n); p.add([(RI+.052,a,WZ+b) for a,b in r],[tuple(range(n))],'glass',False)
    p.rbox('wall',(RI+.012,0,WZ+WH*.40+.02),(.012,WW*.90,.045),.004,2); return p.make('sidewall')   # shade, half up
def out_mesh():
    p=P_(); panel(p,1,-WP/2,WP/2,.0,2.2,(0,WZ,WW*.86,WH*.86),'skinout',RO); n=40; r=rr_ring(WW*.86,WH*.86,.3,n); p.add([(RO-.012,a,WZ+b) for a,b in r],[tuple(range(n))],'glass',False); reveal(p,1,0,WZ,WW*.86,WH*.86,lambda z:xi(z,RO),RO-.02,'alu',.94)
    for k in range(44):
        z=.02+2.16*k/43; q=Matrix.Translation((xi(z,RO),-WP/2+.02,z))
        p.lathe('alu',[(0,.0012),(.0028,.0009),(.004,0)],6,q@Matrix.Rotation(pi/2-math.asin((z-ZC)/RO),4,'Y'))
    return p.make('outskin')
def seat_mesh(tilt=.20,head=True,cush=True):
    """one seat, centre x=0; the sitter faces -y; hips at y~0"""
    p=P_(); W=.445; T=Matrix.Rotation(-tilt,3,'X'); b0=Vector((0,.20,.44))
    if cush: p.cushion('leather',(0,-.06,.405),(W,.50,.125),.045,Matrix.Rotation(.06,3,'X'),.020)
    at=lambda x,y,z:b0+T@Vector((x,y,z))
    p.cushion('leather',at(0,0,.30),(W-.01,.095,.56),.035,T,.014); p.rbox('shell',at(0,.052,.33),(W-.004,.028,.66),.012,3,T); p.rbox('shell',at(0,.075,.44),(W-.05,.022,.27),.010,3,T); p.rbox('alu',at(0,.088,.575),(.05,.012,.018),.004,2,T)
    p.rbox('leather2',at(0,.075,.17),(W-.06,.018,.22),.008,2,T); p.rbox('paper',at(-.05,.066,.29),(.20,.006,.10),.001,1,T); p.rbox('magazine',at(.07,.069,.285),(.19,.005,.10),.001,1,T)
    if head: headrest(p,at,T)
    return p
def headrest(p,at,T):
    p.cushion('leather2',at(0,-.004,.665),(.40,.10,.215),.045,T,.016)
    for s in(-1,1): p.cushion('leather2',at(s*.175,-.030,.655),(.085,.10,.185),.035,T@Matrix.Rotation(-s*.45,3,'Z'),.006,8)
def row_mesh(nohead=(),skip=()):
    p=P_(); X=(.53,1.01,1.49)
    for i,x in enumerate(X):
        if i in skip: continue
        q=seat_mesh(head=i not in nohead)
        o=len(p.v); p.v+=[(v[0]+x,v[1],v[2]) for v in q.v]
        for k in q.ms: k in p.ms or p.ms.append(k)
        p.f+=[tuple(a+o for a in f) for f in q.f]; p.m+=[p.ms.index(q.ms[a]) for a in q.m]; p.s+=q.s; p.uv+=q.uv
    for x in(.285,.77,1.25,1.735): p.rbox('shell',(x,.02,.625),(.045,.40,.035),.014,3); p.rbox('alu',(x,.18,.54),(.03,.05,.20),.01,2)
    for x in(.42,1.60): 
        for y in(-.14,.16): p.tube('alu',[(x,y,.34),(x,y+(-.05 if y<0 else .05),.02)],.016,10)
    p.rbox('alu',(1.01,-.14,.335),(1.40,.045,.04),.01,2); p.rbox('alu',(1.01,.16,.335),(1.40,.045,.04),.01,2); return p.make('seatrow')
PX,PZ=1.01,1.62  # passenger service unit
def psu_mesh(liner=True):
    """one row's service panel with a mask hatch opening at (PX,0)"""
    p=P_(); a,b=.52,1.655; w,d=.30,.21; y0,y1=-PIT/2+.002,PIT/2-.002; z=PZ; t=.012
    for x0,x1,ya,yb in((a,PX-w/2,y0,y1),(PX+w/2,b,y0,y1),(PX-w/2,PX+w/2,y0,-d/2),(PX-w/2,PX+w/2,d/2,y1)): p.rbox('psu',((x0+x1)/2,(ya+yb)/2,z+t/2),(x1-x0,yb-ya,t),.0015,2)
    for x in(-.09,0,.09):
        p.lathe('psu',[(.030,-.001),(.028,-.007),(.018,-.009),(.017,-.003),(0,-.002)],28,Matrix.Translation((PX+x*1.05,.265,z))); p.lathe('psudark',[(.013,-.0095),(.006,-.012),(0,-.012)],20,Matrix.Translation((PX+x*1.05,.265,z)))
        p.lathe('psu',[(.026,-.0005),(.024,-.005),(.019,-.005),(.016,.002)],28,Matrix.Translation((PX+x*1.05,-.20,z))); p.lathe('readl',[(.016,-.0005),(0,-.0005)],20,Matrix.Translation((PX+x*1.05,-.20,z)),sharp=True)
    p.rbox('psudark',(PX-.30,-.05,z-.001),(.10,.045,.004),.002,2); p.rbox('sign',(PX-.30,-.05,z-.0032),(.085,.03,.001),0,1)
    if liner:
     for x0,x1,ya,yb in((PX-w/2-.012,PX-w/2,-d/2,d/2),(PX+w/2,PX+w/2+.012,-d/2,d/2),(PX-w/2,PX+w/2,-d/2-.012,-d/2),(PX-w/2,PX+w/2,d/2,d/2+.012)): p.rbox('alu',((x0+x1)/2,(ya+yb)/2,z+.065),(x1-x0,yb-ya,.13),.001,1)
    return p.make('psu')
def door_mesh():
    p=P_(); p.rbox('psu',(0,.105,0),(.298,.208,.008),.003,2); p.rbox('psudark',(0,.10,.006),(.24,.15,.004),.002,1); p.rbox('alu',(0,.004,.005),(.26,.010,.010),.002,2); p.rbox('alu',(0,.195,.008),(.03,.012,.014),.002,2); return p.make('door')
em('readl',(1,.86,.66),2.0); em('sign',(1,.72,.35),.9); em('cove',(1,.93,.84),3.); em('floorl',(1,.72,.35),2.)
def bins_mesh(L):
    p=P_(); pr=[(.50,1.86),(.485,1.90),(.50,2.00),(.56,2.10),(.66,2.17),(.80,2.20)]; und=[(1.60,1.80),(1.2,1.80),(.62,1.80),(.54,1.82),(.50,1.86)]
    n=max(1,round(L/1.2)); d=L/n
    for i in range(n):
        y0,y1=-L/2+i*d+.003,-L/2+(i+1)*d-.003; V=[(x,y,z) for y in(y0,y1) for x,z in pr]; m=len(pr); p.add(V,[(k,k+1,m+k+1,m+k) for k in range(m-1)],'bin'); V=[(x,y,z) for y in(y0,y1) for x,z in und]; m=len(und); p.add(V,[(k,k+1,m+k+1,m+k) for k in range(m-1)],'bin'); p.rbox('psudark',(.492,(y0+y1)/2,1.915),(.012,.16,.02),.005,2)
    return p.make('bins',True)
def valance_mesh(L):
    p=P_(); n=max(1,round(L/PIT)); d=L/n
    for i in range(n): p.rbox('bin',(.515,-L/2+(i+.5)*d,1.71),(.014,d-.004,.185),.005,2)
    return p.make('valance')
def ceil_mesh(L):
    p=P_(); V=[];m=13
    for y in(-L/2,L/2): V+=[(-.56+1.12*k/(m-1),y,2.26-.07*abs(2*k/(m-1)-1)**3) for k in range(m)]
    p.add(V,[(k,k+1,m+k+1,m+k) for k in range(m-1)],'ceil')
    for s in(-1,1): p.add([(s*.60,-L/2,2.175),(s*.72,-L/2,2.215),(s*.72,L/2,2.215),(s*.60,L/2,2.175)],[(0,1,2,3)],'cove',False)
    return p.make('ceiling')
def hull_mesh(Y0,Y1):
    p=P_(); N=40; a=math.asin((2.2-ZC)/RO); b=math.asin((ZC-0)/RO); arc=lambda q0,q1,ya,yb,mt,n=N: p.add([(RO*math.cos(q0+(q1-q0)*k/n),y,ZC+RO*math.sin(q0+(q1-q0)*k/n)) for y in(ya,yb) for k in range(n+1)],[(k,k+1,n+k+2,n+k+1) for k in range(n)],mt)
    for ya,yb in((Y0,Y1),): arc(a-.012,pi+b,ya,yb,'skinout'); arc(pi+b,2*pi-b,ya,yb,'navy')
    arc(-b,pi+b,-24,Y0,'skinout'); arc(-b,pi+b,Y1,12,'skinout'); arc(pi+b,2*pi-b,-24,Y0,'navy'); arc(pi+b,2*pi-b,Y1,12,'navy')
    n=40
    for i in range(-45,26):
        y=i*WP+.1
        if Y0-.3<y<Y1+.3: continue
        r=rr_ring(WW*.86,WH*.86,.3,n); p.add([(xi(WZ+q,RO)+.004,y+c_,WZ+q) for c_,q in r],[tuple(range(n))],'winfar' if (i*7)%5 else 'dark',False)
    for y in(-3.4,-1.0,Y1+.6,Y1+3.0,Y1+5.4): p.tube('wing',[(RO*math.cos(q)*1.0008,y,ZC+RO*math.sin(q)*1.0008) for q in np.linspace(-b,a+.5,30)],.0035,6)
    return p.make('hull')
em('winfar',(1,.80,.55),1.1)
class Cabin:
    """rows of seats at y=i*PIT; both sides; hole=(row index) opens the left wall behind that row"""
    def __init__(s,r0,r1,sides=(1,-1),hole=None,outer=False,skiprow=(),liner=True):
        Y0,Y1=(r0-.9)*PIT,(r1+1.1)*PIT; L=Y1-Y0; yc=(Y0+Y1)/2; s.Y0,s.Y1=Y0,Y1; s.bin={}; s.val={}; s.door={}; s.plug=[]; s.masks={}; s.seat={}; s.side={}
        sw=side_mesh(); ou=out_mesh() if outer else None; rw=row_mesh(); ps=psu_mesh(liner); dr=door_mesh(); bn=bins_mesh(L); vl=valance_mesh(L)
        ob(P_().rbox('carpet',(0,yc,-.03),(3.06,L,.06),.0,1).make('floor')); ob(ceil_mesh(L),(0,yc,0)); s.ends=[ob(P_().add([(1.79*math.cos(2*pi*k/64),q,1+1.79*math.sin(2*pi*k/64)) for k in range(64)],[tuple(range(64))],'wall',False).rbox('psu',(0,q+(.03 if q<yc else -.03),1.02),(.80,.03,2.02),.02,3).rbox('alu',(.30,q+(.055 if q<yc else -.055),1.02),(.03,.03,.16),.008,2).make('end')) for q in(Y0,Y1)]; s.hy=(hole*PIT+.52) if hole is not None else None
        n=round(L/WP)+1
        for sd in sides:
            f=(1,1,1) if sd>0 else(-1,1,1); s.bin[sd]=ob(bn,(0,yc,0),sc=f); s.val[sd]=ob(vl,(0,yc,0),sc=f)
            ob(P_().rbox('wall',(1.47,yc,.07),(.08,L,.16),.03,3).make('kick'),sc=f)
            y=(s.hy if s.hy is not None else yc); ks=range(-n,n+1)
            for k in ks:
                yy=y+k*WP
                if yy<Y0-.1 or yy>Y1+.1: continue
                q=ob(sw,(0,yy,0),sc=f); s.side[sd,k]=q
                if outer and sd>0: q2=ob(ou,(0,yy,0))
                if sd>0 and s.hy is not None and k in(0,1): s.plug.append(q); outer and s.plug.append(q2)
            for r in range(r0,r1+1):
                if (sd,r) not in skiprow: s.seat[sd,r]=ob(rw,(0,r*PIT,0),sc=f)
                ob(ps,(0,r*PIT-.16,0),sc=f); d=empty((sd*PX,r*PIT-.16-.105,PZ+.005)); ob(dr,par=d); s.door[sd,r]=d
    def opendoor(s,k,u): s.door[k].rotation_euler=(-u,0,0)
    def drop(s,k,n=3,L=.40):
        sd,r=k; q=random.Random(r*7+sd); s.masks[k]=[Mask((sd*(PX+(i-(n-1)/2)*.085),r*PIT-.16+q.uniform(-.04,.04),PZ+.10),L+q.uniform(-.03,.05),q.uniform(0,6),q.uniform(0,6)) for i in range(n)]; return s.masks[k]
def lights(L,yc,e=1.,warm=(1,.93,.84),read=True,rows=()):
    o=[area((0,yc,2.20),(0,yc,0),.9,55*e*L/5,warm,L*.95)]
    for s in(-1,1): o.append(area((s*1.05,yc,2.24),(s*.2,yc,2.3),.3,9*e*L/5,warm,L*.95))
    return o
# ---------- people, in plain modern clothes
_pc={}
def plain(col,nm):
    if nm in _pc: return _pc[nm]
    _pc[nm]=sm('cl_'+nm,col,.92,nor='weave_n',ns=(16,16,16),nst=.55,uv=True,sheen=.25,spec=.2); return _pc[nm]
class Pax:
    def __init__(s,name,col=None,nm=None,sub=1):
        s.a=a=Actor(name,sub); s.nm=name; a.skirt and setattr(a.skirt,'hide_render',True)
        if col is None: return
        for n,p in a.parts.items():
            if 'suit' in n or str(p[0].data.materials[0].name).endswith('_suit'):
                m=p[0].data.materials[0]; nt=m.node_tree; c=plain(col,nm or name); f=f'{HERE_}/../beforeac/hum/tex/{name}_suit_n.jpg'
                if os.path.exists(f):
                    n_=c.node_tree.nodes; t=n_.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f,check_existing=True); t.image.colorspace_settings.name='Non-Color'; q=n_.new('ShaderNodeNormalMap'); q.inputs[0].default_value=1.1; c.node_tree.links.new(t.outputs[0],q.inputs[1]); c.node_tree.links.new(q.outputs[0],[b for b in n_ if b.type=='BSDF_PRINCIPLED'][0].inputs['Normal'])
                p[0].data.materials[0]=c
    def sit(s,t,loc,rz=0.,L=None,R=None,lk=(0,0),lean=-.16,seed=0,mor={},gz=(0,.0),lp=(1,.35,-.6),rp=(-1,.35,-.6),shake=0.,fist=False,shift=(0,0,0),roll=0.,seat=.468,legs=None,hx=0.,yaw=0.):
        """L/R: world points for the wrists (None = hands on the lap)"""
        a=s.a; k=a.k; G=a.rest(); r=np.random.default_rng(seed); ph=r.uniform(0,6.28,6); br=math.sin(2*pi*t/3.2+ph[0]); root=np.array([0,.02,seat+.085*k])+np.array(shift); G['Hips']=Rx(-.12+lean*.6); G['LHipJoint']=G['RHipJoint']=G['Hips']; G['LowerBack']=Rx(lean); G['Spine']=Rx(lean+.004*br); G['Spine1']=Rx(lean*.9-.010*br)@Rz(.03*math.sin(t*.6+ph[1]))
        if roll or yaw:
            for b,f in(('LowerBack',.4),('Spine',.75),('Spine1',1.)): G[b]=Rz(yaw*f)@Ry(roll*f)@G[b]
        if shake: q=Rx(shake*.02*math.sin(t*37+ph[2]))@Ry(shake*.02*math.sin(t*31+ph[3])); G['Spine1']=q@G['Spine1']
        for b in a.bones:
            if b.startswith(('LeftSh','RightSh','Neck','Head')): G[b]=G['Spine1'].copy()
        for sd,l,q in(('Left','LL',1),('Right','RL',-1)): tg=np.array([q*.12*k,-.47*k,a.h(sd+'Foot')[2]-a.floor]) if legs is None else np.array(legs[0 if q>0 else 1],float); a.ik(G,root,l,tg,(q*.3,-1,.8)); G[sd+'Foot']=Rz(q*.2); G[sd+'ToeBase']=G[sd+'Foot']
        P=a.fk(G,root); Q=Rz(-rz); 
        for sd,l,W,po,q in(('Left','LA',L,lp,1),('Right','RA',R,rp,-1)):
            if W is None: a.ik(G,root,l,P[a.I[sd+'Leg']]+np.array([-q*.03*k,.14*k,.075*k]),po); a.hand(G,sd[0],Rx(.35)@G[sd+'ForeArm'])
            else: a.ik(G,root,l,Q@(np.asarray(W,float)-np.asarray(loc,float)),po); a.hand(G,sd[0],G[sd+'ForeArm'])
        look(G,*lk); a.zfloor=-9; a.apply(G,root,loc,rz,{'blink':blinkf(t,seed+3),**mor},gz); return a.Pw
    def head(s): return s.a.Pw[s.a.I['Head']]
    def face(s,off=.008):
        """where a mask sits: point and rotation"""
        a=s.a; Rh=a.R[a.I['Head']].astype(float); return a.head_point(a.d['mouth'])+Rh@np.array([0,-off,.008]),Matrix((Rh@Rx(pi/2+.10)).tolist()).to_quaternion()
    def wear(s,m,t=0,bag=0.):
        f,q=s.face(); m.show(True); m.band(True); m.at(f,q,t=t,slack=0,bagsw=(-1.62+bag,0)); return f
    def frozen(s): return [(o.data.copy(),o) for o in s.a.objs if not o.hide_render]
