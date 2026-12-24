"""Castle film: shared materials, people, fire, breath, snow."""
import os,sys,math,time,random
HERE_=os.path.dirname(os.path.abspath(__file__)); NY=next(p for p in(HERE_+'/../beforeac','/home/claude/nyc') if os.path.exists(p+'/kit.py')); sys.path.insert(0,NY); os.environ.setdefault('FOGD','[200,900,0]'); sys.path.insert(0,HERE_)
from moves import *
import kit
from kit import R as KR
pi=math.pi; PL=False; T00=time.time()
sys.path.append('/usr/local/lib/python3.13/dist-packages/bpy/5.3/python/lib/python3.13/site-packages')
for q_ in sys.path[:]:
    if os.path.isdir(q_+'/bpy/5.3/python/lib/python3.13/site-packages'): sys.path.append(q_+'/bpy/5.3/python/lib/python3.13/site-packages')
import openvdb,hairgen
def blocks(name,w,h,mort,rough=.9):
    m=pbr(name,brick=True,rough=rough,noise=.42,nscale=.9,bump=.03,bscale=9); nt=m.node_tree
    b=[n for n in nt.nodes if n.type=='TEX_BRICK'][0]; b.inputs['Brick Width'].default_value=w; b.inputs['Row Height'].default_value=h; b.inputs['Mortar Size'].default_value=mort; b.inputs['Mortar Smooth'].default_value=.6; b.inputs['Color1'].default_value=(1.2,1.15,1.08,1); b.inputs['Color2'].default_value=(.66,.66,.68,1); b.inputs['Mortar'].default_value=(.42,.41,.40,1)
    bp=[n for n in nt.nodes if n.type=='BUMP'][0]; q=nt.nodes.new('ShaderNodeBump'); q.invert=True; q.inputs['Distance'].default_value=.05; q.inputs['Strength'].default_value=.8; nt.links.new(b.outputs['Fac'],q.inputs['Height']); s=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; nt.links.new(bp.outputs[0],q.inputs['Normal']); nt.links.new(q.outputs[0],s.inputs['Normal']); M[name]=m
blocks('ash',.86,.40,.018); blocks('flag',.9,.9,.02)
M['straw']=pbr('straw',rough=.75,noise=.25,nscale=6,bump=.001,bscale=200); M['sack']=pbr('sack',rough=.95,noise=.25,nscale=4,bump=.006,bscale=140); M['beam']=pbr('beam',rough=.8,noise=.45,nscale=2.2,bump=.02,bscale=22); M['char']=pbr('char',rough=.95,noise=.6,nscale=14,bump=.02,bscale=40)
STN=(.30,.275,.245); BM=(.115,.070,.040)
rr=random.Random(5)
def rock(c,h,col,rz=0):
    from mathutils import noise as ns; V=[];F=[]; nu,nv=22,14; Q=Matrix.Rotation(rz,3,'Z')
    for j_ in range(nv+1):
        for i_ in range(nu):
            t=pi*j_/nv;p=2*pi*i_/nu; v=Vector((math.sin(t)*math.cos(p),math.sin(t)*math.sin(p),math.cos(t))); m_=max(abs(v.x),abs(v.y),abs(v.z)); v=v*(1/m_)*.62+v*.40; w=Vector((v.x*h[0],v.y*h[1],v.z*h[2])); w=Q@w+Vector(c); w+=ns.noise_vector(w*9)*.014+ns.noise_vector(w*30)*.004; V.append(tuple(w))
    for j_ in range(nv):
        for i_ in range(nu): F.append((j_*nu+i_,(j_+1)*nu+i_,(j_+1)*nu+(i_+1)%nu,j_*nu+(i_+1)%nu))
    bt('stone').add(V,F,col,True)
