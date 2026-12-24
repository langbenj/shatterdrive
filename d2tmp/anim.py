import numpy as np,cv2,os
from PIL import Image
rng=np.random.default_rng(11)
G=cv2.imread('greet.png',-1).astype(np.float32);A=G[...,3:]/255;P=G.copy();P[...,:3]*=A   # premultiplied BGRA
al=(G[...,3]>2);ys,xs=np.where(al);H,W=1080,1920;step=64
src=open('art.py').read();exec('def voro'+src.split('def voro')[1].split('def text')[0]);lab,_=voro(H,W,step);sh=[]
lab=np.where(al,lab,-1)
for i in np.unique(lab[lab>=0]):
    m=(lab==i).astype(np.uint8);n,cc,st,ce=cv2.connectedComponentsWithStats(m,connectivity=8)
    for k in range(1,n):
        x,y,w,h,a=st[k]
        x0,y0=x-1,y-1;x1,y1=x+w+1,y+h+1
        mk=(cc[y0:y1,x0:x1]==k).astype(np.float32)[...,None];sh.append((P[y0:y1,x0:x1]*mk,x0,y0,ce[k]))
print('shards',len(sh))
R=[]
for s,x,y,c in sh:
    row=0 if c[1]<372 else 1;t0=4+30*(c[0]/W)+(14 if row else 0)+rng.uniform(0,7);d=rng.uniform(30,38)
    ang=rng.uniform(0,6.28);r=rng.uniform(420,900);sx=960+(c[0]-960)*1.35+np.cos(ang)*r*.6;sy=c[1]+np.sin(ang)*r*.75+rng.uniform(-60,160)
    R.append((t0-16,d+14,np.array([sx,sy]),rng.uniform(-420,420),rng.uniform(1.2,2.6)*rng.choice([-1,1]),rng.uniform(1.3,2.3)))
end=max(r[0]+r[1] for r in R);print('assembled at',end)
os.makedirs('gf',exist_ok=True)
sil=cv2.resize(P[...,3],(480,270),interpolation=cv2.INTER_AREA)
N=int(np.ceil(end))+1;N2=N+44
gy,gx=np.mgrid[0:H,0:W].astype(np.float32)
def shadow(a):
    q=cv2.resize(a,(480,270),interpolation=cv2.INTER_AREA);q=np.clip(cv2.GaussianBlur(q,(0,0),9)*1.05+cv2.GaussianBlur(q,(0,0),2.5)*.5,0,190);return cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC)
def save(f,cv):
    s=np.clip(shadow(cv[...,3]),0,255)/255;a=np.clip(cv[...,3]/255,0,1);oa=a+s*(1-a);rgb=np.clip(cv[...,:3]/np.maximum(oa,1e-3)[...,None],0,255);rgb[oa<.004]=0
    cv2.imwrite('gf/g%03d.webp'%f,np.dstack([rgb,oa*255]).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84])
def render(f):
    cv=np.zeros((H,W,4),np.float32)
    for (s,x,y,c),(t0,d,p0,rot,tw,sc) in zip(sh,R):
        q=(f-t0)/d
        if q<=0:continue
        q=min(1,q);e=1-(1-q)**3.2;fade=min(1,q*5);u=1-e
        if q>=1:M=None
        ctr=np.array(c);pos=p0*(u)+ctr*e+np.array([np.sin(e*3.14)*40*np.sign(rot),-np.sin(e*3.14)*50]);k=1+(sc-1)*u
        th=np.deg2rad(rot*u);sq=np.cos(tw*3.14*u);sq=np.sign(sq)*max(.08,abs(sq)) if sq else .08
        ca,sa=np.cos(th),np.sin(th);M=np.array([[ca,-sa],[sa,ca]])@np.diag([sq*k,k])
        h,w=s.shape[:2]
        if q>=1:cv[y:y+h,x:x+w]+=s;continue
        cs=np.array([[0,0],[w,0],[0,h],[w,h]],float)+[x,y]-ctr;q4=cs@M.T+pos;a0=np.floor(q4.min(0)).astype(int)-1;b0=np.ceil(q4.max(0)).astype(int)+2
        x0,y0=max(0,a0[0]),max(0,a0[1]);x1,y1=min(W,b0[0]),min(H,b0[1])
        if x1<=x0 or y1<=y0:continue
        T=np.zeros((2,3),np.float64);T[:,:2]=M;T[:,2]=pos-M@(ctr-[x,y])-[x0,y0]
        o=cv2.warpAffine(s,T,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)
        o[...,:3]*=1+.55*u*(.5+.5*np.sin(rot+f*.35));o[...,:3]=np.minimum(o[...,:3],o[...,3:]);o*=fade
        r=cv[y0:y1,x0:x1]
        if q>.9:
            b=(q-.9)/.1;over=o+r*(1-o[...,3:]/255);add=np.minimum(o+r,255);r[:]=over*(1-b)+add*b
        else:r[:]=o+r*(1-o[...,3:]/255)
    return cv
def glint(cv,f,a):
    p=(f-a)/44;c=-300+p*2700;b=np.exp(-((gx+gy*.55-c)/75)**2)*.75;cv=cv.copy();cv[...,:3]+= (cv[...,3:]-cv[...,:3])*b[...,None];return cv
import sys
fr=range(N2) if len(sys.argv)<2 else map(int,sys.argv[1:])
fin=np.zeros((H,W,4),np.float32);fin[:]=P
for f in fr:
    cv=render(f) if f<N else fin
    if f>=N:cv=glint(cv,f,N)
    save(f,cv)
save(N2,fin);print('N',N,'glint end',N2)
