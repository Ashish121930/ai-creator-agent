env('empty_warehouse_01_1k',.32,0.,(.015,.05,.14),(.004,.012,.04)); EXPO=.25
NF=14; SF=shaft_mesh(NF); SHS=[ob(SF) for _ in range(5)]
CA=empty(); ob(car_mesh(),par=CA); LT=[]
def lt(o,z): LT.append((o,z)); return o
lt(area((-1.2,-3.2,4.4),(0,0,2.4),1.5,170,(1,.95,.88)),0); lt(area((2.2,-3.,.2),(0,0,1.),1.4,95,(.55,.75,1)),0); lt(area((0,-.2,7.5),(0,0,3.),1.2,120,(.8,.9,1)),0); lt(point((0,-.1,1.9),16,(1,.93,.82),.2),0); L0=[o.location.copy() for o,_ in LT]
RP=[Rope() for _ in RPX]; p=P_(); [strand(p,x,y,CARZ+.72,CARZ+4.6) for x,y in RPX]; RS=ob(p.make('strands'),par=CA); RL=[]
for x,y in RPX: p=P_(); strand(p,x,y,CARZ+.72,CARZ+9.,.0135,'ropel'); RL.append(ob(p.make('lit'),par=CA))
GR=Rope('grope',.0055,8); UP=[Rope() for _ in RPX]; SPK=Streaks('sprk',160,.0022); sq=np.random.default_rng(3).uniform(0,1,(160,4))
MAN=Pax('dad'); PF=Puffs(40,(.42,.40,.37),.12); pq=np.random.default_rng(6).uniform(0,1,(40,4))
def man(t,z,look_=(0,0),arms='down',jolt=0.,worry=.5):
    hide(MAN.a.objs,False); MAN.a.skirt and hide([MAN.a.skirt]); stand(MAN.a,t,-.10,.12,z+.06-.02*jolt,.25,seed=1,arms=arms,lk=look_,worry=worry,lean=.05*jolt,mor={'open':.5*jolt})
def base(z,t,lit=(),ropes=range(6),str_=True,gz=True):
    CA.location=(0,0,z); [setattr(o,'location',q+V3((0,0,z))) for (o,_),q in zip(LT,L0)]; k=math.floor(z/(NF*3.6)); [setattr(o,'location',(0,0,(k+i)*NF*3.6)) for i,o in zip((0,1,-1,-2,-3),SHS)]
    ropes=set(ropes); show(RS,str_ and len(ropes)==6)
    for i,(r,(x,y)) in enumerate(zip(RP,RPX)): show(r.t.o,i in ropes); r.line((x,y,z+CARZ+(4.55 if str_ and len(ropes)==6 else .70)),(x,y,z+34)); show(UP[i].t.o,False); show(RL[i],i in lit)
    show(GR.t.o,gz); GR.line((.93,.35,z-30),(.93,.35,z+34)); SPK.off(); PF.off(); hide(MAN.a.objs,True)
def snap(i,t,t0,z,L=1.5):
    """rope i breaks at t0, 1.5 m above the hitch"""
    y=t-t0; x_,y_=RPX[i]; a=(x_,y_,z+CARZ+.70); r=RP[i]; show(r.t.o,True); show(UP[i].t.o,True); q=min(1,y*2.6); r.whip_low(a,L,q,i*1.9+.4,t); up=6.5*y+9*y*y; u=np.linspace(0,1,40); w=.16*math.exp(-1.2*y)*np.sin(u*9-t*22+i)*(1-u)**2; UP[i].t.set(np.stack([x_+w,y_+.5*w,a[2]+L+up+u*22],1)); show(UP[i].t.o,up<9)
def sparks(t,t0,c,v=1.):
    y=t-t0; q=sq; 
    if not 0<=y<.7: SPK.off(); return
    a=q[:,0]*2*pi; V=np.stack([np.cos(a)*(.4+1.7*q[:,1]),-abs(np.sin(a))*(.4+1.4*q[:,2]),(.2+2.2*q[:,3])],1)*v; SPK.o.hide_render=False; SPK.set(np.array(c)+V*y+[0,0,-4.9*y*y],V+[0,0,-9.8*y],.02)
Z0=30.
TS1=.42
def a1(t,x,u):
    base(Z0,t,(),range(1,6) if t>=TS1 else range(6),t<TS1); 
    if t>=TS1:
        for i in range(1,6): RP[i].line((*RPX[i],Z0+CARZ+.70),(*RPX[i],Z0+34))
        snap(0,t,TS1,Z0); sparks(t,TS1,(*RPX[0],Z0+CARZ+2.2))
    j=.02*math.exp(-5*max(0,t-TS1))*math.sin(50*t)*(t>TS1); k=smooth(u); view(V3((-1.05+.35*k,-3.0+.35*k,Z0+CARZ+2.6+j))+hand(t,2),V3((-.05,0,Z0+CARZ+1.25+j)),34)
