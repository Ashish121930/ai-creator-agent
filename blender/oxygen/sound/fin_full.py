import cv2,numpy as np,subprocess,os,sys
from PIL import Image,ImageDraw,ImageFont
W,H=1920,1080; NF=round(365.9*24); DIRS=['/home/claude/ox/f/','/home/claude/ox/full/']; cv2.setNumThreads(2); fc=lambda q:subprocess.run(['fc-match','-f','%{file}',q],capture_output=True,text=True).stdout
FN=fc('Liberation Sans:bold'); FR=fc('Liberation Sans')
def cap(big,small,sz=46):
    im=Image.new('L',(W,190),0); d=ImageDraw.Draw(im); h=(sz+16 if big else 0)+(34 if small else 0); y=178-h
    if big: d.text((96,y),big,font=ImageFont.truetype(FN,sz),fill=255); y+=sz+16
    if small: d.text((98,y),small,font=ImageFont.truetype(FR,28),fill=215)
    m=np.asarray(im).astype(np.float32)/255; return m[...,None],cv2.GaussianBlur(m,(0,0),7)[...,None]*.8
CP=[(16.6,19.2,'About 500°F on the outside','Heat view: an illustration'),(33.7,38.0,'Portland, Oregon','January 5, 2024  |  3D recreation'),(40.0,42.4,'','3D recreation. The people are stand-ins.'),
(81.0,83.7,'About 16,000 feet',''),(84.7,87.7,'Around 35,000 feet','Useful consciousness: about 30 seconds to a minute (FAA)'),(91.9,94.1,'Altitude chamber','Where crews learn what low oxygen feels like'),
(124.8,127.3,'Inside the can','Cutaway illustration'),(128.2,131.3,'Sodium chlorate: salt with oxygen locked inside','Illustration, not to scale'),(136.3,139.4,"What's left is mostly table salt",''),(158.4,160.7,'About 12 minutes on many planes',''),(182.1,184.2,'About 5½ minutes to thicker air',''),
(247.2,249.6,'177 people on',''),(249.75,252.3,'177 people off',''),(259.2,261.4,'62 oxygen cans in the ceiling',''),(265.5,268.6,'60 of 62 had moved','NTSB investigation'),(282.2,285.4,'More than 2,600 planes to check','FAA order, July 2024'),(292.3,295.9,'1996',''),(329.2,333.1,'ValuJet Flight 592','May 11, 1996  |  110 people'),(334.0,336.7,'Smoke detector',''),(337.1,338.8,'Fire suppression',''),(362.0,365.5,'Black box or airplane toilet?','Pick one in the comments')]
CP=[(a,b,*cap(c,d,72 if c.startswith('177') else 46)) for a,b,c,d in CP]
yy,xx=np.mgrid[0:804,0:W].astype(np.float32); vg=1-.20*np.clip(((xx/W-.5)**2*2.2+(yy/804-.5)**2*2.2),0,1); vg=(vg[...,None]*np.ones(3,np.float32)); g=np.random.default_rng(1); GR=[g.normal(0,2.0,(804,W,1)).astype(np.float32).repeat(3,2) for _ in range(6)]; GP=[np.clip(x,0,99).astype(np.uint8) for x in GR]; GM=[np.clip(-x,0,99).astype(np.uint8) for x in GR]
a0,a1=(int(x) for x in sys.argv[2].split('-')) if len(sys.argv)>2 else (0,NF)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-ss',str(a0/24),'-i','/home/claude/ox/mix_full.wav','-t',str((a1-a0)/24),'-c:v','libx264','-preset','medium','-crf','18','-maxrate','14M','-bufsize','28M','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
miss=0; last=np.zeros((804,W,3),np.uint8)
for i in range(a0,a1):
    f=next((d+'%05d.png'%i for d in DIRS if os.path.exists(d+'%05d.png'%i)),None); im=cv2.imread(f) if f else None
    if im is None: miss+=1; im=last
    if im.shape[1]!=W: im=cv2.resize(im,(W,804),interpolation=cv2.INTER_CUBIC)
    last=im; t=i/24; x=cv2.multiply(im,vg,dtype=cv2.CV_8U); bl=cv2.GaussianBlur(cv2.resize(cv2.subtract(im,(150,)*4),(480,201)),(0,0),7); x=cv2.addWeighted(x,1,cv2.resize(bl,(W,804)),.35,0); x=cv2.subtract(cv2.add(x,GP[i%6]),GM[i%6])
    o=np.zeros((H,W,3),np.uint8); o[138:942]=x
    for a,b,m,s in CP:
        q=min(1,max(0,(t-a)/.35))*min(1,max(0,(b-t)/.35))
        if q>0: r=o[750:940].astype(np.float32)*(1-s*q*.75); o[750:940]=np.clip(r*(1-m*q)+m*q*np.float32([240,244,248]),0,255).astype(np.uint8)
    k=min(1,(i+1)/6)*min(1,max(0,(NF-i)/14)); o=cv2.convertScaleAbs(o,alpha=k) if k<1 else o; p.stdin.write(cv2.cvtColor(o,cv2.COLOR_BGR2RGB).tobytes())
p.stdin.close(); p.wait(); print('done missing',miss)
