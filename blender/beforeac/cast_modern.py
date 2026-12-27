"""modern passengers and crew for the oxygen film (same builder as cast.py)"""
import sys,cast; from cast import *
MORPH['smile']={'mouth-corner-puller':.95,'mouth-upward-retraction':.10,'eye-left-slit':.25,'eye-right-slit':.25}
_m=cast.morphs; cast.morphs=lambda h,shp,which=('blink','worry','squint','open','smile'):_m(h,shp,which)
_s=cast.suit; cast.suit=lambda h,n,k,nolegs=False,legs=True,**kw:_s(h,n,k,nolegs=not legs,**kw)
_k=cast.skin; cast.skin=lambda *a,**k:_k(*a,**{**k,'under':None,'lid':.45})
M6='male_casualsuit06';M2='male_casualsuit02';M1='male_casualsuit01';M5='male_casualsuit05';F1='female_casualsuit01';FE='female_elegantsuit01';ME='male_elegantsuit01';MW='male_worksuit01'
jean=(.045,.075,.135); D=dict(S=1024,sw=0,trous=jean); Wo={'eyebrows-left-inner-up':.25,'eyebrows-right-inner-up':.25}
def t(sh,tr=jean): return dict(S=1024,sw=0,shirt=sh,stripe=sh,trous=tr)
nt=lambda q,h:True
P=dict(
 teen=dict(shp=dict(gender=1,age=.35,muscle=.42,weight=.36,height=.60),clothes=(M6,'shoes05'),hair='short02',skin_='young_lightskinned_male_diffuse',suitkey=M6,suitk=t((.30,.31,.33)),brows='eyebrow002',eye='hazel',hairtint=(1.9, 1.5, 1.05),red=.35,expr=Wo),
 mom=dict(shp=dict(gender=0,age=.60,muscle=.42,weight=.46,height=.47,cupsize=.45),clothes=(FE,'shoes03'),hair='long01',skin_='middleage_lightskinned_female_diffuse',suitkey=FE,suitk=dict(S=1024,sw=0,shirt=(.28,.075,.09),stripe=(.2,.05,.06),trous=(.03,.03,.035),legs=False),brows='eyebrow006',eye='hazel',hairtint=(1.5, 0.95, 0.7),red=.45,expr=Wo),
 ais=dict(shp=dict(gender=0,age=.46,muscle=.45,weight=.44,height=.46,cupsize=.4,race={'caucasian':.6,'asian':.4}),clothes=(F1,'shoes05'),hair='ponytail01',skin_='young_lightskinned_female_diffuse3',suitkey=F1,suitk=t((.06,.20,.17)),brows='eyebrow004',eye='brown',hairtint=(.30,.26,.24),red=.35),
 afm=dict(shp=dict(gender=1,age=.55,muscle=.6,weight=.5,height=.55,race={'african':1.}),clothes=(M2,'shoes05'),hair='short01',skin_='middleage_darkskinned_male_diffuse',suitkey=M2,suitk=t((.50,.42,.10),(.05,.05,.055)),brows='eyebrow001',eye='brown',hairtint=(.6,.5,.5),red=0),
 aff=dict(shp=dict(gender=0,age=.45,muscle=.45,weight=.48,height=.46,cupsize=.45,race={'african':1.}),clothes=(F1,'shoes05'),hair='afro01',skin_='young_darkskinned_female_diffuse',suitkey=F1,suitk=t((.55,.53,.50)),brows='eyebrow004',eye='brown',hairtint=(.9,.8,.8),red=0),
 asm=dict(shp=dict(gender=1,age=.42,muscle=.5,weight=.42,height=.48,race={'asian':1.}),clothes=(M1,'shoes03'),hair='short01',skin_='young_lightskinned_male_diffuse3',suitkey=M1,suitk=t((.16,.26,.36),(.04,.04,.045)),brows='eyebrow001',eye='brown',hairtint=(.5,.45,.45),red=.2,tone=(1.0,.94,.84)),
 asf=dict(shp=dict(gender=0,age=.55,muscle=.4,weight=.46,height=.42,cupsize=.4,race={'asian':1.}),clothes=(FE,'shoes03'),hair='long01',skin_='middleage_lightskinned_female_diffuse2',suitkey=FE,suitk=dict(S=1024,sw=0,shirt=(.36,.40,.52),stripe=(.3,.3,.4),trous=(.03,.03,.035),legs=False),brows='eyebrow006',eye='brown',hairtint=(0.32, 0.3, 0.3),red=.3,tone=(1.0,.95,.86)),
 dad=dict(shp=dict(gender=1,age=.58,muscle=.52,weight=.50,height=.52),clothes=(M5,'shoes03'),hair='short02',skin_='middleage_lightskinned_male_diffuse',suitkey=M5,suitk=dict(S=1024,sw=.3,shirt=(.10,.12,.085),stripe=(.05,.06,.05),trous=jean),brows='eyebrow003',eye='blue',hairtint=(1.,.9,.8),stub=.35,red=.4),
 lass=dict(shp=dict(gender=0,age=.17,muscle=.5,weight=.47,height=.5,cupsize=0),clothes=(F1,'shoes05'),hair='long01',skin_='young_lightskinned_female_diffuse',suitkey=F1,suitk=t((.62,.30,.36)),brows='eyebrow007',eye='blue',hairtint=(1.7,1.35,1.0),red=.5,tone=(1.,.94,.88)),
 old=dict(shp=dict(gender=1,age=.86,muscle=.42,weight=.56,height=.46),clothes=(M1,'shoes03'),hair='short04',skin_='old_lightskinned_male_diffuse',suitkey=M1,suitk=t((.38,.30,.24),(.07,.065,.055)),brows='eyebrow001',eye='blue',hairtint=(5,5,5),red=.4),
 pil=dict(shp=dict(gender=1,age=.60,muscle=.55,weight=.46,height=.53),clothes=(M1,'shoes03'),hair='short02',skin_='middleage_lightskinned_male_diffuse2',suitkey=M1,suitk=t((.70,.71,.73),(.012,.014,.024)),brows='eyebrow001',eye='brown',hairtint=(.8,.7,.65),red=.35),
 pif=dict(shp=dict(gender=0,age=.52,muscle=.5,weight=.44,height=.5,cupsize=.4),clothes=(FE,'shoes03'),hair='ponytail01',skin_='young_lightskinned_female_diffuse',suitkey=FE,suitk=dict(S=1024,sw=0,shirt=(.70,.71,.73),stripe=(.6,.6,.6),trous=(.012,.014,.024),legs=False),brows='eyebrow004',eye='brown',hairtint=(1.6,1.3,1.),red=.35),
 crew=dict(shp=dict(gender=0,age=.50,muscle=.45,weight=.42,height=.5,cupsize=.4,race={'caucasian':.5,'african':.5}),clothes=(FE,'shoes03'),hair='ponytail01',skin_='middleage_darkskinned_female_diffuse',suitkey=FE,suitk=dict(S=1024,sw=0,shirt=(.022,.040,.10),stripe=(.02,.03,.08),trous=(.016,.03,.075),legs=False),brows='eyebrow006',eye='brown',hairtint=(0.35, 0.3, 0.28),red=0,tone=(1.25,1.2,1.15)),
 mec=dict(shp=dict(gender=1,age=.62,muscle=.62,weight=.55,height=.5),clothes=(MW,'shoes03'),hair='short04',skin_='middleage_lightskinned_male_diffuse',suitkey=MW,suitk=dict(S=1024,sw=.0,shirt=(.10,.13,.17),stripe=(.1,.1,.1),trous=(.055,.08,.13)),brows='eyebrow003',eye='brown',hairtint=(1.5,1.3,1.1),stub=.45,red=.5,mous=1.0),
)
P['teenb']={**P['teen']}
if __name__=='__main__':
    for i,(n,k) in enumerate(P.items()):
        if len(sys.argv)>1 and n not in sys.argv[1:]: continue
        if n=='teenb':
            _mo=cast.morphs
            def mo(h,shp):
                k_=h.k; top=h.H['Hips'][2]+.10*k_; have={tuple(f) for f in h.P['body'][1]}; add=[i for i,g in enumerate(BG) if g=='body' and tuple(BF[i]) not in have and h.Vb[BF[i],2].mean()>top-.03*k_]; p=h.P['body']; h.P['body']=(p[0],p[1]+[BF[i] for i in add],p[2]+[BFT[i] for i in add],*p[3:]); q=h.P[M6]; g=[i for i,f in enumerate(q[1]) if q[0][f][:,2].mean()<top]; h.P[M6]=(q[0],[q[1][i] for i in g],[q[2][i] for i in g],*q[3:]); return _mo(h,shp)
            cast.morphs=mo; make(n,seed=i,**k); cast.morphs=_mo
        else: make(n,seed=i,**k)
