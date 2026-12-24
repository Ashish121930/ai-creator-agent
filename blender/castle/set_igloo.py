# a snow house on the sea ice: outside, then cut open like the castle
EXPO=1.42; SN=(.66,.75,.86); SNB=(.74,.80,.88); M['snk']=pbr('snk',rough=.8,noise=.10,nscale=.8,bump=.05,bscale=2.6,spec=.25); M['sblk']=pbr('sblk',rough=.75,noise=.14,nscale=2.2,bump=.018,bscale=22,sss=.0,spec=.2); qi=random.Random(6)
RO,RI=2.30,1.98; CUT=JOBS[0][0]!='g1'; PLZ=.62
def dome(front):
    """spiral courses of snow blocks; the front ones can be left out"""
    n=11
    for k in range(n):
        t0=pi/2*k/n; t1=pi/2*(k+1)/n; m=max(4,int(round(24*math.cos((t0+t1)/2)))); 
        for i in range(m):
            a0=2*pi*(i+.5*(k%2)+.04*k)/m; a1=a0+2*pi/m; am=(a0+a1)/2%(2*pi); f=-math.sin(am)*math.cos((t0+t1)/2)
            isf=f>.30 
            if isf!=front: continue
            if k<3 and abs(((am+pi/2+pi)%(2*pi))-pi)<.26 : continue
            g=.012/RO; V=[]
            for r_ in(RI,RO*qi.uniform(.992,1.012)):
                for th in(t0+g,t1-g):
                    for a in(a0+g/max(.12,math.cos(th)),a1-g/max(.12,math.cos(th))): V.append(Vector((r_*math.cos(th)*math.cos(a),r_*math.cos(th)*math.sin(a),r_*math.sin(th))))
            bt('sblk').add([V[0],V[1],V[3],V[2],V[4],V[5],V[7],V[6]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],jit(SNB,.06))
def tunnel(half=False):
    for k in range(6):
        y=-RO-.05-k*.36
        for i in range(8):
            a0,a1=pi*i/8,pi*(i+1)/8
            if half and a1>pi*.42: continue
            V=[]; 
            for r_ in(.50,.74):
                for yy in(y,y-.345):
                    for a in(a0+.02,a1-.02): V.append(Vector((r_*math.cos(a),yy,r_*1.05*math.sin(a)-.30)))
            bt('sblk').add([V[0],V[1],V[3],V[2],V[4],V[5],V[7],V[6]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],jit(SNB,.06))
dome(False)
if not CUT: dome(True); tunnel()
else: tunnel(True)
def gf(u,v):
    x,y=u*90,v*90+20; r=math.hypot(x,y); z=.10*math.sin(x*.5+y*.3)+.05*math.sin(x*1.7-y)+.5*math.sin(x*.07)*math.cos(y*.06)*min(1,max(0,(r-8)/20))
    if CUT and r<RI: z=0
    if CUT and abs(x)<.52 and -4.6<y<-1.2: z=-.42
    if CUT and r<4: z=min(z,0)
    return (x,y,z-.02)
def gnd():
    X=np.unique(np.r_[np.linspace(-90,90,90),np.linspace(-6,6,90),[-.53,-.52,.52,.53]]); Y=np.unique(np.r_[np.linspace(-70,110,90),np.linspace(-7,5,90),[-4.62,-4.6,-1.2,-1.19]]); V=[gf(x/90,(y-20)/90) for y in Y for x in X]; nx=len(X); bt('snk').add(V,[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(len(Y)-1) for i in range(nx-1)],SN,True)
