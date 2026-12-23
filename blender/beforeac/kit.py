"""Shared kit: materials, builders, sculpted people, cloth. Before AC, 1-minute sample."""
import bpy, math, random, os, sys, numpy as np
from mathutils import Vector, Matrix, Euler
FPS=24; HERE=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; R=random.Random(1896)
FOG=eval(os.environ.get('FOG','[0.027,0.034,0.056]')); FOGD=eval(os.environ.get('FOGD','[26,300,.72]')); NOPAR=[]; STRIP=[]; BR1=[]
# ---------- materials
def mat(name): 
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); return m,nt
def finish(nt,shader,fog=1.0):
    n=nt.nodes; l=nt.links; cam=n.new('ShaderNodeCameraData'); mp=n.new('ShaderNodeMapRange'); mp.inputs[1].default_value=FOGD[0]; mp.inputs[2].default_value=FOGD[1]; mp.inputs[3].default_value=0; mp.inputs[4].default_value=FOGD[2]*fog
    l.new(cam.outputs['View Distance'],mp.inputs[0]); lp=n.new('ShaderNodeLightPath'); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(mp.outputs[0],mu.inputs[0]); l.new(lp.outputs['Is Camera Ray'],mu.inputs[1])
    em=n.new('ShaderNodeEmission'); em.inputs[0].default_value=(*FOG,1); mx=n.new('ShaderNodeMixShader'); l.new(mu.outputs[0],mx.inputs[0]); l.new(shader,mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2])
    o=n.new('ShaderNodeOutputMaterial'); l.new(mx.outputs[0],o.inputs[0])
