def oldstreet(p,y0=0.,seed=3,day=True,s=-1,n=7,near=True):
    """a wall of tenements facing s*y at y0"""
    r=random.Random(seed)
    for i in range(-n,n+1):
        x=i*7.6; h=2.9*5+r.uniform(-.6,1.2); mt=('brk1','brk2','brk3')[(i+seed)%3]; p.rbox(mt,(x,y0-s*3,h/2),(7.55,6,h),0,1); p.rbox('limes',(x,y0+s*.18,h-.1),(7.6,.6,.4),.02,1)
        for k in range(4):
            for f in range(5):
                if f==0 and k in(1,2) : continue
                win_(p,x-2.75+1.83*k,y0,1.6+2.9*f,.95,1.65,s,'gln' if day or r.random()>.25 else 'glw')
        p.rbox('wodd',(x,y0+s*.05,1.25),(1.1,.14,2.4),.01,1); p.rbox('limes',(x,y0+s*.08,2.62),(1.7,.24,.30),.02,1); [p.rbox('wodm',(x+a,y0+s*.13,1.2),(.42,.03,2.0),.01,1) for a in(-.25,.25)]; p.rbox('brst',(x,y0+s*.4,.09),(1.6,.8,.18),.01,1)
        if i%2: [p.rbox('iron',(x+.9,y0+s*.75,2.9*f+.35),(2.7,1.1,.05),0,1) or [p.tube('iron',[(x-.45,y0+s*1.3,2.9*f+.35+q),(x+2.25,y0+s*1.3,2.9*f+.35+q)],.018,6) for q in(.45,.85)] for f in range(1,5)]
