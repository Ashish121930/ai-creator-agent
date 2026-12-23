# London Bridge, winter 1282: the ice takes five arches
EXPO=1.55; PIT=7.6; NSP=19; X0=-PIT*NSP/2; TOPZ=7.4; BW=6.0
blocks('msn',.8,.5,.03); STB=(.29,.275,.25)
def archz(dx): # dx from the middle of the opening; pointed arch 5 m wide
    a=abs(dx)/2.45
    return -9 if a>1 else 2.3+3.2*(1-a**1.75)**.62
def openw(z): return 0 if z>5.5 else 2.45 if z<2.3 else 2.45*(1-((z-2.3)/3.2)**(1/.62))**(1/1.75)
FALL=range(8,13); BL=[]  # falling blocks: centre, 8 vertices
rg=random.Random(7)
def span(i,falling):
    xm=X0+PIT*(i+.5); nx=11; w=PIT/nx; rows=15; h=TOPZ/rows
    for r_ in range(rows):
        z0=r_*h; off=(r_%2)*.5*w
        for c_ in range(nx+1):
            a=xm-PIT/2+c_*w-off; b=a+w; a=max(a,xm-PIT/2); b=min(b,xm+PIT/2)
            if b-a<.05: continue
            wa,wb=openw(z0+.004),openw(z0+h-.004); q0,q1=[a,b],[a,b]; bad=False
            for q,w_ in((q0,wa),(q1,wb)):
                l_,r__=xm-w_,xm+w_
                if q[0]>=l_ and q[1]<=r__: q[0]=q[1]=None
                elif q[0]<l_<q[1] and q[1]<=r__: q[1]=l_
                elif q[0]>=l_ and q[0]<r__<q[1]: q[0]=r__
            if q1[0] is None and q0[0] is None: continue
            if q0[0] is None: e_=q1[1] if q1[0]>xm else q1[0]; q0=[e_-.004,e_+.004]
            if q1[0] is None: e_=q0[1] if q0[0]>xm else q0[0]; q1=[e_-.004,e_+.004]
            for yk in range(3):
                y0=-BW/2+yk*BW/3+rg.uniform(-.03,.03)*(yk==0); y1=-BW/2+(yk+1)*BW/3; j=rg.uniform(-.045,.0) if yk==0 else (rg.uniform(0,.045) if yk==2 else 0); ya,yb=(y0+j,y1) if yk<2 else (y0,y1+j)
                V=[(q0[0],ya,z0),(q0[1],ya,z0),(q0[1],yb,z0),(q0[0],yb,z0),(q1[0],ya,z0+h),(q1[1],ya,z0+h),(q1[1],yb,z0+h),(q1[0],yb,z0+h)]; col=jit(STB,.22)
                if falling and z0>1.4+abs(rg.gauss(0,.35))+(1.6 if (i==FALL[0] and c_<2) or (i==FALL[-1] and c_>nx-3) else 0): BL.append((V,col))
                else: bt('msn').add([Vector(v) for v in V],CF,col)
def ring(i,falling):
    xm=X0+PIT*(i+.5); P=[]
    for z in np.linspace(.9,5.5,60): P.append((openw(z),z))
    P=[(-w,z) for w,z in P]+[(w,z) for w,z in P[::-1]]; P=np.array(P); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=27; g=np.linspace(0,d[-1],n+1); Q=np.stack([np.interp(g,d,P[:,0]),np.interp(g,d,P[:,1])],1); T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); N_=np.stack([-T[:,1],T[:,0]],1); O=Q+N_*.52; Q=Q-N_*.03
    for k in range(n):
        for yk in range(3):
            y0=-BW/2+yk*BW/3-(.09 if yk==0 else 0); y1=-BW/2+(yk+1)*BW/3+(.09 if yk==2 else 0); a,b,c_,e=Q[k],Q[k+1],O[k+1],O[k]; V=[(xm+a[0],y0,a[1]),(xm+b[0],y0,b[1]),(xm+b[0],y1,b[1]),(xm+a[0],y1,a[1]),(xm+e[0],y0,e[1]),(xm+c_[0],y0,c_[1]),(xm+c_[0],y1,c_[1]),(xm+e[0],y1,e[1])]; col=jit((.33,.315,.285),.16)
            if falling and min(v[2] for v in V)>1.9: BL.append((V,col))
            else: bt('stone').add([Vector(v) for v in V],CF,col)
