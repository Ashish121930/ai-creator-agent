# ================= things for the long film: heat vision, smoke, people lying down, a dog, curtains
_thm={}
class Thermal:
    """swap every material for a heat camera look and back"""
    def __init__(s,nhot=16):
        s.on_=False; s.sv=[]; s.hot=[]
        def mk(name,body):
            m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); n=nt.nodes; l=nt.links
            def M_(op,a,b=None,clamp=False):
                k=n.new('ShaderNodeMath'); k.operation=op; k.use_clamp=clamp
                for i,v in enumerate((a,b)):
                    if v is None: continue
                    if isinstance(v,(int,float)): k.inputs[i].default_value=v
                    else: l.new(v,k.inputs[i])
                return k.outputs[0]
            lw=n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; fc=M_('SUBTRACT',1.,lw.outputs['Facing']); at=n.new('ShaderNodeAttribute'); at.attribute_type='OBJECT'; at.attribute_name='heat'; g=n.new('ShaderNodeNewGeometry'); nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=7; nz.inputs['Detail'].default_value=3; l.new(g.outputs[0],nz.inputs[0])
            if body: t=M_('MULTIPLY',at.outputs['Fac'],M_('ADD',M_('MULTIPLY',fc,.42),M_('ADD',.50,M_('MULTIPLY',nz.outputs[0],.16))))
            else:
                ao=n.new('ShaderNodeAmbientOcclusion'); ao.samples=6; ao.inputs['Distance'].default_value=.9; t=M_('MULTIPLY',M_('ADD',.09,M_('MULTIPLY',fc,.20)),M_('ADD',.25,M_('MULTIPLY',ao.outputs['AO'],.75))); t=M_('ADD',t,at.outputs['Fac'])
                for i in range(nhot):
                    c=n.new('ShaderNodeCombineXYZ'); d=n.new('ShaderNodeVectorMath'); d.operation='DISTANCE'; l.new(g.outputs[0],d.inputs[0]); l.new(c.outputs[0],d.inputs[1]); a=M_('MULTIPLY',d.outputs['Value'],1.); r_=a.node; e=M_('MULTIPLY',M_('EXPONENT',M_('MULTIPLY',M_('MULTIPLY',a,a),-1.)),0.); s.hot.append((c,r_.inputs[1],e.node.inputs[1])); t=M_('ADD',t,e)
            rp=n.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=0; e[0].color=(.001,.003,.020,1); e[1].position=1; e[1].color=(1,.86,.45,1)
            for p,c in((.14,(.004,.012,.085)),(.30,(.035,.018,.30)),(.46,(.30,.012,.26)),(.62,(.85,.07,.05)),(.78,(1,.27,.015)),(.90,(1,.55,.06))): q=e.new(p); q.color=(*c,1)
            l.new(M_('MULTIPLY',t,1.,True),rp.inputs[0]); em=n.new('ShaderNodeEmission'); l.new(rp.outputs[0],em.inputs[0]); o=n.new('ShaderNodeOutputMaterial'); l.new(em.outputs[0],o.inputs[0]); return m
        s.env=mk('th_env',False); s.body=mk('th_body',True)
    def on(s,keep=()):
        """objects with a 'body' property use the body look; volumes, hair and lights go away"""
        if s.on_: return
        s.on_=True; s.sv=[]; s.vt=(S.view_settings.view_transform,S.view_settings.look,S.view_settings.exposure)
        for o in list(S.collection.objects):
            if o in keep: continue
            if o.type in('CURVES','VOLUME','LIGHT') or (o.type=='MESH' and o.data.materials and o.data.materials[0] and any(q.type=='OUTPUT_MATERIAL' and q.inputs['Volume'].links for q in o.data.materials[0].node_tree.nodes)):
                s.sv.append((o,None,o.hide_render)); o.hide_render=True; continue
            if o.type!='MESH' or not o.material_slots: continue
            s.sv.append((o,[(k.link,k.material) for k in o.material_slots],o.hide_render))
            if 'heat' not in o: o['heat']=0.
            for k in o.material_slots: k.link='OBJECT'; k.material=s.body if o.get('body') else s.env
        S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.view_settings.exposure=0
    def off(s):
        if not s.on_: return
        s.on_=False
        for o,m,h in s.sv:
            o.hide_render=h
            if m is not None:
                for k,(li,ma) in zip(o.material_slots,m): k.material=ma if li=='OBJECT' else None; k.link=li
        S.view_settings.view_transform,S.view_settings.look,S.view_settings.exposure=s.vt
    def heat(s,obs,v):
        for o in obs: o['heat']=float(v); o.update_tag()
    def spots(s,L):
        """L: (x,y,z,radius,amp)"""
        for i,(c,r_,a) in enumerate(s.hot):
            if i<len(L): x,y,z,r,am=L[i]; c.inputs[0].default_value=x; c.inputs[1].default_value=y; c.inputs[2].default_value=z; r_.default_value=1/r; a.default_value=am
            else: a.default_value=0
