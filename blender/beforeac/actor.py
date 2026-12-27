"""Runtime: puts the dressed humans of cast.py into a scene and moves them (CMU motion capture, IK, morphs, skirts)."""
import numpy as np,bpy,os,math
HR=os.path.dirname(os.path.abspath(__file__))+'/hum/'
def rv(axis,a):
    x=np.asarray(axis,float); x=x/(np.linalg.norm(x)+1e-12); K=np.array([[0,-x[2],x[1]],[x[2],0,-x[0]],[-x[1],x[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
Rx=lambda a:rv((1,0,0),a); Ry=lambda a:rv((0,1,0),a); Rz=lambda a:rv((0,0,1),a)
C=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
class Clip:
    def __init__(s,n):
        d=np.load(HR+f'clip_{n}.npz'); s.G,s.P,s.fps=d['G'].astype(float),d['P'].astype(float),float(d['fps']); s.b=[str(x) for x in d['bones']]; s.leg=float(d['leg']); dp=s.P[-1]-s.P[0]; s.head=math.atan2(dp[0],-dp[1]); s.n=len(s.P); s.dur=s.n/s.fps; s.mkloop()
    def mkloop(s):
        lo,hi=int(.75*s.fps),int(1.7*s.fps); best=(9e9,0,0); D=s.G.reshape(s.n,-1)
        for i in range(4,s.n-lo-8):
            for j in range(i+lo,min(i+hi,s.n-7)):
                d=((D[i]-D[j])**2).sum()+((D[i+4]-D[j+4])**2).sum()+((D[i-3]-D[j-3])**2).sum()
                if d<best[0]: best=(d,i,j)
        s.i0,s.j0=best[1:]; s.dP=(s.P[s.j0]-s.P[s.i0])*np.array([1,1,0])
    def raw(s,x): x=max(0,min(s.n-1.001,x)); i=int(x); f=x-i; return s.G[i]*(1-f)+s.G[i+1]*f,s.P[i]*(1-f)+s.P[i+1]*f
    def at(s,t):
        x=t*s.fps; off=np.zeros(3); L=s.j0-s.i0
        while x>s.j0: x-=L; off=off+s.dP
        G,p=s.raw(x); w=min(5,s.i0-0)
        if x>s.j0-w and w>0: # ease into the start of the next step cycle
            a=.5*(1-(s.j0-x)/w)*2; a=a*a*(3-2*a); G2,p2=s.raw(x-L); G=G*(1-a)+G2*a; p=p*(1-a)+(p2+s.dP)*a
        U,_,V=np.linalg.svd(G); return {b:g for b,g in zip(s.b,U@V)},p+off
_M={}
def material(kind,name,h):
    import kit
    key=(kind,name,h.name if kind in('hair','hairstrand','eye','eyebrows','eyelashes','skirt','apron','bun') else '')
    if key in _M: return _M[key]
    m,nt=kit.mat('h_'+name); n=nt.nodes;l=nt.links; b=n.new('ShaderNodeBsdfPrincipled'); T=HR+'tex/'; S=HR+'src/'
    def img(p,nc=False):
        t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p,check_existing=True)
        if nc: t.image.colorspace_settings.name='Non-Color'
        return t
    def bump(st,sc,det=4,prev=None):
        z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=sc; z.inputs['Detail'].default_value=det; tc=n.new('ShaderNodeTexCoord'); l.new(tc.outputs['UV'],z.inputs['Vector']); q=n.new('ShaderNodeBump'); q.inputs['Distance'].default_value=st; l.new(z.outputs[0],q.inputs['Height']); 
        if prev: l.new(prev,q.inputs['Normal'])
        return q.outputs[0]
    def tint(sock,c):
        x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; l.new(sock,x.inputs[6]); x.inputs[7].default_value=(*c,1); return x.outputs[2]
    out=b.outputs[0]; ht=tuple(float(x) for x in h.d['hairtint'])
    if kind=='skin':
        t=img(T+name+'.jpg'); l.new(t.outputs[0],b.inputs[0]); b.inputs['Roughness'].default_value=.47; b.inputs['Specular IOR Level'].default_value=.42; b.inputs['Subsurface Weight'].default_value=.18; b.inputs['Subsurface Radius'].default_value=(1,.32,.16); b.inputs['Subsurface Scale'].default_value=.007; l.new(bump(.0009,900,3),b.inputs['Normal'])
    elif kind=='cloth':
        t=img(T+name+'_d.jpg'); l.new(t.outputs[0],b.inputs[0]); b.inputs['Roughness'].default_value=.92; b.inputs['Specular IOR Level'].default_value=.2; b.inputs['Sheen Weight'].default_value=.15
        if os.path.exists(T+name+'_n.jpg'): t=img(T+name+'_n.jpg',True); q=n.new('ShaderNodeNormalMap'); q.inputs[0].default_value=1.3; l.new(t.outputs[0],q.inputs[1]); l.new(q.outputs[0],b.inputs['Normal'])
        else: l.new(bump(.0015,500),b.inputs['Normal'])
    elif kind=='hair' or kind=='bun':
        t=img(S+name+'_diffuse.png'); l.new(tint(t.outputs[0],ht),b.inputs[0]); b.inputs['Roughness'].default_value=.42; b.inputs['Specular IOR Level'].default_value=.45; b.inputs['Anisotropic'].default_value=.5
        if kind=='hair': l.new(t.outputs[1],b.inputs['Alpha'])
        l.new(bump(.0012,260 if kind=='hair' else 90),b.inputs['Normal'])
    elif kind in('eyebrows','eyelashes'):
        t=img(S+name+'.png'); base=(.045,.028,.018) if kind=='eyebrows' else (.012,.009,.008); b.inputs[0].default_value=(*[min(.5,c*x) for c,x in zip(base,ht)],1); b.inputs['Roughness'].default_value=.6; l.new(t.outputs[1],b.inputs['Alpha'])
    elif kind=='hairstrand': b.inputs[0].default_value=(*[min(.55,c*x) for c,x in zip((.052,.031,.019),ht)],1); b.inputs['Roughness'].default_value=.5
    elif kind=='stock': b.inputs[0].default_value=(.018,.017,.018,1); b.inputs['Roughness'].default_value=.95; l.new(bump(.002,700),b.inputs['Normal'])
    elif kind=='shoe' and name=='shoes05': t=img(S+'shoes05_diffuse.png'); l.new(t.outputs[0],b.inputs[0]); b.inputs['Roughness'].default_value=.5
    elif kind=='shoe': b.inputs[0].default_value=(.022,.015,.011,1); b.inputs['Roughness'].default_value=.38; l.new(bump(.0012,160),b.inputs['Normal'])
    elif kind in('skirt','apron'):
        c=tuple(float(x) for x in h.d['dress']) if kind=='skirt' else (.62,.59,.52); z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=7; tc=n.new('ShaderNodeTexCoord'); l.new(tc.outputs['UV'],z.inputs['Vector']); r=n.new('ShaderNodeMapRange'); r.inputs[3].default_value=.78; r.inputs[4].default_value=1.18; l.new(z.outputs[0],r.inputs[0]); x=n.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[6].default_value=(*c,1); l.new(r.outputs[0],x.inputs[7]); l.new(x.outputs[2],b.inputs[0]); b.inputs['Roughness'].default_value=.95; b.inputs['Specular IOR Level'].default_value=.15; b.inputs['Sheen Weight'].default_value=.2; l.new(bump(.0015,420,2),b.inputs['Normal'])
    elif kind=='eye': t=img(T+f'eye_{name}.png'); l.new(t.outputs[0],b.inputs[0]); b.inputs['Roughness'].default_value=.22; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.02
    kit.finish(nt,out); _M[key]=m; return m
def bmesh(name,v,cnt,f,uv,mat,sub=1):
    me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); me.loops.add(len(f)); me.loops.foreach_set('vertex_index',f.astype(np.int32)); me.polygons.add(len(cnt)); me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(cnt)[:-1]].astype(np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(cnt),bool)); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.asarray(uv,np.float32).ravel()); me.materials.append(mat); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub
    return o
