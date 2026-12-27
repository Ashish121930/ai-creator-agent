BG,BR=env('pedestrian_overpass_1k',1.25,5.2)
E_,CO=car((0,0,0),0.,(.02,.16,.42)); bpy.context.view_layer.update()
sm('conc',(.36,.36,.355),.85,nor='plastic_n',ns=1.2,nst=.5,grime=.25,gs=.25); sm('curb',(.62,.61,.58),.8,grime=.2,gs=.6); sm('pumpw',(.80,.81,.82),.28,coat=.4); sm('pumpr',(.55,.01,.01),.28,coat=.5); em('scr',(.35,.75,1.),1.1); sm('line',(.80,.62,.05),.7,grime=.35,gs=.8)
ob(P_().rbox('conc',(0,0,-.05),(80,80,.1),0,1).make('ground'))
# where the filler sits on the rear fender
from mathutils.bvhtree import BVHTree
o=[q for q in CO if q.name.startswith('BodyRearPanelsColor1')][0]; m=o.matrix_world; bv=BVHTree.FromPolygons([m@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons]); hit,nr,_,_=bv.ray_cast(V3((3,.93,.80)),V3((-1,0,0))); nr=nr if nr.x>0 else -nr; print('filler',hit,nr)
N=Noz(False,fluid=False); d=V3(TD); yaw=pi; N.e.rotation_mode='QUATERNION'; q=Euler((0,-.18,pi)).to_quaternion(); N.e.rotation_quaternion=q; N.e.location=hit-(q@(V3(SPc[150])*1.0)); N.h.hide_render=True; N.set(1,0,0)
p=P_(); Qn=nr.to_track_quat('Z','Y').to_matrix().to_4x4(); T_=Matrix.Translation(hit)@Qn; p.lathe('blk',[(0,.0015),(.050,.0015),(.060,.0035),(.075,.0035),(.078,-.010)],48,T_); p.lathe('ninn',[(0,.0040),(.030,.0040),(.034,.006),(.040,.006),(.042,.002)],48,T_); ob(p.make('port'))
# fuel door, open
p=P_(); p.lathe('paintb',[(0,.004),(.066,.004),(.070,.001),(.070,-.004),(0,-.004)],48); D=ob(p.make('flap')); D.matrix_world=T_@Matrix.Translation((0,.085,.06))@Matrix.Rotation(1.45,4,'X')
# hose to the pump
PU=V3((1.85,3.05,0)); H=Tube('rub',.0165,90); tail=N.e.matrix_basis@V3((-.215,0,-.043)); hd=(q@V3((-1,0,-.25))).normalized(); H.bez(tail,tail+hd*.55+V3((0,0,.05)),V3((1.55,2.2,-.55)),PU+V3((-.36,-.05,1.45)))
p=P_(); x,y=PU.x,PU.y; p.rbox('curb',(x,y+.4,.08),(1.3,4.2,.16),.03,3); p.rbox('pumpw',(x,y,1.05),(.72,.95,1.80),.05,4); p.rbox('pumpr',(x,y,2.08),(.76,1.0,.34),.05,4); p.rbox('blk',(x-.365,y,1.52),(.02,.66,.42),.012,2); p.rbox('scr',(x-.378,y,1.60),(.006,.52,.16),.004,1); p.rbox('blk',(x-.365,y-.02,1.02),(.03,.70,.40),.02,3)
for i,m_ in enumerate(('pumpr','pumpw','pumpr')): p.rbox(m_,(x-.385,y-.22+.22*i,1.10),(.02,.15,.12),.01,2)
p.rbox('blk',(x-.40,y-.42,1.38),(.10,.06,.16),.02,2); p.tube('pumpw',[(x,y+1.2,0),(x,y+1.2,4.6)],.16,24); p.rbox('pumpw',(x-1.5,y+.6,4.75),(9,7.5,.42),.04,2); p.rbox('pumpr',(x-1.5,y+.6-3.76,4.75),(9.02,.02,.20),0,1)
for i in(-1,0,1): p.rbox('canl',(x-1.5+2.4*i,y+.6,4.53),(1.1,.5,.03),.01,1)
em('canl',(1,.97,.9),4.); ob(p.make('pump')); ob(P_().rbox('line',(2.55,.3,.002),(.10,5.2,.004),0,1).make('line'))
# x-ray: tank and pipe
FV=[]; seen=set()
XK=('Paint','Material_2','Mechanical','Interior','Floormat','Hardware','Panel','Glass','Brakelight','Signallight')
for o in CO:
    if o.type!='MESH' or o.name.startswith(('Wheel','Mesh_')): continue
    for m in o.data.materials:
        if m and m.name.startswith(XK) and m.name not in seen: seen.add(m.name); FV.append(mix_fade(m))
sm('tankw',(.75,.85,1.),.12,alpha=.16,coat=.6,emit=(.4,.7,1.,.12)); sm('gasv',(1.,.38,.01),.10,coat=.6,emit=(1.,.34,.0,.25))
TC=V3((.30,.55,.36)); TD_=(1.05,.62,.30); TK=ob(P_().cushion('tankw',TC,TD_,.09,None,.0,20).make('tank')); nk=[hit-nr*.01,hit-nr*.16+V3((0,-.03,-.06)),V3((.72,.72,.52)),V3((.62,.62,.44))]; TN=ob(P_().tube('tankw',resample([tuple(a) for a in nk],[1]*4,40)[0],.031,28,False).make('pipe'))
NF=Flow([tuple(a) for a in nk]+[(.60,.60,.25)],[.02,.02,.02,.02,.02],160,3,.7,False,1); ND_=Dots('gasv',.0075,160,2); LVm=None
def tank(z):
    global LVm
    if LVm: d=LVm.data; bpy.data.objects.remove(LVm); bpy.data.meshes.remove(d)
    p=P_().cushion('gasv',TC,tuple(a-.02 for a in TD_),.08,None,.0,20); zt=TC.z-TD_[2]/2+.01+(TD_[2]-.02)*z; p.v=[(a,b,min(c,zt)) for a,b,c in p.v]; LVm=ob(p.make('gas'))
def xray(k,z,t):
    for v in FV: v.default_value=1-.93*k
    on=k>.02; hide([TK,TN,ND_.o,ND_.b],not on)
    if on: tank(z); P=NF.at(t*.9); P[P[:,2]<TC.z-TD_[2]/2+TD_[2]*z]=(0,0,-99); ND_.set(P)
    elif LVm: hide([LVm])
def a1(t,x,u): k=smooth((t-.35)/.55); xray(k,.30+.22*t,t); q=smooth(u); view(V3((3.25-.60*q,-.35+.25*q,1.30-.12*q))+hand(t,1.5),V3((.90,.84-.08*q,.64-.04*q)),41,4.,None)
ANIM['a1']=a1
def f1(t,x,u): xray(0,.9,t); q=smooth(u); view(V3((3.9-.35*q,-1.9+.8*q,1.35))+hand(t,2.),V3((.95,1.05,.78)),32,5.,None)
ANIM['f1']=f1
