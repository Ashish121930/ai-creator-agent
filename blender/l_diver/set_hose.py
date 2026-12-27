"""the umbilical, cut across"""
env('studio_small_03_1k',.75,1.0,*BG); EXPO=-.15; studio(.03,(0,0,0),.22); sm('hgas',(.85,.86,.84),.4,coat=.4); sm('hhot',(.80,.05,.03),.4,coat=.4); sm('hpwr',(.95,.62,.02),.4,coat=.4); sm('hcom',(.03,.25,.80),.4,coat=.4); sm('sheath',(.92,.42,.02),.45,coat=.25,nor='weave_n',ns=30,nst=.4); sm('copr',(.80,.36,.12),.25,1); em('fgas',(.45,.92,1.),1.8); em('fhot',(1,.28,.05),2.2); em('fpwr',(1,.85,.2),2.2); em('fcom',(.35,.6,1.),2.2); sm('fill',(.05,.055,.06),.7); sm('inside_',(.02,.02,.025),.6)
R0=.0235; HS=[('hgas',(-.0088,.0068),.0082,.0058,'GAS','fgas'),('hhot',(.0096,.0060),.0080,.0056,'HOT WATER','fhot'),('hpwr',(.0070,-.0105),.0056,.0,'LIGHT','fpwr'),('hcom',(-.0068,-.0108),.0054,.0,'RADIO','fcom')]; U=empty(); LEN=.30; RY=Matrix.Rotation(-pi/2,4,'X')   # axis along +y from the cut at y=0
def lay(p,mt,prof,c=(0,0),y0=0.): p.lathe(mt,prof,56,Matrix.Translation((c[0],y0,c[1]))@RY)
p=P_(); lay(p,'sheath',[(R0,.004),(R0+.0022,.004),(R0+.0022,LEN),(R0,LEN)]); lay(p,'fill',[(0,.0045),(R0,.0045)]); 
for mt,c,r,ri,nm,fm in HS:
    lay(p,mt,[(ri if ri else r*.55,-.012),(r,-.012),(r,.02),(ri if ri else r*.55,.02)],c)
    if ri: lay(p,'inside_',[(0,.018),(ri,.018)],c); lay(p,mt,[(ri,.018),(ri,-.012)],c)
    else: lay(p,'fill',[(0,-.012),(r*.55,-.012)],c); [lay(p,'copr',[(0,-.022),(r*.16,-.022),(r*.16,.0),(0,.0)],(c[0]+r*.30*math.cos(a),c[1]+r*.30*math.sin(a))) for a in(0.3,2.4,4.5)]
ob(p.make('hose'),par=U); FD=[Dots(h[5],.0010,90,1) for h in HS]; q9=np.random.default_rng(3).uniform(0,1,(90,4)); LBL=[text3(h[4],h[5] if False else 'refl',.0085,.0005,None,(0,0,0),(pi/2,0,0),('RIGHT','LEFT','LEFT','RIGHT')[i]) for i,h in enumerate(HS)]; LN=[ob(P_().rbox(h[5],(0,0,0),(.001,.001,.001),0,1).make('l')) for h in HS]; RUL=text3('< 2 in','hyel',.012,.0006,None,(0,-.012,-.040),(pi/2,0,0)); LNX=[Tube(h[5],.00035,6) for h in HS]
def flow(t,i,on):
    if on<=0: FD[i].set(np.full((90,3),-9.)); return
    mt,c,r,ri,nm,fm=HS[i]; f=(q9[:,0]+t*1.1)%1; ro=(ri*.8 if ri else r*.35); a=q9[:,1]*2*pi; P=np.stack([c[0]+ro*np.sqrt(q9[:,2])*np.cos(a),.014-.085*f,c[1]+ro*np.sqrt(q9[:,2])*np.sin(a)],1); P[int(90*on):]=(0,0,-9); M=np.array(U.matrix_world); FD[i].set((M[:3,:3]@P.T).T+M[:3,3])
TT=(147.35,150.6,148.55,149.45)
def cu(a,b,lens,t,amp=.12): view(V3(a)+hand(t,amp),V3(b),lens)
def lab(t,i,s):
    c=HS[i][1]; r=HS[i][2]; sx=(-1,1,1,-1)[i]; e=np.array([sx*.040,-.013,c[1]*1.25+.0]); hide([LBL[i],LNX[i].o],s<.02); LBL[i].scale=(max(.01,s),)*3; LBL[i].location=e+[sx*.002,0,0]; LNX[i].set(np.array([c[0]+sx*r*.9,-.0125,c[1]])*(1-L_(0,1,6)[:,None])+e*L_(0,1,6)[:,None])
def f3(t,x,u): k=smooth(x/2.2); U.rotation_euler=(0,0,1.25*(1-k)); bpy.context.view_layer.update(); [flow(t,i,0) for i in range(4)]; [lab(t,i,0) for i in range(4)]; n=bump(t,143.6,10,7)*(k>.5); hide([RUL],n<.03); RUL.scale=(max(.01,n),)*3; q=smooth(u); cu((.04-.04*q,-.30+.04*q,.05-.02*q),(0,0,-.004),45,t)
ANIM['f3']=f3
def f4(t,x,u): U.rotation_euler=(0,0,0); bpy.context.view_layer.update(); hide([RUL]); [flow(t,i,smooth((t-TT[i])/.4)) for i in range(4)]; [lab(t,i,max(0,min(1.12,bump(t,TT[i],11,8)))) for i in range(4)]; q=smooth(u); cu((0,-.26+.02*q,.012),(0,0,0),43,t)
ANIM['f4']=f4
