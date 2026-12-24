exec(open(HERE_+'/set_keep.py').read())
CHX,CHY=IX-.55,1.4
STK=group(lambda:[box('ks',(CHX,CHY,(Zt+5.2+KH+5.4)/2),(2.0,2.3,KH+5.4-Zt-5.2),ST_),box('stone',(CHX,CHY,KH+5.5),(2.5,2.8,.5),(.37,.35,.32)),[box('stone',(CHX+a,CHY+b,KH+6.3),(.45,.45,1.2),(.33,.31,.28)) for a in(-.85,.85) for b in(-1.,1.)],box('snk',(CHX,CHY,KH+5.80),(2.3,2.6,.10),SN)])
STB=group(lambda:box('stone',(CHX,CHY,Zt+4.0),(1.15,1.95,2.95),(.33,.31,.28)))
PL2=Vol((CHX+1.2,CHY-.4,KH+12.5),(9,9,14),'plume2',.10,.42,glow=(1,.17,.015),scale=.55,lean=(.35,-.05)); PL2.o.hide_render=True; TH=Thermal(6)
for g in(STK,STB): [o.__setitem__('body',1) for o in g.children]
def RESET(): TH.off(); PL2.o.hide_render=True; show(SN1.o,True); show(SN2.o,True); [setattr(o.data,'energy',0) for o in COLD]
def h1(t,f):
    keep(t,0); FOGS[0].hide_render=True; show(SN1.o,False); show(SN2.o,False); TH.on(); p=1+.07*math.sin(t*3.6); g=ease(t/1.0); [o.__setitem__('heat',0.) for q in(STK,STB) for o in q.children]; TH.spots([(5.6,-KD_-.1,17.9,1.15,.80*g*p),(-4.2,-KD_-.1,4.6,.85,.72*g*(2-p))]); u=ease(t/4.6); view(mix3((-3,-58,9),(-1.0,-45,10.6),u),mix3((0,0,12.6),(0,0,11.6),u),20,16,None,t,.02)
def l1(t,f): keep(t+30,1.,cold=.5); u=ease(t/3.8*.94+.03); view(mix3((2.0,-22.,9.4),(3.6,-19.5,17.9),u),mix3((.2,-2,9.2),(1.6,0,17.6),u),22,11,None,t,.02)
def l3(t,f):
    keep(t+40,1.,cold=0); show(SN1.o,False); show(SN2.o,False); g=ease(t/1.5); g2=ease((t-1.0)/1.2); g3=ease((t-1.7)/1.8); [o.__setitem__('heat',.10+.52*g) for o in STB.children]; [o.__setitem__('heat',.02+.42*g2) for o in STK.children]; TH.on(keep=[PL2.o]); TH.spots([(IX-.85,1.4,Zt+.7,1.7,.95*(.6+.4*g)),(-4.6,.6,Zt+1.,1.5,.10)]); PL2.o.hide_render=t<1.4; PL2.set(t,.085*g3*(1-.75*ease((t-3.9)/1.)),3.2); PL2.grow(g3)
    u=ease((t-.5)/3.4); view(mix3((5.6,-17.5,17.8),(-5.5,-36,33.5),u),mix3((7.9,1,17.2),(6.4,0,33.5),u),mix3((27,0,0),(23,0,0),u)[0],12,None,t,.02)
def x10(t,f):
    keep(t+14.,1.,cold=.35 if t<1.25 else 0,fire=key(t,(0,.8),(1.2,1.25),(4.4,1.2),(6.3,.7)))
    if t>=1.25:
        show(SN1.o,False); show(SN2.o,False); [o.__setitem__('heat',0.) for q in(STK,STB) for o in q.children]; TH.on(); g=ease((t-1.25)/2.6); d=ease((t-4.3)/1.9); TH.spots([(0,-2.6,Z1_+1.2,2.6,.95*(1-.45*d)),(0,-1,Z1_+4.2,4.0+4.6*g,(.62*g+.12)*(1-.62*d)),(-IX-.6,-3,Z1_+4,1.0+3.6*g,.34*g*(1-.5*d)),(IX+.6,-3,Z1_+4,1.0+3.6*g,.34*g*(1-.5*d)),(0,-3,Z1_-1,1.0+3.4*g,.22*g*(1-.5*d))])
    u=ease((t-.1)/3.0); w=ease((t-3.4)/2.8); a=mix3((0,-46,12.2),(0,-27.5,10.9),u); b=mix3((0,0,11.6),(0,0,10.7),u); view(a.lerp(Vector((4.2,-31.,11.4)),w),b.lerp(Vector((1.2,-1,11.2)),w),key(t,(0,20.),(3.1,22.),(6.3,21.)),11,None,t,.03)
for q in('h1','x10','l1','l3'): ANIM[q]=globals()[q]