M['log']=pbr('log',rough=.95,noise=.55,nscale=16,bump=.03,bscale=34); nt=M['log'].node_tree; bs=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; ge=nt.nodes.new('ShaderNodeNewGeometry'); vo=nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=26; wn=nt.nodes.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value=14; nt.links.new(ge.outputs['Position'],wn.inputs[0]); va=nt.nodes.new('ShaderNodeVectorMath'); va.operation='MULTIPLY_ADD'; va.inputs[1].default_value=(.09,.09,.09); nt.links.new(wn.outputs['Color'],va.inputs[0]); nt.links.new(ge.outputs['Position'],va.inputs[2]); nt.links.new(va.outputs[0],vo.inputs[0]); cr=nt.nodes.new('ShaderNodeMapRange'); cr.inputs[1].default_value=.035; cr.inputs[2].default_value=.0; nt.links.new(vo.outputs['Distance'],cr.inputs[0]); ln=nt.nodes.new('ShaderNodeVectorMath'); ln.operation='DISTANCE'; ln.inputs[1].default_value=(.03,0,.2); nt.links.new(ge.outputs['Position'],ln.inputs[0]); nr_=nt.nodes.new('ShaderNodeMapRange'); nr_.inputs[1].default_value=.34; nr_.inputs[2].default_value=.05; nr_.inputs[4].default_value=2.4; nt.links.new(ln.outputs['Value'],nr_.inputs[0]); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; nt.links.new(cr.outputs[0],mu.inputs[0]); nt.links.new(nr_.outputs[0],mu.inputs[1]); bs.inputs['Emission Color'].default_value=(1,.17,.02,1); nt.links.new(mu.outputs[0],bs.inputs['Emission Strength'])
def log(a,l,z,rad,tilt,sd):
    q=random.Random(sd); d=Vector((math.cos(a),math.sin(a),tilt)).normalized(); Q=d.to_track_quat('Z','Y').to_matrix(); NU,NV=40,46; ph=[(k,q.uniform(0,6.28),q.uniform(.25,1)) for k in(1,2,3,5,9,14)]; V=[]
    for jn in range(NV+1):
        v=jn/NV; bend=.022*math.sin(v*3.1+sd); taper=1-.18*v
        for i_ in range(NU):
            u=2*pi*i_/NU; w=sum(g*math.sin(k*u+p+v*(2+k*.6)) for k,p,g in ph)*.030; ridge=.035*abs(math.sin(9*u+1.5*math.sin(v*7+u*2))); rad_=rad*taper*(1+w-ridge); V.append(tuple(Vector((0,0,z))+Q@Vector((rad_*math.cos(u)+bend,rad_*math.sin(u),(v-.5)*l+.02*math.sin(3*u+sd)*(jn in(0,NV))))))
    F=[(j_*NU+i_,j_*NU+(i_+1)%NU,(j_+1)*NU+(i_+1)%NU,(j_+1)*NU+i_) for j_ in range(NV) for i_ in range(NU)]; bt('log').add(V,F,(.030,.021,.016),True); bt('log').add(V,[tuple(reversed(range(NU))),tuple(range(NV*NU,NV*NU+NU))],(.10,.065,.040))
