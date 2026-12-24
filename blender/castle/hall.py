"""Castle hall at night, one scene, two people styles. python hall.py --style real|plain --cam wide|close --w 1920 --spp 96"""
import argparse,os,sys,math,time
ap=argparse.ArgumentParser(); ap.add_argument('--style',default='real'); ap.add_argument('--cam',default='wide'); ap.add_argument('--w',type=int,default=960); ap.add_argument('--spp',type=int,default=48); ap.add_argument('--out',default='r'); ap.add_argument('--resim',action='store_true'); A=ap.parse_args()
sys.path.insert(0,'/home/claude/nyc'); os.environ['FOGD']='[200,900,0]'
from moves import *
import kit
T00=time.time(); pi=math.pi; W,L0,L1,HW=4.6,-7.5,13.,5.2; AP=9.6
# ---- materials: big stone blocks, straw
def blocks(name,w,h,mort,rough=.9):
    m=pbr(name,brick=True,rough=rough,noise=.42,nscale=.9,bump=.03,bscale=9); nt=m.node_tree
    b=[n for n in nt.nodes if n.type=='TEX_BRICK'][0]; b.inputs['Brick Width'].default_value=w; b.inputs['Row Height'].default_value=h; b.inputs['Mortar Size'].default_value=mort; b.inputs['Mortar Smooth'].default_value=.6; b.inputs['Color1'].default_value=(1.2,1.15,1.08,1); b.inputs['Color2'].default_value=(.66,.66,.68,1); b.inputs['Mortar'].default_value=(.42,.41,.40,1)
    bp=[n for n in nt.nodes if n.type=='BUMP'][0]; q=nt.nodes.new('ShaderNodeBump'); q.invert=True; q.inputs['Distance'].default_value=.05; q.inputs['Strength'].default_value=.8; nt.links.new(b.outputs['Fac'],q.inputs['Height']); s=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; nt.links.new(bp.outputs[0],q.inputs['Normal']); nt.links.new(q.outputs[0],s.inputs['Normal']); M[name]=m
blocks('ash',.86,.40,.018); blocks('flag',.9,.9,.02)
M['straw']=pbr('straw',rough=.75,noise=.25,nscale=6,bump=.001,bscale=200); M['sack']=pbr('sack',rough=.95,noise=.25,nscale=4,bump=.006,bscale=140); M['beam']=pbr('beam',rough=.8,noise=.45,nscale=2.2,bump=.02,bscale=22); M['char']=pbr('char',rough=.95,noise=.6,nscale=14,bump=.02,bscale=40)
STN=(.30,.275,.245); BM=(.115,.070,.040)
# ---- shell
def wall(sx):
    wy=[-4.2,-.2,3.8,7.8,11.4]; ww,z0,z1=.62,2.7,4.5; x=sx*(W+.45); y=L0
    for c in wy: box('ash',(x,(y+c-ww/2)/2,HW/2),(.9,c-ww/2-y,HW),STN); box('ash',(x,c,z0/2),(.9,ww,z0),STN); box('ash',(x,c,(z1+HW)/2),(.9,ww,HW-z1),STN); y=c+ww/2
    box('ash',(x,(y+L1)/2,HW/2),(.9,L1-y,HW),STN)
    for c in wy: box('wood',(sx*(W-.16),c+ww/2+.16,3.6),(.05,.62,1.75),(.13,.08,.045),rz=sx*.95); [box('iron',(sx*(W-.17),c+ww/2+.16,z),(.06,.60,.05),IR,rz=sx*.95) for z in(3.05,4.15)]
for s in(-1,1): wall(s)
box('ash',(0,L1+.4,5),(11,.9,10),STN); box('ash',(0,L0-.4,5),(11,.9,10),STN); box('flag',(0,2.7,-.06),(10.4,21,.12),(.20,.185,.165))
box('beam',(0,L1-.12,1.55),(2.1,.12,3.1),(.10,.06,.035)); [box('iron',(0,L1-.20,z),(2.0,.03,.09),IR) for z in(.6,1.6,2.6)]
sl=math.atan2(AP-HW,W+.3); ln=math.hypot(AP-HW,W+.3)
for s in(-1,1):
    q=Matrix.Rotation(s*sl,3,'Y')
    for i in range(52):
        y=L0+.2+i*.4
        if s==1 and .1<y<1.3: c=Vector((s*(W+.3)*.60,y,HW+(AP-HW)*.40+.1)); box('beam',c,(ln*.76,.39,.05),jit(BM,.2),rot=q)   # smoke opening at the ridge
        else: box('beam',(s*(W+.3)/2,y,(HW+AP)/2+.1),(ln,.39,.05),jit(BM,.2),rot=q)
