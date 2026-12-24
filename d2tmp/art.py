import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
rng=np.random.default_rng(7);S=2
FT='/home/claude/real/trailer/bc.ttf'
def noise(h,w,sc):
    n=rng.random((max(2,int(h/sc)+2),max(2,int(w/sc)+2))).astype(np.float32);return cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC)
def voro(h,w,step):
    ys,xs=np.mgrid[0:h+step:step,0:w+step:step];p=np.stack([xs.ravel(),ys.ravel()],1)+rng.uniform(-.42,.42,(xs.size,2))*step
    m1=np.full((h,w),1e9,np.float32);m2=m1.copy();lab=np.zeros((h,w),np.int32)
    for i,(px,py) in enumerate(p):
        x0,x1=max(0,int(px-2.3*step)),min(w,int(px+2.3*step));y0,y1=max(0,int(py-2.3*step)),min(h,int(py+2.3*step))
        if x1<=x0 or y1<=y0:continue
        Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32);d=np.hypot(X-px,Y-py);a=m1[y0:y1,x0:x1];b=m2[y0:y1,x0:x1];l=lab[y0:y1,x0:x1]
        n=d<a;b[:]=np.where(n,a,np.minimum(b,d));l[n]=i;a[:]=np.where(n,d,a)
    return lab,m2-m1
def text(t,size,pal,step,sw=3):
    f=ImageFont.truetype(FT,size*S);b=f.getbbox(t);pad=16*S;w,h=b[2]-b[0]+2*pad,b[3]-b[1]+2*pad
    im=Image.new('L',(w,h));ImageDraw.Draw(im).text((pad-b[0],pad-b[1]),t,font=f,fill=255,stroke_width=sw*S);m=np.array(im)
    lab,e=voro(h,w,step*S);col=np.array(pal,np.float32)[rng.integers(0,len(pal),lab.max()+1)][lab]
    inn=cv2.distanceTransform((m>127).astype(np.uint8),cv2.DIST_L2,5);out=cv2.distanceTransform((m<=127).astype(np.uint8),cv2.DIST_L2,5)
    lead=np.minimum(e*.75,inn-1.6*S);g=np.clip((lead-2*S)/(1.2*S),0,1)            # glass coverage
    bev=np.clip(1-(lead-2*S)/(7*S),0,1);hh=cv2.GaussianBlur(np.clip(lead,0,12*S).astype(np.float32),(0,0),1.6*S);gx=cv2.Sobel(hh,cv2.CV_32F,1,0,ksize=3);gy=cv2.Sobel(hh,cv2.CV_32F,0,1,ksize=3)
    lit=np.clip((gx+gy)/(4*S),-1,1)
    tex=.80+.34*noise(h,w,34*S)+.16*(noise(h,w,5*S)-.5)+.10*np.linspace(1,-1,h)[:,None]
    c=col*tex[...,None]*(1+.55*(lit*bev))[...,None]+(np.clip(lit,0,1)*bev*70)[...,None]
    rgb=c*g[...,None]+np.array([14,11,16],np.float32)*(1-g[...,None])
    gw=3.4*S;go=np.clip((out*-1+gw)/(1.2*S),0,1);ing=np.clip((1.6*S-inn)/(1.2*S),0,1)*(m>127)+(m<=127)
    gold=np.array([238,178,92],np.float32)*(.82+.42*noise(h,w,40*S)*np.linspace(1.15,.75,h)[:,None])[...,None]
    rgb=rgb*(1-ing[...,None])+gold*ing[...,None];a=np.where(m>127,1,go)
    o=np.dstack([np.clip(rgb,0,255),a*255]).astype(np.float32);o[...,:3]*=a[...,None]
    o=cv2.resize(o,(w//S,h//S),interpolation=cv2.INTER_AREA);o[...,:3]/=np.maximum(o[...,3:]/255,1e-3);return np.clip(o,0,255).astype(np.uint8)
FEST=[(214,28,48),(236,52,70),(20,150,84),(46,190,104),(250,196,64),(255,150,40),(238,244,250),(170,18,60),(120,214,150)]
GOLD=[(250,196,64),(255,160,40),(255,214,110),(232,120,28)]
cv=np.zeros((1080,1920,4),np.uint8)
def paste(im,x,y):
    h,w=im.shape[:2];r=cv[y:y+h,x:x+w].astype(np.float32);s=im.astype(np.float32);a=s[...,3:]/255;b=r[...,3:]/255;oa=a+b*(1-a)
    r[...,:3]=(s[...,:3]*a+r[...,:3]*b*(1-a))/np.maximum(oa,1e-3);r[...,3:]=oa*255;cv[y:y+h,x:x+w]=r
def fit(t,W,pal,step):
    s=100
    f=ImageFont.truetype(FT,1000);b=f.getbbox(t);return text(t,int(1000*(W-32)/(b[2]-b[0])),pal,step)
A=fit("Season's Greetings",1740,FEST,62)
L=np.array(Image.open('/home/claude/vid/logo.webp').convert('RGBA'));al=L[...,3]>40;ys=np.where(al.any(1))[0];rows=al.sum(1)
mid=ys[0]+int((ys[-1]-ys[0])*.35)+int(np.argmin(rows[ys[0]+int((ys[-1]-ys[0])*.35):ys[0]+int((ys[-1]-ys[0])*.65)]))
print('logo',L.shape,'split',mid,'gap',rows[mid])
def crop(z):
    q=z[...,3]>40;y=np.where(q.any(1))[0];x=np.where(q.any(0))[0];return z[y[0]:y[-1]+1,x[0]:x[-1]+1]
T,D=crop(L[:mid]),crop(L[mid:]);H=136
rs=lambda z:np.array(Image.fromarray(z).resize((round(z.shape[1]*H/z.shape[0]),H),Image.LANCZOS))
T,D=rs(T),rs(D);F=text("From",176,GOLD,58,2)
F=crop(F);gap=-14;tot=F.shape[1]+44+T.shape[1]+gap+D.shape[1];x=(1920-tot)//2;print(A.shape,T.shape,D.shape,F.shape,tot)
y1=92;paste(A,(1920-A.shape[1])//2,y1);yb=y1+A.shape[0]+20
paste(F,x,yb+H-F.shape[0]);paste(T,x+F.shape[1]+44,yb);paste(D,x+F.shape[1]+44+T.shape[1]+gap,yb)
Image.fromarray(cv).save('greet.png');bg=np.zeros((1080,1920,3),np.uint8);bg[:]=(38,56,92);bg[700:]=(150,170,200)
a=cv[...,3:]/255.;Image.fromarray((cv[...,:3]*a+bg*(1-a)).astype(np.uint8)).save('greet.jpg',quality=88)
