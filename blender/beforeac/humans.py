"""Real human figures from MakeHuman (CC0) assets: shape, clothing fit, expressions, skeleton, CMU motion capture."""
import numpy as np,gzip,json,os,glob,functools,re
MP=os.environ.get('MPDATA','/home/claude/makehumancommunity/mpfb2/src/mpfb/data'); MA=os.environ.get('MADATA','/home/claude/dmaugis/makehuman-py3-assets/base')
def cv(v): v=np.asarray(v,np.float32); return np.stack([v[...,0],-v[...,2],v[...,1]],-1)*.1
def load_obj(p):
    V=[];T=[];F=[];FT=[];G=[];g='';gs={}
    for l in open(p,errors='ignore'):
        if l[:2]=='v ': V.append([float(x) for x in l.split()[1:4]])
        elif l[:3]=='vt ': T.append([float(x) for x in l.split()[1:3]])
        elif l[:2]=='g ' : g=l.split()[1]
        elif l[:2]=='f ':
            q=[x.split('/') for x in l.split()[1:]]; F.append([int(x[0])-1 for x in q]); FT.append([int(x[1])-1 if len(x)>1 and x[1] else 0 for x in q]); G.append(g)
    return np.array(V,np.float32),np.array(T,np.float32) if T else np.zeros((1,2),np.float32),F,FT,np.array(G)
BV,BT,BF,BFT,BG=load_obj(MP+'/3dobjs/base.obj'); NB=len(BV)
@functools.lru_cache(None)
def target(rel):
    p=f'{MP}/targets/{rel}.target.gz'
    if not os.path.exists(p): return None
    I=[];D=[]
    for l in gzip.open(p,'rt'):
        if l[0]=='#' or not l.strip(): continue
        a=l.split(); I.append(int(a[0])); D.append([float(x) for x in a[1:4]])
    return np.array(I,int),np.array(D,np.float32).reshape(-1,3)
MACRO=json.load(open(MP+'/targets/macrodetails/macro.json'))
def comps(k,v):
    if k=='race': return v
    for p in MACRO['macrotargets'][k]['parts']:
        if p['lowest']<=v<=p['highest']:
            h=(v-p['lowest'])/(p['highest']-p['lowest']); return {n:w for n,w in((p['low'],1-h),(p['high'],h)) if n}
    return {}
def shape(gender=1,age=.5,muscle=.5,weight=.5,height=.5,proportions=.6,race=None,cupsize=.4,firmness=.5,extra={}):
    vals=dict(gender=gender,age=age,muscle=muscle,weight=weight,height=height,proportions=proportions,race=race or {'caucasian':1.},cupsize=cupsize,firmness=firmness)
    V=BV.copy()
    for cn,ks in MACRO['combinations'].items():
        L=[('',1.)]
        for k in ks: L=[(a+('-' if a else '')+n,w*x) for a,w in L for n,x in comps(k,vals[k]).items() if w*x>1e-4]
        for n,w in L:
            t=None
            for pre in ('macrodetails/','macrodetails/universal-','macrodetails/height/','macrodetails/height/universal-','macrodetails/proportions/','macrodetails/proportions/universal-','breast/'):
                t=target(pre+n)
                if t: break
            if t: V[t[0]]+=t[1]*w
    for n,w in extra.items():
        t=target(n); assert t is not None,n; V[t[0]]+=t[1]*w
    return V