em,ee=emis('ember',(1,.20,.025),22); M['ember']=em
def straw(n,seed,f):
    r=np.random.default_rng(seed); p=np.array([f(r) for _ in range(n)]); a=r.uniform(0,pi,n); l=r.uniform(.05,.17,n); w=r.uniform(.0015,.0032,n); t=r.normal(0,.13,n); d=np.stack([np.cos(a),np.sin(a),t],1)*l[:,None]; s=np.stack([-np.sin(a),np.cos(a),0*a+.4],1)*w[:,None]; z=np.array([0,0,1.])*np.abs(d[:,2:3]); c=p+z; V=np.stack([c-d-s,c+d-s,c+d+s,c-d+s],1).reshape(-1,3).astype(np.float32); me=bpy.data.meshes.new('straw'); me.vertices.add(4*n); me.vertices.foreach_set('co',V.ravel()); me.loops.add(4*n); me.loops.foreach_set('vertex_index',np.arange(4*n,dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(n,dtype=np.int32)*4); me.update(calc_edges=True); C_=np.array([.36,.25,.10])*r.uniform(.5,1.35,(n,1))*r.uniform(.92,1.08,(n,3)); ca=me.color_attributes.new('tint','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.repeat(np.c_[C_,np.ones(n)],4,0).astype(np.float32).ravel()); me.materials.append(M['straw']); o=bpy.data.objects.new('straw',me); S.collection.objects.link(o)
def plainmat():
    m,nt=mat('plain'); n=nt.nodes; b=n.new('ShaderNodeBsdfPrincipled'); b.inputs[0].default_value=(.62,.61,.59,1); b.inputs['Roughness'].default_value=.42; b.inputs['Specular IOR Level'].default_value=.45; b.inputs['Subsurface Weight'].default_value=.06; b.inputs['Subsurface Radius'].default_value=(.02,.02,.02); o=n.new('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0],o.inputs[0]); return m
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
M['cloak']=pbr('cloak',rough=.97,noise=.22,nscale=9,bump=.0012,bscale=520,obj=True,spec=.12); nt=M['cloak'].node_tree; bs=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; bs.inputs['Sheen Weight'].default_value=.45; bs.inputs['Sheen Roughness'].default_value=.4
uvn=nt.nodes.new('ShaderNodeUVMap'); wa=nt.nodes.new('ShaderNodeTexWave'); wa.bands_direction='DIAGONAL'; wa.inputs['Scale'].default_value=230; wa.inputs['Distortion'].default_value=1.2; nt.links.new(uvn.outputs[0],wa.inputs[0]); bw=nt.nodes.new('ShaderNodeBump'); bw.inputs['Distance'].default_value=.0009; bw.inputs['Strength'].default_value=.6; nt.links.new(wa.outputs[1],bw.inputs['Height']); ob=[n for n in nt.nodes if n.type=='BUMP' and n!=bw][0]; nt.links.new(ob.outputs[0],bw.inputs['Normal']); nt.links.new(bw.outputs[0],bs.inputs['Normal'])
# ================= fire that burns frame by frame
ENE=np.load(HERE_+'/fire/energy.npy'); ENE=ENE/ENE[:150].mean()
class Fire:
    """one hearth fire: volume + two lights, at (x,y,z), scale s"""
    def __init__(s,loc=(0,0,0),sc=1.,e=62,k=37,name='F'):
        s.loc,s.sc,s.e,s.name=loc,sc,e,name; s.v=bpy.data.volumes.new(name); s.o=bpy.data.objects.new(name,s.v); S.collection.objects.link(s.o); s.o.location=loc; s.o.scale=(sc,)*3
        m,nt=mat('fvol'+name); n=nt.nodes;l=nt.links; at=n.new('ShaderNodeAttribute'); at.attribute_name='fuel'; rp=n.new('ShaderNodeValToRGB'); e_=rp.color_ramp.elements; e_[0].position=0; e_[0].color=(1,.13,.012,1); e_[1].position=1; e_[1].color=(1,.50,.17,1); q=e_.new(.35); q.color=(1,.29,.05,1); l.new(at.outputs['Fac'],rp.inputs[0]); sm=n.new('ShaderNodeMapRange'); sm.interpolation_type='SMOOTHSTEP'; sm.inputs[1].default_value=.01; sm.inputs[2].default_value=.75; sm.inputs[4].default_value=k/sc; s.k=sm.inputs[4]; s.k0=k/sc; l.new(at.outputs['Fac'],sm.inputs[0]); em_=n.new('ShaderNodeEmission'); l.new(rp.outputs[0],em_.inputs[0]); l.new(sm.outputs[0],em_.inputs[1]); o=n.new('ShaderNodeOutputMaterial'); l.new(em_.outputs[0],o.inputs['Volume']); s.v.materials.append(m)
        L=Vector(loc); s.l=[light('POINT',L+Vector((0,0,.55*sc)),(0,0,0),e,(1,.50,.20),.16*sc,name+'1'),light('POINT',L+Vector((0,0,1.*sc)),(0,0,0),e*.23,(1,.44,.16),.25*sc,name+'2')]
    def frame(s,f,mul=1.):
        f=int(f); f=f if f<220 else 219; p=f'/tmp/fire_{f:03d}.vdb'
        if not os.path.exists(p):
            y=np.load(f'{HERE_}/fire/{f:03d}.npz')['y'].astype(np.float32)*(1.25/255); y=np.ascontiguousarray(y.transpose(2,1,0)); g=openvdb.FloatGrid(); g.copyFromArray(y); g.name='fuel'; X_=openvdb.createLinearTransform(.0112); X_.postTranslate((-112*.0056,-112*.0056,.10)); g.transform=X_; openvdb.write(p,grids=[g])
        s.v.filepath=p; s.v.grids.load() if hasattr(s.v.grids,'load') else None; q=float(ENE[f])**.6*mul; q*=1+.06*math.sin(f*1.7)+.05*math.sin(f*.83+1); s.k.default_value=s.k0*min(1.2,mul); 
        s.l[0].data.energy=s.e*q; s.l[1].data.energy=s.e*.23*q; s.l[0].location=Vector(s.loc)+Vector((.03*math.sin(f*.9),.03*math.sin(f*1.13+2),.55+.04*math.sin(f*.7)))*s.sc; return q
def hearth():
    for i in range(15): a=2*pi*i/15; rock((.86*math.cos(a),.86*math.sin(a),.06),(.17,.185*rr.uniform(.9,1.05),.095*rr.uniform(.85,1.2)),jit((.085,.075,.066),.25),rz=a)
    ball('char',(0,0,-.02),.78,(.07,.065,.06),s=(1,1,.17),u=40,v=16)
    for q in((.35,.92,.17,.060,.05,1),(1.55,.80,.20,.055,-.10,2),(2.55,.86,.26,.058,.16,3),(.95,.62,.33,.045,-.22,4),(-.35,.55,.15,.04,.1,5)): log(*q)
    for i in range(420): a=rr.uniform(0,6.28);q=.50*rr.random()**.6; box('ember',(q*math.cos(a),q*math.sin(a),.125-.12*(q/.6)**2+rr.uniform(0,.03)),(rr.uniform(.008,.030),)*3,(1,1,1),rot=Euler((rr.random()*3,rr.random()*3,rr.random()*3)).to_matrix())
# ================= cloaks: simulated once in a base pose, then skinned to the body
CNA,CNR=110,42
def cloakF(): return np.array([(j*CNA+i,j*CNA+(i+1)%CNA,(j+1)*CNA+(i+1)%CNA,(j+1)*CNA+i) for j in range(CNR) for i in range(CNA)])
def simcloak(a,path,fwd,rad=.70,R0=.086,frames=70,floor=True,lift=.012,slope=.62):
    V=[];F=[]
    for n,p in a.parts.items():
        if n=='body' or 'suit' in n or n.startswith('shoes'): me=p[0].data; o=len(V); V+=[tuple(v.co) for v in me.vertices]; F+=[tuple(o+i for i in f.vertices) for f in me.polygons]
    if a.skirt: me=a.skirt.data; o=len(V); V+=[tuple(v.co) for v in me.vertices]; F+=[tuple(o+i for i in f.vertices) for f in me.polygons]
    me=bpy.data.meshes.new('col'); me.from_pydata(V,[],F); co=bpy.data.objects.new('col',me); S.collection.objects.link(co); co.modifiers.new('c','COLLISION'); co.collision.thickness_outer=.012; co.collision.cloth_friction=25
    k=a.k; fw=np.asarray(fwd,float); up=np.array([0,0,1.]); sd=np.cross(up,fw); c=a.Pw[a.I['Neck']]+up*lift*k-fw*.010; VV=[]
    for j in range(CNR+1):
        for i in range(CNA): u=2*pi*i/CNA; r_=(R0+(rad-R0)*j/CNR)*k; p=c+(fw*math.cos(u)+sd*math.sin(u)*1.1)*r_; VV.append(tuple(p+up*(.02*math.sin(5*u)*j/CNR-slope*min(float((p-c)@fw),.10*k))))
    cm=bpy.data.meshes.new('ck'); cm.from_pydata(VV,[],[tuple(int(q) for q in f) for f in cloakF()]); ck=bpy.data.objects.new('ck',cm); S.collection.objects.link(ck); vg=ck.vertex_groups.new(name='pin'); vg.add(list(range(CNA)),1,'REPLACE'); vg.add(list(range(CNA,2*CNA)),.4,'REPLACE')
    q=ck.modifiers.new('cl','CLOTH'); s=q.settings; s.quality=6; s.mass=.45; s.tension_stiffness=s.compression_stiffness=25; s.shear_stiffness=8; s.bending_stiffness=1.2; s.air_damping=1.5; s.vertex_group_mass='pin'; s.pin_stiffness=6; q.collision_settings.distance_min=.008; q.collision_settings.collision_quality=2; q.collision_settings.use_self_collision=True; q.collision_settings.self_distance_min=.006; q.point_cache.frame_start=1; q.point_cache.frame_end=frames; S.frame_end=frames
    for o_ in S.collection.objects:
        if o_ not in(ck,co): o_.hide_viewport=True
    for f in range(1,frames+1): S.frame_set(f)
    me=ck.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); X=np.array([tuple(v.co) for v in me.vertices],np.float32); np.savez_compressed(path,v=X,R=a.R,P=a.Pw); bpy.data.objects.remove(ck); bpy.data.objects.remove(co); print('cloak',path,round(time.time()-T00),flush=True)
    for o_ in S.collection.objects: o_.hide_viewport=False
    S.frame_set(1)
class Cloak:
    def __init__(s,a,path,col,mk='cloak',thick=.007):
        from scipy.spatial import cKDTree
        d=np.load(path); s.a=a; s.X=d['v'].astype(float); s.R0,s.P0=d['R'].astype(float),d['P'].astype(float); W=[];P=[]
        nb=len(a.bones)
        for n,p in a.parts.items():
            if n=='body' or 'suit' in n:
                o,v,wi,w,ms=p; t=s.P0-np.einsum('bij,bj->bi',s.R0,a.H); r=np.einsum('vk,vkij->vij',w,s.R0[wi]); P.append(np.einsum('vij,vj->vi',r,v)+np.einsum('vk,vkj->vj',w,t[wi])); D=np.zeros((len(v),nb)); np.add.at(D,(np.arange(len(v))[:,None],wi),w); W.append(D)
        P=np.concatenate(P);W=np.concatenate(W); dd,ii=cKDTree(P).query(s.X,k=12); ww=1/(dd+.01)**2; ww/=ww.sum(1,keepdims=True); G=(W[ii]*ww[...,None]).sum(1).reshape(CNR+1,CNA,nb)
        for i,b in enumerate(a.bones):   # the head and the hands never drag the wool
            if 'Head' in b or 'Neck1' in b: G[...,a.I['Spine1']]+=G[...,i]; G[...,i]=0
        for _ in range(14): G=(G+np.roll(G,1,1)+np.roll(G,-1,1))/3; G[1:-1]=(G[:-2]+G[1:-1]*2+G[2:])/4
        s.W=(G/G.sum(-1,keepdims=True)).reshape(-1,nb); f=cloakF(); s.o=bmesh('cloak',s.X,np.full(len(f),4),f.ravel(),np.array([(q%CNA/CNA*5,q//CNA/CNR) for q in f.ravel()]),M[mk],2); m=s.o.modifiers.new('t','SOLIDIFY'); m.thickness=thick; ca=s.o.data.color_attributes.new('tint','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.ones(len(s.X)*4,np.float32)); s.o.color=(*col,1)
    def update(s,wind=None):
        a=s.a; Q=np.einsum('bij,bkj->bik',a.R.astype(float),s.R0); t=a.Pw-np.einsum('bij,bj->bi',Q,s.P0); X=np.einsum('vb,bij,vj->vi',s.W,Q,s.X)+s.W@t
        if wind is not None: X=X+wind(X)
        s.now=X; s.o.data.vertices.foreach_set('co',X.astype(np.float32).ravel()); s.o.data.update()
# ================= hair
def hairmat(nm,mel,red,tint=(1,1,1)):
    m,nt=mat(nm); b=nt.nodes.new('ShaderNodeBsdfHairPrincipled'); b.model='CHIANG'; b.parametrization='MELANIN'; b.inputs['Melanin'].default_value=mel; b.inputs['Melanin Redness'].default_value=red; b.inputs['Roughness'].default_value=.34; b.inputs['Radial Roughness'].default_value=.45; b.inputs['Random Color'].default_value=.35; b.inputs['Random Roughness'].default_value=.2; o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0],o.inputs[0]); return m
class Hair:
    def __init__(s,a,X,r0,r1,mt):
        s.a,s.X=a,X; n,m_=X.shape[:2]; c=bpy.data.hair_curves.new('hair'); c.add_curves([m_]*n); s.c=c; ra=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(np.linspace(r0,r1,m_),n).astype(np.float32)); c.materials.append(mt); s.o=bpy.data.objects.new('hair',c); S.collection.objects.link(s.o); s.o.rotation_mode='QUATERNION'; c.attributes['position'].data.foreach_set('vector',X.astype(np.float32).ravel())
    def update(s): a=s.a; h=a.I['Head']; RH=a.R[h].astype(float); t=a.Pw[h]-RH@a.H[h]; s.o.matrix_world=Matrix.Translation(Vector(t))@Matrix(RH.tolist()).to_4x4()
def tunicize(a): a.d={k:a.d[k] for k in a.d.files}; a.d['dress']=np.array((.1,.1,.1)); a.mkskirt(); a.apron.hide_render=True; f0=a.doskirt; a.doskirt=lambda:_short(a,f0)
def _short(a,f0):
    f0(); n=len(a.skirt.data.vertices); v=np.empty(n*3,np.float32); a.skirt.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); t=v[:a.na,2].mean(); v[:,2]=t-(t-v[:,2])*.70; a.skirt.data.vertices.foreach_set('co',v.ravel()); a.skirt.data.update()
class Fur:
    """a fur collar growing out of the first rows of a cloak"""
    def __init__(s,ck,mt,n=26000,rows=6,L=.034,seed=4,seg=5):
        g=np.random.default_rng(seed); i=g.integers(0,CNA,n); j=g.uniform(0,rows,n)**1.0; jj=j.astype(int); s.v0=jj*CNA+i; s.v1=(jj+1)*CNA+i; s.f=(j-jj)[:,None]; P=ck.X[s.v0]*(1-s.f)+ck.X[s.v1]*s.f; c=ck.X[:CNA].mean(0)-np.array([0,0,.05]); no=hairgen.nrm(P-c); d=hairgen.nrm(no+g.normal(0,.42,(n,3))+np.array([0,0,.12])); X=np.zeros((n,seg+1,3)); q=g.normal(0,.006,(n,3))-no*.004; l=L*g.uniform(.6,1.15,n)/seg; X[:,0]=q
        for k in range(1,seg+1): d=hairgen.nrm(d+np.array([0,0,-.16])+g.normal(0,.10,(n,3))); q=q+d*l[:,None]; X[:,k]=q
        s.X=X; s.ck=ck; s.c=bpy.data.hair_curves.new('fur'); s.c.add_curves([seg+1]*n); ra=s.c.attributes.get('radius') or s.c.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(np.linspace(.00022,.00005,seg+1),n).astype(np.float32)); s.c.materials.append(mt); s.o=bpy.data.objects.new('fur',s.c); S.collection.objects.link(s.o)
    def update(s): P=s.ck.now[s.v0]*(1-s.f)+s.ck.now[s.v1]*s.f; s.c.attributes['position'].data.foreach_set('vector',(P[:,None]+s.X).astype(np.float32).ravel()); s.c.update_tag()
class Person:
    """a cast member with grown hair, wool clothes and a cloak"""
    def __init__(s,name,sub=1,cap=None,col=None,cloak=None,hair=(.70,.55),tunic=None,LEN=.078,nh=42000,beard=False,mk='cloak'):
        s.a=a=Actor(name,sub); s.things=[]; s.ck=None
        if tunic is not None:
            tunicize(a); a.objs.remove(a.apron); a.skirt.data.materials[0]=woolmat(tunic)
        dress(a.objs); s.col=col
        for q in list(a.parts):
            if cap and q!='body' and (q==cap or q.startswith('eyebrow') or q=='mous'): a.parts[q][0].hide_render=True
        if cap:
            hm=hairmat('hr'+name,*hair); X,_=hairgen.grow(name,cap,n=nh,LEN=LEN); s.things+=[Hair(a,X,.00011,.00003,hm),Hair(a,hairgen.brows(name),.00010,.00003,hm)]
            if beard: s.things.append(Hair(a,hairgen.beard(name),.00011,.00004,hm))
        if cloak: s.ck=Cloak(a,cloak,col,mk)
        for o in a.objs+[a.parts[q][0] for q in a.parts]:
            if o.hide_render: o['hid']=1
    def sync(s,wind=None): [h.update() for h in s.things]; s.ck and s.ck.update(wind)
_wm={}
def woolmat(c):
    if c not in _wm: m=pbr('wool%d'%len(_wm),rough=.97,noise=.25,nscale=9,bump=.0012,bscale=420,spec=.12); wool(m,c); _wm[c]=m
    return _wm[c]
# ================= breath, haze, snow
class Breath:
    def __init__(s,n=3):
        s.p=[]
        for i in range(n):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=32,ring_count=16); o=bpy.context.object; o.rotation_mode='QUATERNION'; m,nt=mat('breath%d'%i); nn=nt.nodes; l=nt.links; tc=nn.new('ShaderNodeTexCoord'); ln=nn.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; l.new(tc.outputs['Object'],ln.inputs[0]); a=nn.new('ShaderNodeMapRange'); a.interpolation_type='SMOOTHERSTEP'; a.inputs[1].default_value=1; a.inputs[2].default_value=.1; l.new(ln.outputs['Value'],a.inputs[0]); mp=nn.new('ShaderNodeMapping'); l.new(tc.outputs['Object'],mp.inputs[0]); z=nn.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=2.1; z.inputs['Detail'].default_value=5; z.inputs['Distortion'].default_value=1.1; l.new(mp.outputs[0],z.inputs[0]); b=nn.new('ShaderNodeMapRange'); b.inputs[1].default_value=.42; b.inputs[2].default_value=.72; l.new(z.outputs[0],b.inputs[0]); mu=nn.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(a.outputs[0],mu.inputs[0]); l.new(b.outputs[0],mu.inputs[1]); m2=nn.new('ShaderNodeMath'); m2.operation='MULTIPLY'; l.new(mu.outputs[0],m2.inputs[0]); pv=nn.new('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value=(1,1,1,1); l.new(m2.outputs[0],pv.inputs['Density']); q=nn.new('ShaderNodeOutputMaterial'); l.new(pv.outputs[0],q.inputs['Volume']); o.data.materials.append(m); s.p.append((o,m2.inputs[1],mp.inputs['Location']))
    def update(s,t,a,per=2.7,ph=0.,amp=1.,sc=1.):
        """a puff leaves the mouth every per seconds and thins out"""
        mo=a.head_point(a.d['mouth']); fd=a.R[a.I['Head']].astype(float)@np.array([0,-1.,-.02]); fd/=np.linalg.norm(fd); n=len(s.p)
        for i,(o,den,loc) in enumerate(s.p):
            c=math.floor((t+ph)/per-i/1.); j=(math.floor((t+ph)/per)-i)%n; k0=math.floor((t+ph)/per)-((math.floor((t+ph)/per)-i)%n); age=(t+ph)-k0*per; out=ease(min(1,age/1.0)); d=(.03+.13*out+.05*age)*sc; w=(.018+.062*out+.022*age)*sc; o.location=Vector(mo+fd*d+np.array([0,0,.022*age+.010*age*age])); o.scale=(w,w,w*(1.9-.35*min(age,2))); o.rotation_quaternion=Vector(fd).to_track_quat('Z','Y'); den.default_value=amp*34*min(1,age/.25)*math.exp(-max(0,age-.8)*1.35); loc.default_value=(k0*3.1,k0*1.7,-age*.55); o.hide_render=age>5 or den.default_value<.4
def haze(loc,sc,lo=.004,hi=.026,col=(.86,.90,1),scale=.9):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); v=bpy.context.object; v.scale=sc; m,nt=mat('haze'); n=nt.nodes; l=nt.links; pv=n.new('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value=(*col,1); pv.inputs['Anisotropy'].default_value=.35; tc=n.new('ShaderNodeNewGeometry'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.45); nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nz.inputs['Detail'].default_value=4; nz.inputs['Distortion'].default_value=.8; l.new(tc.outputs[0],mp.inputs[0]); l.new(mp.outputs[0],nz.inputs[0]); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.35; mr.inputs[2].default_value=.75; mr.inputs[3].default_value=lo; mr.inputs[4].default_value=hi; l.new(nz.outputs[0],mr.inputs[0]); l.new(mr.outputs[0],pv.inputs['Density']); o=n.new('ShaderNodeOutputMaterial'); l.new(pv.outputs[0],o.inputs['Volume']); v.data.materials.append(m); v.visible_shadow=True; return mp.inputs['Location']
_sm=[None]
def flakemat():
    if _sm[0] is None:
        m,nt=mat('flake'); b=nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs[0].default_value=(.85,.9,1,1); b.inputs['Roughness'].default_value=.6; e=nt.nodes.new('ShaderNodeOutputMaterial'); b.inputs['Emission Color'].default_value=(.6,.75,1,1); b.inputs['Emission Strength'].default_value=.035; nt.links.new(b.outputs[0],e.inputs[0]); _sm[0]=m
    return _sm[0]
class Snow:
    """n flakes inside a box, blown by wind w, wrapped, stretched along their motion"""
    def __init__(s,n,lo,hi,w,r=(.004,.012),seed=1,shutter=.5,near=0.):
        s.near=near
        g=np.random.default_rng(seed); s.lo,s.sz=np.array(lo,float),np.array(hi,float)-np.array(lo,float); s.p=g.random((n,3))*s.sz; s.w=np.array(w,float)*g.uniform(.75,1.25,(n,1)); s.ph=g.uniform(0,6.28,(n,3)); s.r=g.uniform(*r,n); s.sh=shutter/24; g_=(1+5**.5)/2; ic=np.array([(-1,g_,0),(1,g_,0),(-1,-g_,0),(1,-g_,0),(0,-1,g_),(0,1,g_),(0,-1,-g_),(0,1,-g_),(g_,0,-1),(g_,0,1),(-g_,0,-1),(-g_,0,1)])/math.hypot(1,g_); s.ic=ic; F=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]); f=(F[None]+np.arange(n)[:,None,None]*12).reshape(-1,3); me=bpy.data.meshes.new('snow'); me.from_pydata(np.zeros((12*n,3)).tolist(),[],f.tolist()); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool)); me.materials.append(flakemat()); s.me=me; s.o=bpy.data.objects.new('snow',me); S.collection.objects.link(s.o); s.o.visible_shadow=False
    def update(s,t,gust=None):
        sw=np.stack([np.sin(t*1.9+s.ph[:,0]),np.cos(t*1.6+s.ph[:,1]),.4*np.sin(t*2.3+s.ph[:,2])],1); x=(s.p+s.w*t+.12*sw)%s.sz+s.lo; v=s.w+.2*sw; L=np.linalg.norm(v,axis=1,keepdims=True); d=v/L; e1=np.cross(d,[0,0,1.]); e1/=np.linalg.norm(e1,axis=1,keepdims=True)+1e-9; e2=np.cross(d,e1); far=np.clip((np.linalg.norm(x-np.array(cam.location),axis=1)-s.near)/(s.near*2+1e-6),0,1) if s.near else 1.; R_=s.r*far; st=(R_[:,None]+L*s.sh*.5*np.reshape(far,(-1,1)) if s.near else R_[:,None]+L*s.sh*.5); V=x[:,None]+s.ic[None,:,0:1]*(e1*R_[:,None])[:,None]+s.ic[None,:,1:2]*(e2*R_[:,None])[:,None]+s.ic[None,:,2:3]*(d*st)[:,None]; s.me.vertices.foreach_set('co',V.astype(np.float32).ravel()); s.me.update()