def pbr(name,col=None,rough=.8,noise=.25,nscale=3.0,bump=.02,bscale=40,brick=False,metal=0,sss=0,stripe=None,obj=False,quilt=0,spec=.5,sc_=(.35,.42,.6)):
    m,nt=mat(name); n=nt.nodes; l=nt.links; b=n.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.03,.012,.006)
    geo=n.new('ShaderNodeNewGeometry'); at=n.new('ShaderNodeAttribute'); at.attribute_name='tint'; base=at.outputs['Color']; b.inputs['Specular IOR Level'].default_value=spec
    if brick:
        sp=n.new('ShaderNodeSeparateXYZ'); l.new(geo.outputs['Position'],sp.inputs[0]); sn=n.new('ShaderNodeSeparateXYZ'); l.new(geo.outputs['True Normal'],sn.inputs[0]); ab=n.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; l.new(sn.outputs[0],ab.inputs[0]); gt=n.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.5; l.new(ab.outputs[0],gt.inputs[0])
        mxf=n.new('ShaderNodeMix'); mxf.data_type='FLOAT'; l.new(gt.outputs[0],mxf.inputs[0]); l.new(sp.outputs[0],mxf.inputs[2]); l.new(sp.outputs[1],mxf.inputs[3])
        cb=n.new('ShaderNodeCombineXYZ'); l.new(mxf.outputs[0],cb.inputs[0]); l.new(sp.outputs[2],cb.inputs[1])
        bt=n.new('ShaderNodeTexBrick'); bt.inputs['Scale'].default_value=1; bt.inputs['Brick Width'].default_value=.34; bt.inputs['Row Height'].default_value=.115; bt.inputs['Mortar Size'].default_value=.012; bt.inputs['Mortar Smooth'].default_value=.3
        bt.inputs['Color1'].default_value=(1.25,1.18,1.12,1); bt.inputs['Color2'].default_value=(.62,.58,.56,1); bt.inputs['Mortar'].default_value=(.75,.8,.82,1); l.new(cb.outputs[0],bt.inputs['Vector'])
        mm=n.new('ShaderNodeMix'); mm.data_type='RGBA'; mm.blend_type='MULTIPLY'; mm.inputs[0].default_value=1; l.new(base,mm.inputs[6]); l.new(bt.outputs['Color'],mm.inputs[7]); base=mm.outputs[2]
    if stripe:
        uv=n.new('ShaderNodeUVMap'); wv=n.new('ShaderNodeTexWave'); wv.wave_type='BANDS'; wv.bands_direction='X'; wv.inputs['Scale'].default_value=stripe; l.new(uv.outputs[0],wv.inputs[0]); rp=n.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=.62; rp.color_ramp.elements[1].position=.7; rp.color_ramp.elements[0].color=(1,1,1,1); rp.color_ramp.elements[1].color=(*sc_,1); l.new(wv.outputs[1],rp.inputs[0])
        mm=n.new('ShaderNodeMix'); mm.data_type='RGBA'; mm.blend_type='MULTIPLY'; mm.inputs[0].default_value=1; l.new(base,mm.inputs[6]); l.new(rp.outputs[0],mm.inputs[7]); base=mm.outputs[2]
    if obj:
        oi=n.new('ShaderNodeObjectInfo'); mm=n.new('ShaderNodeMix'); mm.data_type='RGBA'; mm.blend_type='MULTIPLY'; mm.inputs[0].default_value=1; l.new(base,mm.inputs[6]); l.new(oi.outputs['Color'],mm.inputs[7]); base=mm.outputs[2]
    if quilt:
        uv=n.new('ShaderNodeUVMap'); 
        if quilt==1:
            vs=n.new('ShaderNodeVectorMath'); vs.operation='SCALE'; vs.inputs['Scale'].default_value=7; l.new(uv.outputs[0],vs.inputs[0]); fl=n.new('ShaderNodeVectorMath'); fl.operation='FLOOR'; l.new(vs.outputs[0],fl.inputs[0]); wn=n.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions='3D'; l.new(fl.outputs[0],wn.inputs['Vector']); rp=n.new('ShaderNodeValToRGB'); rp.color_ramp.interpolation='CONSTANT'; e=rp.color_ramp.elements; cs=[(.55,.48,.36),(.36,.13,.10),(.20,.27,.38),(.50,.36,.18),(.28,.31,.22),(.60,.55,.46)]; e[0].color=(*cs[0],1); e[1].position=1/6; e[1].color=(*cs[1],1)
            for q in range(2,6): x=e.new(q/6); x.color=(*cs[q],1)
            l.new(wn.outputs[0],rp.inputs[0]); base=rp.outputs[0]
        else:
            sp=n.new('ShaderNodeSeparateXYZ'); l.new(uv.outputs[0],sp.inputs[0]); prev=base
            for ax,fr in ((0,11),(1,9)) if quilt==3 else ((0,14),):
                mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=fr; l.new(sp.outputs[ax],mu.inputs[0]); fc=n.new('ShaderNodeMath'); fc.operation='FRACT'; l.new(mu.outputs[0],fc.inputs[0]); gt=n.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.66; l.new(fc.outputs[0],gt.inputs[0]); sc=n.new('ShaderNodeMath'); sc.operation='MULTIPLY'; sc.inputs[1].default_value=.6; l.new(gt.outputs[0],sc.inputs[0]); mm=n.new('ShaderNodeMix'); mm.data_type='RGBA'; mm.blend_type='MULTIPLY'; l.new(sc.outputs[0],mm.inputs[0]); l.new(prev,mm.inputs[6]); mm.inputs[7].default_value=(.30,.26,.30,1); prev=mm.outputs[2]
            base=prev
    nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=nscale; nz.inputs['Detail'].default_value=6; l.new(geo.outputs['Position'],nz.inputs['Vector']); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=1-noise; mr.inputs[4].default_value=1+noise*.6; l.new(nz.outputs[0],mr.inputs[0])
    vm=n.new('ShaderNodeVectorMath'); vm.operation='SCALE'; l.new(base,vm.inputs[0]); l.new(mr.outputs[0],vm.inputs['Scale']); l.new(vm.outputs[0],b.inputs['Base Color'])
    n2=n.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=bscale; n2.inputs['Detail'].default_value=3; l.new(geo.outputs['Position'],n2.inputs['Vector']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.45; bp.inputs['Distance'].default_value=bump; l.new(n2.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    finish(nt,b.outputs[0]); return m
def emis(name,col,st):
    m,nt=mat(name); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=st; finish(nt,e.outputs[0],.5); return m,e

M=dict(brick=pbr('brick',brick=True,rough=.88,noise=.35,nscale=.5),stone=pbr('stone',rough=.8,noise=.25,nscale=2),tar=pbr('tar',rough=.72,noise=.5,nscale=.6,bump=.03,bscale=18),
 wood=pbr('wood',rough=.70,noise=.25,nscale=5),iron=pbr('iron',rough=.45,noise=.2,metal=.5),cloth=pbr('cloth',rough=.95,noise=.12,nscale=5,bump=.006,bscale=120),tick=pbr('tick',rough=.95,noise=.1,stripe=9,bump=.004,bscale=120,obj=True),
 skin=pbr('skin',rough=.55,noise=.12,nscale=20,sss=.25,bump=.003,bscale=60),hair=pbr('hair',rough=.6,noise=.3,nscale=30,bump=.01,bscale=90),ground=pbr('ground',rough=.6,noise=.45,nscale=1.2,bump=.05,bscale=6),glass=pbr('glass',rough=.12,noise=.1),
 fig=pbr('fig',rough=.62,noise=.16,nscale=9,sss=.10,bump=.0025,bscale=170,spec=.35),pil=pbr('pil',rough=.95,noise=.1,nscale=6,bump=.004,bscale=120,obj=True),
 bl0=pbr('bl0',rough=.95,noise=.18,nscale=6,bump=.004,bscale=190,obj=True,spec=.2),bl1=pbr('bl1',rough=.95,noise=.18,nscale=6,bump=.004,bscale=190,quilt=1,spec=.2),bl2=pbr('bl2',rough=.95,noise=.18,nscale=6,bump=.004,bscale=190,obj=True,quilt=2,spec=.2),bl3=pbr('bl3',rough=.95,noise=.18,nscale=6,bump=.004,bscale=190,obj=True,quilt=3,spec=.2),
 paint=pbr('paint',rough=.42,noise=.10,nscale=3,bump=.002,bscale=60),plaster=pbr('plaster',rough=.9,noise=.30,nscale=1.3,bump=.012,bscale=14),steel=pbr('steel',rough=.28,noise=.12,metal=.9,bump=.0015),brass=pbr('brass',rough=.3,noise=.12,metal=.9,bump=.0015),paper=pbr('paper',rough=.9,noise=.06,nscale=8,bump=.001,bscale=200),awn=pbr('awn',rough=.9,noise=.12,stripe=1.6,sc_=(.10,.22,.17),bump=.003,bscale=150),leaf=pbr('leaf',rough=.6,noise=.5,nscale=1.5))
WIN,WINe=emis('winlit',(1,.34,.07),1.25); GLOBE,GLe=emis('globe',(1,.50,.16),9); FLAME,FLe=emis('flame',(1,.58,.2),40); GLOW,GWe=emis('glow',(1,.16,.02),14)
M.update(win=WIN,globe=GLOBE,flame=FLAME,glow=GLOW)
# ---------- geometry batches
class Batch:
    def __init__(s): s.v=[];s.f=[];s.c=[];s.uv=[];s.sm=[]
    def add(s,V,F,col,smooth=False,uv=None):
        o=len(s.v); s.v+= [tuple(p) for p in V]
        for k,f in enumerate(F):
            s.f.append([i+o for i in f]); s.sm.append(smooth); s.c+= [(*col,1)]*len(f); s.uv += [uv[i] for i in f] if uv else [(0,0)]*len(f)
B={}
def bt(m): return B.setdefault(m,Batch())
CF=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(m,c,s,col,rz=0,rot=None):
    x,y,z=[a/2 for a in s]; V=[Vector(p) for p in [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]]
    Q=rot if rot else Matrix.Rotation(rz,3,'Z'); bt(m).add([Q@p+Vector(c) for p in V],CF,col)
def cyl(m,a,b,r,col,r2=None,seg=10,smooth=True,cap=True):
    a=Vector(a);b=Vector(b); r2=r if r2 is None else r2; q=(b-a).to_track_quat('Z','Y').to_matrix(); L=(b-a).length; V=[]
    for z,rr in((0,r),(L,r2)):
        V+=[a+q@Vector((rr*math.cos(2*math.pi*i/seg),rr*math.sin(2*math.pi*i/seg),z)) for i in range(seg)]
    F=[(i,(i+1)%seg,(i+1)%seg+seg,i+seg) for i in range(seg)]; bt(m).add(V,F,col,smooth)
    if cap: bt(m).add(V,[tuple(reversed(range(seg))),tuple(range(seg,2*seg))],col)
def ball(m,c,r,col,s=(1,1,1),rot=None,u=14,v=9):
    V=[];F=[]
    for j in range(v+1):
        for i in range(u):
            t=math.pi*j/v;p=2*math.pi*i/u; q=Vector((r*s[0]*math.sin(t)*math.cos(p),r*s[1]*math.sin(t)*math.sin(p),r*s[2]*math.cos(t))); V.append((rot@q if rot else q)+Vector(c))
    for j in range(v):
        for i in range(u): F.append((j*u+i,(j+1)*u+i,(j+1)*u+(i+1)%u,j*u+(i+1)%u))
    bt(m).add(V,F,col,True)
def limb(m,a,b,r,col,r2=None):
    cyl(m,a,b,r,col,r2,12,True,False); ball(m,a,r,col,u=12,v=6); ball(m,b,r2 or r,col,u=12,v=6)
def jit(c,a=.12): k=1+R.uniform(-a,a); return tuple(max(0,x*k*(1+R.uniform(-a*.3,a*.3))) for x in c)
BR=[(.30,.105,.07),(.36,.15,.095),(.25,.10,.075),(.40,.20,.12),(.28,.13,.10),(.20,.085,.065)]
ST=(.42,.37,.30); IR=(.030,.034,.036); WD=(.17,.105,.06)
ROOFS=[]; LANT=[]; HERO_ON=True; W=7.6
def facade(x,y0,w,H,fl,sg,col,detail=True,corn=True):
    """windows on wall plane x, facing sg"""
    nW=4; fh=H/fl; trim=jit(ST,.15); paint=jit(R.choice([(.10,.13,.10),(.20,.16,.11),(.26,.24,.19),(.12,.07,.05)]),.1)
    for f in range(fl):
        for i in range(nW):
            yc=y0+w*(i+.5)/nW; zc=f*fh+fh*.54; ww,wh=.98,1.85
            if f==0 and detail: 
                if i in(1,): box('wood',(x+sg*.03,yc,1.25),(.12,1.1,2.5),paint); box('stone',(x+sg*.35,yc,.12),(.7,1.5,.24),trim); continue
            lit=R.random()<(.16 if detail else .10)
            box('win' if lit else 'glass',(x+sg*.012,yc,zc),(.03,ww,wh),(.012,.016,.022))
            for dy in(-ww/2,ww/2): box('wood',(x+sg*.05,yc+dy,zc),(.09,.075,wh+.08),paint)
            for dz in(-wh/2,0,wh/2): box('wood',(x+sg*.05,yc,zc+dz),(.09,ww+.07,.075),paint)
            if detail or R.random()<.5:
                op=R.uniform(0,.7); 
                if lit and op>.2: box('cloth',(x+sg*.034,yc,zc+wh/2-op*.5),(.012,ww-.1,op),(.40,.34,.24))
            box('stone',(x+sg*.10,yc,zc-wh/2-.09),(.24,ww+.34,.13),trim)
            if detail:
                box('stone',(x+sg*.08,yc,zc+wh/2+.15),(.20,ww+.38,.24),trim); box('stone',(x+sg*.12,yc,zc+wh/2+.30),(.30,ww+.5,.07),trim)
                if R.random()<.10: box('cloth',(x+sg*.16,yc,zc-wh/2-.35),(.05,.75,.75),jit((.42,.36,.30)))
            else: box('stone',(x+sg*.05,yc,zc+wh/2+.10),(.12,ww+.2,.14),trim)
    if detail:
        box('stone',(x+sg*.10,y0+w/2,fh*1.0+.05),(.24,w-.06,.22),trim)
        if not corn: return
        cc=jit(R.choice([(.13,.16,.12),(.19,.13,.09),(.30,.27,.21)]),.1)
        box('wood',(x+sg*.18,y0+w/2,H-.05),(.42,w-.04,.75),cc); box('wood',(x+sg*.42,y0+w/2,H+.36),(.92,w+.02,.14),cc); box('wood',(x+sg*.36,y0+w/2,H+.24),(.74,w-.02,.12),cc)
        k=int(w/.62)
        for i in range(k): box('wood',(x+sg*.40,y0+w*(i+.5)/k,H+.02),(.42,.13,.34),cc)
def fire_escape(x,y0,w,H,fl,sg):
    fh=H/fl; yA,yB=y0+w*.27,y0+w*.98-w*.0
    for f in range(1,fl):
        z=f*fh+.35; d=1.15; xc=x+sg*(d/2+.05)
        for k in range(9): box('iron',(x+sg*(.12+k*.125),(yA+yB)/2,z),(.055,yB-yA,.03),IR)
        for y in np.linspace(yA,yB,4): box('iron',(xc,y,z-.03),(d,.05,.06),IR)
        for hz in(.5,.95):
            box('iron',(x+sg*(d+.05),(yA+yB)/2,z+hz),(.035,yB-yA,.035),IR)
            for y in(yA,yB): box('iron',(xc,y,z+hz),(d,.035,.035),IR)
        for y in np.arange(yA,yB+.01,.19): box('iron',(x+sg*(d+.05),y,z+.48),(.022,.022,.95),IR)
        if f<fl-1:
            a=Vector((x+sg*.75,yA+.5,z)); b=Vector((x+sg*.75,yB-1.1,z+fh))
            for dx in(-.28,.28): cyl('iron',a+Vector((dx,0,0)),b+Vector((dx,0,0)),.028,IR,seg=5)
            for i in range(1,11): box('iron',a.lerp(b,i/11),(.56,.17,.022),IR)
        if R.random()<.95: sleeper(x+sg*.60,R.uniform(yA+1.2,yB-1.2),z+.03,R.choice([0,math.pi]),R.choice([1,1,.66]))
CL=[(.50,.44,.34),(.42,.40,.38),(.20,.26,.36),(.36,.14,.11),(.30,.32,.24),(.52,.47,.40),(.40,.30,.20),(.24,.20,.26)]
SK=[(.62,.36,.24),(.55,.31,.20),(.66,.42,.30)]; HR=[(.03,.018,.012),(.09,.045,.02),(.16,.09,.04),(.05,.03,.02),(.22,.20,.18)]
# ---------- sculpted people and cloth (instanced)
_MC={}; COL=None
def amesh(n,mk,uvgrid=False):
    if (n,mk) in _MC: return _MC[n,mk]
    d=np.load(f'{HERE}/assets/{n}.npz'); v,f=d['v'],d['f']; me=bpy.data.meshes.new(n); k=f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*k); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    ca=me.color_attributes.new('tint','FLOAT_COLOR','POINT'); c=d['c'] if 'c' in d else np.ones((len(v),3)); ca.data.foreach_set('color',np.c_[c,np.ones(len(v))].astype(np.float32).ravel())
    if uvgrid:
        nn,mm=d['n']; uv=np.stack(np.meshgrid(np.arange(nn+1)/nn,np.arange(mm+1)/nn),-1).reshape(-1,2)[f.ravel()]; u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',uv.astype(np.float32).ravel())
    me.materials.append(M[mk]); me.validate(); _MC[n,mk]=me; return me
def put(me,loc,rz=0,col=(1,1,1),sc=1,coll=None):
    o=bpy.data.objects.new(me.name,me); o.location=loc; o.rotation_euler=(0,0,rz); o.scale=(sc,)*3 if not hasattr(sc,'__len__') else sc; o.color=(*col,1); S.collection.objects.link(o); return o
def grid(name,mk,fn,nu,nv,tint=(1,1,1),uvs=1):
    if (name,mk) in _MC: return _MC[name,mk]
    V=[fn(i/nu*2-1,j/nv*2-1) for j in range(nv+1) for i in range(nu+1)]; F=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]; me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); ca=me.color_attributes.new('tint','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.tile(np.array([*tint,1],np.float32),len(V))); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.array([((k%(nu+1))/nu*uvs,(k//(nu+1))/nv*uvs) for f in F for k in f],np.float32).ravel()); me.materials.append(M[mk]); _MC[name,mk]=me; return me
def _mt(u,v): 
    x=math.copysign(abs(u)**.55,u); y=math.copysign(abs(v)**.45,v); X,Y=x*.47,y*.98; e=(1-abs(x)**10)*(1-abs(y)**18); return (X,Y,.0 if e<=1e-6 else .04+.115*e**.35+.006*math.cos(X*13.4)*math.cos(Y*12.9))
def _pl(u,v):
    x=math.copysign(abs(u)**.7,u);y=math.copysign(abs(v)**.7,v); e=max(0,(1-abs(x)**3.5)*(1-abs(y)**3.5))**.45; return (x*.30*(1+.06*y*y),y*.19*(1+.05*x*x),.115*e-.045*math.exp(-(x*x*5+y*y*3))+.004*math.sin(14*x+5*y)*e)
CLF=[(.50,.44,.34),(.42,.40,.38),(.16,.23,.36),(.38,.13,.10),(.27,.31,.22),(.56,.50,.42),(.42,.29,.17),(.24,.19,.27)]
AD=['man0','man1','wom0','wom1']; KD=['kid0','kid1','kid2']
def sleeper(x,y,z,rz,sc=1.0,mat_=True,who=None,blk=None,bm=None,bc=None):
    who=who or R.choice(KD if sc<.8 else AD); loc=(x,y,z); q=R.uniform(.97,1.03); out=[]
    out.append(put(grid('mattress','tick',_mt,28,44,(.62,.57,.48)),loc,rz,jit((1,1,1),.10)))
    hy={'kid0':.52,'kid1':.55,'kid2':.47}.get(who,.70); Q=Matrix.Rotation(rz,3,'Z'); p=Vector(loc)+Q@Vector((0,hy,.125)); out.append(put(grid('pillow','pil',_pl,22,16,(.66,.62,.54)),p,rz+R.uniform(-.12,.12),jit((1,1,1),.08)))
    out.append(put(amesh('L_'+who,'fig'),Vector(loc)+Vector((0,0,.150)),rz)); k=R.choice([0,1]) if blk is None else blk; m=bm or R.choice(['bl0','bl0','bl1','bl2','bl3']); o=put(amesh(f'B_{who}{k}',m,True),loc,rz,bc or jit(R.choice(CLF),.18)); out.append(o); return out
def person(n,x,y,z,rz,sc=1): return put(amesh(n,'fig'),(x,y,z),rz,sc=sc)
# ---------- rooftop props
def tank(x,y,z,s=1):
    for a in range(4):
        an=math.pi/4+a*math.pi/2; bx,by=x+1.05*s*math.cos(an),y+1.05*s*math.sin(an); cyl('wood',(bx*1.0,by,z),(bx,by,z+2.1*s),.085,WD,seg=6)
        an2=an+math.pi/2; cyl('wood',(bx,by,z+.2),(x+1.05*s*math.cos(an2),y+1.05*s*math.sin(an2),z+1.9*s),.04,WD,seg=5)
    box('wood',(x,y,z+2.14*s),(2.5*s,2.5*s,.12),WD); n=26; r=1.16*s;h=2.3*s;z0=z+2.2*s
    for i in range(n):
        a=2*math.pi*i/n; box('wood',(x+r*math.cos(a),y+r*math.sin(a),z0+h/2),(.07,2*math.pi*r/n*.95,h),jit((.21,.125,.07),.28),rz=a)
    cyl('wood',(x,y,z0+.05),(x,y,z0+h-.05),r*.96,(.06,.035,.02),seg=20)
    for k in(.12,.38,.64,.90):
        for i in range(n): a=2*math.pi*i/n; box('iron',(x+(r+.045)*math.cos(a),y+(r+.045)*math.sin(a),z0+h*k),(.02,2*math.pi*r/n*1.08,.055),IR,rz=a)
    cyl('wood',(x,y,z0+h),(x,y,z0+h+.95*s),r*1.13,(.12,.085,.06),r2=.05,seg=18,smooth=False)
def chimney(x,y,z,col):
    h=R.uniform(1.5,2.3); w=R.uniform(.7,1.0); d=R.uniform(1.1,1.9); box('brick',(x,y,z+h/2),(w,d,h),col); box('brick',(x,y,z+h-.12),(w+.16,d+.16,.16),col); box('stone',(x,y,z+h+.03),(w+.10,d+.10,.08),ST)
    for i in range(2 if d<1.5 else 3): yy=y+(i-.5*(1 if d<1.5 else 2))*.48; cyl('stone',(x,yy,z+h),(x,yy,z+h+.42),.13,(.34,.15,.09),r2=.105,seg=12)
def bulkhead(x,y,z,col):
    box('wood',(x,y,z+1.15),(1.7,2.4,2.3),jit((.22,.17,.12))); box('tar',(x,y,z+2.36),(1.95,2.65,.12),(.05,.05,.055)); box('wood',(x+.87,y,z+.98),(.05,.85,1.9),(.09,.11,.09)); 
    for i in range(8): box('wood',(x+.86,y-1.05+i*.3,z+1.15),(.02,.03,2.25),(.10,.075,.05))
def skylight(x,y,z):
    box('wood',(x,y,z+.2),(1.5,1.9,.4),(.16,.15,.13)); rot=Matrix.Rotation(.45,3,'Y'); box('glass',(x+.35,y,z+.55),(.85,1.8,.04),(.05,.07,.09),rot=rot); box('glass',(x-.35,y,z+.55),(.85,1.8,.04),(.05,.07,.09),rot=Matrix.Rotation(-.45,3,'Y'))
def building(x0,x1,y0,w,fl,front,detail,rooflife):
    H=fl*3.35+R.uniform(-.25,.35); col=jit(R.choice(BR),.15); xc=(x0+x1)/2; box('brick',(xc,y0+w/2,H/2),(x1-x0,w-.03,H),col)
    fx=x1 if front>0 else x0; bx=x0 if front>0 else x1
    facade(fx,y0,w,H,fl,front,col,detail,not(front>0 and any(abs(y0-q)<.1 for q in NOPAR))); facade(bx,y0,w,H,fl,-front,col,False)
    p=.62; t=.26
    box('tar',(xc,y0+w/2,H+.03),(x1-x0-.1,w-.1,.08),jit((.060,.060,.066),.2))
    for yy in(y0+t/2,y0+w-t/2-.03): box('brick',(xc,yy,H+p/2),(x1-x0,t,p),col); box('stone',(xc,yy,H+p+.03),(x1-x0+.05,t+.08,.07),jit(ST))
    np_=any(abs(y0-q)<.1 for q in NOPAR) and front>0; st_=any(abs(y0-q)<.1 for q in STRIP) and front>0
    for xx in((x0+t/2,) if np_ else (x0+t/2,x1-t/2)): box('brick',(xx,y0+w/2,H+p/2),(t,w-.03,p),col); box('stone',(xx,y0+w/2,H+p+.03),(t+.08,w,.07),jit(ST))
    if detail and not np_: fire_escape(fx,y0,w,H,fl,front)
    z=H+.07
    for i in range(R.randint(2,4)): box('tar',(R.uniform(x0+2,x1-2),R.uniform(y0+1.5,y0+w-1.5),z+.006),(R.uniform(1,3),R.uniform(1,2.2),.012),jit((.045,.045,.052),.4),rz=R.uniform(-.1,.1))
    occ=[]
    def free(x,y,r):
        if not(x0+r*.8+.3<x<x1-r*.8-.3 and y0+r*.6+.3<y<y0+w-r*.6-.3): return False
        if any((x-a)**2+(y-b)**2<(r+c)**2 for a,b,c in occ): return False
        occ.append((x,y,r)); return True
    sgn=front
    cx=bx+sgn*R.uniform(1.2,2.2); cy=y0+R.choice([1.3,w-1.3]); chimney(cx,cy,z,col); occ.append((cx,cy,1.0))
    cx=fx-sgn*(9.5 if abs(y0-(-22+6*7.6))<.1 and front>0 else R.uniform(5,8)); cy=y0+R.choice([.95,w-.95]); cy=y0+w-.95 if st_ else cy; chimney(cx,cy,z,col); occ.append((cx,cy,.95))
    bxx=xc-sgn*R.uniform(1.5,3); byy=y0+R.choice([2.0,w-2.0]); bulkhead(bxx,byy,z,col); occ.append((bxx,byy,1.45))
    if np_: occ.append((fx-1.3,y0+3.8,2.3))
    if st_:
        for q in range(15): occ.append((x0+3+q*1.0,y0+3.8,.85))
    if st_: pass
    elif R.random()<.42: tx,ty=bx+sgn*4.4,y0+w/2; tank(tx,ty,z,R.uniform(.85,1.1)); occ.append((tx,ty,1.7))
    elif R.random()<.6: tx,ty=bx+sgn*5,y0+w/2; skylight(tx,ty,z); occ.append((tx,ty,1.2))
    if rooflife:
        for _ in range(60):
            lx,ly=R.uniform(x0+3,x1-3),R.uniform(y0+1.6,y0+w-1.6)
            if free(lx,ly,.62): LANT.append((lx,ly,z)); break
    ROOFS.append((x0,x1,y0,w,z,rooflife))
    hero=HERO_ON and front>0 and detail and abs(y0-(-22+6*W))<.1
    if hero:
        occ[:]=[o for o in occ]; occ.append((-11.4,y0+3.6,3.3))
        R2=R.getstate(); R.seed(77)
        BR1.clear(); sleeper(-12.75,y0+3.75,z,.06,1,who='wom0',blk=0,bm='bl1',sub=1,breathe=BR1); sleeper(-11.72,y0+3.62,z,-.03,.7,who='kid1',blk=0,bm='bl0',bc=(.50,.40,.24),sub=1,breathe=BR1); sleeper(-10.70,y0+3.85,z,-.07,1,who='man0',blk=1,bm='bl2',bc=(.30,.36,.46),sub=1,breathe=BR1); sleeper(-13.85,y0+3.4,z,.12,.7,who='kid0',blk=1,bm='bl3',bc=(.46,.24,.17),sub=1,breathe=BR1)
        R.setstate(R2)
    if rooflife:
        for k in range(int(75*rooflife)):
            x,y=R.uniform(x0+1,x1-1),R.uniform(y0+1,y0+w-1); sc=R.choice([1,1,1.05,.95,.72,.66,.8])
            if free(x,y,.62*sc+.05):
                sleeper(x,y,z,R.choice([0,0,math.pi/2,math.pi,-math.pi/2])+R.uniform(-.18,.18),sc)
                if R.random()<.45 and free(x+.95,y+R.uniform(-.1,.1),.42): sleeper(x+.95,y,z,occ and R.uniform(-.1,.1),R.choice([.62,.7,.95]))
        for k in range(3):
            x,y=R.uniform(x0+1,x1-1),R.uniform(y0+1,y0+w-1)
            if free(x,y,.25): cyl('wood',(x,y,z),(x,y,z+.33),.16,WD,r2=.19,seg=12)
    return H,z
LAMPS=[]; LAMPPOS=[]
def lamp(x,y):
    cyl('iron',(x,y,.2),(x,y,.7),.15,IR,r2=.09); cyl('iron',(x,y,.7),(x,y,3.6),.055,IR); box('iron',(x,y,3.35),(.06,.8,.05),IR); cyl('globe',(x,y,3.68),(x,y,4.2),.12,(1,1,1),r2=.2,seg=6,smooth=False)
    cyl('iron',(x,y,4.2),(x,y,4.48),.27,IR,r2=.04,seg=6,smooth=False)
    for a in range(6): an=a*math.pi/3; cyl('iron',(x+.13*math.cos(an),y+.13*math.sin(an),3.66),(x+.215*math.cos(an),y+.215*math.sin(an),4.2),.014,IR,seg=4)
    ld=bpy.data.lights.new('L','POINT'); ld.color=(1,.52,.20); ld.energy=560; ld.shadow_soft_size=.18; o=bpy.data.objects.new('L',ld); o.location=(x-.0,y,4.02); S.collection.objects.link(o); LAMPS.append((ld,560,R.uniform(0,99)))
    LAMPPOS.append((x,y))
def wagon(x,y,rz):
    Q=Matrix.Rotation(rz,3,'Z');P=lambda a,b,c:Vector((x,y,0))+Q@Vector((a,b,c)); box('wood',P(0,0,1.0),(1.5,2.9,.12),WD,rz)
    for s in(-1,1):
        box('wood',P(s*.74,0,1.3),(.06,2.9,.5),(.13,.16,.12),rz)
        for yy,r in((-1.0,.55),(1.0,.45)):
            for k in range(16): a=2*math.pi*k/16;b=a+2*math.pi/16; cyl('wood',P(s*.86,yy+r*math.cos(a),r+r*math.sin(a)+.05),P(s*.86,yy+r*math.cos(b),r+r*math.sin(b)+.05),.04,WD,seg=5)
            for k in range(8): a=math.pi*k/4; cyl('wood',P(s*.86,yy,r+.05),P(s*.86,yy+r*math.cos(a),r+r*math.sin(a)+.05),.022,WD,seg=4)
    for k in range(6): cyl('wood',P(R.uniform(-.5,.5),R.uniform(-1.2,1.2),1.06),P(0,0,1.06)+Q@Vector((R.uniform(-.5,.5),R.uniform(-1.2,1.2),.6)),.2,WD,seg=10)
def lantern(x,y,z,e=26):
    cyl('iron',(x,y,z),(x,y,z+.05),.1,IR); cyl('flame',(x,y,z+.09),(x,y,z+.19),.022,(1,1,1),r2=.004,seg=8); cyl('iron',(x,y,z+.27),(x,y,z+.36),.085,IR,r2=.03)
    for a in range(4): an=a*math.pi/2+.4; cyl('iron',(x+.085*math.cos(an),y+.085*math.sin(an),z+.04),(x+.085*math.cos(an),y+.085*math.sin(an),z+.28),.008,IR,seg=4)
    for k in range(8): a=math.pi*k/8;b=math.pi*(k+1)/8; cyl('iron',(x+.09*math.cos(a),y,z+.33+.13*math.sin(a)),(x+.09*math.cos(b),y,z+.33+.13*math.sin(b)),.007,IR,seg=4)
    ld=bpy.data.lights.new('T','POINT'); ld.color=(1,.50,.18); ld.energy=e; ld.shadow_soft_size=.05; ld['roof']=1; o=bpy.data.objects.new('T',ld); o.location=(x,y,z+.17); S.collection.objects.link(o); LAMPS.append((ld,e,R.uniform(0,99)))
def emit(name,b,m):
    me=bpy.data.meshes.new(name); me.from_pydata(b.v,[],b.f); me.polygons.foreach_set('use_smooth',b.sm); ca=me.color_attributes.new('tint','FLOAT_COLOR','CORNER'); ca.data.foreach_set('color',np.array(b.c,dtype=np.float32).ravel()); uv=me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',np.array(b.uv,dtype=np.float32).ravel()); me.materials.append(m); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); return o
def flush():
    global B
    r=[emit(k,b,M[k]) for k,b in B.items()]; B={}; return r
CLOTHS=[]
def cloth(x0,w,z1,h,y,col,sag=None,ph=0,nx=16,ny=14,amp=1,axis='x',pin=1.4,m='cloth',folds=13):
    sag=sag or (lambda x:z1); me=bpy.data.meshes.new('c'); V=[(x0+w*i/nx,y,sag(x0+w*i/nx)-h*j/ny) for j in range(ny+1) for i in range(nx+1)]; F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); ca=me.color_attributes.new('tint','FLOAT_COLOR','CORNER'); ca.data.foreach_set('color',np.tile(np.array([*col,1],dtype=np.float32),len(me.loops))); me.materials.append(M[m]); o=bpy.data.objects.new('c',me); S.collection.objects.link(o); CLOTHS.append((me,np.array(V,dtype=np.float32),y,h,sag,ph,amp,pin,folds)); return o
