"""Performances: walking with real capture data, sitting, waiting, fanning"""
from people import *; import kit
_c={}
def clip(n):
    if n not in _c: _c[n]=Clip(n)
    return _c[n]
def blinkf(t,seed):
    r=np.random.default_rng(seed); x=r.uniform(.3,1.8); b=0
    while x<t+1: b=max(b,math.exp(-((t-x)/.075)**2)); x+=r.uniform(1.5,3.6)
    return min(1,b*1.08)
def look(G,yaw,pit=0,roll=0):
    """turn neck and head on top of the pose"""
    B=G['Spine1']
    for b,f in(('Neck',.25),('Neck1',.55),('Head',1.)): 
        U,_,V=np.linalg.svd(G[b]*(1-.75*f)+B*.75*f); G[b]=(U@V)@Rz(yaw*f)@Rx(pit*f)@Ry(roll*f)
def twist(G,r,bs): 
    for b in bs: G[b]=r@G[b]
UP=('LowerBack','Spine','Spine1','Neck','Neck1','Head','LeftShoulder','RightShoulder','LeftArm','RightArm','LeftForeArm','RightForeArm','LeftHand','RightHand','LeftFingerBase','RightFingerBase','LeftHandFinger1','RightHandFinger1','LThumb','RThumb')
def cradle(a,G,r,rz,dz=0):
    """a folded quilt lying across both forearms, hands under its front edge"""
    yw=Rz(rz); k=a.k; P=a.fk(G,r); ch=P[a.I['Spine1']]; cen=ch+yw@np.array([0,-.275*k,-.135*k+dz])
    for s,sg in(('L',1),('R',-1)): a.ik(G,r,s+'A',cen+yw@np.array([sg*.115*k,-.085*k,-.105*k]),yw@np.array([sg*.55,.55,-.8])); a.hand(G,s,rv(yw@np.array([1.,0,0]),-.42)@G[('Left' if s=='L' else 'Right')+'ForeArm'])
    return cen
def walk(a,cn,t,x,y,z,heading,t0=.3,speed=1.,carry=None,lk=(0,0),seed=0,gaze=(0,0),worry=.3,maxd=None):
    c=clip(cn); G,p=a.walk(c,t0+t*speed,heading); _,q=a.walk(c,t0,heading); q=q*np.array([1,1,0]); r=np.array([p[0]-q[0],p[1]-q[1],0.]); 
    if carry=='bundle':
        yw=Rz(heading); 
        for b in('LeftShoulder','RightShoulder'): G[b]=G['Spine1']
        twist(G,rv(yw@np.array([1.,0,0]),-.07),UP); r[2]-=a.ground(G,r); P=a.fk(G,r); ch=P[a.I['Spine1']]; k=a.k; cen=ch+yw@np.array([0,-.345*k,-.055*k]); 
        for s,sg in(('L',1),('R',-1)): a.ik(G,r,s+'A',cen+yw@np.array([sg*.235*k,.030*k,-.132*k]),yw@np.array([sg*.75,.45,-.7])); a.hand(G,s,G[('Left' if s=='L' else 'Right')+'ForeArm']@np.eye(3))
        a.bund=(cen,heading)
    elif carry=='quilt':
        r[2]-=a.ground(G,r); cen=cradle(a,G,r,heading)
        a.bund=(cen,heading)
    else:
        r[2]-=a.ground(G,r)
        if a.skirt:
            yw=Rz(heading)
            for s,sg in(('Left',1),('Right',-1)):
                q=yw@Ry(-sg*.26)@yw.T
                for b in a.bones:
                    if b.startswith((s+'Arm',s+'ForeArm',s+'Hand',s+'Finger')) or b==s[0]+'Thumb': G[b]=q@G[b]
    look(G,*lk); a.zfloor=z; a.apply(G,r,(x,y,z),0,{'blink':blinkf(t,seed+3),'worry':worry},gaze); 
    if carry: a.bund=(a.bund[0]+np.array([x,y,z]),heading)
    return a.Pw
def warm(a,f,t,n=10):
    """run the skirt forward so that its lag is settled and identical on every render machine"""
    if a.skirt is None: f(t); return
    a.resetskirt()
    for i in range(n,-1,-1): f(t-i/24)
