"""grade + bloom + grain. python post.py in.png out.png"""
import cv2,numpy as np,sys
def grade(im,seed=0,bl=1.,gam=1.):
    h,w=im.shape[:2]; sm=cv2.resize(im,(w//4,h//4),interpolation=cv2.INTER_AREA).astype(np.float32); m=np.clip((sm.max(2)-175)/80,0,1)[...,None]; hi=sm*m
    b=cv2.GaussianBlur(hi,(0,0),w/500)*.22*bl+cv2.GaussianBlur(hi,(0,0),w/110)*.30*bl; b=np.clip(cv2.resize(b,(w,h),interpolation=cv2.INTER_LINEAR),0,255).astype(np.uint8); im=cv2.add(im,b)
    x=(np.arange(256)/255.)**gam; c=np.clip(x+.10*np.sin((x-.5)*2*np.pi)*-.0+ (x*x*(3-2*x)-x)*.28,0,1)
    l=np.dstack([np.clip(c*.98+.012*(1-x),0,1),c,np.clip(c*1.03,0,1)])*255; im=cv2.LUT(im,l.astype(np.uint8))
    yy,xx=np.mgrid[0:h,0:w]; v=1-.30*(((xx-w/2)/(w/2))**2*.55+((yy-h/2)/(h/2))**2*.45)**1.3; im=cv2.multiply(im,cv2.merge([v.astype(np.float32)]*3),dtype=cv2.CV_8U)
    g=np.zeros((h,w),np.int8); r=np.random.default_rng(seed); n=(r.normal(0,2.2,(h,w))).astype(np.int16); return np.clip(im.astype(np.int16)+n[...,None],0,255).astype(np.uint8)
if __name__=='__main__': cv2.imwrite(sys.argv[2],grade(cv2.imread(sys.argv[1])))
