# python fin2.py <new frames dir> <s2 dir> <out> <width> [a b]   : the whole film
import cv2,subprocess,numpy as np,sys,os
sys.path.insert(0,'/home/claude/nyc'); cv2.setNumThreads(1)
from post import grade
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
ND,S2,OUT,W=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]); H=W*9//16; NF=round(365.6*24); k=W/1920; OD='/home/claude/castle/old'; A,B_=(int(float(x)*24) for x in sys.argv[5:7]) if len(sys.argv)>6 else (0,NF)
FN=subprocess.run(['fc-match','-f','%{file}','Liberation Serif'],capture_output=True,text=True).stdout
def src(i):
    n=lambda d,q:f'{d}/{q:05d}.png'
    if i<432: return n(S2,i) if 149<=i<214 else n(OD,i)
    if i<854: return n(OD,i+5)
    if 965<=i<1182 or 1334<=i<1529:
        o=i-103; return n(ND,o) if 1394<=o<=1430 else n(OD,o)
    return n(ND,i)
def cap(big,small):
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); x=int(96*k)
    if big: d.text((x,int(806*k)),big,font=ImageFont.truetype(FN,int(46*k)),fill=255)
    d.text((x+int(2*k),int(866*k)),small,font=ImageFont.truetype(FN,int(28*k)),fill=205); return np.array(im)
CAPS=[(.9,5.0,'A castle, midwinter','3D recreation'),(10.6,16.2,'','Tom is our stand-in for thousands of real servants.'),(18.3,23.6,'London, 1282','3D recreation'),(36.2,40.0,'','Heat view: an illustration, not a real scan'),(66.4,71.6,'King Henry III’s bedroom, 1236','3D recreation'),(114.8,117.6,'A town at curfew','3D recreation'),(120.6,124.8,'couvre-feu','“cover the fire,” in French'),(137.8,142.6,'About 75 watts','One sleeping adult. Heat table: ASHRAE, via Penn State'),(197.0,200.8,'','On bed curtains: Hollie Morgan, University of York'),(230.4,234.6,'The garderobe','A castle bathroom'),(299.4,304.6,'The Arctic','An Inuit snow house, 3D recreation'),(312.2,316.3,'','Example: about 41°F inside at 40 below, with a lamp (Indiana Public Media)'),(327.0,330.8,'','Source: U.S. Department of Energy'),(331.1,334.0,'','Babies and older adults need a warmer room.'),(341.4,346.9,'Roman Britain, 300s AD','3D recreation')]
CAPS=[(a,b,c,cv2.GaussianBlur(c,(0,0),6*k)) for a,b,c in [(a,b,cap(x,y)) for a,b,x,y in CAPS]]
TH=[(35.6,40.2),(50.5,55.6),(136.03,150.0),(156.6,165.5),(175.8,180.7),(214.6,225.3),(311.42,316.6),(334.0,339.2)]
def read(i):
    for q in(0,-1,1,-2,2,-3,3,-4,4):
        p=src(max(0,min(NF-1,i+q)))
        if os.path.exists(p): return cv2.imread(p)
    return np.zeros((round(W*804/1920/2)*2,W,3),np.uint8)
def one(i):
    im=read(i); t=i/24; dark=8.9<=t<17.9 or 129.9<=t<136 or 150<=t<156.6 or 244<=t<249.6 or 264<=t<289.6 or 354.8<=t<358.7; th=any(a<=t<b for a,b in TH); hh=round(W*804/1920/2)*2
    if im.shape[1]!=W: im=cv2.resize(im,(W,hh),interpolation=cv2.INTER_AREA)
    im=grade(im,i,.45 if th else .35,1.0 if th else (.76 if dark else .86)); g=np.zeros((H,W,3),np.uint8); y=(H-im.shape[0])//2; g[y:y+im.shape[0]]=im
    for a,b,C,S in CAPS:
        q=min(1,max(0,(t-a)/.6))*min(1,max(0,(b-t)/.6))
        if q>0: m=C[...,None]/255.*q*.92; s=S[...,None]/255.*q*.7; ys=slice(int(780*k),int(925*k)); r=g[ys]*(1-s[ys]); g[ys]=(r*(1-m[ys])+np.array([225,238,246])*m[ys]).astype(np.uint8)
    f=min(1,(i+1)/8)*min(1,max(0,(NF-1-i)/20))
    if f<1: g=cv2.convertScaleAbs(g,alpha=f)
    return cv2.cvtColor(g,cv2.COLOR_BGR2RGB).tobytes()
if __name__=='__main__':
    miss=[i for i in range(A,B_) if not os.path.exists(src(i))]; print('missing',len(miss),miss[:20])
    rate='-crf 19 -maxrate 13M -bufsize 26M' if W>1300 else '-crf 23 -maxrate 3500k -bufsize 7M'
    p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 24 -i - -ss {A/24} -i mixfull.wav -vf hqdn3d=1:1:3:3 -c:v libx264 -preset medium {rate} -pix_fmt yuv420p -c:a aac -b:a 224k -t {(B_-A)/24} -movflags +faststart {OUT}'.split(),stdin=subprocess.PIPE)
    with Pool(2) as P:
        for b in P.imap(one,range(A,B_),chunksize=4): p.stdin.write(b)
    p.stdin.close(); p.wait()
