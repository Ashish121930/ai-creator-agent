import cv2,subprocess,numpy as np,sys,glob
from post import grade
from multiprocessing import Pool
D='/tmp/hi/a/'
from PIL import Image,ImageDraw,ImageFont
F=[f for f in subprocess.run(['fc-match','-f','%{file}','Liberation Serif'],capture_output=True,text=True).stdout.split('\n')][0]
def cap():
    im=Image.new('L',(1920,1080),0); d=ImageDraw.Draw(im); d.text((96,926),'New York City, August 1896',font=ImageFont.truetype(F,46),fill=255); d.text((98,984),'3D recreation',font=ImageFont.truetype(F,27),fill=190); return np.array(im)
C=cap(); SHD=cv2.GaussianBlur(C,(0,0),7)
def one(i):
    g=grade(cv2.imread(f'{D}{i:05d}.png'),i,.22 if 586<=i<914 else .8,1.0 if 586<=i<914 else .88); t=i/24
    a=min(1,max(0,(t-.7)/.7))*min(1,max(0,(4.6-t)/.7))
    if a>0:
        y=slice(890,1060); x=slice(60,760); m=(C[y,x,None]/255.*a*.92); s=(SHD[y,x,None]/255.*a*.6); r=g[y,x]*(1-s); g[y,x]=(r*(1-m)+np.array([225,238,246])*m).astype(np.uint8)
    k=min(1,(i+1)/10)*min(1,max(0,(1439-i)/30)); 
    if k<1: g=cv2.convertScaleAbs(g,alpha=k)
    return g.tobytes()
if __name__=='__main__':
    p=subprocess.Popen('ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 24 -i - -i mixn.wav -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 224k -t 60 -movflags +faststart Before_AC_Sample_1min.mp4'.split(),stdin=subprocess.PIPE)
    with Pool(2) as P:
        for b in P.imap(one,range(1440),chunksize=4): p.stdin.write(b)
    p.stdin.close(); p.wait()