gnd()
for i in range(34): a=qi.uniform(0,6.28); d=qi.uniform(24,80); x,y=d*math.cos(a),d*math.sin(a)+20; (y>6 or abs(x)>18) and rock((x,y,.2),(qi.uniform(.8,2.6),qi.uniform(.6,2),qi.uniform(.4,1.7)),(.50,.62,.76),rz=qi.uniform(0,3))
flush()
if CUT:
    # the sleeping bench across the back, skins, people, a seal-oil lamp
    def bench(u,v): a=(u+1)*pi/2; x=RI*.985*math.cos(a)*1.; yb=RI*.985*math.sin(a); y0=.02; y=y0+(yb-y0)*(v+1)/2; return (x,y,PLZ)
    put(grid('bn','sblk',bench,50,16,SNB),(0,0,0)); box('sblk',(0,.0,PLZ/2),(2*RI*.985,.07,PLZ),SNB); flush()
    def skin(u,v): x=u*1.62*math.sqrt(max(0,1-((v+1)*.36)**2)); y=.10+(v+1)*.76; return (x,y,PLZ+.045+.014*math.sin(9*x+4*y)+.010*math.sin(17*y-6*x))
    M['furm']=pbr('furm',rough=1,noise=.5,nscale=7,bump=.02,bscale=60,obj=True,spec=.1); o=put(grid('skn','furm',skin,60,40),(0,0,0)); o.color=(.40,.33,.25,1)
    BOD=[]; COL=[(.16,.10,.06),(.30,.24,.17),(.11,.075,.05)]
    def person(who,x,y,rz,c,sc,sd):
        ms,hd=bedmeshes(who,1); obs=[]
        for me,sm in ms:
            me=me.copy(); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); co[:,2]=flat(co); me.vertices.foreach_set('co',co.ravel()); o=put(me,(x,y,PLZ+.02),rz,sc=sc); obs.append(o)
        dress(obs); V=np.concatenate([np.array([v.co[:] for v in me.vertices]) for me,sm in ms if sm]); V[:,2]=flat(V.astype(np.float32)); V=V[V[:,1]<float(hd[1])-.20]; P,n=cover(V,-.44,.44,-1.0,float(hd[1])-.17,.05,nx=60,ny=90,th=.045,am=.02,bl=2.4,seed=sd); P=P*sc; o=covermesh(P,n,'furm',c,'sf%d'%sd,.04); o.location=(x,y,PLZ+.02); o.rotation_euler=(0,0,rz); obs.append(o); 
        for q in obs: q['body']=1; q['hf']=.72 if q is o else 1.
        BOD.extend(obs)
    person('cas2',-.62,.92,-1.95,COL[0],.90,1); person('kid1',.18,.92,pi-.02-pi,COL[1],.92,2) if False else None
    person('wom0',-.52,.42,-1.72,COL[1],.88,3); person('kid0',.86,.98,2.15,COL[2],.90,4)
    LMP=group(lambda:[ball('stone',(0,0,.05),.20,(.15,.14,.135),s=(1.25,.62,.30),u=26,v=12),box('sblk',(0,0,-.16),(.62,.42,.34),SNB)]+[cyl('globe',(-.17+.034*i,-.075+.02*math.sin(i),.085),(-.17+.034*i,-.075+.02*math.sin(i),.125+.012*(i%3)),.009,(1,1,1),r2=.002) for i in range(11)]); LMP.location=(1.18,-.32,.36)
    LL=light('POINT',(1.14,-.42,.62),(0,0,0),26,(1,.55,.22),.10,'lamp'); LL2=light('AREA',(.4,-.4,1.75),(-.1,.9,.7),9,(1,.66,.38),1.,'lbounce')
    TH=Thermal(6); WRM=Vol((0,.55,1.22),(3.5,2.5,1.15),'warm',.62,.42,glow=(1,.22,.03),scale=1.1); WRM.o.hide_render=True; CLD=Vol((0,-2.5,-.02),(1.05,4.2,.85),'coldair',.75,.35,glow=(.05,.25,1),scale=2.); CLD.o.hide_render=True
GLO=light('POINT',(0,0,.8),(0,0,0),0 if CUT else 60,(1,.55,.24),.3,'glo')
if not CUT: [n for n in M['sblk'].node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0].inputs['Emission Color'].default_value=(1,.48,.17,1); [n for n in M['sblk'].node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0].inputs['Emission Strength'].default_value=.11; box('emb_' if 'emb_' in M else 'win',(0,-RO-2.10,-.02),(.62,.03,.42),(1,1,1)); flush()
light('SUN',(-30,-22,30),(0,0,0),.62,(.42,.60,1),.03); light('AREA',(9,9,6),(0,0,.8),260,(.45,.62,1),5); sky((.012,.022,.050),(.006,.011,.026),1.)
SN1=Snow(12000,(-16,-16,0),(16,18,9),(4.6,.8,-1.0),r=(.004,.011),near=1.6)
st_=np.random.default_rng(4)
def RESET():
    if CUT: TH.off(); WRM.o.hide_render=CLD.o.hide_render=True; SN1.o.hide_render=False
def inside(t): k=1+.07*math.sin(t*8)+.05*math.sin(t*13.7); LL.data.energy=26*k; LL2.data.energy=9*k; SN1.update(t)
def g1(t,f): SN1.update(t); GLO.data.energy=60*(1+.06*math.sin(t*7)); u=ease(t/6.7); view(mix3((-11.5,-15.5,3.4),(-3.6,-6.9,1.35),u),mix3((0,2,1.4),(-.05,0,.85),u),mix3((25,0,0),(29,0,0),u)[0],8,None,t,.015)
def g2(t,f):
    inside(t); u=ease(t/2.2); w=ease((t-2.0)/2.0); g=ease(t/1.2); CLD.o.hide_render=False; CLD.set(-t*1.0,.85*g*(1-w)); WRM.o.hide_render=False; WRM.set(t,.16*w,.5); view(mix3((2.9,-5.6,1.5),(2.2,-5.1,1.15),u).lerp(Vector((.35,-4.5,1.62)),w),mix3((.2,-1.6,.35),(.1,-1.9,.05),u).lerp(Vector((0,.5,.95)),w),mix3((26,0,0),(28,0,0),w)[0],7,None,t,.006)
def g3(t,f):
    inside(t+5); 
    if t>=1.75:
        for o in BOD: o['heat']=.95*o['hf']*ease((t-1.7)/1.2); o.update_tag()
        g=ease((t-2.2)/3.0); SN1.o.hide_render=True; TH.on(keep=[WRM.o]); TH.spots([(1.16,-.36,.45,.30,.95),(-.4,.75,.75,.95,.26*g),(.6,.9,.8,.8,.24*g),(0,.6,1.5,1.0,.30*g)]); WRM.o.hide_render=False; WRM.set(t,.16*g,.5)
    if t<1.75: view(mix3((7.5,-11.5,2.6),(6.4,-10.0,2.3),t/1.75),(0,0,1.05),26,9,None,t,.012)
    else: u=ease((t-1.75)/5.1); view(mix3((-1.1,-5.0,1.8),(.15,-4.0,1.45),u),mix3((0,.2,.75),(0,.5,.92),u),mix3((25,0,0),(28,0,0),u)[0],7,None,t,.006)
for q in(('g1','g2','g3') if CUT else ('g1',)): ANIM[q]=globals()[q]
