"""Real hair strands for a cast member, grown in head rest space."""
import numpy as np; from scipy.spatial import cKDTree
import os; HR=next(p for p in(os.path.dirname(os.path.abspath(__file__))+'/../beforeac/hum/','/home/claude/nyc/hum/') if os.path.exists(p))
def nrm(a): return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
def surface(d,n=400000,seed=1):
    v=d['body/v'].astype(float); cnt=d['body/n']; f=d['body/f']; st=np.r_[0,np.cumsum(cnt)[:-1]]; T=[]
    for q in(1,2): m=cnt>q+1; T.append(np.stack([f[st[m]],f[st[m]+q],f[st[m]+q+1]],1))
    T=np.concatenate(T); T=T[v[T].mean(1)[:,2]>d['mouth'][2]-.03]; a,b,c=v[T[:,0]],v[T[:,1]],v[T[:,2]]; fn=np.cross(b-a,c-a); ar=np.linalg.norm(fn,axis=1)
    N=np.zeros_like(v); [np.add.at(N,T[:,i],fn) for i in range(3)]; N=nrm(N); r=np.random.default_rng(seed); i=r.choice(len(T),n,p=ar/ar.sum()); u=r.random((n,2)); m=u.sum(1)>1; u[m]=1-u[m]; w=np.c_[1-u.sum(1),u]; P=(v[T[i]]*w[...,None]).sum(1); M=nrm((N[T[i]]*w[...,None]).sum(1)); c=(P.max(0)+P.min(0))/2; M*=np.sign((M*(P-c)).sum(1)).reshape(-1,1).mean()and 1; 
    if ((M*(P-c)).sum(1)>0).mean()<.5: M=-M
    return P,M
def grow(name,cap,n=42000,seg=11,seed=3,LEN=.078):
    d=np.load(HR+name+'.npz'); k=float(d['k']); P,M=surface(d); tr=cKDTree(P); hv=d[cap+'/v'].astype(float); ey=(d['eye_l'][:3]+d['eye_r'][:3])/2; r=np.random.default_rng(seed)
    front=P[:,1]<ey[1]+.075*k*1.0
    # hairline: forehead line high, over the ears, down to the nape
    x,y,z=((P-ey)/k).T; fy=y # y grows backwards from the eyes
    line=np.interp(fy,[-.03,.015,.045,.075,.10,.13,.20],[.082,.078,.060,.020,.030,-.035,-.050])
    dist=cKDTree(hv).query(P)[0]; ok=(z>line+.004*np.sin(x*180)+.004*np.sin(x*71+1))&(dist<.03*k); idx=r.choice(np.where(ok)[0],n); p=P[idx]; nn=M[idx]
    top=P[ok]; crown=np.array([.008*k,ey[1]+.150*k,0]); j=tr.query(np.array([crown[0],crown[1],P[:,2].max()]))[1]; crown=P[j]; t=p-crown; t-=nn*(t*nn).sum(1,keepdims=True); sw=np.cross(nn,nrm(t)); dr=nrm(nrm(t)+.30*sw*np.exp(-np.linalg.norm(p-crown,axis=1)/(.05*k))[:,None]); dr=nrm(dr+r.normal(0,.13,(n,3))+nn*.55)
    zz=(p[:,2]-ey[2])/k; yy=(p[:,1]-ey[1])/k; L=LEN*k*(np.clip((zz-.0)/.09,.42,1.15))*r.uniform(.72,1.12,n); lift=(.0012+.0065*np.clip((zz-.02)/.09,0,1)*r.random(n)**1.0)*k
    nc=1100; cen=p[r.choice(n,nc)]; cl=cKDTree(cen).query(p)[1]; cwave=r.normal(0,.40,(nc,3)); cph=r.uniform(0,6.28,nc); cl_len=r.uniform(.80,1.12,nc); L=L*cl_len[cl]
    X=np.zeros((n,seg+1,3)); X[:,0]=p-nn*.0008; q=p.copy(); dd=dr; st=L/seg
    for s in range(1,seg+1):
        u=s/seg; dd=nrm(dd+np.array([0,0,-1.])*(.10+.22*u)+cwave[cl]*.085*np.sin(cph[cl]+u*2.6)[:,None]*1.4+r.normal(0,.028,(n,3))); q=q+dd*st[:,None]; g,i=tr.query(q); no=M[i]; h=((q-P[i])*no).sum(1); need=lift*min(1,u*3.0); push=np.maximum(need-h,0); q=q+no*push[:,None]; dd=nrm(dd+no*(push/st)[:,None]*.55); X[:,s]=q
    # clumps close towards the tip
    mean=np.zeros((nc,seg+1,3)); c=np.bincount(cl,minlength=nc)[:,None]+1e-9
    for s in range(seg+1): 
        for a in range(3): mean[:,s,a]=np.bincount(cl,X[:,s,a],nc)/c[:,0]
    off=mean[cl]; u=np.linspace(0,1,seg+1)[None,:,None]; tight=r.uniform(.5,.96,nc)[cl][:,None,None]; X=X+(off-X)*(u**1.1)*tight
    # trim whatever hangs into the eyes
    zlim=ey[2]+.043*k+.017*k*np.sin(cph[cl])*np.cos(cl*1.7); inface=(X[:,-1,1]<ey[1]+.03*k); keep=np.ones(n,bool); R=np.linspace(1,0,seg+1)[None]
    for i in np.where(inface&(X[:,-1,2]<zlim))[0]:
        z_=X[i,:,2]; g=np.argmax(z_<zlim[i]) 
        if g<2: keep[i]=False; continue
        s_=np.interp(np.linspace(0,g,seg+1),np.arange(seg+1),np.arange(seg+1)); X[i]=np.stack([np.interp(s_,np.arange(seg+1),X[i,:,a]) for a in range(3)],1)
    return X[keep].astype(np.float32),cl[keep]
