"""Hand-sculpted miniature people from signed distance fields -> meshes with vertex paint. Saves assets/*.npz"""
import numpy as np, sys
from skimage import measure
SK=[(.62,.36,.24),(.55,.31,.20),(.66,.42,.30)]; HR=[(.035,.02,.013),(.10,.05,.022),(.17,.095,.042),(.05,.03,.02),(.30,.28,.25)]
def rotm(rx=0,ry=0,rz=0):
    cx,sx,cy,sy,cz,sz=np.cos(rx),np.sin(rx),np.cos(ry),np.sin(ry),np.cos(rz),np.sin(rz)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
class Sculpt:
    def __init__(s): s.p=[]; s.M=np.eye(3); s.o=np.zeros(3); s.k=1.
    def frame(s,M=np.eye(3),o=(0,0,0),k=1.): s.M=np.asarray(M,float); s.o=np.array(o,float); s.k=k; return s
    def w(s,a): return s.M@(np.array(a,float)*s.k)+s.o
    def cap(s,a,b,r1,r2,c,k=.02,flat=None): s.p.append(('cap',s.w(a),s.w(b),r1*s.k,r2*s.k,c,k*s.k,flat)); return s
    def ell(s,c,r,col,k=.02,sub=False,rot=np.eye(3)): s.p.append(('ell',s.w(c),np.array(r)*s.k,s.M@rot,sub,col,k*s.k)); return s
    def bake(s,h=.012,pad=.03,paint=None):
        lo=np.full(3,9e9);hi=-lo
        for q in s.p:
            if q[0]=='cap': R=max(q[3],q[4]); lo=np.minimum(lo,np.minimum(q[1],q[2])-R); hi=np.maximum(hi,np.maximum(q[1],q[2])+R)
            elif not q[4]: R=np.abs(q[3])@q[2]; lo=np.minimum(lo,q[1]-R); hi=np.maximum(hi,q[1]+R)
        lo-=pad;hi+=pad; ax=[np.arange(lo[i],hi[i]+h,h) for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(np.float32); D=np.full(G.shape[:3],9.,np.float32)
        def ev(q,P):
            if q[0]=='cap':
                a,b,r1,r2=q[1:5]; ba=b-a; t=np.clip(((P-a)@ba)/max(ba@ba,1e-9),0,1); return np.linalg.norm(P-a-t[...,None]*ba,axis=-1)-(r1+(r2-r1)*t)
            L=(P-q[1])@q[3]; r=q[2]; k0=np.linalg.norm(L/r,axis=-1); k1=np.linalg.norm(L/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-6)
        for q in s.p:
            d=ev(q,G).astype(np.float32); k=max(q[6],1e-4)
            if q[0]=='ell' and q[4]: h_=np.clip(.5-.5*(D+d)/k,0,1); D=D*(1-h_)+(-d)*h_+k*h_*(1-h_)
            else: h_=np.clip(.5+.5*(d-D)/k,0,1); D=D*h_+d*(1-h_) if False else (D*(1-h_)+d*h_-k*h_*(1-h_) if False else np.minimum(D,d)-np.maximum(k-np.abs(D-d),0)**2/(4*k))
        V,F,N,_=measure.marching_cubes(D,0,spacing=(h,)*3); V=V+lo; W=np.zeros(len(V)); C=np.zeros((len(V),3)); best=np.full(len(V),9.)
        ds=[(np.abs(ev(q,V)) if not(q[0]=='ell' and q[4]) else None,q[5]) for q in s.p]
        dm=np.min(np.stack([d for d,_ in ds if d is not None]),0)
        for d,c in ds:
            if d is None: continue
            w=np.exp(-(d-dm)/(h*.22)); W+=w; C+=w[:,None]*np.array(c)
        C/=np.maximum(W,1e-9)[:,None]
        bad=W<1e-8
        if bad.any():
            A=np.stack([d if d is not None else np.full(len(V),9.) for d,_ in ds]); idx=A.argmin(0); C[bad]=np.array([c for _,c in ds])[idx[bad]]
        if paint: C=paint(V,C)
        return V.astype(np.float32),F[:,::-1].astype(np.int32),C.astype(np.float32)
def head(S,M,o,k,skin,hair,style='man',closed=True,marks=None):
    """face toward local -Y, up +Z; origin = head centre"""
    S.frame(M,o,k); dk=tuple(x*.80 for x in skin); kid=getattr(S,'kid',False); red=(min(1,skin[0]*1.02),skin[1]*.90,skin[2]*.86)
    S.cap((0,.022,-.09),(0,.035,-.19),.044,.052,skin,.03)
    S.ell((0,.016,.028),(.078,.097,.094),skin,.03); S.ell((0,-.018,-.045),(.060,.071,.070),skin,.035); S.ell((0,-.066,-.098),(.022,.018,.017),skin,.03)
    for s in(-1,1): S.ell((s*.036,-.066,-.032),(.026,.022,.024),red,.03); S.cap((s*.012,-.090,.032),(s*.050,-.074,.032),.004 if kid else .008,.003 if kid else .006,skin,.018)
    for s in(-1,1): S.ell((s*.032,-.103,.006),(.017,.014,.011) if closed else ((.020,.014,.0155) if kid else (.018,.013,.0105)),skin,.014,True)
    for s in(-1,1): S.ell((s*.032,-.0775,.005),(.0185,.0135,.0125) if closed else ((.0195,.0145,.0150) if kid else (.0170,.0130,.0105)),skin if closed else (.60,.55,.49),.003)
    S.cap((0,-.092,.016),(0,-.108 if kid else -.113,-.022 if kid else -.026),.0065 if kid else .0085,.0105 if kid else .0135,red,.014); 
    for s in(-1,1): S.ell((s*.011,-.102,-.030),(.008,.009,.007),red,.008)
    lip=(skin[0]*.88,skin[1]*.66,skin[2]*.64); S.ell((0,-.0885,-.0575),(.021,.009,.0052),lip,.006); S.ell((0,-.0865,-.0665),(.017,.009,.0058),lip,.006)
    for s in(-1,1): S.ell((s*.079,.010,-.004),(.010,.021,.030),red,.010)
    if style!='bald': S.ell((0,.032,.044),(.0875,.099,.094),hair,.004)
    if style in('man','stache','cap'):
        for s in(-1,1): S.cap((s*.078,-.006,.020),(s*.074,-.012,-.018),.009,.006,hair,.006)
        S.cap((-.045,-.052,.095),(.05,-.045,.098),.022,.026,hair,.02)
    if style=='stache' or style=='cap':
        for s in(-1,1): S.cap((0,-.101,-.043),(s*.034,-.088,-.054),.0085,.0045,hair,.008)
    if style=='bun': S.ell((0,.125,.070),(.045,.042,.042),hair,.015); [S.cap((s*.03,-.058,.088),(s*.080,.0,.030),.018,.020,hair,.018) for s in(-1,1)]
    if style=='girl': [S.cap((s*.075,.03,.03),(s*.082,.045,-.10),.032,.018,hair,.02) for s in(-1,1)]; S.cap((-.05,-.055,.085),(.05,-.055,.085),.022,.022,hair,.02)
    if style=='cap': cc=(.12,.10,.085); S.ell((0,.022,.092),(.108,.122,.042),cc,.008); S.cap((-.04,-.098,.078),(.04,-.098,.078),.017,.017,cc,.02)
    if style=='helmet': cc=(.045,.055,.085); S.ell((0,.018,.075),(.098,.112,.092),cc,.008); S.ell((0,.012,.045),(.118,.140,.012),cc,.008); S.ell((0,-.092,.085),(.018,.01,.022),(.55,.42,.16),.004)
    L=np.array(M,float); oo=np.array(o,float)
    def paint(V,C):
        P=((V-oo)@L)/k
        for s in(-1,1):
            u=(P[:,0]-s*.032)/.0175; z=P[:,2]-.0005+.0045*(1-u*u)*(1 if closed else -1.2); m=(np.abs(u)<1.02)&(P[:,1]<-.074)&(np.abs(z)<(.0022)); C[m]=np.array(hair)*.5
            if not closed: m=((P[:,0]-s*.032)**2+(P[:,2]-(.005))**2<(.0112 if kid else .0088)**2)&(P[:,1]<-.078); C[m]=(.05,.03,.02)
            m=(np.abs(u)<1.15)&(P[:,1]<-.066)&(np.abs(P[:,2]-(.033 if kid else .0290)-.006*(1-u*u))<(.0022 if kid else .0033)); C[m]=C[m]*.45+np.array(hair)*.55
        return C
    S.frame(); return paint
def chain(ps):
    def f(V,C):
        for p in ps: C=p(V,C)
        return C
    return f
def hand(S,p,d,skin,r=.036): p=np.array(p,float);d=np.array(d,float);d/=np.linalg.norm(d)+1e-9; S.cap(p,p+d*.075,r,r*.72,skin,.015)
def seated(S,skin,hair,style,shirt,pants,HM,fan=True,vest=None,sk=1):
    S.cap((0,.02,.15),(0,.10,.60),.165,.150,shirt,.05); S.cap((-.13,.09,.61),(.13,.09,.61),.078,.078,shirt,.05)
    if vest: S.cap((0,.0,.2),(0,.075,.56),.163,.150,vest,.02)
    for s in(-1,1):
        kn=(s*.17,-.42,.45); S.cap((s*.09,.0,.13),kn,.092,.072,pants,.05); S.cap(kn,(s*.15,-.62,.09),.068,.048,pants,.03); S.cap((s*.15,-.60,.05),(s*.17,-.78,.045),.05,.043,(.05,.032,.022),.02)
    S.cap((-.21,.08,.59),(-.27,-.12,.41),.058,.048,shirt,.03); S.cap((-.27,-.12,.41),(-.15,-.36,.50),.045,.034,skin,.01); hand(S,(-.15,-.36,.50),(.6,-.6,-.1),skin)
    for s in(-1,1): S.cap((s*.075,-.045,.62),(s*.085,-.13,.30),.012,.012,(.12,.06,.03),.006)
    return head(S,HM,(0,.045,.80),1.12,skin,hair,style)
def stander(S,kind,skin,hair,t=None,carry=None,look=0,sit=None):
    """height ~1.7; t = walk phase or None. returns paint"""
    ph=0 if t is None else t; A=0 if t is None else 1; bob=.018*abs(np.sin(ph))*A
    if kind=='woman':
        sk=(.17,.20,.26) if carry!=2 else (.24,.13,.10); bl=(.60,.55,.46); sw=.035*np.sin(ph)*A
        S.cap((sw,.0,.13),(0,0,.98),.255,.115,sk,.04); S.cap((sw,-.095,.20),(0,-.045,.95),.185,.095,(.52,.48,.40),.012); S.cap((0,0,1.02+bob),(0,.0,1.27+bob),.120,.135,bl,.05); hz=1.52
    elif kind=='man':
        pt=(.095,.080,.070); sh=(.56,.51,.42); vs=(.13,.075,.045)
        for s in(-1,1):
            a=.42*np.sin(ph+(0 if s>0 else np.pi))*A; lift=max(0,np.cos(ph+(0 if s>0 else np.pi)))*A; hip=np.array((s*.085,0,.86+bob)); kn=hip+np.array((0,-np.sin(a+.25*lift)*.40,-np.cos(a)*.40)); an=kn+np.array((0,np.sin(.75*lift-a)*.38,-np.cos(.6*lift-a*.6)*.37)); S.cap(hip,kn,.088,.066,pt,.04); S.cap(kn,an,.063,.052,pt,.03); S.cap(an+np.array((0,0,-.035)),an+np.array((0,-.15,-.05)),.047,.038,(.045,.03,.02),.02)
        S.cap((0,0,.92+bob),(0,0,1.29+bob),.125,.145,sh,.05); S.cap((0,-.137,1.03+bob),(0,-.130,1.33+bob),.015,.013,(.70,.66,.58),.008); [S.ell((0,-.154+.002*q,1.08+q*.065+bob),(.008,.005,.008),(.18,.13,.09),.001) for q in range(4)]; S.cap((-.02,0,.86+bob),(.02,0,.97+bob),.140,.138,pt,.02); S.cap((0,-.004,1.0+bob),(0,-.004,1.02+bob),.136,.136,(.05,.03,.02),.004)
        for s in(-1,1): (S.cap((s*.078,-.137,1.02+bob),(s*.084,-.146,1.22+bob),.014,.014,vs,.003),S.cap((s*.084,-.146,1.22+bob),(s*.092,-.066,1.378+bob),.014,.014,vs,.003))
        hz=1.555
    elif kind=='cop':
        nv=(.040,.052,.090)
        for s in(-1,1): S.cap((s*.08,0,.86),(s*.10,0,.10),.095,.062,nv,.03); S.cap((s*.10,.0,.05),(s*.11,-.14,.045),.05,.043,(.02,.02,.02),.02)
        S.cap((0,0,.72),(0,0,1.30),.185,.170,nv,.05); S.cap((0,0,.98),(0,0,1.0),.180,.180,(.03,.022,.016),.006); hz=1.56
        for i in range(5): S.ell((0,-.186+.004*i,1.06+i*.075),(.012,.008,.012),(.62,.47,.18),.002)
    else: # child
        S.kid=True
        c=(.50,.44,.34) if kind=='boy' else (.40,.22,.20); pt=(.12,.10,.09)
        if kind=='girl': S.cap((0,.02*np.sin(ph)*A,.33+bob),(0,0,.62+bob),.190,.080,c,.01); S.cap((0,0,.58+bob),(0,0,.82+bob),.094,.094,c,.012); S.cap((0,-.050,.33+bob),(0,-.030,.62+bob),.163,.072,(.66,.62,.54),.006); S.cap((0,-.028,.60+bob),(0,-.030,.80+bob),.080,.074,(.66,.62,.54),.004); S.ell((0,0,.13+bob),(.6,.6,.19),c,.012,True)
        for s in(-1,1):
            a=.42*np.sin(ph+(0 if s>0 else np.pi))*A; S.cap((s*.055,0,.52+bob),(s*.06,-np.sin(a)*.25,.29),.066,.045,pt,.03); S.cap((s*.06,-np.sin(a)*.25,.29),(s*.06,-np.sin(a)*.36+.02,.06),.038,.032,skin,.01); S.cap((s*.06,-np.sin(a)*.36+.02,.04),(s*.065,-np.sin(a)*.36-.07,.035),.036,.03,(.05,.03,.02),.015)
        hz=1.02
        if kind=='girl': pass
        else:
            S.cap((-.02,0,.50+bob),(.02,0,.58+bob),.102,.098,pt,.02); S.cap((0,0,.63+bob),(0,0,.82+bob),.094,.090,c,.03)
            for s in(-1,1): S.cap((s*.05,-.083,.58+bob),(s*.055,-.078,.84+bob),.010,.010,(.12,.07,.04),.004) 
        for s in(-1,1):
            a=.45*np.sin(ph+(np.pi if s>0 else 0))*A; S.cap((s*.12,0,.83+bob),(s*.155,-np.sin(a)*.18-.02,.63+bob),.042,.036,c,.02); S.cap((s*.155,-np.sin(a)*.18-.02,.63+bob),(s*.15,-np.sin(a)*.30-.06,.47+bob),.030,.026,skin,.01)
        return head(S,rotm(0,0,look),(0,-.005,hz+bob),1.10,skin,hair,'girl' if kind=='girl' else 'man',closed=False)
    S.cap((0,.012,1.345+bob),(0,.004,1.385+bob),.066,.060,{'woman':(.70,.66,.58),'man':(.70,.67,.60),'cop':(.03,.04,.07)}[kind],.012)
    if kind=='woman':
        for i in range(4): S.ell((0,-.128-.004*i,1.10+i*.055+bob),(.008,.006,.008),(.30,.24,.16),.002)
        for s in(-1,1): S.ell((s*.175,0,1.285+bob),(.082,.080,.095),(.60,.55,.46),.03)
    sl={'woman':(.60,.55,.46),'man':(.56,.51,.42),'cop':(.040,.052,.090)}[kind]; sz=1.31+bob
    S.cap((-.115,0,sz),(.115,0,sz),.062,.062,sl,.06)
    for s in(-1,1):
        if carry and carry!=3: el=(s*.26,-.10,1.07+bob); hd=(s*.13,-.31,1.10+bob)
        elif kind=='cop': el=(s*.30,.05,1.06); hd=(s*.17,.20,.92)
        else: a=.40*np.sin(ph+(np.pi if s>0 else 0))*A; el=(s*.235,-np.sin(a)*.20+.02,1.05+bob); hd=(s*.225,-np.sin(a)*.42-.05,.83+bob)
        S.cap((s*.185,0,sz),el,.062,.052,sl,.03); S.cap(el,hd,.047,.036,sl if kind!='man' else skin,.012); hand(S,hd,(-s*.5,-.4,-.3) if carry else (0,-.1,-1),skin,.034)
    if carry and carry!=3:
        c=[(.45,.40,.31),(.33,.15,.12),(.24,.30,.40)][(carry-1)%3]; S.cap((-.30,-.36,1.16+bob),(.30,-.36,1.16+bob),.135,.135,c,.006); 
        for x in(-.16,.16): S.cap((x,-.36,1.16+bob),(x+.004,-.36,1.16+bob),.141,.141,(.20,.14,.08),.003)
    st={'woman':'bun','man':'stache' if carry!=2 else 'cap','cop':'helmet'}[kind]
    hp=head(S,rotm(0,0,look),(0,-.005,hz+bob),1.12,skin,hair,st,closed=False)
    def pp(V,C):
        if kind!='man': return C
        m=(np.abs(C-np.array((.56,.51,.42))).sum(1)<.05); w=(np.sin(V[:,0]*2*np.pi/.034)>.5)&m; C[w]*=np.array((.62,.66,.78)); return C
    return chain([pp,hp])
def lying(S,skin,hair,style,shirt,turn,arm,k,leg=0):
    """on back, head toward +Y, z up; mattress top z=0"""
    HM=rotm(0,0,0)@np.array([[1,0,0],[0,0,1],[0,-1,0]],float)   # face(-Y)->+Z , up(Z)->+Y
    HM=rotm(0,turn,0)@HM; S.frame(np.eye(3),(0,0,0),k)
    S.cap((0,.36,.105),(0,-.05,.10),.150,.140,shirt,.06); S.cap((-.13,.40,.10),(.13,.40,.10),.075,.075,shirt,.05)
    S.cap((0,.40,.11),(0,.50,.14),.06,.05,shirt,.03); wh=(.74,.71,.64)
    S.cap((-.012,.485,.145),(.012,.485,.145),.066,.066,wh,.006)
    for s in(-1,1): S.cap((s*.012,.445,.232),(s*.062,.480,.205),.019,.014,wh,.006)
    S.cap((0,.02,.243),(0,.43,.238),.014,.014,wh,.008)
    for q in range(4): S.ell((0,.07+q*.095,.258),(.009,.009,.005),(.20,.15,.10),.001)
    S.cap((-.05,-.06,.10),(.05,-.06,.10),.115,.115,shirt,.05)
    for s in(-1,1):
        kz=.10 if s*turn>0 else (.10,.30,.20)[leg]; kx=s*(.10 if s*turn>0 else (.12,.10,.24)[leg]); ky=-.47 if kz<.25 else -.40; fy=-.90 if kz<.25 else -.70
        S.cap((s*.085,-.10,.10),(kx,ky,kz),.092,.068,shirt,.04); an=(s*.11 if kx*s<.2 else s*.13,fy,.075); S.cap((kx,ky,kz),an,.062,.045,shirt,.02); fx=an[0]+s*.035
        S.cap(an,(an[0],fy-.05,.07),.040,.042,skin,.01); S.cap((an[0],fy-.06,.06),(fx,fy-.085,.19),.040,.030,skin,.02)
        for t in range(5): S.ell((fx+s*(t-2)*.0155,fy-.09,.215-abs(t)*.004),(.0095,.013,.013),skin,.008)
    for s in(-1,1):
        if arm==0 or s*turn<0: a=(s*.20,.38,.11);b=(s*.30,.12,.13);c=(s*.10,-.03,.262)
        elif arm==1: a=(s*.20,.38,.12);b=(s*.38,.55,.10);c=(s*.22,.78,.17)
        else: a=(s*.20,.38,.11);b=(s*.33,.10,.09);c=(s*.36,-.16,.10)
        S.cap(a,b,.060,.050,shirt,.03); S.cap(b,c,.047,.034,skin,.012); q=np.array(c)-np.array(b); S.cap(c,np.array(c)+q/np.linalg.norm(q)*.07,.034,.022,skin,.015)
    st=S.stripe
    def pp(V,C):
        m=(np.abs(C-np.array(shirt)).sum(1)<.05)&(V[:,1]<.47*k); x=V[:,0]/k; w=(np.sin(x*2*np.pi/.030)>.45)&m; C[w]=C[w]*np.array(st); return C
    return chain([pp,head(S,HM,np.array((0,.665,.185))*k,1.12*k if k>.8 else 1.28*k,skin,hair,style)])
def save(n,m): np.savez_compressed(f'assets/{n}.npz',v=m[0],f=m[1],c=m[2]); print(n,len(m[0]))
if __name__=='__main__':
    cr=(.62,.58,.50); H=.0085
    LG=dict(man0=0,man1=1,wom0=2,wom1=0,kid0=1,kid1=0,kid2=2)
    L=[('man0','stache',0,0,.35,0,1),('man1','cap' if 0 else 'man',1,1,-.5,1,1),('wom0','bun',1,2,-.45,0,.97),('wom1','bun',2,3,.7,2,.97),('kid0','man',2,2,.5,0,.68),('kid1','girl',0,1,-.35,1,.72),('kid2','man',1,3,.8,2,.60)]
    for n,st,s,h,tn,ar,k in L:
        S=Sculpt(); S.stripe={'man0':(.45,.52,.70),'man1':(.72,.50,.44),'wom0':(.86,.70,.70),'wom1':(.70,.76,.86),'kid0':(.55,.60,.75),'kid1':(.90,.66,.64),'kid2':(.60,.70,.60)}[n]; p=lying(S,SK[s],HR[h],st,cr if n[0]!='m' else (.55,.55,.54),tn,ar,k,LG[n]); save('L_'+n,S.bake(H*(k if k<.9 else 1),paint=p))
    S=Sculpt(); p=seated(S,SK[1],HR[0],'stache',cr,(.10,.085,.075),rotm(.10,0,-.25),vest=(.17,.12,.09)); save('S_fan',S.bake(H,paint=p))
    S=Sculpt(); S.cap((0,0,0),(.05,-.26,-.10),.058,.047,cr,.02); S.cap((.05,-.26,-.10),(-.08,-.38,.07),.044,.034,SK[1],.01); hand(S,(-.08,-.38,.07),(-.5,-.3,.7),SK[1]); save('S_arm',S.bake(.0085))
    for n,kd,s,h,ca,lk in[('cop','cop',0,1,None,.0),('manb','man',1,0,1,0),('womb','woman',2,1,3,-.3),('boy','boy',2,2,None,.2),('girl','girl',0,1,None,-.2),('man2','man',2,3,3,.3)]:
        S=Sculpt(); p=stander(S,kd,SK[s],HR[h],None,ca,lk); save('U_'+n,S.bake(H,paint=p))
    for n,kd,s,h,ca in[('man','man',1,0,1),('wom','woman',2,1,3),('girl','girl',0,1,None),('boy','boy',2,2,None)]:
        for q in range(12):
            S=Sculpt(); p=stander(S,kd,SK[s],HR[h],2*np.pi*q/12,ca,0); save(f'W_{n}{q}',S.bake(.011,paint=p))