def shiver(t,a=1.): return a*(math.sin(t*41)*.5+math.sin(t*53+1)*.5)*max(0,math.sin(t*1.9+.4))**2
# ================= hands that close round a pole
class Grip:
    def __init__(s,a,name):
        g=np.load(NY+'/hum/'+name+'_grip.npz'); s.a=a; p=list(a.parts['body']); p[1]=g['v'].astype(np.asarray(p[1]).dtype); a.parts['body']=tuple(p) if isinstance(a.parts['body'],tuple) else p
        s.d={sd:(g[q+'c'].astype(float),g[q+'a'].astype(float)/np.linalg.norm(g[q+'a']),a.h(sd+'Hand')) for sd,q in(('Left','L'),('Right','R'))}; s.sg={}
    def hold(s,G,root,sd,pt,ax,pole):
        """close the hand of side sd round the axis ax at pt (local space)"""
        c,ar,wr=s.d[sd]; a=s.a; ax=np.asarray(ax,float)/np.linalg.norm(ax); limb=sd[0]+'A'; pt=np.asarray(pt,float); W=pt.copy(); R=None
        for it in range(7):
            a.ik(G,root,limb,W,pole); Fq=G[sd+'ForeArm']; v=Fq@ar
            if sd not in s.sg: s.sg[sd]=1. if v@ax>0 else -1.
            t=ax*s.sg[sd]; cr=np.cross(v,t); n=np.linalg.norm(cr); Q=rv(cr/n,math.atan2(n,v@t))@Fq if n>1e-6 else Fq
            R=Q; W=.5*W+.5*(pt-R@(c-wr))
        _,w=a.ik(G,root,limb,pt-R@(c-wr),pole); a.hand(G,sd[0],R); s.err=np.linalg.norm(w-(pt-R@(c-wr))); return math.degrees(math.acos(max(-1,min(1,(np.trace(R@G[sd+'ForeArm'].T)-1)/2))))