class Vol:
    """a box of rising smoke (scatter) or heat (glow); shape narrows from r0 at the foot to r1 at the top (box units)"""
    def __init__(s,loc,sc,name,r0=.2,r1=.45,glow=None,scale=2.2,col=(.62,.60,.58),lean=(0,0)):
        bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=sc; o.name=name; s.o=o; m,nt=mat(name); n=nt.nodes; l=nt.links
        def M_(op,a,b=None):
            k=n.new('ShaderNodeMath'); k.operation=op
            for i,v in enumerate((a,b)):
                if v is None: continue
                if isinstance(v,(int,float)): k.inputs[i].default_value=v
                else: l.new(v,k.inputs[i])
            return k.outputs[0]
        tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'],sp.inputs[0]); h=M_('ADD',sp.outputs[2],.5); g=n.new('ShaderNodeNewGeometry'); mp=n.new('ShaderNodeMapping'); l.new(g.outputs[0],mp.inputs[0]); mp.inputs['Scale'].default_value=(1,1,.42); nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nz.inputs['Detail'].default_value=5; nz.inputs['Distortion'].default_value=1.4; l.new(mp.outputs[0],nz.inputs[0]); s.loc=mp.inputs['Location']
        wb=M_('MULTIPLY',M_('SUBTRACT',nz.outputs[0],.5),.22); dx=M_('SUBTRACT',M_('ADD',sp.outputs[0],wb),M_('MULTIPLY',h,lean[0])); dy=M_('SUBTRACT',M_('ADD',sp.outputs[1],wb),M_('MULTIPLY',h,lean[1])); r=M_('SQRT',M_('ADD',M_('MULTIPLY',dx,dx),M_('MULTIPLY',dy,dy))); R_=M_('ADD',r0,M_('MULTIPLY',h,r1-r0)); a=n.new('ShaderNodeMapRange'); a.interpolation_type='SMOOTHERSTEP'; l.new(M_('DIVIDE',r,R_),a.inputs[0]); a.inputs[1].default_value=1; a.inputs[2].default_value=.1
        b=n.new('ShaderNodeMapRange'); b.interpolation_type='SMOOTHSTEP'; b.inputs[1].default_value=.40; b.inputs[2].default_value=.70; l.new(nz.outputs[0],b.inputs[0]); e0=n.new('ShaderNodeMapRange'); e0.interpolation_type='SMOOTHSTEP'; e0.inputs[1].default_value=.0; e0.inputs[2].default_value=.10; l.new(h,e0.inputs[0]); e1=n.new('ShaderNodeMapRange'); e1.interpolation_type='SMOOTHSTEP'; l.new(h,e1.inputs[0]); e1.inputs[1].default_value=1.; e1.inputs[2].default_value=.8; s.top=e1
        d=M_('MULTIPLY',M_('MULTIPLY',a.outputs[0],b.outputs[0]),M_('MULTIPLY',e0.outputs[0],e1.outputs[0])); q=M_('MULTIPLY',d,1.); s.den=q.node.inputs[1]; ou=n.new('ShaderNodeOutputMaterial')
        if glow: v=n.new('ShaderNodeEmission'); v.inputs[0].default_value=(*glow,1); l.new(q,v.inputs[1])
        else: v=n.new('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value=(*col,1); v.inputs['Anisotropy'].default_value=.2; l.new(q,v.inputs['Density'])
        l.new(v.outputs[0],ou.inputs['Volume']); o.data.materials.append(m)
    def set(s,t,den,sp=.9): s.loc.default_value=(0,0,-t*sp*.42); s.den.default_value=den; s.o.hide_render=den<1e-4
    def grow(s,u): s.top.inputs[1].default_value=max(.02,u*1.05); s.top.inputs[2].default_value=max(0,u*1.05-.22)
def lie(a,loc,rz,t=0,side=0.,lift=.10,up=.16,arms=1,mor={},lk=(0,0),gz=(0,0)):
    """on the back, head towards +y (turned by rz), face up; side rolls the body"""
    k=a.k; B0=Rx(-pi/2); B=Ry(side)@B0; G={b:B.copy() for b in a.bones}; br=.010*math.sin(2*pi*t/4.2); G['Spine1']=Ry(side)@Rx(-pi/2+up*.4+br); G['Spine']=Ry(side)@Rx(-pi/2+up*.2)
    for b in a.bones:
        if b.startswith(('LeftSh','RightSh')): G[b]=G['Spine1'].copy()
        if b.startswith(('Neck','Head')): G[b]=Ry(side)@Rx(-pi/2+up)
    root=np.array([0,0,lift]); P=a.fk(G,root); ch=P[a.I['Spine1']]
    for sd,l,s_ in(('Left','LA',1),('Right','RA',-1)): a.ik(G,root,l,ch+Ry(side)@np.array([s_*.03*k,-.10*k,.115*k]),Ry(side)@np.array([s_*1.,-.4,-.35])); a.hand(G,l[0],G[sd+'ForeArm'])
    look(G,*lk); a.zfloor=-9; a.apply(G,root,loc,rz,mor,gz); return P
def cover(V,x0,x1,y0,y1,base,nx=70,ny=90,th=.03,seed=1,edge=.35,bl=2.2,am=.012,top=None,dil=5):
    """a blanket that lies on whatever is under it (V: vertices), local frame"""
    import cv2
    H=np.full((ny+1,nx+1),base,np.float32); i=((V[:,0]-x0)/(x1-x0)*nx).round().astype(int); j=((V[:,1]-y0)/(y1-y0)*ny).round().astype(int); ok=(i>=0)&(i<=nx)&(j>=0)&(j<=ny); np.maximum.at(H,(j[ok],i[ok]),V[ok,2])
    H=cv2.dilate(H,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(dil,dil)) if dil>5 else np.ones((5,5))); H=cv2.GaussianBlur(H,(0,0),bl); H=np.maximum(H,cv2.GaussianBlur(H,(0,0),bl*2.2)); g=np.random.default_rng(seed); X,Y=np.meshgrid(np.linspace(x0,x1,nx+1),np.linspace(y0,y1,ny+1)); q=cv2.GaussianBlur(g.normal(size=H.shape).astype(np.float32),(0,0),3.2); q/=q.std(); w=.006*np.sin(26*X+9*Y+3*np.sin(5*Y))+am*.7*q; ex=np.minimum((X-x0),(x1-X))/edge; Z=H+th+w*np.clip((H-base)*4+.5,0,1); return np.stack([X,Y,Z],-1).reshape(-1,3),(nx,ny)
