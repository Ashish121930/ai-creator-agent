# builds dogmesh.npz: smooth-blended hound body, head, ears (local frames as Dog in extra.py; faces -y)
import numpy as np
from skimage.measure import marching_cubes
def cone(p,a,b,r1,r2):
    a,b=np.array(a,float),np.array(b,float); d=b-a; h=np.clip(((p-a)@d)/(d@d),0,1); return np.linalg.norm(p-a-h[...,None]*d,axis=-1)-(r1+(r2-r1)*h)
def ell(p,c,r): q=(p-np.array(c,float))/np.array(r,float); k0=np.linalg.norm(q,axis=-1); k1=np.linalg.norm(q/np.array(r,float),axis=-1)+1e-9; return k0*(k0-1)/k1
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def mesh(f,lo,hi,st=.0055):
    ax=[np.arange(l,h,st) for l,h in zip(lo,hi)]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1); D=f(P); v,fc,n,_=marching_cubes(D,0,spacing=(st,)*3); return v+np.array(lo),fc[:,::-1]
def body(p):
    d=cone(p,(0,-.02,.165),(0,.16,.140),.092,.092); d=smin(d,cone(p,(0,.16,.140),(0,.36,.130),.086,.090),.05); d=smin(d,cone(p,(0,-.06,.170),(0,-.19,.150),.074,.054),.05)
    for s in(1,-1):
        d=smin(d,cone(p,(s*.085,.36,.105),(s*.125,.25,.075),.070,.046),.03); d=smin(d,cone(p,(s*.138,.25,.045),(s*.135,.40,.028),.026,.019),.018); d=smin(d,cone(p,(s*.145,.38,.024),(s*.158,.27,.020),.018,.022),.012)
        d=smin(d,cone(p,(s*.070,-.01,.130),(s*.098,.045,.050),.050,.030),.03); d=smin(d,cone(p,(s*.098,.045,.038),(s*.078,-.20,.026),.028,.020),.014); d=smin(d,ell(p,(s*.074,-.245,.022),(.026,.040,.021)),.012)
        for q in(-.013,0,.013): d=smin(d,ell(p,(s*.074+q,-.276,.016),(.0085,.017,.013)),.004)
    T=[(0,.43,.115),(.05,.50,.050),(.15,.50,.030),(.225,.42,.026),(.235,.32,.026)]; R=[.030,.024,.021,.018,.010]
    for a,b,r,q in zip(T,T[1:],R,R[1:]): d=smin(d,cone(p,a,b,r,q),.012)
    return d
def head(p):
    d=ell(p,(0,-.055,.030),(.060,.070,.052)); d=smin(d,cone(p,(0,-.10,.012),(0,-.205,-.004),.037,.0245),.030); d=smin(d,cone(p,(0,.05,-.005),(0,-.03,.012),.056,.050),.03)
    for s in(1,-1): d=smin(d,ell(p,(s*.034,-.075,.004),(.030,.042,.032)),.018); d=smin(d,ell(p,(s*.024,-.112,.050),(.017,.014,.010)),.012); d=smin(d,ell(p,(s*.014,-.195,-.012),(.017,.028,.018)),.008); d=-smin(-d,ell(p,(s*.0345,-.127,.0315),(.010,.007,.007)),.006)
    d=smin(d,cone(p,(0,-.10,-.022),(0,-.180,-.030),.024,.013),.006); return d
def ear(s):
    def f(p):
        a=.30*s; q=p-np.array([s*.052,-.040,.055]); x=q[...,0]*np.cos(a)+q[...,2]*np.sin(a); z=-q[...,0]*np.sin(a)+q[...,2]*np.cos(a); y=q[...,1]; q=np.stack([x*s,y,z],-1); c=.004*np.cos(q[...,2]*40)
        w=np.clip((-q[...,2])/.105,0,1); r=.020+.019*np.sin(np.pi*np.clip(w*.9+.08,0,1)); e=np.maximum(np.abs(q[...,0]-.004-.012*np.sin(w*3.0))-.0042,np.abs(y+.006*w)-r); e=np.maximum(e,q[...,2]-.006); return np.maximum(e,-(q[...,2]+.108-.35*(np.abs(y)**2)/.03))*.8+c*0
    return f
O={}
for n,f,lo,hi,st in(('body',body,(-.24,-.33,-.02),(.29,.56,.30),.0055),('head',head,(-.10,-.27,-.09),(.10,.14,.12),.0036),('earL',ear(1),(.0,-.11,-.09),(.14,.04,.08),.0026),('earR',ear(-1),(-.14,-.11,-.09),(.0,.04,.08),.0026)):
    v,t=mesh(f,lo,hi,st); O[n+'_v']=v.astype(np.float32); O[n+'_f']=t.astype(np.int32); print(n,len(v),len(t),v.min(0),v.max(0))
np.savez_compressed('/home/claude/castle/film/dogmesh.npz',**O)