# ================= a fir with drooping, ragged, snow-loaded branches
def fir(x,y,z,h,q,snow=(.62,.71,.82),dark=(.018,.030,.026),mk='snk'):
    cyl('wood',(x,y,z-.3),(x,y,z+h*.3),h*.022,(.05,.035,.025),seg=7); nt_=8; m=22
    for k in range(nt_):
        u=k/(nt_-1); zt=z+h*(.26+.74*(u*.90+.10)); r_=h*.205*(1-u)**.85+h*.018; dz=h*.17*(1-.45*u); ph=q.uniform(0,6.28); P=[(x,y,zt)]; P2=[(x,y,zt+.012*h)]
        for i in range(m): a=ph+2*pi*i/m; rr_=r_*(1. if i%2 else .60)*q.uniform(.82,1.14); P.append((x+rr_*math.cos(a),y+rr_*math.sin(a),zt-dz*(1. if i%2 else .72)*q.uniform(.9,1.1))); s_=.70*q.uniform(.72,1.05); P2.append((x+rr_*s_*math.cos(a),y+rr_*s_*math.sin(a),zt-dz*s_*.92+.012*h))
        F=[(0,1+i,1+(i+1)%m) for i in range(m)]; bt('needle').add([Vector(p) for p in P],F,jit(dark,.25)); bt(mk).add([Vector(p) for p in P2],F,snow,True)
M['needle']=pbr('needle',rough=.95,noise=.4,nscale=5,bump=.02,bscale=30,spec=.1)
