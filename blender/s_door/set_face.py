"""the whole door from outside-ish view: load arrows, then two elephants"""
EXPO=-1.15; env('studio_small_03_1k',.75,1.0,(.030,.110,.34),(.006,.018,.075)); area((1.8,-3.4,3.2),(0,0,1),1.4,150,(1,.95,.88)); area((-2.8,-2.2,1.6),(0,0,1),1.4,95,(.5,.72,1)); area((.8,2.6,2.6),(0,0,1),1.2,80,(1,.75,.5))
DR,HA=door_in(); p=P_(); frame_in(p); q=[(a,b+DH/2) for a,b in rr(DW+.10,DH+.10,.20)]; o_=[(a*1.0,b) for a,b in [(x,z+DH/2) for x,z in rr(3.0,3.0,.24)]]; slab(p,o_,-.04,.01,'galw_',q) if 'galw_' in MT else slab(p,o_,-.04,.01,'sectw',q); ob(p.make('wall')); 
AR=[]
for i in range(4):
    for j in range(6): a=ob(P_().lathe('arr',[(0,0),(.055,.085),(.025,.085),(.025,.24),(0,.24)],24).make('a')); a.rotation_euler=(pi/2,0,0); AR.append((a,(-.33+.22*i,.20+.29*j),i+j))
sm('elsk',(.27,.265,.27),.75,nor='leather_n',ns=2.2,nst=.9,grime=.25,gs=1.2); sm('tusk',(.82,.76,.62),.3,coat=.3); sm('elpad',(.40,.30,.28),.8)
def elephant():
    """blended from balls, then voxel-smoothed; faces +y, feet at z=0, about 1.7 tall"""
    p=P_(); B=lambda c,s:p.lathe('elsk',[(math.sin(a),-math.cos(a)) for a in np.linspace(0,pi,20)],28,Matrix.Translation(c)@Matrix.Diagonal((*s,1)))
    B((0,-.45,1.08),(.47,.66,.50)); B((0,-.05,1.12),(.42,.45,.46)); B((0,.46,1.36),(.29,.30,.33)); B((0,.42,1.55),(.20,.22,.18)); B((0,.18,1.28),(.28,.35,.30))
    for sx in(-1,1):
        for y in(-.78,.08): p.tube('elsk',[(sx*.25,y,1.0),(sx*.25,y+.02,.55),(sx*.24,y,.16),(sx*.24,y+.01,.0)],[.20,.16,.145,.165],20)
    p.tube('elsk',resample([(0,.62,1.36),(0,.80,1.15),(0,.86,.82),(0,.84,.50),(0,.94,.34)],[1]*5,24)[0],list(np.linspace(.165,.062,24)),18); p.tube('elsk',[(0,-1.05,1.25),(0,-1.16,1.0),(0,-1.14,.72)],[.045,.03,.02],10); o=ob(p.make('ele')); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.022; m.use_smooth_shade=True; s=o.modifiers.new('s','SMOOTH'); s.factor=.6; s.iterations=9
    p=P_()
    for sx in(-1,1):
        V=[];F=[]; n,mn=16,8
        for i in range(mn+1):
            for k in range(n+1): r_=i/mn; a=-pi*.62+pi*1.25*k/n; R_=.40*(1+.16*math.cos(a*2-.6)); V.append((sx*(.24+r_*R_*math.cos(a)*.72+.05*r_),.36-.10*r_-.07*math.sin(a*3)*r_-.16*r_*max(0,math.cos(a)),1.42+r_*R_*math.sin(a)))
        F=[(i*(n+1)+k,i*(n+1)+k+1,(i+1)*(n+1)+k+1,(i+1)*(n+1)+k) for i in range(mn) for k in range(n)]; p.add(V,F,'elsk')
    q=ob(p.make('ears')); so=q.modifiers.new('s','SOLIDIFY'); so.thickness=.028; su=q.modifiers.new('u','SUBSURF'); su.levels=su.render_levels=1; p=P_()
    for sx in(-1,1): p.tube('tusk',resample([(sx*.13,.66,1.20),(sx*.17,.86,1.06),(sx*.16,1.02,1.12)],[1]*3,12)[0],list(np.linspace(.036,.008,12)),12); p.lathe('blk',[(.026*math.sin(a),-.026*math.cos(a)) for a in np.linspace(0,pi,10)],14,Matrix.Translation((sx*.245,.60,1.46)))
    e=empty(); t_=ob(p.make('tusks'),par=e); o.parent=e; q.parent=e; return e
EL=[elephant()]; e2_=empty(); [ (lambda c:(S.collection.objects.link(c),setattr(c,'parent',e2_)))(o.copy()) for o in EL[0].children]; EL.append(e2_); FLR=ob(P_().rbox('sectw',(0,-2.,-.035),(5,4.4,.07),.01,1).make('fl'))
cam_=lambda c,r,az,el,lens,t=0,fs=None,a=1.: view(orbit(c,r,az,el)+hand(t,.12*a*r),c,lens,fs,r)
def c3(t,x,u):
    hide(EL+[FLR])
    for a,(X,Z),k in AR: s=max(0,min(1.12,bump(t,17.6+.05*k,11,8))); hide([a],s<=.02); a.scale=(s,s,s*(1.15+.12*math.sin(t*7+k))); a.location=(X,-.15-.02*math.sin(t*7+k),Z)
    k=smooth(u); cam_(V3((0,-.1,.95)),4.5-.5*k,-.72+.50*k,.12,50,t)
ANIM['c3']=c3
def d3(t,x,u):
    hide([a for a,_,_ in AR]); hide(EL+[FLR],False); k=smooth((t-30.0)/.55)
    for i,e in enumerate(EL): s=(-1,1)[i]; e.location=(s*.62,-1.42-.9*(1-k),0); w=.018*math.sin(t*2.2+i*2); e.rotation_euler=(-.045-.02*math.sin(t*2.6+i)*k,w,-s*.16)
    q=smooth(u); cam_(V3((0,-1.05,.90)),8.0-.6*q,-.92+.2*q,.27,48,t)
ANIM['d3']=d3