def line(x0,x1,y,z,seed):
    r=random.Random(seed)
    for x in(x0,x1): cyl('wood',(x,y,z),(x,y,z+2.25),.055,WD,seg=7); box('wood',(x,y,z+2.15),(.05,.8,.06),WD)
    sag=lambda x:z+2.15-.16*(1-((2*(x-x0)/(x1-x0))-1)**2)
    pts=np.linspace(x0,x1,14)
    for a,b in zip(pts[:-1],pts[1:]): cyl('cloth',(a,y,sag(a)),(b,y,sag(b)),.012,(.45,.4,.32),seg=4)
    x=x0+.3
    while x<x1-.8:
        w=r.uniform(.55,1.35); h=r.uniform(.7,1.35)
        if x+w>x1-.2: break
        cloth(x,w,0,h,y,jit(r.choice([(.68,.65,.58),(.66,.62,.55),(.50,.55,.60),(.58,.40,.33),(.62,.56,.42)]),.08),sag,r.uniform(0,9)); x+=w+r.uniform(.05,.3)
def wave(t):
    for ld,e0,ph in LAMPS: ld.energy=e0*(1+.07*math.sin(t*7.3+ph)+.05*math.sin(t*13.1+ph*2)+.04*math.sin(t*23+ph))
    FLe.inputs[1].default_value=40*(1+.12*math.sin(t*11))
    for me,V0,y,h,sag,ph,amp,pin,fo in CLOTHS:
        V=V0.copy(); top=np.array([sag(x) for x in V[:,0]]); d=np.clip((top-V[:,2])/h,0,1); sw=(.16+.10*math.sin(t*1.05+ph)+.05*math.sin(t*2.3+ph))*amp; V[:,1]=y+d**pin*sw+amp*d*.05*np.sin(V[:,0]*6+t*2.2+ph)+.035*np.sin(V[:,0]*fo+ph)*(.3+d); V[:,2]+=d*d*.05*amp; me.vertices.foreach_set('co',V.ravel()); me.update()