for y in(-5.8,-2.2,1.8,5.8,9.8):
    c=(.13,.08,.046)
    for s in(-1,1):
        q=Matrix.Rotation(s*sl,3,'Y'); box('beam',(s*(W+.1)/2,y,(HW+AP)/2-.13),(ln,.26,.34),c,rot=q); box('beam',(s*(W-.12),y,4.25),(.24,.26,2.3),c); box('ash',(s*(W-.14),y,3.0),(.34,.4,.26),STN)
        P=[Vector((s*(W-.2-(1.9)*(1-math.cos(a))),y,3.6+2.35*math.sin(a))) for a in np.linspace(0,pi/2,9)]
        for a,b in zip(P[:-1],P[1:]): d=b-a; box('beam',(a+b)/2,(.20,.2,d.length+.05),c,rot=d.to_track_quat('Z','Y').to_matrix())
    box('beam',(0,y,5.95),(2*W-1.7,.28,.34),c); box('beam',(0,y,7.6),(.24,.24,3.2),c)
for z,x in((HW+1.5,W-1.6),(HW+3.,W-3.2)):
    for s in(-1,1): box('beam',(s*(x+.05),2.7,z),(.2,20.6,.22),(.12,.074,.042))
for x in(-2.9,2.9): # high table pushed aside, benches stacked at the wall
    pass
box('wood',(3.7,6.6,.78),(.9,3.4,.07),(.16,.10,.055)); [box('wood',(3.7+a,6.6+b,.38),(.09,.09,.76),(.13,.08,.045)) for a in(-.33,.33) for b in(-1.5,1.5)]
# ---- hearth: kerb stones, ash bed, logs, embers, flames
rr=random.Random(5)
def rock(c,h,col,rz=0):
    from mathutils import noise as ns; V=[];F=[]; nu,nv=22,14; Q=Matrix.Rotation(rz,3,'Z')
    for j_ in range(nv+1):
        for i_ in range(nu):
            t=pi*j_/nv;p=2*pi*i_/nu; v=Vector((math.sin(t)*math.cos(p),math.sin(t)*math.sin(p),math.cos(t))); m_=max(abs(v.x),abs(v.y),abs(v.z)); v=v*(1/m_)*.62+v*.40; w=Vector((v.x*h[0],v.y*h[1],v.z*h[2])); w=Q@w+Vector(c); w+=ns.noise_vector(w*9)*.014+ns.noise_vector(w*30)*.004; V.append(tuple(w))
    for j_ in range(nv):
        for i_ in range(nu): F.append((j_*nu+i_,(j_+1)*nu+i_,(j_+1)*nu+(i_+1)%nu,j_*nu+(i_+1)%nu))
    bt('stone').add(V,F,col,True)