class Clo:
    def __init__(s,p):
        d=os.path.dirname(p); s.idx=[];s.w=[];s.o=[]; s.sc={};s.delv=[];mode=None
        for l in open(p,errors='ignore'):
            a=l.split()
            if not a or a[0][0]=='#': continue
            if a[0]=='obj_file': s.obj=os.path.join(d,a[1])
            elif a[0] in('x_scale','y_scale','z_scale'): s.sc[a[0][0]]=(int(a[1]),int(a[2]),float(a[3]))
            elif a[0]=='verts': mode='v'
            elif a[0]=='delete_verts': mode='d'
            elif a[0]=='weights': mode=None
            elif not re.match(r'^-?\d',a[0]): continue
            elif mode=='v':
                if len(a)==1: s.idx.append([int(a[0])]*3); s.w.append([1,0,0]); s.o.append([0,0,0])
                else: s.idx.append([int(x) for x in a[:3]]); s.w.append([float(x) for x in a[3:6]]); s.o.append([float(x) for x in a[6:9]] if len(a)>=9 else [0,0,0])
            elif mode=='d':
                i=0
                while i<len(a):
                    if i+2<len(a) and a[i+1]=='-': s.delv+=range(int(a[i]),int(a[i+2])+1); i+=3
                    else: s.delv.append(int(a[i])); i+=1
        s.idx=np.array(s.idx);s.w=np.array(s.w,np.float32);s.o=np.array(s.o,np.float32); _,s.T,s.F,s.FT,_=load_obj(s.obj)
    def fit(s,V):
        k=np.array([abs(V[s.sc[a][0],i]-V[s.sc[a][1],i])/s.sc[a][2] if a in s.sc else 1 for i,a in enumerate('xyz')],np.float32); return (V[s.idx]*s.w[...,None]).sum(1)+s.o*k
@functools.lru_cache(None)
def clo(kind,n): 
    c=glob.glob(f'{MA}/{kind}/{n}/{n}.mhclo') or glob.glob(f'{MA}/{kind}/*/{n}.mhclo'); return Clo(c[0])
RIG=json.load(open(MP+'/rigs/standard/rig.cmu_mb.json')); RIG=RIG.get('bones',RIG); _w=json.load(open(MP+'/rigs/standard/weights.cmu_mb.json'))['weights']
ORDER=[]; 
def _o(b): 
    ORDER.append(b)
    for c in RIG:
        if RIG[c]['parent']==b: _o(c)
_o('Hips'); BI={b:i for i,b in enumerate(ORDER)}
def wmat(wd,names):
    W=np.zeros((NB,len(names)),np.float32)
    for i,b in enumerate(names):
        a=wd.get(b,[])
        if a: a=np.array(a); W[a[:,0].astype(int),i]=a[:,1]
    s=W.sum(1,keepdims=True); W=np.where(s>0,W/np.maximum(s,1e-6),0); W[s[:,0]==0,0]=1; return W
W0=wmat(_w,ORDER)
RD=json.load(open(MP+'/rigs/standard/rig.default.json')); RD=RD.get('bones',RD); _wd=json.load(open(MP+'/rigs/standard/weights.default.json'))['weights']
CUBE={}
for f,g in zip(BF,BG):
    if g.startswith('joint-'): CUBE.setdefault(g,set()).update(f)
CUBE={k:np.array(sorted(v)) for k,v in CUBE.items()}
def jpos(V,e):
    s=e.get('strategy')
    if s=='CUBE': return V[CUBE[e['cube_name']]].mean(0)
    if s=='VERTEX': return V[e['vertex_index']]
    if s=='MEAN': return V[e['vertex_indices']].mean(0)
    raise Exception(e)