def stand(a,t,x,y,z,rz,seed=0,arms='down',lk=(0,0),gaze=(0,0),sway=1.,worry=.5,lean=0,mor={}):
    k=a.k; r=np.random.default_rng(seed); ph=r.uniform(0,6.28,6); G=a.rest(); w=math.sin(t*.62+ph[0])*.65+math.sin(t*.27+ph[1])*.5; hx=.016*w*k*sway; hy=.005*math.sin(t*.8+ph[2])*k; br=math.sin(2*math.pi*t/3.6+ph[3]); root=a.h('Hips').copy(); root[2]+=-a.floor-.010*k; root[0]+=hx; root[1]+=hy
    G['Hips']=Ry(-.020*w*sway)@Rz(.03*math.sin(t*.4+ph[4])*sway); G['LowerBack']=Ry(.010*w*sway)@Rx(.02+lean*.4); G['Spine']=Ry(.018*w*sway)@Rx(.03+.004*br+lean*.8); G['Spine1']=Ry(.022*w*sway)@Rz(.03*math.sin(t*.5+ph[5])*sway)@Rx(.02-.010*br+lean); 
    for b in a.bones:
        if b.startswith(('LeftSh','RightSh','Neck','Head')): G[b]=G['Spine1'].copy()
    G['LeftShoulder']=G['Spine1']@Ry(.03-.008*br); G['RightShoulder']=G['Spine1']@Ry(-.03+.008*br); G['LHipJoint']=G['Hips'];G['RHipJoint']=G['Hips']
    for sd,l in(('Left','LL'),('Right','RL')):
        s=1 if sd=='Left' else -1; f=a.h(sd+'Foot'); tg=np.array([s*.085*k,f[1]+(-.03 if s*(-1)**seed>0 else .03)*k,f[2]-a.floor]); a.ik(G,root,l,tg,(s*.25,-1,0)); G[sd+'Foot']=Rz(s*.22); G[sd+'ToeBase']=G[sd+'Foot']
    P=a.fk(G,root); 
    if arms=='down':
        for sd,l,s in(('Left','LA',1),('Right','RA',-1)): sh=P[a.I[sd+'Arm']]; a.ik(G,root,l,sh+np.array([s*.075*k,-.045*k+.01*math.sin(t*.7+ph[1]),-.515*k]),(s*.6,1,0)); a.hand(G,l[0])
    elif arms=='bundle':
        twist(G,Rx(-.07),UP); ch=a.fk(G,root)[a.I['Spine1']]; cen=ch+np.array([0,-.345*k,-.055*k+.004*br*k])
        for s,sg in(('L',1),('R',-1)): a.ik(G,root,s+'A',cen+np.array([sg*.235*k,.030*k,-.132*k]),(sg*.75,.45,-.7)); a.hand(G,s)
        a.bund=(cen,0)
    elif arms=='box':   # palms flat on both sides of a carton
        ch=a.fk(G,root)[a.I['Spine1']]; cen=ch+np.array([0,-.36*k,-.10*k+.004*br*k])
        for s,sg in(('L',1),('R',-1)): a.ik(G,root,s+'A',cen+np.array([sg*.232,.085*k,-.045*k]),(sg*.8,.6,-.7)); f=G[('Left' if sg>0 else 'Right')+'ForeArm']; a.hand(G,s,Rz(-sg*.18)@f)
        a.bund=(cen,0)
    elif arms=='quilt':
        cen=cradle(a,G,root,0,.004*br*k)
        a.bund=(cen,0)
    elif arms=='back':
        for s,sg in(('L',1),('R',-1)): a.ik(G,root,s+'A',(sg*.045*k,.175*k,P[0][2]+.02*k+(.03*k if sg>0 else 0)),(sg*1,.25,-.1)); a.hand(G,s)
    elif arms=='halt':   # palm raised
        sh=P[a.I['LeftArm']]; a.ik(G,root,'LA',sh+np.array([.06*k,.02*k,-.52*k]),(.6,1,0)); a.hand(G,'L'); u=ease(t/.9); sh=P[a.I['RightArm']]; tg=(sh+np.array([-.07*k,-.05*k,-.51*k]))*(1-u)+(sh+np.array([-.02*k,-.47*k,-.05*k+.01*math.sin(t*2)]))*u; a.ik(G,root,'RA',tg,(-.8,.2,-.7)); f=G['RightForeArm']; a.hand(G,'R',Rx(-1.15*u)@f)
    look(G,*lk); a.zfloor=z; a.apply(G,root,(x,y,z),rz,{'blink':blinkf(t,seed+3),'worry':worry,**mor},gaze)
    if arms in('bundle','quilt','box'): a.bund=(Rz(rz)@a.bund[0]+np.array([x,y,z]),rz)