ANIM['a1']=a1
def a2(t,x,u): base(Z0,t,(),range(1,6),False); man(t,Z0,(.1,-.55*smooth(x/.6)*(1-smooth((x-1.7)/.5))),worry=.7); snap(0,t,TS1-1,Z0); k=smooth(u); view(V3((.35-.3*k,-4.5+.7*k,Z0+1.65))+hand(t,2),V3((0,0,Z0+1.42)),31)
ANIM['a2']=a2
def b1(t,x,u): base(Z0,t); k=smooth(u); view(V3((-1.3+.6*k,-2.4+.25*k,Z0+CARZ+1.9))+hand(t,1.5),V3((0,0,Z0+CARZ+1.05)),36)
ANIM['b1']=b1
def b2(t,x,u): base(Z0,t,range(min(6,1+int((t-7.35)/.17)) if t>7.35 else 0)); k=smooth(u); view(V3((.55-.4*k,-1.95,Z0+CARZ+1.35))+hand(t,1.5),V3((0,0,Z0+CARZ+1.15)),38)
ANIM['b2']=b2
def b3(t,x,u): base(Z0,t,(2,),(2,),False); show(RP[2].t.o,False); man(t,Z0,(.05,-.1),worry=.3); k=smooth(u); view(V3((-.9+1.2*k,-6.4,Z0+2.6))+hand(t,2),V3((0,0,Z0+2.55)),30)
ANIM['b3']=b3
SN=[12.30,12.42,12.50,12.62,12.70,12.80]
def c1(t,x,u):
    z=Z0-(4.2*max(0,t-12.86)**2); on=[i for i in range(6) if t<SN[i]]; base(z,t,(),on,t<SN[0]); 
    for i in range(6):
        if t>=SN[i]: snap(i,t,SN[i],z)
    for i in range(6):
        if 0<=t-SN[i]<.3: sparks(t,SN[i],(*RPX[i],z+CARZ+2.2)); 
    k=smooth(u); j=.012*math.sin(t*70)*(12.3<t<13); view(V3((1.05-.5*k,-3.1,Z0+CARZ+2.4+j)),V3((0,0,Z0+CARZ+1.1+j-.5*max(0,t-12.9))),34)
ANIM['c1']=c1
def drop(t): y=t-13.4; return 60-4.0*y-3.4*y*y
def c2(t,x,u): z=drop(t); base(z,t,(),(),False); man(t,z+.05,(0,-.2),jolt=1.); [snap(i,t,12.6,z) for i in range(6)]; [show(UP[i].t.o,False) for i in range(6)]; j=.03*math.sin(t*63); view(V3((.6+j,-4.3,z+.5)),V3((0,0,z+1.45)),28)
ANIM['c2']=c2
def c3(t,x,u): z=drop(14.9)-7*(t-14.9)-.6*(t-14.9)**2; base(z,t,(),(),False); man(t,z+.05,(0,-.2),jolt=1.); [snap(i,t,12.6,z) for i in range(6)]; [show(UP[i].t.o,False) for i in range(6)]; k=smooth((x-1.1)/1.4); j=.015*math.sin(t*63); view(V3((-1.0+1.2*k+j,-4.6+1.1*k,z+1.0+2.8*k)),V3((.10*(1-k)+.5*k,0,z+1.4+3.4*k)),28)
ANIM['c3']=c3
def d3(t,x,u):
    v=1-smooth((t-23.3)/.5); z=-20-2.2*(t-22.7)*.5; base(z,t,(),(),False); [snap(i,t,12.6,z) for i in range(6)]; [show(UP[i].t.o,False) for i in range(6)]; p_=.0; view(V3((.10+.12*u,-2.2+.3*u,z+CARZ+1.25))+hand(t,2),V3((.80,.20,z+CARZ+.42)),42)
    if t>23.0: sparks(t,23.0,(.93,.33,z+CARZ+.3),.5)
ANIM['d3']=d3
def d6(t,x,u):
    y=t-30.6; T0=.38; z=-1.35*(1-min(1,y/T0))**2; base(z,t,(),(),False); man(t,z,(.1,-.25*smooth(y/.8)),jolt=math.exp(-3*max(0,y-.1)),worry=.5); [snap(i,t,12.6,z) for i in range(6)]; [show(UP[i].t.o,False) for i in range(6)]
    if y<.75: q=sq; s_=np.where(q[:,0]>.5,1,-1); a=(q[:,1]+t*5)%1; V=np.stack([-s_*(.1+.6*q[:,2]),-.5-1.2*q[:,3],2.6+1.5*q[:,1]],1); P=np.stack([s_*.93,0*a-.03,0*a+z-.15],1)+V*(a*.30)[:,None]; SPK.o.hide_render=y>.5; SPK.set(P,V,.022)
    j=.02*math.exp(-6*y)*math.sin(60*y); k=smooth(u); view(V3((.5-.3*k,-4.9+.4*k,1.15+j))+hand(t,2),V3((0,0,1.12+j)),29)
ANIM['d6']=d6
def e4(t,x,u): z=300-26*(x)-4.5*x*x; base(z,t,(),(),False,False); [snap(i,t,38.4,z) for i in range(6)]; [show(UP[i].t.o,False) for i in range(6)]; j=.02*math.sin(t*61); k=smooth(u); view(V3((.0+j,-.95-1.5*k,z+9.5-2.*k)),V3((0,-.15,z)),24)
ANIM['e4']=e4
def g2(t,x,u): z=1.0+1.9*x; base(z,t,range(6) if t>58.3 else ()); man(t,z,(.05,-.05),worry=.0); k=smooth(u); view(V3((-.8+.9*k,-5.9+1.5*k,z+2.1+1.7*k))+hand(t,2),V3((0,0,z+1.9+1.5*k)),30)
ANIM['g2']=g2