for i in range(15): a=2*pi*i/15; rock((.86*math.cos(a),.86*math.sin(a),.06),(.17,.185*rr.uniform(.9,1.05),.095*rr.uniform(.85,1.2)),jit((.085,.075,.066),.25),rz=a)
ball('char',(0,0,-.02),.78,(.07,.065,.06),s=(1,1,.17),u=40,v=16)
M['log']=pbr('log',rough=.95,noise=.55,nscale=16,bump=.03,bscale=34); nt=M['log'].node_tree; bs=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; ge=nt.nodes.new('ShaderNodeNewGeometry'); vo=nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=26; wn=nt.nodes.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value=14; nt.links.new(ge.outputs['Position'],wn.inputs[0]); va=nt.nodes.new('ShaderNodeVectorMath'); va.operation='MULTIPLY_ADD'; va.inputs[1].default_value=(.09,.09,.09); nt.links.new(wn.outputs['Color'],va.inputs[0]); nt.links.new(ge.outputs['Position'],va.inputs[2]); nt.links.new(va.outputs[0],vo.inputs[0]); cr=nt.nodes.new('ShaderNodeMapRange'); cr.inputs[1].default_value=.035; cr.inputs[2].default_value=.0; nt.links.new(vo.outputs['Distance'],cr.inputs[0]); ln=nt.nodes.new('ShaderNodeVectorMath'); ln.operation='DISTANCE'; ln.inputs[1].default_value=(.03,0,.2); nt.links.new(ge.outputs['Position'],ln.inputs[0]); nr_=nt.nodes.new('ShaderNodeMapRange'); nr_.inputs[1].default_value=.34; nr_.inputs[2].default_value=.05; nr_.inputs[4].default_value=2.4; nt.links.new(ln.outputs['Value'],nr_.inputs[0]); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; nt.links.new(cr.outputs[0],mu.inputs[0]); nt.links.new(nr_.outputs[0],mu.inputs[1]); bs.inputs['Emission Color'].default_value=(1,.17,.02,1); nt.links.new(mu.outputs[0],bs.inputs['Emission Strength'])
def log(a,l,z,rad,tilt,sd):
    q=random.Random(sd); d=Vector((math.cos(a),math.sin(a),tilt)).normalized(); Q=d.to_track_quat('Z','Y').to_matrix(); NU,NV=40,46; ph=[(k,q.uniform(0,6.28),q.uniform(.25,1)) for k in(1,2,3,5,9,14)]; V=[]
    for jn in range(NV+1):
        v=jn/NV; bend=.022*math.sin(v*3.1+sd); taper=1-.18*v
        for i_ in range(NU):
            u=2*pi*i_/NU; w=sum(g*math.sin(k*u+p+v*(2+k*.6)) for k,p,g in ph)*.030; ridge=.035*abs(math.sin(9*u+1.5*math.sin(v*7+u*2))); rad_=rad*taper*(1+w-ridge); V.append(tuple(Vector((0,0,z))+Q@Vector((rad_*math.cos(u)+bend,rad_*math.sin(u),(v-.5)*l+.02*math.sin(3*u+sd)*(jn in(0,NV))))))
    F=[(j_*NU+i_,j_*NU+(i_+1)%NU,(j_+1)*NU+(i_+1)%NU,(j_+1)*NU+i_) for j_ in range(NV) for i_ in range(NU)]; bt('log').add(V,F,(.030,.021,.016),True); bt('log').add(V,[tuple(reversed(range(NU))),tuple(range(NV*NU,NV*NU+NU))],(.10,.065,.040))
for q in((.35,.92,.17,.060,.05,1),(1.55,.80,.20,.055,-.10,2),(2.55,.86,.26,.058,.16,3),(.95,.62,.33,.045,-.22,4),(-.35,.55,.15,.04,.1,5)): log(*q)
em,ee=emis('ember',(1,.20,.025),22); M['ember']=em
for i in range(260): a=rr.uniform(0,6.28);q=.50*rr.random()**.6; box('ember',(q*math.cos(a),q*math.sin(a),.125-.12*(q/.6)**2+rr.uniform(0,.03)),(rr.uniform(.012,.045),)*3,(1,1,1),rot=Euler((rr.random()*3,rr.random()*3,rr.random()*3)).to_matrix())
def flamemat():
    m,nt=mat('fl'); n=nt.nodes;l=nt.links; at=n.new('ShaderNodeAttribute'); at.attribute_name='tint'; sp=n.new('ShaderNodeSeparateColor'); l.new(at.outputs['Color'],sp.inputs[0]); lw=n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; iv=n.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; l.new(lw.outputs['Facing'],iv.inputs[1]); pw=n.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=1.6; l.new(iv.outputs[0],pw.inputs[0]); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(pw.outputs[0],mu.inputs[0]); fd=n.new('ShaderNodeMath'); fd.operation='SUBTRACT'; fd.inputs[0].default_value=1; l.new(sp.outputs[0],fd.inputs[1]); l.new(fd.outputs[0],mu.inputs[1])
    rp=n.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].color=(1,.42,.09,1); e[1].color=(1,.10,.01,1); l.new(sp.outputs[0],rp.inputs[0]); em=n.new('ShaderNodeEmission'); l.new(rp.outputs[0],em.inputs[0]); em.inputs[1].default_value=7; tr=n.new('ShaderNodeBsdfTransparent'); mx=n.new('ShaderNodeMixShader'); l.new(mu.outputs[0],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2]); o=n.new('ShaderNodeOutputMaterial'); l.new(mx.outputs[0],o.inputs[0]); return m
M['fl']=flamemat()
sys.path.append('/usr/local/lib/python3.13/dist-packages/bpy/5.3/python/lib/python3.13/site-packages'); import openvdb
def fire(n):
    d=np.load(f'fire/{n:04d}.npz'); y=d['y'].astype(np.float32).transpose(2,1,0); p=os.path.abspath(f'fire/{n:04d}.vdb'); g=openvdb.FloatGrid(); g.copyFromArray(np.ascontiguousarray(np.where(y<.004,0,y),dtype=np.float32)); g.name='fuel'; X_=openvdb.createLinearTransform(.0112); X_.postTranslate((-112*.0056,-112*.0056,.10)); g.transform=X_; openvdb.write(p,grids=[g]); return p