def sit(a,t,x,y,z,rz,seat=.46,seed=0,fan=False,lk=(0,0),lean=.10,knee=0,spread=.13):
    k=a.k; r=np.random.default_rng(seed); ph=r.uniform(0,6.28,6); G=a.rest(); br=math.sin(2*math.pi*t/3.4+ph[0]); root=np.array([0,0,seat+.085*k]); G['Hips']=Rx(-.10); G['LHipJoint']=G['RHipJoint']=G['Hips']; G['LowerBack']=Rx(lean*.5); G['Spine']=Rx(lean+.004*br); G['Spine1']=Rx(lean*1.5-.010*br)@Rz(.03*math.sin(t*.6+ph[1]))
    for b in a.bones:
        if b.startswith(('LeftSh','RightSh','Neck','Head')): G[b]=G['Spine1'].copy()
    for sd,l,s in(('Left','LL',1),('Right','RL',-1)):
        tg=np.array([s*(spread+.02)*k,(-.44+knee*(s>0))*k,a.h(sd+'Foot')[2]-a.floor]); a.ik(G,root,l,tg,(s*.35,-1,.8)); G[sd+'Foot']=Rz(s*.28); G[sd+'ToeBase']=G[sd+'Foot']
    P=a.fk(G,root); a.ik(G,root,'LA',P[a.I['LeftLeg']]+np.array([0,.10*k,.075*k]),(1,.35,-.2)); a.hand(G,'L',rv((1,0,0),.35)@G['LeftForeArm'])
    if fan:
        sw=math.sin(t*5.6+ph[2]); sh=P[a.I['RightArm']]; w=sh+np.array([(.035+.06*sw)*k,-.36*k,(-.235+.02*math.cos(t*5.6+ph[2]))*k]); a.ik(G,root,'RA',w,(-1,.2,-.8)); a.hand(G,'R',rv((0,0,1),-.35*sw)@G['RightForeArm']); a.fanpose=(w,sw)
    else: a.ik(G,root,'RA',P[a.I['RightLeg']]+np.array([0,.10*k,.075*k]),(-1,.35,-.2)); a.hand(G,'R',rv((1,0,0),.35)@G['RightForeArm'])
    look(G,*lk); a.zfloor=z; a.apply(G,root,(x,y,z),rz,{'blink':blinkf(t,seed+3),'squint':.35},(0,.05))
    if fan and hasattr(a,'fan'):
        h=a.I['RightHand']; M_=a.R[h]@np.eye(3); c=a.Pw[h]; o=a.fan; Q=Rz(rz)@Ry(.30+.22*a.fanpose[1])@Rz(.55-.30*a.fanpose[1])@Rx(.30); o.matrix_world=Matrix.Translation(Vector(c+Rz(rz)@np.array([.02,-.055,-.01])*k))@Matrix(Q.tolist()).to_4x4()
def mkfan(a):
    def f():
        cyl('wood',(0,0,-.05),(0,0,.10),.007,(.34,.22,.11)); n=22
        V=[(0,0,.08)]+[(.125*math.sin(-1.9+3.8*i/n)*1.0,0,.215+.125*math.cos(-1.9+3.8*i/n)) for i in range(n+1)]; bt('paper').add(V,[(0,i,i+1) for i in range(1,n+1)],(.62,.50,.30))
    a.fan=group(f)
