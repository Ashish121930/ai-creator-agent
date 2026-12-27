"""gas soaking into a body"""
env('studio_small_03_1k',.6,1.0,*BG); EXPO=-.1; studio(.75,(0,0,1.2)); os.environ['TMB']='30'; sm('xbod',(.20,.50,.95),.35,emit=(.05,.22,.7,.30)); XF=mix_fade(MT['xbod']); XF.default_value=.12; sm('lung9',(.86,.30,.28),.42,nor='leather_n',ns=5,nst=.35,coat=.35); sm('hrt',(.62,.03,.025),.4,coat=.5); em('ves',(1,.05,.03),.9); em('gdot',(.45,.92,1.),1.8); sm('bone',(.82,.78,.68),.5); sm('fatt',(.95,.72,.22),.5,alpha=.55,emit=(1,.6,.1,.25)); em('hot',(1,.30,.05),2.2); em('jnt',(.6,.95,1.),1.6); em('o2',(.25,1.,.45),1.8)
M=Pax('pil'); a_=M.a; 
for n,p in a_.parts.items():
    if n=='body' or 'suit' in n or 'shoe' in n: p[0].data.materials.clear(); p[0].data.materials.append(MT['xbod'])
    else: p[0].hide_render=True
PO=act(a_,0.,(0,0,0),0.,L=np.array([.50,-.10,.98]),R=np.array([-.50,-.10,.98]),lk=(0,-.05),seed=2,feet=((.15,0),(-.15,0))); J=lambda b:np.array(a_.Pw[a_.I[b]],float); C=J('Spine1')+[0,-.035,.075]; LG=[]
for s in(-1,1):
    p=P_(); sp=lambda c,r:p.lathe('lung9',[(math.sin(q),-math.cos(q)) for q in L_(0,pi,18)],24,Matrix.Translation(c)@Matrix.Diagonal((*r,1))); sp((0,0,-.03),(.058,.062,.105)); sp((-s*.012,0,.065),(.042,.048,.068)); sp((s*.012,.005,-.095),(.054,.058,.052)); o=ob(p.make('lung')); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.007; m.use_smooth_shade=True; q=o.modifiers.new('s','SMOOTH'); q.factor=.6; q.iterations=8; o.location=C+[s*.068,0,0]; LG.append(o)
HR=ob(ball_g(.045) if 'ball_g' in globals() else P_().lathe('hrt',[(.045*math.sin(q),-.055*math.cos(q)) for q in L_(0,pi,18)],22).make('h')); HR.location=C+[.02,-.045,-.05]; W=[]; H=C+[.02,-.03,-.04]
def path(*P): W.append(resample([np.array(q,float) for q in P],[1]*len(P),60)[0])
for sd,s in(('Left',1),('Right',-1)): path(H,J(sd+'Arm')+[0,-.02,0],J(sd+'ForeArm')+[0,-.02,0],J(sd+'Hand')); path(H,J('Hips')+[s*.04,-.03,.05],J(sd+'UpLeg')+[0,-.02,-.05],J(sd+'Leg')+[0,-.02,0],J(sd+'Foot')); path(H,J(sd+'Arm')+[-s*.10,-.02,.03],J(sd+'ForeArm')*.3+J(sd+'Arm')*.7+[0,.02,0],J(sd+'Hand')*.4+J(sd+'ForeArm')*.6); path(H,J('Hips')+[s*.09,0,.10],J(sd+'Leg')*.5+J(sd+'UpLeg')*.5+[s*.03,.02,0],J(sd+'Foot')*.3+J(sd+'Leg')*.7+[s*.02,.02,0])
path(H,J('Neck')+[.03,0,0],J('Head')+[.03,-.02,.08]); path(H,J('Neck')+[-.03,0,0],J('Head')+[-.03,-.02,.08]); p=P_(); [p.tube('ves',V,list(L_(.0085,.0035,60)),8) for V in W]; VS=ob(p.make('ves')); JNT=[J(b)+[0,-.02,0] for b in('LeftArm','RightArm','LeftForeArm','RightForeArm','LeftLeg','RightLeg','LeftUpLeg','RightUpLeg')]; FAT=[(ob(P_().lathe('fatt',[(r*math.sin(q),-r*1.2*math.cos(q)) for q in L_(0,pi,16)],20).make('f')),c) for r,c in((.050,J('Hips')+[.115,-.02,.11]),(.050,J('Hips')+[-.115,-.02,.11]),(.055,J('LeftUpLeg')+[.045,.0,-.09]),(.055,J('RightUpLeg')+[-.045,.0,-.09]))]; JG=[(ob(P_().lathe('jnt',[(.032*math.sin(q),-.032*math.cos(q)) for q in L_(0,pi,14)],18).make('j')),c) for c in JNT]
N=1500; q9=np.random.default_rng(3).uniform(0,1,(N,5)); n9=np.random.default_rng(4).normal(0,1,(N,3)); n9/=np.linalg.norm(n9,axis=1)[:,None]; GD=Dots('gdot',.0060,N,1); VV=np.array(W); OD=Dots('o2',.0066,500,1); AIRP=np.stack([1.1*(q9[:,0]*2-1),.05+.5*q9[:,1],.05+2.1*q9[:,2]],1)
def gas(t,lung=1.,blood=0.,fat=0.,jnt=0.,amb=0.):
    """share of the dots in each place, 0..1"""
    P=np.full((N,3),-99.); i=0
    k=260; s=n9[:k]*(q9[:k,3:4]**.4)*np.array([.046,.045,.095]); c=np.where((np.arange(k)%2)[:,None]==0,C+np.array([.068,0,-.02]),C+np.array([-.068,0,-.02])); P[:k]=np.where(q9[:k,4:5]<lung,c+s+.003*np.sin(t*6+q9[:k,:3]*30),-99)
    a=k; k=700; u=(q9[a:a+k,0]+t*.10*(.6+.8*q9[a:a+k,1]))%1; u=u*min(1,blood*1.0); ix=(u*59).astype(int); f=(u*59-ix)[:,None]; w=np.arange(k)%len(W); A0=VV[w,ix]; A1=VV[w,np.minimum(59,ix+1)]; P[a:a+k]=np.where(q9[a:a+k,4:5]<min(1,blood*1.2),A0*(1-f)+A1*f+n9[a:a+k]*.007,-99)
    a+=k; k=220; fc=np.array([c for _,c in FAT])[np.arange(k)%4]; P[a:a+k]=np.where(q9[a:a+k,4:5]<fat,fc+n9[a:a+k]*(q9[a:a+k,3:4]**.4)*.050,-99)
    a+=k; k=160; jc=np.array(JNT)[np.arange(k)%8]; P[a:a+k]=np.where(q9[a:a+k,4:5]<jnt,jc+n9[a:a+k]*(q9[a:a+k,3:4]**.4)*.034,-99)
    a+=k; k=N-a; P[a:]=np.where(q9[a:,4:5]<amb,AIRP[a:]+.03*np.sin(t*2+q9[a:,:3]*20),-99); GD.set(P)
