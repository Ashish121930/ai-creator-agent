_t=open(HERE_+'/set_hall.py').read(); _a,_b="ball('sack',(TX-fw[0]","u=36,v=20); flush()"; _i=_t.index(_a); _j=_t.index(_b)+len(_b); exec(_t[:_i]+'SEATO=group(lambda:'+_t[_i:_j].replace('; flush()','')+')'+_t[_j:])
TH=Thermal(18); SMK=Vol((.30,.35,5.2),(2.9,2.9,8.6),'smoke',.10,.42,scale=1.5,lean=(.10,.12)); PLM=Vol((.20,2.6,5.0),(7.4,8.4,8.6),'plume',.46,.07,glow=(1,.16,.012),scale=1.2,lean=(.05,-.22)); PLM.o.hide_render=True; SMK.o.hide_render=True
def hname(o): 
    m=o.data.materials[0].name if o.type=='MESH' and o.data.materials and o.data.materials[0] else ''; return m
for P_ in PAL:
    for o in P_:
        nm=hname(o)
        if nm in('sack','straw') or o.type!='MESH': continue
        o['body']=1; o['blk']=1. if nm=='bl0' else (0. if nm.endswith('_skin') or '_skin.' in nm else .5)
HOTP=[Vector((sum(o.location.x for o in P_)/len(P_),sum(o.location.y for o in P_)/len(P_),.15)) for P_ in PAL]
for o in TOM.a.objs+[TOM.ck.o]: o['body']=1
def pheat(i,v):
    for o in PAL[i]:
        if o.get('body'): o['heat']=(1.02-.28*o['blk'])*v+.04; o.update_tag()
def tomshow(v):
    show(SEATO,v)
    for o in TOM.a.objs+[h.o for h in TOM.things]+[TOM.ck.o]+[p[0] for p in BRE.p]: o.hide_render=(not v) or bool(o.get('hid'))
SPARK=group(lambda:ball('ember',(0,0,0),.0042,(1,1,1),u=10,v=8)); SPL=light('POINT',(0,0,0),(0,0,0),0,(1,.35,.08),.01,'spl'); show(SPARK,False)
# the boy who squeezes in: his own pallet, on a carrier
_pr=set(bpy.data.objects); pallet(0,0,.06,'kid0',4,77); KID=list(set(bpy.data.objects)-_pr); KE=bpy.data.objects.new('ke',None); S.collection.objects.link(KE); [setattr(o,'parent',KE) for o in KID]; KE.location=(-.12,3.72,-50)
for o in KID:
    nm=hname(o)
    if nm not in('sack','straw'): o['body']=1; o['blk']=1. if nm=='bl0' else (0. if nm.endswith('_skin') or '_skin.' in nm else .5)
def tom(t,br=True,**k): tomshow(True); tompose(TOM.a,t,**k); TOM.sync(); BRE.update(t,TOM.a,ph=1.2,amp=1 if br else 0)
def RESET():
    TH.off(); tomshow(False); men(0,False); show(SPARK,False); SPL.data.energy=0; SMK.o.hide_render=PLM.o.hide_render=True; F.o.hide_render=False; KE.location=(-.12,3.72,-50); KE.rotation_euler=(0,0,0); EMB.data.energy=0; ee.inputs[1].default_value=9; FILL.data.color=(.35,.52,1); ASH['heat']=0.
    for l in _sp: l.data.color=(.36,.58,1); l.data.energy=23000 if l.location.y<7 else 9000