def brows(name,n=300,seed=5,seg=5):
    d=np.load(HR+name+'.npz'); k=float(d['k']); P,M=surface(d); tr=cKDTree(P); e=d['eye_l'][:3]; r=np.random.default_rng(seed); O=[]
    for sg in(1,-1):
        u=r.random(n)**.9; xx=(.0125+.048*u)*k; zz=e[2]+(.0205+.0062*np.sin(np.pi*np.clip(u,0,1)**1.25)-.0042*u)*k+r.normal(0,1,n)*(.0024*(1-.62*u))*k
        # find the face surface in front of each (x,z)
        m=P[:,1]<e[1]+.03; t2=cKDTree(P[m][:,[0,2]]); i=t2.query(np.c_[sg*xx,zz])[1]; p=P[m][i]; no=M[m][i]; up=np.clip(1-u*2.2,0,1)*.9-.18*u; dr=nrm(np.c_[sg*np.ones(n),0*u,up]+r.normal(0,.14,(n,3))); dr-=no*(dr*no).sum(1,keepdims=True); dr=nrm(dr+no*.22); L=(.0095-.002*u)*k*r.uniform(.7,1.15,n); s=np.linspace(0,1,seg+1)[None,:,None]; O.append(p[:,None]-no[:,None]*.0003+dr[:,None]*L[:,None,None]*s-no[:,None]*(.0011*k)*s**2)
    return np.concatenate(O).astype(np.float32)
def beard(name,n=9000,seed=9,seg=7,LEN=.034):
    d=np.load(HR+name+'.npz'); k=float(d['k']); P,M=surface(d); tr=cKDTree(P); ey=(d['eye_l'][:3]+d['eye_r'][:3])/2; mo=d['mouth'].astype(float); r=np.random.default_rng(seed); x,y,z=((P-mo)/k).T
    jaw=(z<.012+np.abs(x)*.75)&(z>-.075)&(y<.105)&(np.abs(x)>.004-0*x)&~((np.abs(x)<.026)&(z>-.008)&(z<.009)); mous=(z>.006)&(z<.017-.10*np.abs(x))&(np.abs(x)<.034)&(y<.03); ok=(jaw|mous)&(z<.05); W=np.where(mous,1.,np.clip((.012+np.abs(x)*.75-z)/.030,0,1)*np.clip((.105-y)/.02,0,1)**.5)*ok+1e-12; idx=r.choice(len(P),n,p=W/W.sum()); p=P[idx]; nn=M[idx]; dr=nrm(np.c_[np.sign(p[:,0])*.25*(p[:,2]>mo[2]),-.15+0*p[:,0],-1+0*p[:,0]]+nn*.5+r.normal(0,.16,(n,3))); L=LEN*k*r.uniform(.55,1.15,n)*np.where(z[idx]>.004,.45,1); X=np.zeros((n,seg+1,3)); X[:,0]=p-nn*.0006; q=p.copy(); st=L/seg
    for s in range(1,seg+1): dr=nrm(dr+np.array([0,0,-.14])+r.normal(0,.09,(n,3))); q=q+dr*st[:,None]; g,i=tr.query(q); h=((q-P[i])*M[i]).sum(1); q+=M[i]*np.maximum(.0015*k*s/seg-h,0)[:,None]; X[:,s]=q
    return X.astype(np.float32)
