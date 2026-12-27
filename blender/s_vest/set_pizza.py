env('studio_small_03_1k',.8,1.0,*BG); EXPO=-.1; area((.7,-1.0,1.1),(0,0,0),.5,11,(1,.93,.84)); area((-.9,-.7,.5),(0,0,0),.5,6,(.5,.72,1)); area((.3,1.0,.8),(0,0,0),.5,7,(1,.8,.55)); os.environ['TMB']='40'
exec(open(DIR9+'/pizza.py').read()); BXO,LID=box_(); PZ=pizza_(); PZ.location=(0,0,.012); S9=Puffs(26,(.95,.95,.97),.9); q9=np.random.default_rng(4).uniform(-1,1,(26,4))
def a4(t,x,u):
    k=min(1.04,bump(t,6.15,6,6)); LID.rotation_euler=(-1.95*k,0,0); q=smooth(u); BXO.rotation_euler=PZ.rotation_euler=(0,0,.35-.25*q); view(orbit((0,.02,.05),1.32-.17*q,.0,.72)+hand(t,1.5),V3((0,.03,.07)),42); f=((q9[:,0]+1)/2+t*.32)%1; S9.set(np.stack([q9[:,1]*.13+.02*np.sin(t*2+q9[:,3]*5),q9[:,2]*.13,.04+.42*f],1),.05+.09*f,.26*np.sin(f*pi)*smooth((t-6.3)/.5),t)
ANIM['a4']=a4
