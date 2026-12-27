"""Dress the MakeHuman figures for 1896: bake costumes, hair, morphs -> hum/<name>.npz + hum/tex/*.jpg|png"""
import numpy as np,cv2,ctypes,os,sys
from humans import *
SRC='hum/src/'; OUT='hum/tex/'; os.makedirs(OUT,exist_ok=True)
L=ctypes.CDLL('./uvr.so'); fp=np.ctypeslib.ndpointer(np.float32,flags='C'); L.uvr.argtypes=[fp,fp,ctypes.c_int,ctypes.c_int,fp,np.ctypeslib.ndpointer(np.uint8,flags='C'),ctypes.c_int]
def tris(F):
    a=[];
    for i,f in enumerate(F):
        for k in range(1,len(f)-1): a.append((i,0,k,k+1))
    return a
def bake(F,FT,T,at,S):
    tr=tris(F); vi=np.array([[F[i][a],F[i][b],F[i][c]] for i,a,b,c in tr]); ti=np.array([[FT[i][a],FT[i][b],FT[i][c]] for i,a,b,c in tr]); K=at.shape[1]; o=np.zeros((S,S,K),np.float32); m=np.zeros((S,S),np.uint8); L.uvr(np.ascontiguousarray(T[ti].reshape(-1,6),np.float32),np.ascontiguousarray(at[vi].reshape(-1,K),np.float32),len(tr),K,o,m,S); return o,m