_sp=[l for l in bpy.data.objects if l.type=='LIGHT' and l.name.startswith('moon')]
def blaze(t,f,m=1.,sm=1.,rt=1.): F.o.hide_render=False; F.frame(2+int(f*rt)%146,m); ash(0); sparks(t); SMK.set(t,.16*sm); air(t)
def k4(t,f): men(t,False); FILL.data.energy=120; air(t+3); embers(t,26); tom(t+30,yaw=key(t,(0,.0),(1.6,.0),(2.6,-.22)),pit=key(t,(0,.10),(1.7,.08),(2.8,-.16)),sh=1.5); h=Vector((TX+fw[0]*.11,TY+fw[1]*.11,.80)); u=t/4.3; view(h+Vector((fw[0]*.95-.62,fw[1]*.95-.28,.10-.05*u)),h+Vector((0,0,-.05)),mix3((44,0,0),(52,0,0),u)[0],4.5,None,t,.004)
def h2(t,f): men(t,False); tom(t+40); blaze(t+10,f,1.15,rt=.86); FILL.data.energy=170; u=ease(t/7.2); view(mix3((3.7,-6.3,4.7),(1.9,-3.9,1.65),u),mix3((-.7,3.4,.6),(-.35,2.4,.35),u),mix3((22,0,0),(27,0,0),u)[0],7,None,t,.01)
def h3(t,f): men(t,False); tomshow(False); blaze(t+20,f,1.2,rt=.73); FILL.data.energy=80; u=ease(t/8.2*.94+.03); a=mix3((-.95,0,0),(.42,0,0),u)[0]; r_=3.9-1.0*u; view((r_*math.sin(a),-r_*math.cos(a),1.0-.25*u),(0,0,.80),mix3((27,0,0),(32,0,0),u)[0],4,None,t,.006)
def h4(t,f): men(t,False); tomshow(False); blaze(t+30,f+70,1.2,1.7); FILL.data.energy=120; u=ease(t/3.0); view(mix3((1.35,-2.6,1.0),(.75,-1.3,5.3),u),mix3((.1,.15,1.9),(.72,.75,9.3),ease(t/1.9)),mix3((25,0,0),(27,0,0),u)[0],6,None,t,.008)
def a1(t,f): air(t+4); F.frame(110+t*20,1-.55*t/1.4); ash(.28+.30*t/1.4); AK[0]=.28+.30*t/1.4; sparks(t+3); men(t+5); tomshow(False); ee.inputs[1].default_value=8; view(mix3((-1.55,-1.0,.44),(-1.35,-1.12,.42),t/1.4),(.15,.35,.38),32,2.6,None,t,.006)
def a2(t,f): men(t,False); tomshow(False); blaze(t+44,f+20,.75,.6); FILL.data.energy=200+190*ease(t/3.); u=ease(t/4.9); view(mix3((1.05,1.42,.13),(.35,.2,3.3),u),mix3((.1,2.55,.03),(.15,4.7,.05),ease(t/3.6)),mix3((36,0,0),(24,0,0),u)[0],mix3((3.2,0,0),(6,0,0),u)[0],None,t,.004)
def a3(t,f):
    men(t,False); tomshow(False); blaze(t+50,f+20,.7,.3); FILL.data.energy=150; p0=Vector((.55,.45,.62)); p1=Vector((1.22,1.62,.028)); q=min(1,t/1.05); p=p0.lerp(p1,q)+Vector((0,0,.38*math.sin(pi*q)*(1-q*.3)+.02*math.sin(t*21)*(1-q))); show(SPARK,True); SPARK.location=p; g=max(0,t-1.05); SPARK.scale=(1+2.2*g,)*2+(1,); SPL.location=p+Vector((0,0,.05)); SPL.data.energy=.12+g*1.1*(1+.25*math.sin(t*31)); view((1.62-.05*t,.98+.04*t,.20),(1.20,1.62,.05),58,2.2,.77,t,.002)
def a6(t,f):
    men(t,False); tom(t+60); air(t+60); u=ease((t-.1)/3.0); F.frame(60+t*20,max(0,.62*(1-u*1.25))); ash(.40+.60*u); sparks(t,1-u); SMK.set(t,.10*(1-u)); FILL.data.energy=60+260*u; ee.inputs[1].default_value=7-4*u; EMB.data.energy=26*(1-.45*u); view(mix3((2.9,-4.6,2.9),(2.5,-4.1,3.2),t/4.9),(-.35,2.7,.35),25,7,None,t,.008)
SNOR=FaceAt((-3.33,2.72,.335),(.16,-.10,1.))
def u1(t,f): men(t,False); tomshow(False); BRE.update(t,SNOR,per=2.6,ph=.5,amp=1.5,sc=1.1); embers(t,30); air(t+66); FILL.data.energy=300; u=ease(t/5.4); view(mix3((-2.15,2.95,1.10),(-2.45,2.72,.72),u),mix3((-3.15,2.35,.12),(-3.38,2.55,.16),u),mix3((30,0,0),(40,0,0),u)[0],3.4,None,t,.004)
def heatmix(t): # sleepers warm up one after another
    amp=[ease((t-1.2-.42*i)/1.1) for i in range(18)]; o_=[4,5,6,0,1,2,8,9,10,11,3,12,7,13,14,15,16,17]; L=[]
    for r_,i in enumerate(o_): pheat(i,amp[r_]); h=HOTP[i]; L.append((h.x,h.y,.1,.62,.20*amp[r_]))
    TH.spots(L)