for i in range(NSP): span(i,i in FALL); ring(i,i in FALL)
SN=(.62,.70,.80)
for i in range(NSP+1): # starlings: boat-shaped rafts of oak piles, iced over
    x=X0+PIT*i; P_=[(2.1,-6.2),(2.1,6.2),(0,10.5),(-2.1,6.2),(-2.1,-6.2),(0,-10.5)]; n=6
    for a,b in zip(P_,P_[1:]+P_[:1]):
        L_=math.hypot(b[0]-a[0],b[1]-a[1]); m=int(L_/.34)
        for q in range(m): u=(q+.5)/m; cyl('wood',(x+a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,-1),(x+a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,.95+rg.uniform(-.15,.2)),.17,jit((.075,.058,.045),.25),seg=8)
    V=[(x+p[0]*.93,p[1]*.95,.92) for p in P_]+[(x,0,1.12)]; bt('snow_').add(V,[(k,(k+1)%6,6) for k in range(6)],SN,True) if 'snow_' in M else None
M['snow_']=pbr('snow_',rough=.75,noise=.10,nscale=2,bump=.03,bscale=9,sss=.0,spec=.3)
for i in range(NSP+1):
    x=X0+PIT*i; V=[(x+2.05*math.cos(t_)*(1 if abs(math.sin(t_))<.7 else .5),9.8*math.sin(t_),.95) for t_ in np.linspace(0,2*pi,20)[:-1]]+[(x,0,1.25)]; bt('snow_').add(V,[(k,(k+1)%19,19) for k in range(19)],SN,True)
# road, parapets, houses (none over the arches that fall)
def onsp(i): return X0+PIT*i
fx0,fx1=onsp(FALL[0]),onsp(FALL[-1]+1)
for a,b in((X0,fx0),(fx1,-X0)):
    for s in(-1,1): box('msn',((a+b)/2,s*(BW/2-.2),TOPZ+.45),(b-a,.4,.9),STB); box('snow_',((a+b)/2,s*(BW/2-.2),TOPZ+.95),(b-a,.5,.12),SN)
    box('snow_',((a+b)/2,0,TOPZ+.05),(b-a,BW-.8,.12),SN)
def house(x,w,d,h,y,lit):
    z=TOPZ-.2; box('plaster',(x,y,z+h/2),(w,d,h),jit((.36,.31,.24),.15)); f=y-d/2 if y<0 else y+d/2
    for q in np.linspace(-w/2,w/2,max(3,int(w/1.0))): box('beam',(x+q,f,z+h/2),(.16,.12,h),(.06,.042,.03))
    for q in(.03,.5,.97): box('beam',(x,f,z+h*q),(w,.13,.17),(.06,.042,.03))
    rh=w*.62
    for s in(-1,1): # gable to the river
        qn=Matrix.Rotation(s*math.atan2(rh,w/2),3,'Y'); ln=math.hypot(rh,w/2)+.35; box('snow_',(x+s*w/4,y,z+h+rh/2+.05),(ln,d+.7,.20),SN,rot=qn)
    for yy in(y-d/2,y+d/2): bt('plaster').add([(x-w/2,yy,z+h),(x+w/2,yy,z+h),(x,yy,z+h+rh)],[(0,1,2)],(.33,.28,.22))
    for zz in(.30,.70):
        for q in(-.24,.24):
            l_=rg.random()<lit; box('win' if l_ else 'iron',(x+q*w,f-(.07 if y<0 else -.07),z+h*zz),(.55,.04,.75),(1,1,1) if l_ else (.012,.014,.02)); box('beam',(x+q*w,f-(.09 if y<0 else -.09),z+h*zz),(.05,.05,.8),(.06,.042,.03))