def rv(axis,a):
    x=np.asarray(axis,float); x=x/(np.linalg.norm(x)+1e-12); K=np.array([[0,-x[2],x[1]],[x[2],0,-x[0]],[-x[1],x[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def align(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);c=np.cross(a,b);s=np.linalg.norm(c); return np.eye(3) if s<1e-7 else rv(c,np.arctan2(s,a@b))
def Rx(a): return rv((1,0,0),a)
def Ry(a): return rv((0,1,0),a)
def Rz(a): return rv((0,0,1),a)
FING=[f'finger{i}-{j}.{s}' for i in range(1,6) for j in(1,2,3) for s in 'LR']
WF=wmat({k:_wd.get(k,[]) for k in FING},FING); _hasf=np.zeros(NB,bool)
for k in FING:
    for a in _wd.get(k,[]): _hasf[int(a[0])]=True
def curl(V,amt,thumb=.35,spread=0):
    """bend the fingers of the rest hand (V in Blender metres); per-side amount dict or scalar"""
    out=V.copy()
    for s in 'LR':
        a=amt[s] if isinstance(amt,dict) else amt
        for i in range(1,6):
            b=[f'finger{i}-{j}.{s}' for j in(1,2,3)]; p=[jpos(V,RD[x]['head']) for x in b]+[jpos(V,RD[b[2]]['tail'])]; d=p[1]-p[0]; k1=jpos(V,RD[f'finger2-1.{s}']['head']); k2=jpos(V,RD[f'finger5-1.{s}']['head']); ax=k2-k1; ax/=np.linalg.norm(ax); ax=ax if s=='L' else -ax
            if i==1: ax=np.cross(d,(k1+k2)/2-p[0]); ax/=np.linalg.norm(ax)+1e-9; am=[a*thumb*.5,a*thumb,a*thumb]
            else: am=[a*(.75+.07*i),a*1.0,a*.65]
            R=np.eye(3); pos=p[0]; M=[]
            for j in range(3): R=rv(ax,am[j])@R if False else R@rv(ax,am[j]); M.append((R.copy(),pos)); pos=pos+R@(p[j+1]-p[j])
            for j in range(3):
                w=WF[:,FING.index(b[j])]*_hasf; m=w>0; q=(V[m]-p[j])@M[j][0].T+M[j][1]; out[m]+=(q-V[m])*w[m,None]
    return out
class BVH:
    def __init__(s,p,step=5):
        L=open(p).read().split('\n'); s.n=[];s.par={};s.off={};s.ch=[];st=[];i=0
        while not L[i].startswith('MOTION'):
            a=L[i].split()
            if a:
                if a[0] in('ROOT','JOINT'): cur=a[1]; s.n.append(cur); s.par[cur]=st[-1] if st else None; pend=cur
                elif a[0]=='End': pend='End_'+st[-1]; s.par[pend]=st[-1]
                elif a[0]=='{': st.append(pend)
                elif a[0]=='}': st.pop()
                elif a[0]=='OFFSET': s.off[st[-1]]=np.array([float(x) for x in a[1:4]])
                elif a[0]=='CHANNELS': s.ch+=[(st[-1],c) for c in a[2:]]
            i+=1
        s.D=np.array([[float(x) for x in l.split()] for l in L[i+3:] if l.strip()]); s.fps=round(1/float(L[i+2].split()[-1]))
    def frame(s,f):
        """global rotations in Blender axes, root position (bvh units)"""
        f=np.clip(f,0,len(s.D)-1); d=s.D[int(round(f))]; R={b:np.eye(3) for b in s.n}; pos=np.zeros(3)
        for (b,c),v in zip(s.ch,d):
            if c.endswith('position'): 
                if b==s.n[0]: pos['XYZ'.index(c[0])]=v
            else: R[b]=R[b]@{'X':Rx,'Y':Ry,'Z':Rz}[c[0]](np.radians(v))
        G={}
        for b in s.n: G[b]=(G[s.par[b]] if s.par[b] else np.eye(3))@R[b]
        return {b:C@g@C.T for b,g in G.items()},C@pos
C=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
TP={}
class Human:
    """parts: name -> (verts rest, faces, uvs, weights, material)"""
    def __init__(s,shp={},clothes=(),hair=None,brows='eyebrow001',lashes='eyelashes01',expr={},curlf=.35,skin='young_lightskinned_male_diffuse',scale=1.,blink=0,hide_body=True):
        ex=dict(shp.get('extra',{})); 
        for k,v in expr.items(): ex['expression/units/caucasian/'+k]=ex.get('expression/units/caucasian/'+k,0)+v
        if blink: 
            for q in('left','right'): ex[f'expression/units/caucasian/eye-{q}-closure']=blink
        sh={k:v for k,v in shp.items() if k!='extra'}; V=shape(extra=ex,**sh); s.skin=skin
        base=shape(extra=shp.get('extra',{}),**sh)
        s.P={}; dele=set(); C_=[]
        for kind,n in [('clothes',c) for c in clothes]+([('hair',hair)] if hair else [])+([('eyebrows',brows)] if brows else [])+([('eyelashes',lashes)] if lashes else []):
            c=clo(kind,n); C_.append((kind,n,c)); dele|=set(c.delv) if kind=='clothes' and hide_body else set()
        # move everything through Blender coords, curl fingers, floor to z=0
        Vb=curl(cv(V),curlf); s.Vb=Vb
        z=Vb[[i for f,g in zip(BF,BG) if g=='body' for i in f],2].min(); 
        fb=[i for i,g in enumerate(BG) if g=='body' and not any(v in dele for v in BF[i])]
        s.scale=scale; s.V=V
        s.P['body']=(Vb,[BF[i] for i in fb],[BFT[i] for i in fb],BT,W0,'skin')
        for kind,n,c in C_:
            v=cv(c.fit(V)); w=(W0[c.idx]*c.w[...,None]).sum(1); w=np.clip(w,0,None); w/=w.sum(1,keepdims=True); s.P[n]=(v,c.F,c.FT,c.T,w,kind)
        for q in 'lr':
            vi=np.array(sorted({i for f,g in zip(BF,BG) if g==f'helper-{q}-eye' for i in f})); e=Vb[vi]; s.P['eye_'+q]=((e.min(0)+e.max(0))/2,float((e.max(0)-e.min(0)).max()/2))
        s.H={b:jpos(Vb,RIG[b]['head']).astype(float) for b in ORDER}; s.T={b:jpos(Vb,RIG[b]['tail']).astype(float) for b in ORDER}; s.A=None
        s.floor=min(s.P[n][0][:,2].min() for n in s.P if n.startswith('shoes')) if any(n.startswith('shoes') for n in s.P) else z
        s.gaze=np.array([0,0.])
    def tpose(s,bv):
        """per-bone rotation taking the MakeHuman rest pose to the capture skeleton's zero pose"""
        ch={'LeftArm':'LeftForeArm','LeftForeArm':'LeftHand','LeftShoulder':None,'LeftUpLeg':'LeftLeg','LeftLeg':'LeftFoot','LeftHand':None}; A={}
        for b in ORDER: A[b]=np.eye(3)
        for sd in('Left','Right'):
            for b,c in(('Arm','ForeArm'),('ForeArm','Hand'),('UpLeg','Leg'),('Leg','Foot')): A[sd+b]=align(s.H[sd+c]-s.H[sd+b],C@bv.off[sd+c])
            A[sd+'Hand']=A[sd+'ForeArm']
            for f in('FingerBase','HandFinger1'): A[sd+f]=A[sd+'Hand']
            A[('L' if sd=='Left' else 'R')+'Thumb']=A[sd+'Hand']
        s.A=A; return A
    def solve(s,G,root):
        """G: bone->global rotation from rest. returns transforms (R,t) per bone"""
        P={}; M=[]
        for b in ORDER:
            p=RIG[b]['parent']; R=G[b]
            if not p: P[b]=np.asarray(root,float)
            else: P[b]=P[p]+G[p]@(s.H[b]-s.H[p])
            M.append((R,P[b]-R@s.H[b]))
        s.J=P; return M
    def skin_(s,M,parts=None):
        Rm=np.stack([m[0] for m in M]).astype(np.float32); tm=np.stack([m[1] for m in M]).astype(np.float32); out={}
        for n,p in s.P.items():
            if n.startswith('eye_'): h=BI['Head']; out[n]=(Rm[h]@p[0]+tm[h],p[1],Rm[h]); continue
            v,w=p[0],p[4]; R=np.einsum('vb,bij->vij',w,Rm,optimize=True); out[n]=np.einsum('vij,vj->vi',R,v)+w@tm
        return out
def two_bone(s,G,sd,target,pole):
    """arm IK: put the wrist at target (world), elbow toward pole direction"""
    b=[sd+'Arm',sd+'ForeArm',sd+'Hand']; h=[s.H[x] for x in b]; a=np.linalg.norm(h[1]-h[0]); c=np.linalg.norm(h[2]-h[1]); o=s.J[b[0]]; d=np.asarray(target,float)-o; L=min(np.linalg.norm(d),(a+c)*.995); d/=np.linalg.norm(d); x=(a*a+L*L-c*c)/(2*L); y=np.sqrt(max(a*a-x*x,0)); p=np.asarray(pole,float); p=p-d*(p@d); p/=np.linalg.norm(p); e=o+d*x+p*y; w=o+d*L
    def fr(u,v): u=u/np.linalg.norm(u); n=np.cross(u,v); n/=np.linalg.norm(n); return np.stack([u,n,np.cross(u,n)],1)
    # rest bend plane of the MakeHuman arm: elbow points back (+y) and slightly down
    r0=np.array([0,1.,-.25]); G[b[0]]=fr(e-o,p)@fr(h[1]-h[0],r0).T; G[b[1]]=fr(w-e,p)@fr(h[2]-h[1],r0).T; return e,w