def sph(n=40,m=28):
    V=[];F=[];U=[]
    for j in range(m+1):
        th=math.pi*j/m
        for i in range(n+1): ph=2*math.pi*i/n; V.append((math.sin(th)*math.cos(ph),-math.cos(th),math.sin(th)*math.sin(ph)))
    for j in range(m):
        for i in range(n): a=j*(n+1)+i; F+=[a,a+1,a+n+2,a+n+1]; U+=[(i/n,1-j/m),((i+1)/n,1-j/m),((i+1)/n,1-(j+1)/m),(i/n,1-(j+1)/m)]
    V=np.array(V,np.float32); V*=(1+.10*np.exp(-((V[:,1]+1)/.09)**1))[:,None]; return V,np.full(n*m,4),np.array(F),np.array(U)
EYE=sph()
def fr(u,v): u=u/np.linalg.norm(u); n=np.cross(u,v); n/=np.linalg.norm(n); return np.stack([u,n,np.cross(u,n)],1)
class Actor:
    def __init__(s,name,sub=1):
        d=np.load(HR+name+'.npz',allow_pickle=False); s.d=d; s.name=name; s.bones=[str(b) for b in d['bones']]; s.I={b:i for i,b in enumerate(s.bones)}; s.par=d['par']; s.H=d['H'].astype(float); s.A=d['A'].astype(float); s.k=float(d['k']); s.floor=float(d['floor']); s.parts={}; s.objs=[]; s.h=lambda b:s.H[s.I[b]]
        for n in [str(x) for x in d['names']]:
            mt=str(d[n+'/mat']); kind,nm={'skin':('skin',mt)}.get(n,(None,None))
            if n=='body': kind,nm='skin',mt
            elif mt.endswith('_suit'): kind,nm='cloth',mt
            elif n.startswith('shoes'): kind,nm='shoe',('shoes05' if n=='shoes05' else 'shoe')
            elif mt=='hair': kind,nm='hair',n
            elif mt.startswith('hair:'): kind,nm='bun',mt[5:]
            elif mt in('eyebrows','eyelashes'): kind,nm=mt,n
            elif mt=='hairstrand': kind,nm=mt,'strand'
            elif mt=='stock': kind,nm='stock','stock'
            else: raise Exception((n,mt))
            sb=0 if kind in('hairstrand','eyelashes','eyebrows','bun') else sub; o=bmesh(name+'_'+n,d[n+'/v'],d[n+'/n'],d[n+'/f'],d[n+'/uv'],material(kind,nm,s),sb); s.parts[n]=(o,d[n+'/v'].astype(np.float32),d[n+'/wi'].astype(int),d[n+'/w'].astype(np.float32),{m[len(n)+3:]:d[m].astype(np.float32) for m in d.files if m.startswith(n+'/m_')}); s.objs.append(o)
        for q in 'lr': e=d['eye_'+q]; o=bmesh(name+'_eye'+q,EYE[0]*e[3],EYE[1],EYE[2],EYE[3],material('eye',str(d['eye']),s),0); s.parts['eye_'+q]=(o,e); s.objs.append(o)
        s.sk=None; s.hist=[]; s.skirt=None
        if len(d['dress'])==3: s.mkskirt()
    def show(s,v):
        for o in s.objs: o.hide_render=not v
    # ---- pose
    def rest(s): return {b:np.eye(3) for b in s.bones}
    def fk(s,G,root):
        P=np.zeros((len(s.bones),3))
        for i,b in enumerate(s.bones): p=s.par[i]; P[i]=root if p<0 else P[p]+G[s.bones[p]]@(s.H[i]-s.H[p])
        return P
    def ik(s,G,root,limb,target,pole):
        b=dict(LA=('LeftArm','LeftForeArm','LeftHand'),RA=('RightArm','RightForeArm','RightHand'),LL=('LeftUpLeg','LeftLeg','LeftFoot'),RL=('RightUpLeg','RightLeg','RightFoot'))[limb]; h=[s.h(x) for x in b]; P=s.fk(G,root); a=np.linalg.norm(h[1]-h[0]);c=np.linalg.norm(h[2]-h[1]); o=P[s.I[b[0]]]; d=np.asarray(target,float)-o; L=min(np.linalg.norm(d),(a+c)*.996); d/=np.linalg.norm(d); x=(a*a+L*L-c*c)/(2*L); y=math.sqrt(max(a*a-x*x,0)); p=np.asarray(pole,float); p=p-d*(p@d); p/=np.linalg.norm(p); e=o+d*x+p*y; w=o+d*L; r0=np.array([0,1.,-.25]) if limb[1]=='A' else np.array([0,-1.,0]); G[b[0]]=fr(e-o,p)@fr(h[1]-h[0],r0).T; G[b[1]]=fr(w-e,p)@fr(h[2]-h[1],r0).T; return e,w
    def hand(s,G,side,R=None):
        q=G[('Left' if side=='L' else 'Right')+'ForeArm'] if R is None else R
        for b in s.bones:
            if b.startswith(('Left' if side=='L' else 'Right')) and ('Hand' in b or 'Finger' in b) or b==('L' if side=='L' else 'R')+'Thumb': G[b]=q
    def walk(s,clip,t,heading,speed=1.):
        """mocap pose; returns G, root (z on the floor, xy = travelled path rotated to heading)"""
        g,p=clip.at(t*speed); sc=s.leg()/clip.leg; Q=Rz(heading-clip.head) if False else rv((0,0,1),-(clip.head-heading)); G={b:Q@g.get(b,np.eye(3))@s.A[i] for i,b in enumerate(s.bones)}; return G,Q@((p-clip.P[0])*np.array([1,1,0]))*sc+np.array([0,0,(p[2]-clip.zf)*sc if hasattr(clip,'zf') else p[2]*sc])
    def leg(s): return np.linalg.norm(s.h('LeftLeg')-s.h('LeftUpLeg'))+np.linalg.norm(s.h('LeftFoot')-s.h('LeftLeg'))
    def ground(s,G,root,z=0):
        P=s.fk(G,root); f=min(P[s.I[b]][2]+(G[b]@(np.array([s.h(b)[0],s.h(b)[1]+dy,s.floor])-s.h(b)))[2] for b in('LeftFoot','RightFoot') for dy in(.04*s.k,-.14*s.k)); return f-z
    def apply(s,G,root,loc=(0,0,0),rz=0,morph={},gaze=(0,0)):
        Q=Rz(rz); P=s.fk(G,root); R=np.stack([Q@G[b] for b in s.bones]).astype(np.float32); Pw=(P@Q.T+np.asarray(loc,float)); t=(Pw-np.einsum('bij,bj->bi',np.stack([Q@G[b] for b in s.bones]),s.H)).astype(np.float32); s.R,s.Pw=R,Pw
        for n,p in s.parts.items():
            if n[:4]=='eye_':
                o,e=p; h=s.I['Head']; c=R[h]@e[:3]+t[h]; g=R[h]@(Rz(gaze[0])@Rx(gaze[1])).astype(np.float32); o.data.vertices.foreach_set('co',((EYE[0]*e[3])@g.T+c).astype(np.float32).ravel()); o.data.update(); continue
            o,v,wi,w,ms=p
            for m,a in morph.items():
                if a and m in ms: v=v+ms[m]*a
            r=np.einsum('vk,vkij->vij',w,R[wi]); x=np.einsum('vij,vj->vi',r,v)+np.einsum('vk,vkj->vj',w,t[wi]); o.data.vertices.foreach_set('co',x.astype(np.float32).ravel()); o.data.update()
        if s.skirt: s.doskirt()
    def head_point(s,p): h=s.I['Head']; return s.R[h]@(np.asarray(p,float)-s.H[h])+s.Pw[h]
    # ---- skirt: follows the pelvis, pushed out by the legs with a little lag, folds
    def mkskirt(s,na=144,nr=34):
        s.na,s.nr=na,nr; F=[];U=[]
        for j in range(nr):
            for i in range(na): a=j*na+i;b=j*na+(i+1)%na; F+=[a,b,b+na,a+na]; U+=[(i/na*3,j/nr),((i+1)/na*3,j/nr),((i+1)/na*3,(j+1)/nr),(i/na*3,(j+1)/nr)]
        s.skirt=bmesh(s.name+'_skirt',np.zeros((na*(nr+1),3)),np.full(na*nr,4),np.array(F),np.array(U),material('skirt','skirt',s),1); s.objs.append(s.skirt); sm=s.skirt.modifiers.new('t','SOLIDIFY'); sm.thickness=.003
        s.ai=[i for i in range(na) if abs((i/na*2*math.pi+math.pi)%(2*math.pi)-math.pi)<.95]; s.ai=sorted(s.ai,key=lambda i:(i/na*2*math.pi+math.pi)%(2*math.pi)); s.arow=int(nr*.80); m=len(s.ai); F=[];U=[]
        for j in range(s.arow):
            for i in range(m-1): a=j*m+i; F+=[a,a+1,a+m+1,a+m]; U+=[(i/m,j/nr),((i+1)/m,j/nr),((i+1)/m,(j+1)/nr),(i/m,(j+1)/nr)]
        s.apron=bmesh(s.name+'_apron',np.zeros((m*(s.arow+1),3)),np.full((m-1)*s.arow,4),np.array(F),np.array(U),material('apron','apron',s),1); s.objs.append(s.apron); sm=s.apron.modifiers.new('t','SOLIDIFY'); sm.thickness=.003
        r=np.random.default_rng(len(s.name)*7+ord(s.name[0])); s.fo=[(f,r.uniform(0,6.28),r.uniform(.4,1)) for f in(9,13,17,22)]; s.long=s.name in('mother','wom0','wom1')
    def resetskirt(s): s.sk=None
    def doskirt(s):
        k=s.k; na,nr=s.na,s.nr; P={b:s.Pw[s.I[b]] for b in s.bones}; hip=P['Hips']; RH=s.R[s.I['Hips']].astype(float); fwd=RH@np.array([0,-1.,0]); yaw=math.atan2(fwd[0],-fwd[1]); up=(P['Spine1']-hip); up/=np.linalg.norm(up); top=hip+up*(.060 if s.long else .095)*k+RH@np.array([0,.0,0]); flo=s.zfloor if hasattr(s,'zfloor') else 0; hem=flo+(.060*k if s.long else P['LeftLeg'][2]-flo-.12*k if False else (.045*k if s.long else .30*k)); ph=np.arange(na)/na*2*math.pi; ca=np.sin(ph+yaw*0),-np.cos(ph); dirx=np.cos(yaw)*np.sin(ph)-np.sin(yaw)*(-np.cos(ph)); diry=np.sin(yaw)*np.sin(ph)+np.cos(yaw)*(-np.cos(ph)); out=np.zeros((nr+1,na,3)); rr=np.zeros((nr+1,na)); SU=np.zeros((nr+1,na)); cx=np.zeros((nr+1,2))
        for j in range(nr+1):
            u=j/nr; z=top[2]+(hem-top[2])*u; feet=(P['LeftFoot'][:2]+P['RightFoot'][:2])/2; c=top[:2]*(1-u)+(top[:2]*.45+feet*.55)*u; cx[j]=c; a0=(.128+.02*math.exp(-u*9))*k; prof=u**.55; w=(.150+(.215 if s.long else .17)*prof)*k; dep=(.112+(.225 if s.long else .175)*prof)*k; base=1/np.sqrt((np.sin(ph)/w)**2+(np.cos(ph)/dep)**2); base+=.035*k*prof*(np.cos(ph-math.pi)>0)*np.cos(ph-math.pi)**2
            sup=np.zeros(na)
            for sd in('Left','Right'):
                for a,b,ra,rb in((P[sd+'UpLeg'],P[sd+'Leg'],.095,.078),(P[sd+'Leg'],P[sd+'Foot'],.080,.055),(P[sd+'Foot'],P[sd+'ToeBase'],.062,.060)):
                    lo,hi=min(a[2],b[2])-.03,max(a[2],b[2])+.03
                    if z<lo or z>hi: continue
                    f=np.clip((z-a[2])/(b[2]-a[2]+1e-9),0,1); q=a+(b-a)*f; r=(ra+(rb-ra)*f)*k+.024; dx,dy=q[0]-c[0],q[1]-c[1]; al=dirx*dx+diry*dy; pe=np.abs(-diry*dx+dirx*dy); sup=np.maximum(sup,np.where(pe<r*1.0,al+np.sqrt(np.maximum(r*r-pe*pe,0)),al-(pe-r)*1.4))
            SU[j]=sup; sm=.02*k; rr[j]=np.maximum(base,sup)+sm*np.log1p(np.exp(-np.abs(base-sup)/sm))
        K=np.exp(-(np.arange(-9,10)/4.)**2); K/=K.sum(); r2=np.stack([np.convolve(np.r_[x[-9:],x,x[:9]],K,'valid') for x in rr]); rr=np.maximum(rr*.25+r2*.75,0)
        for _ in range(3): rr[1:-1]=(rr[:-2]+2*rr[1:-1]+rr[2:])/4
        rr=np.maximum(rr,np.maximum(SU,np.maximum(np.roll(SU,1,1),np.roll(SU,-1,1)))+.004)
        st=np.concatenate([rr.ravel(),cx.ravel()])
        if s.sk is None: s.sk=st.copy()
        lag=np.r_[np.repeat(np.linspace(.9,.34,nr+1),na),np.repeat(np.linspace(1,.42,nr+1),2)]; s.sk=s.sk+(st-s.sk)*lag; r3=np.maximum(s.sk[:rr.size].reshape(rr.shape),rr-.002*k); c3=s.sk[rr.size:].reshape(cx.shape)
        u=np.linspace(0,1,nr+1)[:,None]; fold=sum(a*np.cos(f*ph+p+1.2*u*(f%3-1)) for f,p,a in s.fo)/2.2; r3=r3+k*(.004+.017*u**.8)*fold*(1-.4*np.cos(ph)*0); X=c3[:,0:1]+r3*dirx; Y=c3[:,1:2]+r3*diry; tp=np.linspace(0,1,nr+1)[:,None]; Z=top[2]*(1-tp)+hem*tp+0*X; tilt=(X-top[0])*0; Z=Z+(1-tp)**6*((X-top[0])*(-up[0])+(Y-top[1])*(-up[1]))+.010*k*tp*fold; V=np.stack([X,Y,Z],-1); s.skirt.data.vertices.foreach_set('co',V.astype(np.float32).ravel()); s.skirt.data.update()
        n=np.stack([dirx,diry,0*dirx],-1); A=V+n*(.007*k); s.apron.data.vertices.foreach_set('co',A[:s.arow+1][:,s.ai].astype(np.float32).ravel()); s.apron.data.update()