OFF=np.full((500,3),-99.); HW=[ob(P_().tube('hot',resample([(0,0,0),(.03,0,.06),(-.03,0,.13),(.02,0,.20),(0,0,.27)],[1]*5,30)[0],[.003+.007*math.sin(pi*k/29) for k in range(30)],10).make('hw')) for _ in range(16)]
def base(t,v=1.,f=0.,j=0.): VS.hide_render=v<=0; [(hide([o],f<.02),setattr(o,'location',c),setattr(o,'scale',(max(.02,f),)*3)) for o,c in FAT]; [(hide([o],j<.02),setattr(o,'location',c),setattr(o,'scale',(max(.02,j)*(1+.12*math.sin(t*6)),)*3)) for o,c in JG]; hide(HW); OD.set(OFF); b=1+.03*math.sin(t*2); [setattr(o,'scale',(b,b,b)) for o in LG]; h=1+.10*max(0,math.sin(t*7)); HR.scale=(h,h,h); XF.default_value=.12
cam_=lambda c,r,az,el,lens,t: view(orbit(c,r,az,el)+hand(t,2),V3(c),lens)
def c1(t,x,u): base(t,1.); gas(t,1.,smooth((t-43.0)/2.2),0,0,.8); q=smooth(u); cam_((0,0,1.36),3.0-.55*q,-.45+.3*q,.05,42,t)
ANIM['c1']=c1
def c2(t,x,u): f=bump(t,47.85,9,7); j=bump(t,48.65,9,7); base(t,1.,.0+f*.9*(t>47.8),j*(t>48.6)); gas(t,1.,1.,smooth((t-47.8)/.6),smooth((t-48.6)/.6),.5); q=smooth(u); cam_((0,0,1.20-.12*q),3.0+.9*q,-.15+.25*q,.04,42,t)
ANIM['c2']=c2
def c6(t,x,u): k=smooth((t-70.2)/3.6); base(t,1.,.9,.8); gas(t,1.,1.,.35+.65*k,.35+.65*k,.7); q=smooth(u); cam_((.0,0,1.02),4.3-.4*q,.35-.5*q,.04,42,t)
ANIM['c6']=c6
def e1(t,x,u):
    base(t,1.); gas(t,1.,.4,0,0,1.); q=smooth(u)
    for i,o in enumerate(HW): f=((i*.618+t*.42)%1); s=(-1,1)[i%2]; hide([o],False); z=.55+1.15*((i*.37)%1); o.location=(s*(.24+.55*f),-.05,z+.12*f); o.rotation_euler=(0,s*1.25,0); g=math.sin(pi*f); o.scale=(1.1*g+.01,)*3
    cam_((0,0,1.22),3.35-.25*q,-.3+.3*q,.04,42,t)
ANIM['e1']=e1
def j6(t,x,u):
    base(t,1.); gas(t,0,0,0,0,0); k=smooth((t-274.3)/1.8); u_=(q9[:500,0]+t*.06*(1-.5*smooth(x/3)))%1; ix=(u_*59).astype(int); w=np.arange(500)%len(W); P=VV[w,ix]+n9[:500]*.009; P[q9[:500,4]>.22+.78*k]=(-99,-99,-99); OD.set(P); b=1+.02*math.sin(t*.9); [setattr(o,'scale',(b,b,b)) for o in LG]; h=1+.10*max(0,math.sin(t*3.0)); HR.scale=(h,h,h); q=smooth(u); cam_((0,0,1.30),3.2-.4*q,.4-.6*q,.04,42,t)
ANIM['j6']=j6