fv=bpy.data.volumes.new('fire'); fv.filepath=fire(35); fo_=bpy.data.objects.new('fire',fv); S.collection.objects.link(fo_)
def firemat():
    m,nt=mat('fvol'); n=nt.nodes;l=nt.links; at=n.new('ShaderNodeAttribute'); at.attribute_name='fuel'; rp=n.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=0; e[0].color=(1,.13,.012,1); e[1].position=1; e[1].color=(1,.50,.17,1); q=e.new(.35); q.color=(1,.29,.05,1); l.new(at.outputs['Fac'],rp.inputs[0]); sm=n.new('ShaderNodeMapRange'); sm.interpolation_type='SMOOTHSTEP'; sm.inputs[1].default_value=.01; sm.inputs[2].default_value=.75; sm.inputs[4].default_value=FIREK; l.new(at.outputs['Fac'],sm.inputs[0]); em=n.new('ShaderNodeEmission'); l.new(rp.outputs[0],em.inputs[0]); l.new(sm.outputs[0],em.inputs[1]); o=n.new('ShaderNodeOutputMaterial'); l.new(em.outputs[0],o.inputs['Volume']); return m
FIREK=37; fv.materials.append(firemat())
# ---- loose straw over the floor
def straw(n,seed,f):
    r=np.random.default_rng(seed); p=np.array([f(r) for _ in range(n)]); a=r.uniform(0,pi,n); l=r.uniform(.05,.17,n); w=r.uniform(.0015,.0032,n); t=r.normal(0,.13,n); d=np.stack([np.cos(a),np.sin(a),t],1)*l[:,None]; s=np.stack([-np.sin(a),np.cos(a),0*a+.4],1)*w[:,None]; z=np.array([0,0,1.])*np.abs(d[:,2:3]); c=p+z; V=np.stack([c-d-s,c+d-s,c+d+s,c-d+s],1).reshape(-1,3).astype(np.float32); me=bpy.data.meshes.new('straw'); me.vertices.add(4*n); me.vertices.foreach_set('co',V.ravel()); me.loops.add(4*n); me.loops.foreach_set('vertex_index',np.arange(4*n,dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(n,dtype=np.int32)*4); me.update(calc_edges=True); C_=np.array([.36,.25,.10])*r.uniform(.5,1.35,(n,1))*r.uniform(.92,1.08,(n,3)); ca=me.color_attributes.new('tint','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.repeat(np.c_[C_,np.ones(n)],4,0).astype(np.float32).ravel()); me.materials.append(M['straw']); o=bpy.data.objects.new('straw',me); S.collection.objects.link(o)
def onfloor(r):
    while 1:
        x,y=r.uniform(-W,W),L0+(L1-L0)*r.random()**1.25
        if math.hypot(x,y)>1.12: return (x,y,.004+abs(r.normal(0,.012)))
straw(150000,1,onfloor)
flush()
print('shell',round(time.time()-T00),flush=True)
# ---- people
PL=A.style=='plain'
def plainmat():
    m,nt=mat('plain'); n=nt.nodes; b=n.new('ShaderNodeBsdfPrincipled'); b.inputs[0].default_value=(.62,.61,.59,1); b.inputs['Roughness'].default_value=.42; b.inputs['Specular IOR Level'].default_value=.45; b.inputs['Subsurface Weight'].default_value=.06; b.inputs['Subsurface Radius'].default_value=(.02,.02,.02); o=n.new('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0],o.inputs[0]); return m
PM=plainmat()
def wool(m,c):
    nt=m.node_tree; b=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]
    for k in list(b.inputs[0].links): nt.links.remove(k)
    z=nt.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=60; z.inputs['Detail'].default_value=5; r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.3; e[0].color=(*[x*.65 for x in c],1); e[1].position=.75; e[1].color=(*[x*1.25 for x in c],1); g=nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(g.outputs[0],z.inputs[0]); nt.links.new(z.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs[0]); b.inputs['Sheen Weight'].default_value=.3
WC=[(.13,.085,.05),(.09,.10,.085),(.12,.06,.045),(.07,.08,.10),(.16,.13,.085),(.10,.085,.07)]
BC=[(.20,.155,.10),(.13,.12,.105),(.19,.10,.07),(.10,.115,.135),(.24,.20,.145),(.14,.13,.085)]
def dress(objs):
    for o in list(objs):
        mt=o.data.materials[0]; nm=mt.name
        if PL:
            if any(k in nm for k in('hair','eyebrow','eyelash','ponytail','short0','long0','strand','h_eye')) or nm.startswith(('h_brown','h_blue','h_hazel')): o.hide_render=True; continue
            if nm.endswith('_skin') or '_skin.' in nm: o.data.materials[0]=PM; continue
        if '_suit' in nm and not mt.get('w'): wool(mt,WC[sum(map(ord,nm))%6]); mt['w']=1
def flat(c):
    """feet and knees lie low, so no blanket stands up like a tent"""
    f=1-.80*np.clip((-.20-c[:,1])/.30,0,1)-.25*np.clip((.10-c[:,1])/.3,0,1)*(c[:,1]>-.5); f=np.clip(f,.18,1); return np.where(c[:,2]>.13,.13+(c[:,2]-.13)*f,c[:,2])+.0
def pallet(x,y,rz,who,b,seed,hi=0):
    r=random.Random(seed); loc=(x,y,.0); put(grid('pal','sack',kit._mt,28,44,(.27,.215,.14)),loc,rz,(1,1,1),(1.02,1.02,.80)); ms,hd=bedmeshes(who,hi); Q=Matrix.Rotation(rz,3,'Z'); z=-.026; os_=[]
    put(grid('pls','sack',kit._pl,22,16,(.30,.24,.16)),Vector((x,y,z))+Q@Vector((float(hd[0])*.8,float(hd[1])+.02,float(hd[2])-.078)),rz)
    for me,sm in ms:
        me=me.copy(); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); co[:,2]=flat(co)-.022*np.clip((-.30-co[:,1])/.2,0,1)*(co[:,2]>.12); me.vertices.foreach_set('co',co.ravel()); me.update()
        o=put(me,(x,y,z),rz); os_.append(o)
        if sm: s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=1
    dress(os_); k=seed%2 if who[:3]=='cas' else 1; bm_=blanket(who,k,'bl0').copy(); co=np.empty(len(bm_.vertices)*3,np.float32); bm_.vertices.foreach_get('co',co); co=co.reshape(-1,3); z0_=co[:,2].copy(); co[:,2]=np.maximum(flat(co),np.minimum(z0_,.232)); bm_.vertices.foreach_set('co',co.ravel()); bm_.update(); put(bm_,(x,y,z),rz,jit(BC[b],.12))
    straw(500,seed+50,lambda q:(x+q.normal(0,.55),y+q.normal(0,.85),.01+abs(q.normal(0,.02))))
r=random.Random(3)
SP=[(-2.55,2.7,1.45,'cas1'),(-2.7,1.55,1.62,'cas0'),(-2.6,3.9,1.5,'cas2'),(-2.8,5.2,1.7,'man3'),(-.75,3.15,.12,'cas3'),(.45,3.3,-.08,'cas1'),(1.65,3.05,-.15,'kid0'),(-2.6,6.5,1.5,'cas0'),(-.7,5.7,.05,'cas2'),(.55,5.9,.1,'cas4'),(1.8,5.6,-.1,'cas3'),(2.75,1.7,-1.5,'cas0'),(2.7,.45,-1.62,'cas4'),(-2.7,7.9,1.6,'cas1'),(-.6,8.2,0,'cas3'),(.8,8.4,.1,'cas2'),(2.,8.1,0,'cas0'),(2.75,-1.0,-1.5,'cas1')]
for i,(x,y,z,w) in enumerate(SP): pallet(x,y,z,w,(i*5+2)%6,100+i)
print('sleepers',round(time.time()-T00),flush=True)
# ---- Tom, awake by the fire on a sack of straw
import types
tom=Actor('boy',2); TX,TY,TR=-1.42,.10,1.02; SEAT=.30
def tompose():
    a=tom; k=a.k; G=a.rest(); root=np.array([0,0,SEAT+.085*k]); le=.10; G['Hips']=Rx(-.05); G['LHipJoint']=G['RHipJoint']=G['Hips']; G['LowerBack']=Rx(le*.7); G['Spine']=Rx(le*1.3); G['Spine1']=Rx(le*1.9)
    for b in a.bones:
        if b.startswith(('LeftSh','RightSh','Neck','Head')): G[b]=G['Spine1'].copy()
    for sd,l,s in(('Left','LL',1),('Right','RL',-1)): a.ik(G,root,l,np.array([s*.085*k,(-.40+.03*s)*k,a.h(sd+'Foot')[2]-a.floor]),(s*.12,-1,.9)); G[sd+'Foot']=Rz(s*.18); G[sd+'ToeBase']=G[sd+'Foot']
    P=a.fk(G,root); kn=(P[a.I['LeftLeg']]+P[a.I['RightLeg']])/2
    for sd,l,s in(('Left','LA',1),('Right','RA',-1)): a.ik(G,root,l,kn+np.array([s*.055*k,-.055*k+.02*s,.055*k]),(s*.9,.35,-.5)); a.hand(G,l[0],rv((0,0,1),-s*.75)@G[sd+'ForeArm'])
    look(G,-.05,-.02,.04); a.zfloor=0; a.apply(G,root,(TX,TY,0),TR,{'blink':1. if PL else .12,'worry':.12},(0,.08))
tompose(); dress(tom.objs)
if not PL:
    for o in tom.objs:
        if '_suit' in o.data.materials[0].name: pass
fw=np.array([math.sin(TR),-math.cos(TR),0]); ball('sack',(TX-fw[0]*.03,TY-fw[1]*.03,.15),.30,(.25,.20,.13),s=(1,1,.56),u=36,v=20); flush()
# cloak: ring of wool dropped over the shoulders, simulated once
CF_='cloak.npz'; na,nr=110,42
def ringF(): return [(j*na+i,j*na+(i+1)%na,(j+1)*na+(i+1)%na,(j+1)*na+i) for j in range(nr) for i in range(na)]
if A.resim or not os.path.exists(CF_):
    dg=bpy.context.evaluated_depsgraph_get(); V=[];F=[]
    for n,p in tom.parts.items():
        if n=='body' or 'casualsuit' in n or n.startswith('shoes'):
            me=p[0].data; o=len(V); V+=[tuple(v.co) for v in me.vertices]; F+=[tuple(o+i for i in f.vertices) for f in me.polygons]
    me=bpy.data.meshes.new('col'); me.from_pydata(V,[],F); co=bpy.data.objects.new('col',me); S.collection.objects.link(co); m=co.modifiers.new('c','COLLISION'); co.collision.thickness_outer=.012; co.collision.cloth_friction=25
    fm=bpy.data.meshes.new('fl'); fm.from_pydata([(-4,-4,0.01),(4,-4,0.01),(4,4,0.01),(-4,4,0.01)],[],[(0,1,2,3)]); fo=bpy.data.objects.new('flr',fm); S.collection.objects.link(fo); fo.modifiers.new('c','COLLISION')
    k=tom.k; nk=tom.Pw[tom.I['Neck']]; nd=tom.Pw[tom.I['Neck1']]; up=np.array([0,0,1.]); c=nk+up*.012*k-fw*.010; R0,R1=.086*k,.70*k; VV=[]
    sd=np.cross(up,fw)
    for j in range(nr+1):
        for i in range(na): u=2*pi*i/na; rad=R0+(R1-R0)*j/nr; slit=0; p=c+(fw*math.cos(u)*1.0+sd*math.sin(u)*1.1)*rad*(1.) ; p=p+up*(.02*math.sin(5*u)*j/nr-.62*min(float((p-c)@fw),.10*k)); VV.append(tuple(p))
    cm=bpy.data.meshes.new('ck'); cm.from_pydata(VV,[],ringF()); ck=bpy.data.objects.new('ck',cm); S.collection.objects.link(ck); vg=ck.vertex_groups.new(name='pin'); vg.add(list(range(na)),1,'REPLACE'); vg.add(list(range(na,2*na)),.4,'REPLACE')
    q=ck.modifiers.new('cl','CLOTH'); s=q.settings; s.quality=6; s.mass=.45; s.tension_stiffness=s.compression_stiffness=25; s.shear_stiffness=8; s.bending_stiffness=1.2; s.air_damping=1.5; s.vertex_group_mass='pin'; s.pin_stiffness=6; q.collision_settings.distance_min=.008; q.collision_settings.collision_quality=2; q.collision_settings.use_self_collision=True; q.collision_settings.self_distance_min=.006; q.point_cache.frame_start=1; q.point_cache.frame_end=90; S.frame_end=90
    T=time.time()
    for o_ in S.collection.objects:
        if o_ not in(ck,co,fo): o_.hide_viewport=True
    for f in range(1,71): S.frame_set(f); (f%15==0) and print('sim',f,round(time.time()-T),flush=True)
    dg=bpy.context.evaluated_depsgraph_get(); me=ck.evaluated_get(dg).to_mesh(); X=np.array([tuple(v.co) for v in me.vertices],np.float32); np.savez(CF_,v=X); print('cloak sim',round(time.time()-T),'s',X.min(0),X.max(0),flush=True)
    for o in(ck,co,fo): bpy.data.objects.remove(o)
M['cloak']=pbr('cloak',rough=.97,noise=.22,nscale=9,bump=.0012,bscale=520,obj=True,spec=.12); nt=M['cloak'].node_tree; bs=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; bs.inputs['Sheen Weight'].default_value=.45; bs.inputs['Sheen Roughness'].default_value=.4
uvn=nt.nodes.new('ShaderNodeUVMap'); wa=nt.nodes.new('ShaderNodeTexWave'); wa.bands_direction='DIAGONAL'; wa.inputs['Scale'].default_value=230; wa.inputs['Distortion'].default_value=1.2; nt.links.new(uvn.outputs[0],wa.inputs[0]); bw=nt.nodes.new('ShaderNodeBump'); bw.inputs['Distance'].default_value=.0009; bw.inputs['Strength'].default_value=.6; nt.links.new(wa.outputs[1],bw.inputs['Height']); ob=[n for n in nt.nodes if n.type=='BUMP' and n!=bw][0]; nt.links.new(ob.outputs[0],bw.inputs['Normal']); nt.links.new(bw.outputs[0],bs.inputs['Normal'])
X=np.load(CF_)['v']; ck=bmesh('cloak',X,np.full(na*nr,4),np.array(ringF()).ravel(),np.array([(i/na*5,j/nr) for f in ringF() for i,j in [(q%na,q//na) for q in f]]),M['cloak'],2); m=ck.modifiers.new('t','SOLIDIFY'); m.thickness=.007; ca=ck.data.color_attributes.new('tint','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.ones(len(X)*4,np.float32)); ck.color=(.17,.115,.065,1)
if PL: # flatten the face into a mannequin
    b=tom.parts['body'][0]; vg=b.vertex_groups.new(name='h'); wi,w=tom.parts['body'][2],tom.parts['body'][3]; hw=(w*(wi==tom.I['Head'])).sum(1); [vg.add([i],float(x),'REPLACE') for i,x in enumerate(hw) if x>.01]; sm=b.modifiers.new('sm','SMOOTH'); sm.factor=.5; sm.iterations=26; sm.vertex_group='h'; M['plain']=PM; hq=tom.R[tom.I['Head']].astype(float); mp_=tom.head_point(tom.d['mouth']); ball('plain',tuple(mp_+hq@np.array([0,.021,.0])*tom.k),.026*tom.k,(1,1,1),s=(1.25,1,.8),rot=Matrix(hq.tolist()),u=32,v=20); flush()
    for q in 'lr': e=tom.parts['eye_'+q][0]; e.hide_render=False; e.data.materials[0]=PM
    b.modifiers.move(len(b.modifiers)-1,0)
print('cloak',round(time.time()-T00),flush=True)
if not PL:
    import hairgen
    for q in('short02','eyebrow007'): tom.parts[q][0].hide_render=True
    HX,HC=hairgen.grow('boy','short02'); BX=hairgen.brows('boy'); h_=tom.I['Head']; RH=tom.R[h_].astype(float); tH=tom.Pw[h_]-RH@tom.H[h_]
    def strands(nm,X,r0,r1,mt,tint=None):
        n,m_=X.shape[:2]; W_=(X.reshape(-1,3)@RH.T+tH).astype(np.float32); c=bpy.data.hair_curves.new(nm); c.add_curves([m_]*n); c.attributes['position'].data.foreach_set('vector',W_.ravel()); ra=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(np.linspace(r0,r1,m_),n).astype(np.float32)); c.materials.append(mt); o=bpy.data.objects.new(nm,c); S.collection.objects.link(o); return o
    def hairmat(nm,mel,red):
        m,nt=mat(nm); b=nt.nodes.new('ShaderNodeBsdfHairPrincipled'); b.model='CHIANG'; b.parametrization='MELANIN'; b.inputs['Melanin'].default_value=mel; b.inputs['Melanin Redness'].default_value=red; b.inputs['Roughness'].default_value=.34; b.inputs['Radial Roughness'].default_value=.45; b.inputs['Random Color'].default_value=.35; b.inputs['Random Roughness'].default_value=.2; o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0],o.inputs[0]); return m
    strands('hair',HX,.00011,.00003,hairmat('hr',.70,.55)); strands('brow',BX,.00010,.00003,hairmat('hb',.72,.5)); print('hair',HX.shape,flush=True)
# ---- light: fire, moon through the shutters, haze
fl=light('POINT',(0,0,.55),(0,0,0),62,(1,.50,.20),.16,'fire'); light('POINT',(.0,0,1.0),(0,0,0),14,(1,.44,.16),.25,'fire2')
for y in(-.2,3.8,7.8,11.4):
    o=light('SPOT',(-W-5.2,y-1.2,8.1),(-W-.4,y,3.62),23000,(.36,.58,1),.18,'moon'); o.data.spot_size=.36; o.data.spot_blend=.4
light('AREA',(1.6,.7,9.3),(0,.7,0),420,(.45,.63,1),.9)
light('AREA',(0,-5.8,3.6),(0,3,1),70,(.35,.52,1),3.)
sky((.02,.032,.06),(.01,.016,.035),.6)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,2.7,5)); v=bpy.context.object; v.scale=(2*W+.8,20.4,11); m,nt=mat('haze'); n=nt.nodes; l=nt.links; pv=n.new('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value=(.86,.90,1,1); pv.inputs['Anisotropy'].default_value=.35
tc=n.new('ShaderNodeNewGeometry'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.45); nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.9; nz.inputs['Detail'].default_value=4; nz.inputs['Distortion'].default_value=.8; l.new(tc.outputs[0],mp.inputs[0]); l.new(mp.outputs[0],nz.inputs[0]); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.35; mr.inputs[2].default_value=.75; mr.inputs[3].default_value=.004; mr.inputs[4].default_value=.026; l.new(nz.outputs[0],mr.inputs[0]); l.new(mr.outputs[0],pv.inputs['Density']); o=n.new('ShaderNodeOutputMaterial'); l.new(pv.outputs[0],o.inputs['Volume']); v.data.materials.append(m)
# ---- camera
hd=tom.head_point(tom.d['mouth'] if len(tom.d['mouth'])==3 else tom.h('Head')); 
if A.cam=='wide': C0=Vector((.95,-2.45,.92)); view(C0,(-.30,1.6,.86),25,2.8,(Vector(hd)-C0).length)
else: h=Vector(hd); c=h+Vector((fw[0]*.80+.10,fw[1]*.80-.66,.05)); view(c,h+Vector((.05,.12,-.03)),46,5.,(h-c).length-.03)
# breath in the cold air
if A.cam=='close':
    fd=tom.R[tom.I['Head']]@np.array([0,-1.,.10]); fd=np.array(fd,float)/np.linalg.norm(fd); p=Vector(np.asarray(hd)+fd*.15); bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=32,ring_count=16,location=p); o=bpy.context.object; o.scale=(.075,.075,.15); o.rotation_euler=Vector(fd).to_track_quat('Z','Y').to_euler(); m,nt=mat('breath'); n=nt.nodes; l=nt.links; tc=n.new('ShaderNodeTexCoord'); ln=n.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; l.new(tc.outputs['Object'],ln.inputs[0]); a=n.new('ShaderNodeMapRange'); a.interpolation_type='SMOOTHERSTEP'; a.inputs[1].default_value=1; a.inputs[2].default_value=.1; l.new(ln.outputs['Value'],a.inputs[0]); z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=2.1; z.inputs['Detail'].default_value=5; z.inputs['Distortion'].default_value=1.1; l.new(tc.outputs['Object'],z.inputs[0]); b=n.new('ShaderNodeMapRange'); b.inputs[1].default_value=.42; b.inputs[2].default_value=.72; l.new(z.outputs[0],b.inputs[0]); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(a.outputs[0],mu.inputs[0]); l.new(b.outputs[0],mu.inputs[1]); m2=n.new('ShaderNodeMath'); m2.operation='MULTIPLY'; m2.inputs[1].default_value=27; l.new(mu.outputs[0],m2.inputs[0]); pv=n.new('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value=(1,1,1,1); pv.inputs['Anisotropy'].default_value=.0; l.new(m2.outputs[0],pv.inputs['Density']); q=n.new('ShaderNodeOutputMaterial'); l.new(pv.outputs[0],q.inputs['Volume']); o.data.materials.append(m)
r=S.render; r.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.samples=A.spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.transparent_max_bounces=24; c.max_bounces=5; c.diffuse_bounces=3; c.glossy_bounces=2; c.volume_bounces=0; c.sample_clamp_indirect=2; c.sample_clamp_direct=8; c.caustics_reflective=False; c.use_light_tree=True; c.volume_step_rate=2 if hasattr(c,'volume_step_rate') else 1
r.resolution_x=A.w; r.resolution_y=int(A.w/2.39)//2*2; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=1.15
r.filepath=os.path.abspath(f'{A.out}/{A.style}_{A.cam}.png'); T=time.time(); bpy.ops.render.render(write_still=True); print('render',round(time.time()-T),'s')
