"""Bake a closed-fist version of a cast member's body (needs the MakeHuman assets): python bakegrip.py father:1.75 cop:1.75"""
import sys,os; os.chdir('/home/claude/nyc'); sys.path.insert(0,'/home/claude/nyc')
import numpy as np,cast
real=np.savez_compressed; got={}
np.savez_compressed=lambda p,**d: got.__setitem__('d',d)
import cv2; cast.save=lambda *a,**k:None
_iw=cv2.imwrite; cv2.imwrite=lambda *a,**k:True
import humans as hu
_c=hu.curl
def curl2(V,amt,*a,**k):
    J={}
    for sd in 'LR':
        k1=hu.jpos(V,hu.RD[f'finger2-1.{sd}']['head']); k2=hu.jpos(V,hu.RD[f'finger5-1.{sd}']['head']); ax=(k2-k1)/np.linalg.norm(k2-k1); O=[]
        for i in range(2,6):
            b=[f'finger{i}-{j}.{sd}' for j in(1,2,3)]; p=[hu.jpos(V,hu.RD[x]['head']) for x in b]+[hu.jpos(V,hu.RD[b[2]]['tail'])]; am=[amt*(.75+.07*i),amt,amt*.65]; R=np.eye(3); pos=p[0]; Q=[pos]; sg=ax if sd=='L' else -ax
            for j in range(3): R=R@hu.rv(sg,am[j]); pos=pos+R@(p[j+1]-p[j]); Q.append(pos)
            O.append(np.mean(Q,0))
        J[sd+'c']=np.mean(O,0); J[sd+'a']=ax; J[sd+'k']=(k1+k2)/2
    got['J']=J; return _c(V,amt,*a,**k)
hu.curl=curl2
for m_ in(cast,): 
    if hasattr(m_,'curl'): m_.curl=curl2
for q in sys.argv[1:]:
    n,c=q.split(':'); k=dict(cast.CAST[n]); k['curlf']=float(c); cast.make(n,seed=list({**cast.CAST,**cast.SL}).index(n),**k); d=got['d']; o=np.load(f'hum/{n}.npz'); a,b=d['body/v'],o['body/v']; print(n,a.shape,b.shape,'moved',(np.linalg.norm(a-b,axis=1)>1e-4).sum() if a.shape==b.shape else 'MISMATCH'); real(f'hum/{n}_grip.npz',v=a.astype(np.float32),**got['J']); print({k:v.round(3) for k,v in got['J'].items()},o['H'][[str(x) for x in o['bones']].index('LeftHand')].round(3))