for a,b in((X0+3,fx0-1.6),(fx1+1.6,-X0-3)):
    x=a
    while x<b-3:
        w=rg.uniform(3.6,5.4)
        if rg.random()<.86:
            for y in(-2.6,2.6): house(x+w/2,w*.95,3.0,rg.uniform(4.2,7.2),y,.22)
        x+=w+rg.uniform(.1,.9)
# chapel on the great pier, just left of the gap
cx_=onsp(FALL[0])-9.2; 
# far bank
for i in range(70): x=rg.uniform(-150,150); y=rg.uniform(70,120); h=rg.uniform(4,9); w=rg.uniform(5,9); box('plaster',(x,y,h/2),(w,6,h),(.06,.055,.05)); bt('snow_').add([(x-w/2-.3,y-3.3,h),(x+w/2+.3,y-3.3,h),(x,y-3.3,h+w*.6),(x-w/2-.3,y+3.3,h),(x+w/2+.3,y+3.3,h),(x,y+3.3,h+w*.6)],[(0,1,2),(1,4,5,2),(0,2,5,3)],(.35,.42,.52)); (rg.random()<.3) and box('win',(x,y-3.05,h*.5),(.6,.05,.8),(1,1,1))
for s in(-1,1): box('ground',(0,s*0+95,.6),(420,60,2.2),(.30,.36,.44))
flush()
# water and ice
wm=pbr('wat',rough=.10,noise=.15,nscale=.3,bump=.06,bscale=1.1,spec=.6); M['wat']=wm; box('wat',(0,20,-.35),(420,240,.1),(.006,.011,.018)); flush()
ig=np.random.default_rng(5); PL_=[]
def plates():
    s_=2.7; n=0
    for iy in range(-17,19):
        for ix in range(-28,29):
            c=np.array([(ix+(iy%2)*.5)*s_,iy*s_*.87])+ig.uniform(-.45,.45,2); 
            if c[1]>-2 and c[1]<3 : pass
            m=ig.integers(5,8); a=np.sort(ig.uniform(0,2*pi,m)+0)*1.; a=np.linspace(0,2*pi,m,endpoint=False)+ig.uniform(-.25,.25,m); r_=s_*ig.uniform(.42,.60,m); PL_.append((c,np.stack([r_*np.cos(a),r_*np.sin(a)],1),ig.uniform(.16,.38),ig.uniform(0,6.28,3),ig.uniform(.3,1)))
plates()
IV=[];IF=[];IC=[]; IDX=[]
for c,p,th,ph,q in PL_:
    b=len(IV); m=len(p); IDX.append((b,m)); IV+= [(0,0,0)]*(2*m+1); IF+=[(b+k,b+(k+1)%m,b+2*m) for k in range(m)]+[(b+m+k,b+m+(k+1)%m,b+(k+1)%m,b+k) for k in range(m)]; 