ss=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def rd(n,S,fl=cv2.IMREAD_COLOR): return cv2.resize(cv2.imread(SRC+n+'.png',fl),(S,S),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
def dil(img,m,n=10):
    img=img.copy(); m=(m>0).astype(np.uint8)
    for _ in range(n):
        d=cv2.dilate(img,np.ones((3,3))); md=cv2.dilate(m,np.ones((3,3),np.uint8)); q=(md>0)&(m==0); img[q]=d[q] if img.ndim==2 or d.ndim==3 else d[q]; m=md
    return img
def lin(c): c=np.clip(np.asarray(c,np.float32),0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)   # linear rgb -> srgb
def noise(S,f,seed): r=np.random.default_rng(seed); return cv2.resize(r.normal(size=(f,f)).astype(np.float32),(S,S),interpolation=cv2.INTER_CUBIC)
def save(n,rgb,m=None): 
    im=dil(rgb,m,8) if m is not None else rgb; cv2.imwrite(OUT+n+'.jpg',(np.clip(im[...,::-1],0,1)*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93])
def arms(h,p): w=p[4]; return sum(w[:,BI[s+b]] for s in('Left','Right') for b in('Arm','ForeArm','Hand'))+.45*sum(w[:,BI[s+'Shoulder']] for s in('Left','Right'))
def suit(h,name,key,S=1536,shirt=(.66,.62,.53),stripe=(.22,.27,.40),sw=.5,trous=(.075,.062,.052),vest=None,susp=None,pin=None,seed=1,nolegs=False):
    """bake shirt/vest/suspenders/trousers for casualsuit03-type meshes; also a normal map with cloth folds"""
    v,F,FT,T,W,_=h.P[key]; ar=arms(h,h.P[key]); lay=np.zeros(len(v))
    at=np.c_[v,ar]; o,m=bake(F,FT,T,at.astype(np.float32),S); x,y,z,a=[o[...,i] for i in range(4)]
    src=rd(key+'_diffuse',S); hs=cv2.cvtColor((src*255).astype(np.uint8),cv2.COLOR_BGR2HSV); g=src.mean(2)
    ao=rd(key+'_ao',S).mean(2) if os.path.exists(SRC+key+'_ao.png') else np.ones((S,S)); ao=.45+.55*np.clip(ao/np.percentile(ao[m>0],85),0,1)
    HJ=h.H; waist=HJ['Hips'][2]+WD.get(key,.055)*h.k; neck=HJ['Neck'][2]; front=y<(HJ['Spine1'][1]+.0)
    leg=z<(waist if key!='female_elegantsuit01' and not nolegs else -9)
    det=g/np.maximum(cv2.GaussianBlur(g,(0,0),S/60),.02)
    # striped shirt: the source stripe mask
    jn=z<waist if nolegs and key!='female_elegantsuit01' else z<-9; g=np.where(jn,np.percentile(g[(m>0)&~jn],35),g); st=np.clip((g-np.percentile(g[(m>0)&~leg],35))/(np.percentile(g[(m>0)&~leg],93)-np.percentile(g[(m>0)&~leg],35)+1e-6),0,1); sh=np.array(shirt)[None,None]*(1-sw*st[...,None])+np.array(stripe)[None,None]*sw*st[...,None]
    c=np.where(leg[...,None],np.array(trous)[None,None]*np.clip(1+.55*(det-1),.6,1.5)[...,None]*(1+.10*noise(S,40,seed))[...,None],sh*(1+.05*noise(S,30,seed+1))[...,None]); H=np.zeros((S,S),np.float32)
    if pin is not None: # pinstripe wool
        q=(np.sin(x*2*np.pi/.016)>.93)&leg; c[q]*=1.6
    k=h.k
    if susp is not None:
        fx=np.abs(x)-(.085-.02*np.clip((z-waist)/(neck-waist),0,1))*k; b=ss(-np.abs(fx),-.0165*k,-.0145*k)*front; bx=np.abs(x)-(.015+.085*np.clip((z-waist-.12*k)/(neck-waist-.12*k),0,1))*k; b2=ss(-np.abs(bx),-.0165*k,-.0145*k)*(~front); q=np.maximum(b,b2)*(~leg)*(a<.75); c=c*(1-q[...,None])+np.array(susp)[None,None]*(1+.25*np.sin(fx*2*np.pi/(.009*k)))[...,None]*q[...,None]; H+=q*.004
    if vest is not None:
        vn=.10+.0*z; vz=(neck-z)/k; vee=np.where(front,np.abs(x)/k-(.012+.42*np.clip(.235-vz,0,1)),1.); q=ss(vee,-.002,.002)*ss(-a,-.34,-.32)*ss(z,waist-.045*k-(.02*k*(1-np.abs(np.abs(x)/k-.05)/.08)),waist-.041*k); q=np.clip(q,0,1); edge=np.exp(-((vee-.012)/.004)**2)*front; cc=np.array(vest)[None,None]*(1+.13*noise(S,300,3))[...,None]*(1-.35*edge)[...,None]
        seam=np.exp(-(x/(.0016*k))**2)*front*(vz>.23); cc=cc*(1-.6*seam[...,None]); c=c*(1-q[...,None])+cc*q[...,None]; H+=q*.006
        for i in range(5): d=np.hypot(x-.009*k,(vz-.27-i*.052)*k); b=(d<.0075*k)&front; c[b]=np.array((.05,.035,.025)); H+=np.where(front,ss(-d,-.0085*k,-.006*k),0)*.004
    if pin==2: pass
    c=c*ao[...,None]*(1+.035*noise(S,S//3,9))[...,None]; img=lin(c); save(name+'_d',img,m)
    nm=rd(key+'_normal',S)[...,::-1]*2-1; hh=H*S*.9+.10*noise(S,S//2,5); gx=cv2.Sobel(hh,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(hh,cv2.CV_32F,0,1,ksize=3)/8; nm[...,0]=nm[...,0]*1.5-gx; nm[...,1]=nm[...,1]*1.5+gy; nm/=np.linalg.norm(nm,axis=2,keepdims=True); cv2.imwrite(OUT+name+'_n.jpg',(np.clip(nm[...,::-1]*.5+.5,0,1)*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95]); return o,m
def eyetex():
    S=768; v,u=np.mgrid[0:S,0:S]/S; th=v*np.pi; ph=u*2*np.pi; r=np.random.default_rng(2)
    for n,c1,c2 in(('brown',(.10,.045,.018),(.20,.10,.04)),('hazel',(.075,.055,.028),(.16,.115,.055)),('blue',(.05,.085,.12),(.13,.19,.24))):
        R=th/.50; f=sum(np.sin(ph*k+r.uniform(0,6))*r.uniform(.3,1) for k in(11,17,23,31,47,61,89))/3.2; ir=np.array(c1)+(np.array(c2)-np.array(c1))*np.clip(.5+.35*f+.5*(R-.55),0,1)[...,None]; ir*=(1-.75*ss(R,.82,1.0))[...,None]; ir*=ss(R,.30,.36)[...,None]
        sc=np.array((.62,.55,.49))*(1-.25*ss(th,.8,1.5))[...,None]; vein=np.clip(np.sin(ph*13+3*np.sin(th*6))*np.sin(ph*29+th*9),.86,1)-.86; sc=sc-np.stack([vein*.3,vein*1.6,vein*1.6],-1)*ss(th,.6,1.2)[...,None]; w=ss(R,.97,1.06)[...,None]; c=ir*(1-w)+sc*w; cv2.imwrite(OUT+f'eye_{n}.png',(lin(c)[...,::-1]*255).astype(np.uint8))
def skin(n,out,red=.0,stub=0,tone=(1,1,1),h=None,under=None,lid=.45):
    S=2048; im=rd(n,S)[...,::-1]; v,F,FT,T,W,_=h.P['body']; o,m=bake(F,FT,T,v.astype(np.float32),S); hd=h.H['Head']; k=h.k; mo=h.mouth; x,y,z=[o[...,i] for i in range(3)]; c=np.where(im<=.04045,im/12.92,((im+.055)/1.055)**2.4)*np.array(tone)
    ck=np.exp(-(((np.abs(x)-.036*k)/(.018*k))**2+((z-mo[2]-.035*k)/(.018*k))**2))*(y<hd[1]-.02*k); ns=np.exp(-((x/(.012*k))**2+((z-mo[2]-.040*k)/(.012*k))**2))*(y<hd[1]-.05*k); q=np.clip(ck*.75+ns*.25,0,1)[...,None]*red; c=c*(1-q*np.array([.02,.28,.26]))
    cheek=c[(m>0)&(ck>.6)].mean(0) if ((m>0)&(ck>.6)).any() else np.array((.5,.35,.28))
    for q in 'lr':
        e=h.P['eye_'+q]; d=np.sqrt(((o-e[0])**2).sum(-1))/e[1]; w=(1-ss(d,1.6,2.3+(.5 if lid>.8 else 0)))*(m>0)*lid; c=c+np.maximum(cheek*.86-c,0)*w[...,None]
    if stub: 
        j=ss(mo[2]+.012*k-z,-.004*k,.012*k)*ss(z-(mo[2]-.085*k),0,.03*k)*(y<hd[1]+.02*k)+np.exp(-((z-mo[2]-.014*k)/(.008*k))**2)*(np.abs(x)<.03*k)*(y<hd[1]-.04*k); r=np.random.default_rng(3); dots=cv2.GaussianBlur((r.random((S,S))>.80).astype(np.float32),(0,0),.7); j=np.clip(j,0,1)*stub; c=c*(1-(j*(.28+.7*dots))[...,None]*np.array([.80,.74,.66]))
    if under is not None:
        nk=h.H['Neck'][2]; lim=nk+(.030*k if under[0]=='F' else -.075*k)+.0*x; q=ss(lim-z,-.0015*k,.0015*k)*(np.abs(x)<.13*k)*(z>h.H['LowerBack'][2]); uc=np.array(under[1]); rib=1+.10*np.sin(x*2*np.pi/(.005*k)); edge=np.exp(-((lim-.006*k-z)/(.003*k))**2)*.18; c=c*(1-q[...,None])+(uc[None,None]*(rib-edge)[...,None])*q[...,None]
        if under[0]=='F':
            for i in range(6): c[(np.hypot(x,z-(lim-.02*k-i*.028*k))<.0052*k)&(y<h.H['Neck'][1])]=np.array((.75,.70,.60))*.75
    hr=[n for n,p in h.P.items() if len(p)>5 and p[5]=='hair']
    if hr: # scalp under the hair takes the hair colour, so parted strands never show bare skin
        from scipy.spatial import cKDTree
        p=h.P[hr[0]]; hv=p[0][np.unique(np.concatenate([np.array(f) for f in p[1]]))]; q=(m>0)&(z>h.k_eye[2]+.012*k); d=np.full((S,S),9.,np.float32); d[q]=cKDTree(hv).query(o[q])[0]; w=(1-ss(d,.010*k,.017*k))*np.maximum(ss(y,h.k_eye[1]+.045*k,h.k_eye[1]+.075*k),ss(z,h.k_eye[2]+.075*k,h.k_eye[2]+.095*k)); hc=np.array((.030,.019,.013))*np.array(h.ht); c=c*(1-w[...,None])+np.minimum(hc,.4)*w[...,None]
    c*=(1+.05*noise(S,500,2)+.05*noise(S,120,3))[...,None]; save(out+'_skin',lin(c))
def tube_strands(roots,dirs,nrm,ln,seg,w,seed,curlz=0,grav=(0,0,-1)):
    r=np.random.default_rng(seed); V=[];F=[];U=[]
    for i,(p,d,n) in enumerate(zip(roots,dirs,nrm)):
        l=ln*r.uniform(.7,1.15); s=np.cross(n,d); s/=np.linalg.norm(s)+1e-9; q=np.array(p,float); dd=np.array(d,float); b=len(V)
        for k in range(seg+1):
            t=k/seg; ww=w*(1-t**2.2)+w*.12; V+= [q-s*ww,q+s*ww]; dd=dd+np.array(grav)*curlz/seg+r.normal(size=3)*.05; dd/=np.linalg.norm(dd); q=q+dd*l/seg
            if k: a=b+2*k; F.append((a-2,a-1,a+1,a))
    return np.array(V,np.float32),F
class Cast(Human): pass
def finish(h,name,mats,morphs={},extra={}):
    """write the compact runtime file"""
    d={'names':[]}
    for n,p in h.P.items():
        if n.startswith('eye_'): d[n]=np.r_[p[0],p[1]].astype(np.float32); continue
        v,F,FT,T,W=p[:5]
        if not len(F): continue
        used=np.unique(np.concatenate([np.array(f) for f in F])); mp=-np.ones(len(v),int); mp[used]=np.arange(len(used)); d['names'].append(n); d[n+'/v']=v[used].astype(np.float32); d[n+'/n']=np.array([len(f) for f in F],np.uint8); d[n+'/f']=mp[np.concatenate([np.array(f) for f in F])].astype(np.int32); d[n+'/uv']=T[np.concatenate([np.array(f) for f in FT])].astype(np.float32); w=W[used]; i=np.argsort(-w,1)[:,:4]; q=np.take_along_axis(w,i,1); q/=q.sum(1,keepdims=True); d[n+'/wi']=i.astype(np.uint8); d[n+'/w']=q.astype(np.float32); d[n+'/mat']=mats.get(n,p[5])
        for mn,D in morphs.items():
            if n in D: d[f'{n}/m_{mn}']=D[n][used].astype(np.float32)
    d['H']=np.array([h.H[b] for b in ORDER]); d['A']=np.array([h.A[b] for b in ORDER]); d['par']=np.array([BI[RIG[b]['parent']] if RIG[b]['parent'] else -1 for b in ORDER]); d['bones']=np.array(ORDER); d['floor']=h.floor; d['k']=h.k; d['names']=np.array(d['names']); d.update(extra); np.savez_compressed(f'hum/{name}.npz',**d); print(name,{n:len(d[n+'/v']) for n in d['names']},'height',round(float(h.P['body'][0][:,2].max()-h.floor),2),flush=True)
WD={'male_casualsuit06':-.052,'male_casualsuit02':-.052,'female_casualsuit01':-.010,'male_casualsuit05':-.075}
MORPH=dict(blink={'eye-left-closure':1,'eye-right-closure':1},worry={'eyebrows-left-inner-up':1.,'eyebrows-right-inner-up':1.,'mouth-depression':.55},squint={'eye-left-slit':.6,'eye-right-slit':.6,'eyebrows-left-down':.6,'eyebrows-right-down':.6},open={'mouth-open':.30})
def morphs(h,shp,which=('blink','worry','squint','open')):
    out={}; ex0=dict(shp.get('extra',{})); ex0.update({'expression/units/caucasian/'+k:v for k,v in h.expr.items()}); sh={k:v for k,v in shp.items() if k!='extra'}; b0=shape(extra=ex0,**sh)
    for m in which:
        ex=dict(ex0)
        for k,v in MORPH[m].items(): k='expression/units/caucasian/'+k; ex[k]=ex.get(k,0)+v
        V=shape(extra=ex,**sh); D={'body':cv(V)-cv(b0)}
        for n,p in h.P.items():
            if n.startswith('eyebrow') or n.startswith('eyelash'): c=clo('eyebrows' if n.startswith('eyebrow') else 'eyelashes',n); D[n]=cv(c.fit(V))-cv(c.fit(b0))
        out[m]=D
    return out
def make(name,shp,clothes,hair,skin_,seed=0,brows='eyebrow001',lashes='eyelashes01',expr={},curlf=.40,suitk={},suitkey=None,stub=0,red=.5,tone=(1,1,1),mous=None,bun=False,knick=False,barefoot=False,dress=None,eye='brown',hairtint=(1,1,1),keep=None,mats={}):
    h=Cast(shp,clothes,hair,brows,lashes,expr,curlf,skin_); h.expr=expr; h.k=float(h.H['Head'][2]-h.floor)/1.50; v=h.Vb; k=h.k
    lip=[i for i in range(NB) if W0[i,BI['Head']]>.5]; 
    ey=(h.P['eye_l'][0]+h.P['eye_r'][0])/2; h.mouth=ey+np.array([0,-.02*k,-.066*k]); h.k_eye=ey; h.ht=hairtint
    bv=BVH('/home/claude/ext/bvh/07_01.bvh'); h.tpose(bv); mt=dict(mats)
    skin(skin_,name,red=red,stub=stub,tone=tone,h=h,lid=1. if (shp['gender']<.5 or shp['age']<.3) else .45,under=(('F' if shp['gender']<.5 else 'M'),suitk.get('shirt',(.6,.57,.5)) if shp['gender']<.5 else (.55,.52,.46)) if suitkey else None); mt['body']=name+'_skin'
    for c in clothes:
        if c==suitkey: suit(h,name+'_suit',c,nolegs=shp['gender']<.5,**suitk); mt[c]=name+'_suit'
    if suitkey: # body behind the open collar
        have={tuple(f) for f in h.P['body'][1]}; add=[i for i,g in enumerate(BG) if g=='body' and tuple(BF[i]) not in have and h.H['Neck'][2]-(.10 if shp['gender']<.5 else .15)*k<h.Vb[BF[i],2].mean()<h.H['Neck'][2]+.05*k and np.abs(h.Vb[BF[i],0]).max()<.050*k and h.Vb[BF[i],1].mean()<h.H['Neck'][1]+.02*k]; p=h.P['body']; vv=p[0].copy(); low=np.array(sorted({j for i in add for j in BF[i] if h.Vb[j,2]<h.H['Neck'][2]-.035*k}),int); vv[low,1]+=.007*k; h.P['body']=(vv,p[1]+[BF[i] for i in add],p[2]+[BFT[i] for i in add],*p[3:])
    if keep: # drop faces of a garment
        for c,fn in keep.items():
            p=h.P[c]; ct=[p[0][f].mean(0) for f in p[1]]; g=[i for i,q in enumerate(ct) if fn(q,h)]; h.P[c]=(p[0],[p[1][i] for i in g],[p[2][i] for i in g],*p[3:])
    if knick or dress or barefoot: # legs: the hidden body faces come back below the knee, as wool stockings (or bare feet)
        zk=h.H['LeftLeg'][2]+(.10*k if not barefoot else -9); top=(zk if (knick or dress) else (h.H['Hips'][2] if shp['gender']<.5 else h.H['LeftFoot'][2]+.09*k)); bf=[i for i,g in enumerate(BG) if g=='body' and h.Vb[BF[i],2].mean()<top and abs(h.Vb[BF[i],0].mean())<.32*k]
        have={tuple(f) for f in h.P['body'][1]}; sock=[i for i in bf if barefoot or True]
        if barefoot: add=[i for i in sock if tuple(BF[i]) not in have]; p=h.P['body']; h.P['body']=(p[0],p[1]+[BF[i] for i in add],p[2]+[BFT[i] for i in add],*p[3:])
        else:
            nz=h.Vb.copy(); f_=[f for i,f in enumerate(BF) if BG[i]=='body']; N=np.zeros_like(nz)
            for f in f_: a,b,c=nz[f[0]],nz[f[1]],nz[f[2]]; n=np.cross(b-a,c-a); N[f]+=n
            N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; up=[i for i in sock if h.Vb[BF[i],2].mean()>h.H['LeftFoot'][2]+.02*k]; h.P['stock']=(nz+N*.0035,[BF[i] for i in up],[BFT[i] for i in up],BT,W0,'stock')
            p=h.P['body']; g=[i for i,f in enumerate(p[1]) if h.Vb[f,2].mean()>h.H['Hips'][2]]; h.P['body']=(p[0],[p[1][i] for i in g],[p[2][i] for i in g],*p[3:])
    hw=np.zeros((1,len(ORDER)),np.float32); hw[0,BI['Head']]=1
    if mous:
        r=np.random.default_rng(seed); n=3000; bvv=h.Vb; hdv=np.array([i for i in range(NB) if W0[i,BI['Head']]>.8 and bvv[i,1]<h.mouth[1]+.03*k and abs(bvv[i,2]-h.mouth[2])<.05*k and BG_body[i]]); X=[];D=[];Nn=[]
        for _ in range(n):
            s=r.choice([-1,1]); u=r.random()**.9; x=s*.0225*u*k; z=h.mouth[2]+(.0122-.0052*u+r.uniform(-.0034,.0030)*(1-.45*u))*k; d=np.hypot(bvv[hdv,0]-x,bvv[hdv,2]-z); j=hdv[np.argsort(d)[:4]]; ww=1/(np.sort(d)[:4]+1e-4); y=(bvv[j,1]*ww).sum()/ww.sum(); X.append((x,y+.0004,z)); D.append((s*(.06+.95*u**.7)+r.normal(0,.10),-.34+.36*u,-.90+.42*u)); Nn.append((0,-1,0))
        V,F=tube_strands(X,[np.array(q)/np.linalg.norm(q) for q in D],Nn,.0122*k*mous,5,.00036*k,seed,curlz=.25); h.P['mous']=(V,F,[[0]*4]*len(F),np.zeros((1,2),np.float32),np.repeat(hw,len(V),0),'hairstrand')
    if bun:
        r=np.random.default_rng(3); hd=h.H['Head']; cen=np.array([0,ey[1]+.150*k,ey[2]+.050*k]) if bun==1 else np.array([0,ey[1]+.17*k,ey[2]+.10*k]); V=[];F=[];FT=[];T=[]
        for q in range(1): # coiled rope of hair, seen as a wound knot
            N1,N2=220,18; turns=2.6
            for i in range(N1+1):
                t=i/N1; a=2*np.pi*turns*t; rad=(.043*(1-t)**.8+.006)*k; c=cen+np.array([rad*np.cos(a),.004*k+.034*k*t,rad*np.sin(a)]); th=(.0175-.004*t)*k; e1=np.array([np.cos(a),0,np.sin(a)]); e2=np.array([0,1,0])
                for j in range(N2+1): b=2*np.pi*j/N2; V.append(c+e1*th*np.cos(b)+e2*th*np.sin(b)); T.append((.30+.05*j/N2+.02*np.sin(6*t),.35+.12*t))
            for i in range(N1):
                for j in range(N2): a=i*(N2+1)+j; f=(a,a+1,a+N2+2,a+N2+1); F.append(f); FT.append(f)
        h.P['bun']=(np.array(V,np.float32),F,FT,np.array(T,np.float32),np.repeat(hw,len(V),0),'hairmat')
    mm=morphs(h,shp); finish(h,name,{**mt,**({'bun':'hair:'+hair} if bun else {})},mm,dict(eye=np.array(eye),hairtint=np.array(hairtint),dress=np.array(dress if dress else (0,)),mouth=h.mouth)); return h
BG_body=np.zeros(NB,bool)
for f,g in zip(BF,BG):
    if g=='body': BG_body[f]=True
WORRY={'eyebrows-left-inner-up':.5,'eyebrows-right-inner-up':.5,'mouth-depression':.30}
CS='male_casualsuit03'; FE='female_elegantsuit01'
nose=lambda **k:{('nose/'+a.replace('_','-')):b for a,b in k.items()}
def noTail(q,h): e=h.k_eye; return not(q[1]>e[1]+.165*h.k or (q[2]<e[2]-.035*h.k and q[1]>e[1]+.10*h.k))
CAST=dict(
 father=dict(shp=dict(gender=1,age=.60,muscle=.58,weight=.42,height=.52,proportions=.55),clothes=(CS,'shoes03'),hair='short04',skin_='middleage_lightskinned_male_diffuse',suitkey=CS,suitk=dict(vest=(.085,.052,.034),trous=(.060,.052,.047)),stub=.55,mous=1.,expr=WORRY,eye='brown',red=.6,curlf=.9),
 mother=dict(shp=dict(gender=0,age=.54,muscle=.45,weight=.46,height=.45,proportions=.6,cupsize=.5),clothes=(FE,'shoes03'),hair='ponytail01',skin_='middleage_lightskinned_female_diffuse',suitkey=FE,suitk=dict(shirt=(.60,.57,.50),stripe=(.34,.38,.46),sw=.35),bun=1,expr=WORRY,brows='eyebrow006',eye='hazel',dress=(.10,.125,.17),keep={FE:lambda q,h:q[2]>h.H['Hips'][2]+.0*h.k,'ponytail01':noTail},hairtint=(.75,.6,.5),red=.7),
 girl=dict(shp=dict(gender=0,age=.155,muscle=.5,weight=.48,height=.5,cupsize=0),clothes=(CS,'shoes03'),hair='long01',skin_='young_lightskinned_female_diffuse',suitkey=CS,suitk=dict(shirt=(.42,.20,.19),stripe=(.58,.42,.38),sw=.30),expr={'eyebrows-left-inner-up':.35,'eyebrows-right-inner-up':.35},brows='eyebrow007',eye='blue',tone=(1.0,.92,.86),dress=(.42,.20,.19),keep={CS:lambda q,h:q[2]>h.H['Hips'][2]+.02*h.k},hairtint=(1.5,1.3,1.05),red=.7),
 boy=dict(shp=dict(gender=1,age=.14,muscle=.5,weight=.46,height=.5),clothes=(CS,'shoes03'),hair='short02',skin_='young_lightskinned_male_diffuse',suitkey=CS,suitk=dict(shirt=(.58,.52,.42),stripe=(.40,.34,.26),sw=.25,trous=(.10,.085,.065),susp=(.14,.07,.045)),expr={'eyebrows-left-inner-up':.75,'eyebrows-right-inner-up':.75},brows='eyebrow007',eye='hazel',knick=True,keep={CS:lambda q,h:q[2]>h.H['LeftLeg'][2]-.05*h.k},red=.7),
 fan=dict(shp=dict(gender=1,age=.72,muscle=.5,weight=.60,height=.48),clothes=(CS,'shoes03'),hair='short02',skin_='old_lightskinned_male_diffuse2',suitkey=CS,suitk=dict(shirt=(.58,.55,.48),stripe=(.40,.36,.30),sw=.2,trous=(.07,.06,.05),susp=(.10,.055,.035)),mous=1.15,stub=.4,hairtint=(.7,.7,.7),red=.6,curlf=1.1),
 cop=dict(shp=dict(gender=1,age=.58,muscle=.66,weight=.60,height=.62),clothes=('male_elegantsuit01','shoes03'),hair='short04',skin_='young_lightskinned_male_diffuse',mous=1.2,stub=.35,curlf=.12,expr={'eyebrows-left-down':.4,'eyebrows-right-down':.4},red=.6,mats={'male_elegantsuit01':'cop_suit'}),
)
SL={'man0':dict(shp=dict(gender=1,age=.55,muscle=.55,weight=.45,height=.5),clothes=(CS,),hair='short04',skin_='middleage_lightskinned_male_diffuse2',suitkey=CS,suitk=dict(S=1024,shirt=(.62,.58,.50),stripe=(.30,.36,.50),sw=.5,trous=(.55,.52,.45)),stub=.6,mous=.95,barefoot=True),
 'man1':dict(shp=dict(gender=1,age=.42,muscle=.5,weight=.40,height=.5),clothes=(CS,),hair='short02',skin_='young_lightskinned_male_diffuse3',suitkey=CS,suitk=dict(S=1024,shirt=(.64,.60,.52),stripe=(.50,.26,.20),sw=.35,trous=(.12,.10,.085)),stub=.35,barefoot=True),
 'man2':dict(shp=dict(gender=1,age=.80,muscle=.45,weight=.58,height=.45),clothes=(CS,),hair='short04',skin_='old_lightskinned_male_diffuse',suitkey=CS,suitk=dict(S=1024,shirt=(.60,.57,.50),stripe=(.45,.42,.36),sw=.3,trous=(.07,.06,.055)),stub=.5,mous=1.3,hairtint=(3,3,3),barefoot=True),
 'wom0':dict(shp=dict(gender=0,age=.50,muscle=.4,weight=.45,height=.45,cupsize=.45),clothes=(FE,),hair='ponytail01',skin_='young_lightskinned_female_diffuse3',suitkey=FE,suitk=dict(S=1024,shirt=(.66,.63,.57),stripe=(.55,.50,.46),sw=.3),bun=1,brows='eyebrow006',barefoot=True,keep={FE:lambda q,h:q[2]>h.H['Hips'][2],'ponytail01':noTail},hairtint=(.6,.5,.45)),
 'wom1':dict(shp=dict(gender=0,age=.62,muscle=.4,weight=.58,height=.42,cupsize=.6),clothes=(FE,),hair='ponytail01',skin_='middleage_lightskinned_female_diffuse2',suitkey=FE,suitk=dict(S=1024,shirt=(.58,.60,.62),stripe=(.40,.46,.58),sw=.35),bun=1,brows='eyebrow004',barefoot=True,keep={FE:lambda q,h:q[2]>h.H['Hips'][2],'ponytail01':noTail},hairtint=(1.1,.8,.6)),
 'kid0':dict(shp=dict(gender=1,age=.13,muscle=.5,weight=.45,height=.5),clothes=(CS,),hair='short02',skin_='young_lightskinned_male_diffuse',suitkey=CS,suitk=dict(S=1024,shirt=(.62,.58,.48),stripe=(.40,.46,.55),sw=.4,trous=(.58,.54,.46)),brows='eyebrow002',barefoot=True),
 'kid1':dict(shp=dict(gender=0,age=.15,muscle=.5,weight=.45,height=.5,cupsize=0),clothes=(CS,),hair='long01',skin_='young_lightskinned_female_diffuse',suitkey=CS,suitk=dict(S=1024,shirt=(.64,.55,.50),stripe=(.55,.30,.28),sw=.3),brows='eyebrow007',barefoot=True,keep={CS:lambda q,h:q[2]>h.H['Hips'][2]},hairtint=(1.7,1.35,1.0)),
 'kid2':dict(shp=dict(gender=1,age=.095,muscle=.5,weight=.52,height=.5),clothes=(CS,),hair='short02',skin_='young_lightskinned_male_diffuse3',suitkey=CS,suitk=dict(S=1024,shirt=(.63,.60,.52),stripe=(.45,.50,.40),sw=.25,trous=(.60,.57,.50)),brows='eyebrow002',barefoot=True,hairtint=(1.6,1.25,.9))}
if __name__=='__main__':
    eyetex(); S=1536
    cs=rd('male_elegantsuit01_diffuse',S)[...,::-1]; g=cs.mean(2); d=np.clip(g/.165,.35,1.35); c=np.array((.015,.020,.040))[None,None]*d[...,None]; lt=g>.45; c[lt]=np.array((.015,.020,.040)); save('cop_suit_d',lin(c*(1+.12*noise(S,500,2))[...,None])); 
    for i,(n,k) in enumerate({**CAST,**SL}.items()):
        if len(sys.argv)<2 or n in sys.argv[1:]: make(n,seed=i,**k)