def spiral(L=1.02,r0=.045,r1=.150,turns=3.1,n=110,m=40):
    """a mattress rolled up and tied; ticking stripes, layers visible at the ends"""
    V=[];F=[];U=[];th=.032
    for i in range(n+1):
        t=i/n; a=2*math.pi*turns*t; rad=r0+(r1-r0)*t
        for s in(0,1):
            R_=rad+(th*.92 if s else 0)
            for j in range(m+1):
                x=(j/m-.5)*L; e=1-.10*abs(2*j/m-1)**8; tie=1-.10*math.exp(-((abs(x)-.27)/.022)**2)*(t>.62); V.append((x+.010*math.sin(a*1.7+3*t),R_*tie*e*math.cos(a),R_*tie*e*math.sin(a)*.93-.03*(2*j/m-1)**2)); U.append((j/m*.55,t*2))
    W_=m+1; q=lambda i,s,j:(i*2+s)*W_+j
    for i in range(n):
        for j in range(m): F+=[(q(i,1,j),q(i+1,1,j),q(i+1,1,j+1),q(i,1,j+1)),(q(i,0,j),q(i,0,j+1),q(i+1,0,j+1),q(i+1,0,j))]
        for j in(0,m): F.append((q(i,0,j),q(i+1,0,j),q(i+1,1,j),q(i,1,j)))
    F+=[(q(n,0,j),q(n,1,j),q(n,1,j+1),q(n,0,j+1)) for j in range(m)]
    o=bmesh('roll',np.array(V),np.full(len(F),4),np.array(F).ravel(),np.array([U[k] for f in F for k in f]),M['tick'],0); ca=o.data.color_attributes.new('tint','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.tile(np.array([.60,.55,.46,1],np.float32),len(V))); o.color=(1,1,1,1)
    def rope():
        for x in(-.27,.27):
            for k in range(28): a=2*math.pi*k/28;b=2*math.pi*(k+1)/28; R_=.170; cyl('cloth',(x,R_*math.cos(a),R_*.93*math.sin(a)-.008),(x,R_*math.cos(b),R_*.93*math.sin(b)-.008),.0065,(.36,.27,.16),seg=6)
    g=group(rope); o.parent=g; return g
def quilt():
    """folded quilt held against the chest"""
    V=[];F=[];U=[]
    for l in range(5):
        def fn(u,v,l=l): x=math.copysign(abs(u)**.8,u);y=math.copysign(abs(v)**.8,v); e=max(0,(1-abs(x)**8)*(1-abs(y)**8))**.3*(1+.10*math.sin(7*x+2*l)*math.sin(5*y+l)); return (x*(.200-.003*l)+.004*math.sin(6*y+3*l),-.052+l*.026+.0185*e,y*(.150-.003*l)+.004*math.sin(9*x+l))
        b=len(V); nu,nv=22,18
        for sg in(1,-1):
            c=len(V)
            for j in range(nv+1):
                for i in range(nu+1): p=fn(i/nu*2-1,j/nv*2-1); V.append((p[0],-(-.052+l*.026)+(-(p[1]-(-.052+l*.026)))*sg,p[2])); U.append((i/nu*.6+l*.13,j/nv*.45))
            for j in range(nv):
                for i in range(nu): a=c+j*(nu+1)+i; F.append((a,a+1,a+nu+2,a+nu+1) if sg>0 else (a,a+nu+1,a+nu+2,a+1))
    o=bmesh('quilt',np.array(V),np.full(len(F),4),np.array(F).ravel(),np.array([U[k] for f in F for k in f]),M['bl1'],0); ca=o.data.color_attributes.new('tint','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.ones(len(V)*4,np.float32)); return o
def place(o,b,tilt=0): o.matrix_world=Matrix.Translation(Vector(b[0]))@Matrix.Rotation(b[1],4,'Z')@Matrix.Rotation(tilt,4,'X')
def on_bone(a,o,b): h=a.I[b]; o.matrix_world=Matrix.Translation(Vector(a.Pw[h]))@Matrix(a.R[h].tolist()).to_4x4()@Matrix.Translation(Vector(-a.H[h]))
def helmet(a):
    e=(a.d['eye_l'][:3]+a.d['eye_r'][:3])/2; k=a.k; c=(0,e[1]+.088*k,e[2]+.040*k)
    def f():
        pr=[(.100,.000),(.128,-.008),(.130,-.003),(.106,.010),(.104,.030),(.101,.060),(.092,.092),(.074,.118),(.046,.136),(.016,.144),(.012,.156),(0,.158)]; n=40; V=[];F=[]
        for r,z in pr:
            for i in range(n): q=2*math.pi*i/n; V.append((c[0]+r*k*math.cos(q)*.90,c[1]+r*k*math.sin(q)*1.14-(.006*k if z<0 else 0),c[2]+z*k-.022*k*max(0,-math.sin(q))*(z<.005)))
        for j in range(len(pr)-1):
            for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        bt('cloth').add(V,F,(.020,.026,.045),True)
        for i in range(n): q=2*math.pi*i/n;q2=2*math.pi*(i+1)/n; g=lambda q:(c[0]+.106*k*math.cos(q)*.90,c[1]+.106*k*math.sin(q)*1.14,c[2]+.020*k); cyl('paint',g(q),g(q2),.006*k,(.010,.010,.012),seg=6)
        for i in range(8): q=2*math.pi*i/8; cyl('brass',(c[0]+.024*k*math.cos(q),c[1]-.123*k,c[2]+.055*k+.030*k*math.sin(q)),(c[0]+.024*k*math.cos(q+.785),c[1]-.123*k,c[2]+.055*k+.030*k*math.sin(q+.785)),.004*k,(.6,.44,.18),seg=6)
        ball('brass',(c[0],c[1]-.120*k,c[2]+.055*k),.020*k,(.62,.46,.2),(1,.3,1.2))
    g=group(f); return g