def covermesh(P,n,mk,col,name='cov',thick=.02):
    nx,ny=n; f=np.array([(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]); uv=np.array([((q%(nx+1))/nx,(q//(nx+1))/nx) for q in f.ravel()]); o=bmesh(name,P,np.full(len(f),4),f.ravel(),uv,M[mk],1); m=o.modifiers.new('t','SOLIDIFY'); m.thickness=thick; ca=o.data.color_attributes.new('tint','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.ones(len(P)*4,np.float32) if mk in('furm','cloak') else np.tile(np.array([*col,1],np.float32),len(P))); o.color=(*col,1); return o
def averts(a,skip=()):
    out=[]
    for n,p in a.parts.items():
        if n in('body','stock') or 'suit' in n: v=np.empty(len(p[0].data.vertices)*3,np.float32); p[0].data.vertices.foreach_get('co',v); out.append(v.reshape(-1,3))
    return np.concatenate(out)
class Dog:
    """a floppy-eared hall hound lying with its head on its paws (shape: dogmesh.npz); the head can lift and turn"""
    def __init__(s,n=230000,seed=3,scale=1.,**_):
        g=np.random.default_rng(seed); D=np.load(HERE_+'/dogmesh.npz'); s.root=bpy.data.objects.new('dog',None); s.hd=bpy.data.objects.new('dhead',None); [S.collection.objects.link(o) for o in(s.root,s.hd)]; s.hd.parent=s.root; s.root.scale=(scale,)*3; s.neck=Vector((0,-.20,.17)); s.hd.location=s.neck; s.o=[]
        mts=[hairmat('dogtan',.16,.62),hairmat('dogdark',.55,.55),hairmat('dogwhite',.025,.35)]; dk=pbr('dogskin',rough=.9,noise=.3,nscale=8,bump=.001,bscale=120,spec=.15); X=[[],[],[]]
        pa=[('body',s.root,.50),('head',s.hd,.42),('earL',s.hd,.08),('earR',s.hd,.08)]; jobs={}
        for nm,par,fr in pa:
            v,f=D[nm+'_v'],D[nm+'_f']; me=bpy.data.meshes.new('dog'+nm); me.from_pydata(v.tolist(),[],f.tolist()); me.update(); [setattr(q,'use_smooth',True) for q in me.polygons]; o=bpy.data.objects.new('dog'+nm,me); S.collection.objects.link(o); o.parent=par; o.data.materials.append(dk); o.color=(.34,.21,.11,1) if nm=='body' else (.46,.33,.22,1) if nm=='head' else (.075,.040,.022,1); s.o.append(o)
            a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; nn=np.cross(b-a,c-a); ar=np.linalg.norm(nn,axis=1); ar[ar==0]=1e-12; cy=(a+b+c)[:,1]/3; aw=ar*np.where((nm=='head')&(cy<-.10),2.6,1.)
            if ((nn*((a+b+c)/3-v.mean(0))).sum(1)).mean()<0: nn=-nn
            m=int(n*fr); i=g.choice(len(f),m,p=aw/aw.sum()); u,w=g.random(m),g.random(m); k=u+w>1; u[k],w[k]=1-u[k],1-w[k]; P=a[i]+u[:,None]*(b[i]-a[i])+w[:,None]*(c[i]-a[i]); N=nn[i]/ar[i][:,None]; x,y,z=P.T; no=.012*np.sin(23*x+3)*np.cos(19*y)+.010*np.sin(41*z+7*y)+g.normal(0,.004,m)
            if nm=='body':
                cl=np.where((z+.35*np.abs(x)*0+no>.172)&(y+3.2*no>-.01)&(y+2*no<.37),1,0); paw=((y<-.17)&(z<.062))|((np.abs(x)>.12)&(y<.33)&(z<.05)); chest=(y<-.13)&(z<.150+no); tip=(x>.19)&(y<.36); cl=np.where(paw|chest|tip,2,cl); L=np.where(z<.06,.010,.017)*g.uniform(.6,1.3,m); fl=np.array([0,.95,-.30])
            elif nm=='head':
                cl=np.where((z>.060+no*.4)&(y>-.09)&(np.abs(x)>.016),1,0); mz=(y<-.150+no*.6)|((np.abs(x)<.0125+no*.25)&(z>.02))|((z<-.012+no*.4)&(y<-.05)); cl=np.where(mz,2,cl); L=np.where(y<-.10,.0045,.009)*g.uniform(.6,1.3,m); fl=np.array([0,.95,-.05])
                bad=(np.hypot(np.hypot(np.abs(x)-.031,y+.128),z-.034)<.0125)|(np.hypot(np.hypot(x,y+.226),z-.006)<.0145)|((np.abs(z+.0225+.05*np.abs(x))<.0016)&(y<-.12)); P,N,cl,L=P[~bad],N[~bad],cl[~bad],L[~bad]
            else: cl=np.ones(m,int); L=.0085*g.uniform(.6,1.3,m); fl=np.array([0,.15,-.95])
            m=len(P); d=N*.42+fl*.85+g.normal(0,.13,(m,3)); d-=np.minimum((d*N).sum(1)-.22,0)[:,None]*N; d/=np.linalg.norm(d,axis=1,keepdims=True); sg=4; Y=np.zeros((m,sg,3)); Y[:,0]=P-N*.0008; q=Y[:,0].copy()
            for k in range(1,sg): q=q+d*(L/(sg-1))[:,None]; Y[:,k]=q-N*.0012*(k/sg)**2
            for j in range(3):
                Z=Y[cl==j]
                if not len(Z): continue
                cu=bpy.data.hair_curves.new('dh'); cu.add_curves([sg]*len(Z)); ra=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(np.linspace(.00042,.00010,sg),len(Z)).astype(np.float32)); cu.materials.append(mts[j]); h=bpy.data.objects.new('dh',cu); S.collection.objects.link(h); cu.attributes['position'].data.foreach_set('vector',Z.astype(np.float32).ravel()); h.parent=par; s.o.append(h)
        def flat(nm_,c_,ro):
            mm=bpy.data.materials.new(nm_); mm.use_nodes=True; b=next(q for q in mm.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*c_,1); b.inputs['Roughness'].default_value=ro; return mm
        for o in s.o:
            if o.type=='MESH': o.data.materials[0]=flat(o.name+'m',tuple(o.color)[:3],.9)
        lidm=flat('doglid',(.36,.25,.165),.85)
        gm=pbr('dogeye',rough=.10,noise=0,spec=.9); nm_=pbr('dognose',rough=.38,noise=0,spec=.6)
        def ball(p,r,c_,mt): bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=1,location=p); o=bpy.context.object; o.scale=r; o.data.materials.append(mt); [setattr(q,'use_smooth',True) for q in o.data.polygons]; o.parent=s.hd; o.color=(*c_,1); s.o.append(o); return o
        ball((0,-.2265,.0065),(.0145,.0095,.0105),(.010,.008,.008),nm_); s.lid=[]; s.pup=[]; s.lash=[]
        for q in(1,-1): ball((q*.0305,-.1200,.0325),(.0108,)*3,(.055,.022,.008),gm); s.pup.append(ball((q*.0325,-.1285,.0338),(.0058,.0030,.0058),(.002,.002,.002),gm)); s.lash.append(ball((q*.0335,-.1318,.0270),(.0088,.0028,.0010),(.02,.012,.008),flat('doglash',(.02,.012,.008),.7))); s.lid.append(ball((q*.0305,-.1195,.0330),(.0117,)*3,(.13,.075,.045),lidm))
        bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=10,major_radius=.0635,minor_radius=.0085,location=(0,.012,.002),rotation=(math.radians(82),0,0)); o=bpy.context.object; o.scale=(1.,1.,1.5); o.data.materials.append(pbr('dogcollar',rough=.55,noise=.4,nscale=20,bump=.001,bscale=90,spec=.4)); [setattr(q,'use_smooth',True) for q in o.data.polygons]; o.parent=s.hd; o.color=(.16,.035,.02,1); s.o.append(o)
        for o in s.o: o['body']=1
    def pose(s,loc,rz,yaw=0,pit=0,lift=0,roll=0,sq=1.,shut=0.):
        s.root.location=loc; s.root.rotation_euler=(0,0,rz); s.hd.rotation_euler=(pit,roll,yaw); s.hd.location=s.neck+Vector((0,0,lift-.075))
        for o in s.lid: o.location.z=.0330+.0085*(1-shut); o.location.y=-.1195+.0045*(1-shut)
        for o in s.pup: o.location.y=-.1285+.0065*min(1,shut*1.6)
        for o in s.lash: o.location.y=-.1318+.012*(1-min(1,max(0,shut*2-1)))
    def show(s,v):
        for o in s.o: o.hide_render=not v
class Curt:
    """a curtain on a rod from a to b that draws from one side: open 0..1 of its width stays bunched"""
    def __init__(s,a,b,z0,z1,col,n=11,amp=.05,mk='velv',seed=0):
        s.a,s.b,s.z0,s.z1,s.n,s.amp,s.seed=np.array((*a,0),float),np.array((*b,0),float),z0,z1,n,amp,seed; s.nu,s.nv=n*12,22; f=np.array([(j*(s.nu+1)+i,j*(s.nu+1)+i+1,(j+1)*(s.nu+1)+i+1,(j+1)*(s.nu+1)+i) for j in range(s.nv) for i in range(s.nu)]); s.o=bmesh('curt',np.zeros(((s.nu+1)*(s.nv+1),3)),np.full(len(f),4),f.ravel(),np.zeros((len(f)*4,2)),M[mk],0); ca=s.o.data.color_attributes.new('tint','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.tile(np.array([*col,1],np.float32),(s.nu+1)*(s.nv+1))); s.set(1.)
    def set(s,cl,sway=0.,t=0.):
        """cl: how far it is closed (0.18 bunched .. 1 closed)"""
        cl=max(.16,cl); u=np.linspace(0,1,s.nu+1); v=np.linspace(0,1,s.nv+1)[:,None]; d=s.b-s.a; L=np.linalg.norm(d); d=d/L; no=np.array([-d[1],d[0],0]); am=s.amp*(1+.9*(1-cl)); lag=.05*sway*np.sin(pi*v); w=am*(.5+.5*v)*(np.sin(2*pi*s.n*u+s.seed)+.35*np.sin(2*pi*s.n*u*2.3+1.7+v+s.seed)); x=u*cl*L-lag*L*cl*u; P=s.a+x[...,None]*d+(w+.02*math.sin(t*2)*v*sway)[...,None]*no; P=np.broadcast_to(P,(s.nv+1,s.nu+1,3)).copy(); P[...,2]=s.z1+(s.z0-s.z1)*v+.012*np.sin(9*u+s.seed)*(v==1); s.o.data.vertices.foreach_set('co',P.astype(np.float32).ravel()); s.o.data.update()
class FaceAt:
    """stands in for an actor, so that a sleeper made of one mesh can breathe"""
    def __init__(s,p,d): d=np.asarray(d,float); d/=np.linalg.norm(d); y=-d; x=np.cross(y,[0,0,1.]) if abs(y[2])<.95 else np.array([1.,0,0]); x/=np.linalg.norm(x); s.p=np.asarray(p,float); s.d={'mouth':0}; s.I={'Head':0}; s.R=[np.stack([x,y,np.cross(x,y)],1)]
    def head_point(s,_): return s.p
def newobs(fn):
    pre=set(bpy.data.objects); fn(); return list(set(bpy.data.objects)-pre)
def isbody(o):
    n=o.data.materials[0].name if o.type=='MESH' and o.data.materials and o.data.materials[0] else ''; return n
