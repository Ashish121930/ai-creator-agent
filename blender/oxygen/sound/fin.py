import cv2,numpy as np,subprocess,os,sys
from PIL import Image,ImageDraw,ImageFont
W,H=1920,1080; NF=1394; A='/home/claude/ox/full/'; B='/home/claude/ox/row2/'; cv2.setNumThreads(2); fc=lambda q:subprocess.run(['fc-match','-f','%{file}',q],capture_output=True,text=True).stdout
FN=fc('Liberation Sans:bold'); FR=fc('Liberation Sans')
def cap(big,small):
    im=Image.new('L',(W,150),0); d=ImageDraw.Draw(im); y=14
    if big: d.text((96,y),big,font=ImageFont.truetype(FN,46),fill=255); y+=62
    d.text((98,y),small,font=ImageFont.truetype(FR,28),fill=215); m=np.asarray(im).astype(np.float32)/255; return m[...,None],cv2.GaussianBlur(m,(0,0),7)[...,None]*.8
CP=[(16.6,19.2,*cap('About 500°F on the outside','Heat view: an illustration')),(33.7,38.0,*cap('Portland, Oregon','January 5, 2024  |  3D recreation')),(40.0,42.4,*cap('','3D recreation. The people are stand-ins.'))]
yy,xx=np.mgrid[0:804,0:W].astype(np.float32); vg=1-.20*np.clip(((xx/W-.5)**2*2.2+(yy/804-.5)**2*2.2),0,1); vg=(vg[...,None]*np.ones(3,np.float32)); g=np.random.default_rng(1); GR=[(g.normal(0,2.0,(804,W,1))).astype(np.int8) for _ in range(6)]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-i','/home/claude/ox/mix.wav','-t','58.08','-c:v','libx264','-preset','slow','-crf','17','-maxrate','14M','-bufsize','28M','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
miss=0
for i in range(NF):
    f=B+'%05d.png'%i; f=f if os.path.exists(f) else A+'%05d.png'%i; im=cv2.imread(f)
    if im is None: miss+=1; print('missing',i); im=last
    last=im; t=i/24; x=cv2.multiply(im,vg,dtype=cv2.CV_8U); bl=cv2.GaussianBlur(cv2.resize(cv2.subtract(im,(150,)*4),(480,201)),(0,0),7); x=cv2.addWeighted(x,1,cv2.resize(bl,(W,804)),.35,0); n=GR[i%6]; x=np.clip(x.astype(np.int16)+n,0,255).astype(np.uint8)
    o=np.zeros((H,W,3),np.uint8); o[138:942]=x
    for a,b,m,s in CP:
        q=min(1,max(0,(t-a)/.35))*min(1,max(0,(b-t)/.35))
        if q>0: r=o[790:940].astype(np.float32)*(1-s*q*.75); o[790:940]=np.clip(r*(1-m*q)+m*q*np.float32([240,244,248]),0,255).astype(np.uint8)
    k=min(1,(i+1)/6)*min(1,max(0,(NF-i)/8)); o=cv2.convertScaleAbs(o,alpha=k) if k<1 else o; p.stdin.write(cv2.cvtColor(o,cv2.COLOR_BGR2RGB).tobytes())
p.stdin.close(); p.wait(); print('done missing',miss)