def u2(t,f): 
    men(t,False); tomshow(False); embers(t,20); FILL.data.energy=300; u=ease(t/14.7); view(mix3((0,3.75,5.55),(-.1,4.0,4.7),u),mix3((0,3.76,0),(-.1,4.01,0),u),15.5,11,None,0,0); cam.rotation_euler.z+=.10*(u-.5)
    if t>=.75: TH.on(keep=[PLM.o]); heatmix(t-.75); [k.__setitem__('heat',.42) for k in[ASH]]
def u3(t,f):
    men(t,False); tomshow(False); embers(t,34); air(t+80); FILL.data.energy=330; q=ease((t-.3)/2.3); wr=math.sin(t*9)*.03*(q>.02)*(q<.98); KE.location=(-.14+wr,4.55-.85*q,.012*math.sin(t*12)*(0<q<1)); KE.rotation_euler=(0,0,.10*(1-q)+wr); u=ease(t/6.6); view(mix3((-.2,1.55,2.35),(-.15,2.55,1.45),u),mix3((-.15,4.1,.05),(-.15,4.05,.16),u),mix3((29,0,0),(33,0,0),u)[0],4,None,t,.003)
def u4(t,f):
    men(t,False); tomshow(False); embers(t,0); KE.location=(-.14,3.7,0); g=ease((t-.4)/3.2); [pheat(i,.86) for i in range(18)]
    for o in KID:
        if o.get('body'): o['heat']=(1.02-.28*o['blk'])*.86
    TH.on(keep=[PLM.o]); TH.spots([(h.x,h.y,.1,.62,.17) for h in HOTP]); PLM.o.hide_render=False; PLM.set(t,.42*g*(1-.25*ease((t-6)/2.5)),1.5); PLM.grow(g); u=ease((t-.6)/5.2); w=ease((t-5.6)/3.2); a=mix3((2.7,-3.9,1.7),(1.7,-4.6,2.6),u); b=mix3((-.3,3.4,.5),(.35,1.8,6.2),u); view(a.lerp(Vector((1.6,-2.6,2.1)),w),b.lerp(Vector((-.25,3.6,.4)),w),mix3((25,0,0),(21,0,0),u)[0]+8*w,9,None,t,.004)
def dawn(k):
    for l in _sp: l.data.color=(1,.70,.42); l.data.energy=(9000 if l.location.y<7 else 3500)*k
    FILL.data.color=(.75,.72,.80); FILL.data.energy=300*k
def f1(t,f):
    dawn(1.); AK[0]=.8; men(t+2.); tomshow(False); air(t+90); u=ease(t/2.0); ash(1-.62*u); AK[0]=.8; ee.inputs[1].default_value=3+9*u; EMB.data.energy=8+42*u; sparks(t+2,.9*u); m=ease((t-1.9)/1.4)*.55; F.o.hide_render=m<.01; F.frame(30+t*24,max(.001,m)); view(mix3((.86,-1.55,.72),(.62,-1.28,.60),t/3.5),(0,.08,.26),36,2.4,None,t,.004)
def f2(t,f): dawn(1.25); men(t,False); air(t+94); F.o.hide_render=False; F.frame(40+t*24,.5); ash(.35); sparks(t,.6); tom(t+70,yaw=key(t,(0,.02),(2,.16)),pit=key(t,(0,.02),(1.8,-.06)),sh=.0); u=ease(t/5.1); h=Vector((TX,TY,.78)); view(h+mix3((fw[0]*1.15+.3,fw[1]*1.15-.55,.08),(2.7,-3.5,1.35),u),h.lerp(Vector((-.5,1.9,.55)),u),mix3((42,0,0),(27,0,0),u)[0],5,None,t,.004)
for q in('k4','h2','h3','h4','a1','a2','a3','a6','u1','u2','u3','u4','f1','f2'): ANIM[q]=globals()[q]
