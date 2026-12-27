env('studio_small_03_1k',.6,1.0,*BG); EXPO=-.05; studio(.30,(0,0,1.1),.8); B=BSuit('pil',.014); os.environ['TMB']='30'; MT['flm']=flamemat('flm',7.,False) or MT.get('flm'); FL=[Flame('flm',.42+.12*(i%3),.050,i*1.7) for i in range(26)]; FP=[point((0,0,0),0,(1,.45,.12),.15) for _ in range(2)]; SM=[Flame('flm',.17,.026,i*2.1) for i in range(7)]; RG=ob(P_().tube('redem',[(.12*math.cos(a),0,.12*math.sin(a)) for a in L_(0,2*pi,50)],.008,10,False).make('ring')); fr=np.random.default_rng(3).uniform(-1,1,(26,3))
def pose(t,L,R): act(B.P.a,t,(0,0,0),0.,L=np.array(L),R=np.array(R),feet=((.19,-.03),(-.19,.03)),seed=2,lk=(0,.15)); B.show(True); B.set()
def h1(t,x,u):
    pose(t,(.50,-.22,1.0),(-.50,-.22,1.0)); hide([RG]+[s.o for s in SM]); k=smooth((t-197.0)/1.0)
    for i,f in enumerate(FL): a=2*pi*i/26; hide([f.o],k<.02); f.set(t+i*.3,k*(.9+.5*abs(fr[i,0]))); f.o.location=(.62*math.cos(a)*(1+.12*fr[i,1]),.05+.46*math.sin(a)*(1+.1*fr[i,2]),.05+1.0*((i*.37)%1)*(math.sin(a)>-.2)*.55)
    FP[0].location=(-.6,-.7,.6); FP[1].location=(.7,.5,1.); [setattr(p.data,'energy',(34+7*math.sin(t*17+i))*k) for i,p in enumerate(FP)]; q=smooth(u); cu((-.7+.7*q,-3.7+.4*q,1.25),(0,0,1.02),36,t)
ANIM['h1']=h1
def h2(t,x,u):
    pose(t,(.42,-.34,1.12),(-.50,-.12,1.0)); hide([f.o for f in FL]); h=B.hands[0]; E=np.array(B.P.a.Pw[B.P.a.I['LeftForeArm']]); d=(h-E)/np.linalg.norm(h-E); c=h-d*.045; k=smooth((t-206.7)/.5); s=max(0,min(1.1,bump(t,205.5,11,8)))*(1-smooth((t-206.9)/.3)); hide([RG],s<.02); RG.location=c; RG.scale=(max(.01,s),)*3; RG.rotation_euler=(0,0,.35)
    e1=np.cross(d,[0,0,1.]); e1/=np.linalg.norm(e1); e2=np.cross(e1,d)
    for i,f in enumerate(SM): a=2*pi*i/7; hide([f.o],k<.02); f.set(t+i*.3,k*(.8+.4*math.sin(i*2.)**2)); f.o.location=c+d*.02+(e1*math.cos(a)+e2*math.sin(a))*.060
    FP[0].location=c+[0,-.25,.1]; FP[0].data.energy=2.6*k*(1+.2*math.sin(t*19)); FP[1].data.energy=0; q=smooth(u); cu((.62-.12*q,-1.55+.15*q,1.30),(c[0]-.02,c[1],c[2]+.02),40,t,1.)
ANIM['h2']=h2
