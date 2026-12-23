import cv2,subprocess,numpy as np,sys,os
sys.path.insert(0,'/home/claude/nyc')
from post import grade
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
D,OUT,W=sys.argv[1],sys.argv[2],int(sys.argv[3]); H=W*9//16; NF=1464; k=W/1920
F=subprocess.run(['fc-match','-f','%{file}','Liberation Serif'],capture_output=True,text=True).stdout
def cap(big,small,y=0):
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); x=int(96*k)
    if big: d.text((x,int(806*k)),big,font=ImageFont.truetype(F,int(46*k)),fill=255)
    d.text((x+int(2*k),int(866*k)),small,font=ImageFont.truetype(F,int(28*k)),fill=205); return np.array(im)
CAPS=[(.9,5.0,cap('A castle, midwinter','3D recreation')),(10.6,16.2,cap('','Tom is our stand-in for thousands of real servants.')),(18.5,23.8,cap('London, 1282','3D recreation'))]
CAPS=[(a,b,c,cv2.GaussianBlur(c,(0,0),6*k)) for a,b,c in CAPS]
CUTS=[0,3.25,6.2,8.9,13.5,18.1,20.3,24.5,29.3,30.95,35.9,51.3]
def one(i):
    p=f'{D}/{i:05d}.png'; 
    if not os.path.exists(p): p=next((f'{D}/{i+q:05d}.png' for q in(-1,1,-2,2,-3,3) if os.path.exists(f'{D}/{i+q:05d}.png')),None)
    im=cv2.imread(p); t=i/24; dark=8.9<=t<18.1; im=cv2.resize(im,(W,round(W*804/1920/2)*2)) if im.shape[1]!=W else im
    im=grade(im,i,.35,.80 if dark else .86); g=np.zeros((H,W,3),np.uint8); y=(H-im.shape[0])//2; g[y:y+im.shape[0]]=im
    for a,b,C,S in CAPS:
        q=min(1,max(0,(t-a)/.6))*min(1,max(0,(b-t)/.6))
        if q>0: m=C[...,None]/255.*q*.92; s=S[...,None]/255.*q*.7; ys=slice(int(780*k),int(925*k)); r=g[ys]*(1-s[ys]); g[ys]=(r*(1-m[ys])+np.array([225,238,246])*m[ys]).astype(np.uint8)
    f=min(1,(i+1)/8)*min(1,max(0,(NF-1-i)/16)); 
    if f<1: g=cv2.convertScaleAbs(g,alpha=f)
    return cv2.cvtColor(g,cv2.COLOR_BGR2RGB).tobytes()
if __name__=='__main__':
    p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 24 -i - -i mixn.wav -vf hqdn3d=1:1:3:3 -c:v libx264 -preset medium -crf {20 if W>1000 else 23} -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 224k -t 61 -movflags +faststart {OUT}'.split(),stdin=subprocess.PIPE)
    with Pool(2) as P:
        for b in P.imap(one,range(NF),chunksize=4): p.stdin.write(b)
    p.stdin.close(); p.wait()