def sky(h,z,st):
    w=S.world or bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); n=nt.nodes; tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); rp=n.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=0; e[0].color=(*h,1); e[1].position=.45; e[1].color=(*z,1); nt.links.new(sp.outputs[2],rp.inputs[0]); bg=n.new('ShaderNodeBackground'); bg.inputs[1].default_value=st; nt.links.new(rp.outputs[0],bg.inputs[0]); o=n.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0],o.inputs[0]); return bg
def light(kind,loc,to,e,col,size=1.0,name='L'):
    d=bpy.data.lights.new(name,kind); d.energy=e; d.color=col
    if kind=='AREA': d.size=size
    elif kind=='SUN': d.angle=size
    else: d.shadow_soft_size=size
    if kind=='SPOT': d.spot_size=1.2; d.spot_blend=.6
    o=bpy.data.objects.new(name,d); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); return o
cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); S.collection.objects.link(cam); S.camera=cam; cd.dof.use_dof=True; cd.clip_end=900; cd.clip_start=.03
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def view(c,tg,lens=34,f=.6,fd=None,t=0,shake=.012):
    c=Vector(c)+Vector((shake*math.sin(t*.9),0,shake*math.sin(t*1.3+1))); tg=Vector(tg); cam.location=c; cam.rotation_euler=(tg-c).to_track_quat('-Z','Y').to_euler(); cd.lens=lens; cd.dof.aperture_fstop=f; cd.dof.focus_distance=fd or (tg-c).length
def mix3(a,b,u): return Vector(a).lerp(Vector(b),u)
def text(s,loc,size,m,rot=(math.pi/2,0,0),col=(.05,.04,.03),ext=.004):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=ext; o=bpy.data.objects.new('t',c); S.collection.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); ca=me.color_attributes.new('tint','FLOAT_COLOR','CORNER'); ca.data.foreach_set('color',np.tile(np.array([*col,1],dtype=np.float32),len(me.loops))); me.materials.clear(); me.materials.append(M[m]); o=bpy.data.objects.new('t',me); o.location=loc; o.rotation_euler=rot; S.collection.objects.link(o); return o
def group(fn):
    """run fn, return an empty that carries everything it made"""
    global B
    keep=B; B={}; pre=set(bpy.data.objects); fn(); flush(); B=keep; e=bpy.data.objects.new('g',None); S.collection.objects.link(e)
    for o in set(bpy.data.objects)-pre-{e}:
        if o.parent is None: o.parent=e
    return e
def show(o,v):
    for q in [o]+list(o.children_recursive): q.hide_render=not v