im_=bpy.data.meshes.new('ice'); im_.from_pydata(IV,[],IF); im_.materials.append(M['snow_']); ca=im_.color_attributes.new('tint','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.tile(np.array([.46,.56,.66,1],np.float32),len(IV))); io_=bpy.data.objects.new('ice',im_); S.collection.objects.link(io_)
PX=np.array([X0+PIT*i for i in range(NSP+1)])
def ice(t,push):
    V=np.zeros((len(IV),3))
    for (c,p,th,ph,q),(b,m) in zip(PL_,IDX):
        y=c[1]+.42*t+push*q*.8; x=c[0]+.10*math.sin(t*.5+ph[0]); near=math.exp(-((y+9.5)/4.5)**2)*(1+.8*push); d=np.abs(PX-x).min(); jam=near*math.exp(-(d/2.6)**2); tx=(.05*math.sin(t*.9+ph[1])+.55*jam*q*math.sin(ph[2])); ty=.05*math.cos(t*.8+ph[2])+.60*jam*q; z=.02+.035*math.sin(t*1.1+ph[0])+1.0*jam*q; e=np.c_[p[:,0]+x,p[:,1]*math.cos(ty)+y,z+p[:,1]*math.sin(ty)+p[:,0]*math.sin(tx)]; V[b:b+m]=e; V[b+m:b+2*m]=e-np.array([0,0,th]); V[b+2*m]=(x,y,z+.03)
    im_.vertices.foreach_set('co',V.astype(np.float32).ravel()); im_.update()
# falling masonry
BV=np.array([b[0] for b in BL],float); BC=BV.mean(1); bm_=bpy.data.meshes.new('fall'); bm_.from_pydata(BV.reshape(-1,3).tolist(),[],[tuple(8*i+q for q in f) for i in range(len(BL)) for f in CF]); FM=pbr('msnf',rough=.9,noise=.30,nscale=.9,bump=.03,bscale=9); bm_.materials.append(FM); ca=bm_.color_attributes.new('tint','FLOAT_COLOR','CORNER'); ca.data.foreach_set('color',np.repeat(np.array([(*b[1],1) for b in BL],np.float32),24,0).ravel()); bo_=bpy.data.objects.new('fall',bm_); S.collection.objects.link(bo_)
sg_=np.random.default_rng(12); NB_=len(BL); sp_=(BC[:,0]-fx0)/PIT; ISP=np.clip(sp_.astype(int),0,4); ORD=np.array([1.75,.95,.30,1.35,2.25]); mid=np.abs(sp_-ISP-.5)*2
REL=ORD[ISP]+.45*mid**1.3+.30*np.clip((BC[:,2]-5)/2.5,0,1)*(.4+.6*mid)+sg_.uniform(0,.13,NB_)+.10*(BC[:,1]>1)
AX_=sg_.normal(size=(NB_,3)); AX_/=np.linalg.norm(AX_,axis=1,keepdims=True); OM=sg_.uniform(.4,3.2,NB_); VEL=np.c_[sg_.normal(0,.45,NB_),sg_.uniform(-.2,1.5,NB_),sg_.uniform(-.6,.1,NB_)]
HIT=REL+np.sqrt(2*np.maximum(BC[:,2],.1)/9.8)
hi_=sg_.choice(NB_,min(NB_,420),replace=False); ND=34; dv=np.stack([sg_.normal(0,1.5,(len(hi_),ND)),sg_.normal(0,1.5,(len(hi_),ND)),sg_.uniform(2.,8.5,(len(hi_),ND))],-1); dr_=sg_.uniform(.008,.034,(len(hi_),ND)); nd=len(hi_)*ND; dm_=bpy.data.meshes.new('spray'); dm_.from_pydata(np.zeros((nd*4,3)).tolist(),[],[tuple(4*i+q for q in f) for i in range(nd) for f in((0,1,2),(0,2,3),(0,3,1),(1,3,2))]); dm_.materials.append(flakemat()); do_=bpy.data.objects.new('spray',dm_); S.collection.objects.link(do_)
def collapse(t):
    a=np.clip(t-REL,0,None); wob=np.clip((t-REL+.5)/.5,0,1)*(a==0); c=BC+VEL*a[:,None]+np.array([0,0,-4.9])*(a**2)[:,None]; c[:,2]-=.05*wob; c[:,0]+=.018*wob*np.sin(t*60+BC[:,2]*3); und=np.clip(-c[:,2],0,None); c[:,2]=np.where(c[:,2]<-.3,-.3-(-.3-c[:,2])*.35,c[:,2]); th=OM*a; q=BV-BC[:,None]; k=AX_[:,None]; ct,st=np.cos(th)[:,None,None],np.sin(th)[:,None,None]; q=q*ct+np.cross(np.broadcast_to(k,q.shape),q)*st+k*(q*k).sum(-1,keepdims=True)*(1-ct); bm_.vertices.foreach_set('co',(q+c[:,None]).astype(np.float32).ravel()); bm_.update()
    b=(t-HIT[hi_])[:,None]; al=(b>0)&(b<2); b=np.clip(b,0,2); p=(BC[hi_]+VEL[hi_]*(HIT-REL)[hi_][:,None])[:,None]*np.array([1,1,0])+dv*b[...,None]+np.array([0,0,-4.9])*(b**2)[...,None]; s=dr_*al*(p[...,2]>-.1); ic=np.array([(0,0,1),(.94,0,-.33),(-.47,.82,-.33),(-.47,-.82,-.33)]); V=p[:,:,None]+ic[None,None]*s[...,None,None]*np.array([1,1,1.5]); dm_.vertices.foreach_set('co',V.astype(np.float32).ravel()); dm_.update()
# mist thrown up by the fall
MST=[]
for i in range(5):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=24,ring_count=12); o=bpy.context.object; m,nt=mat('mist%d'%i); n=nt.nodes;l=nt.links; tc=n.new('ShaderNodeTexCoord'); ln=n.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; l.new(tc.outputs['Object'],ln.inputs[0]); a=n.new('ShaderNodeMapRange'); a.interpolation_type='SMOOTHERSTEP'; a.inputs[1].default_value=1; a.inputs[2].default_value=0; l.new(ln.outputs['Value'],a.inputs[0]); z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=2.4; z.inputs['Detail'].default_value=6; z.inputs['Distortion'].default_value=.6; l.new(tc.outputs['Object'],z.inputs[0]); b=n.new('ShaderNodeMapRange'); b.inputs[1].default_value=.45; b.inputs[2].default_value=.70; l.new(z.outputs[0],b.inputs[0]); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(a.outputs[0],mu.inputs[0]); l.new(b.outputs[0],mu.inputs[1]); m2=n.new('ShaderNodeMath'); m2.operation='MULTIPLY'; l.new(mu.outputs[0],m2.inputs[0]); pv=n.new('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value=(.95,.97,1,1); l.new(m2.outputs[0],pv.inputs['Density']); q=n.new('ShaderNodeOutputMaterial'); l.new(pv.outputs[0],q.inputs['Volume']); o.data.materials.append(m); MST.append((o,m2.inputs[1],ORD[i]+1.0,fx0+PIT*(i+.5)))
def mist(t):
    for o,d,t0,x in MST: a=t-t0; o.hide_render=bool(a<=.05); a=max(a,.05); g=1.4+3.6*(1-math.exp(-a*1.3)); o.location=(x,-.8,g*.42); o.scale=(g*1.15,g*1.05,g*.72); d.default_value=.95*math.exp(-a*.55)*min(1,a/.3)
SNW=Snow(26000,(-40,-34,0),(45,16,20),(2.6,1.2,-2.4),r=(.008,.020),near=3.); SNN=Snow(900,(-20,-34,0),(8,-22,7),(2.6,1.2,-2.4),r=(.003,.006),seed=4,near=1.2)
light('SUN',(-60,40,55),(0,0,0),1.9,(.55,.70,1),.02); light('AREA',(-30,-50,30),(0,0,4),9000,(.40,.55,.9),20); sky((.022,.034,.062),(.005,.009,.019),1.)
def s5a(t,f): tt=t; ice(tt,0); collapse(-1); mist(-9); SNW.update(t); SNN.update(t); u=t/2.2; view(mix3((-19.5,-31.5,1.9),(-17.5,-30.0,2.1),u),(3,0,5.6),30,8,34,t,.01)
def s5b(t,f): tt=t+2.2; ice(tt,ease((t-.2)/2.5)); collapse(t-.35); mist(t-.35); SNW.update(tt); SNN.update(tt); q=.05*math.exp(-abs(t-1.9))*math.sin(t*47)+.04*math.exp(-abs(t-2.7))*math.sin(t*53); u=t/4.2; view(mix3((-8.5,-23.5,2.3),(-6.6,-21.5,2.7),u)+Vector((0,0,q)),Vector((1.8,0,4.1+q)),27,8,24,t,.02)
ANIM['s5a']=s5a; ANIM['s5b']=s5b
