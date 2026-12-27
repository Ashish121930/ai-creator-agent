env('studio_small_03_1k',.85,1.0,(.030,.110,.34),(.006,.018,.075)); EXPO=-.2; area((2.6,-3.4,6.9),(0,-.6,4.4),1.4,240,(1,.95,.88)); area((-3,-2.8,5.4),(0,-.6,4.3),1.4,170,(.5,.72,1)); area((1.6,3.,6.),(0,-.6,4.3),1.2,150,(1,.8,.6))
H=ka50(); FL=[]; SK=Streaks('spk',260,.0045); rq=np.random.default_rng(4).normal(0,1,(260,4)); PF=Puffs(66,(.55,.53,.50),.3); pq=np.random.default_rng(6).uniform(-1,1,(66,4)); LT=point((0,-.6,4.3),0,(1,.6,.25),.2); FB=[ob(P_().lathe('flash',[(math.sin(a),-math.cos(a)) for a in np.linspace(0,pi,14)],20).make('fb')) for _ in range(6)]
T0=24.22
def c3(t,x,u):
    tt=t if t<T0 else T0+(t-T0)*.42; a=.35+.55*2*pi*(min(t,T0)-23.55)*.35; H.spin(a,False); y=tt-T0; root=[]
    for r,z,d in((H.rot[0],3.68,1),(H.rot[1],4.78,-1)):
        for i in range(3): th=(a)*d+2*pi*i/3; root.append((np.array([.60*math.cos(th),-.6+.60*math.sin(th),z]),th))
    k=smooth(u); view(orbit((0,-.6,4.22),4.1-.5*k,.55-.3*k,.13)+hand(t,3+18*math.exp(-6*max(0,y))*(y>0)),V3((0,-.6,4.20)),36)
    if y>0:
        for r,sd in zip(H.rot,(1,2)): r.fly(y*1.0,9.,.4,sd)
        s=.30*math.exp(-((y-.03)/.045)**2)*(y<.16); LT.data.energy=1600*math.exp(-14*y)
        for (c,th),o in zip(root,FB): hide([o],s<.015); o.location=c; o.scale=(s*1.3,s,s)
        i=np.arange(260)%6; R=np.array([root[j][0] for j in range(6)])[i]; D=np.array([[math.cos(root[j][1]),math.sin(root[j][1]),0] for j in range(6)])[i]; V=(D*2.2+rq[:,:3]*1.7)*np.exp(-1.2*y); SK.o.hide_render=False; SK.set(R+(D*2.2+rq[:,:3]*1.7)*(1-math.exp(-1.6*y))/1.6+np.array([0,0,-1.2*y*y]),V,.045,rq[:,3]>-1.5+y*2.4)
        i=np.arange(66)%6; R=np.array([root[j][0] for j in range(6)])[i]; D=np.array([[math.cos(root[j][1]),math.sin(root[j][1]),0] for j in range(6)])[i]; PF.set(R+D*(.25+1.1*(1-math.exp(-3*y)))*(.5+.5*np.abs(pq[:,:1]))+pq[:,:3]*(.10+.35*y),.13+.55*y,.62*math.exp(-1.5*y)*min(1,y*14),t)
    else: hide(FB); SK.off(); PF.off(); LT.data.energy=0
ANIM['c3']=c3
