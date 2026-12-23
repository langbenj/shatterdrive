import numpy as np,io,base64,json
from PIL import Image
from scipy.ndimage import gaussian_filter as G
S=2048;SZ=5.0;rng=np.random.default_rng(8);g=lambda a,s:G(a,s,mode='wrap')
def per(fx,fy,seed,o=5,b=1.0): # tiling noise by shaping white noise
    r=np.random.default_rng(seed);w=np.fft.rfft2(r.standard_normal((S,S)));ky=np.fft.fftfreq(S)[:,None]*S;kx=np.fft.rfftfreq(S)[None]*S;k=np.sqrt((kx/fx)**2+(ky/fy)**2);f=np.fft.irfft2(w*np.exp(-0.5*np.maximum(k-1,0)**2/(o*o))/(1+k**2)**(b),(S,S));f-=f.mean();return f/f.std()
x_=np.arange(S)/S;X,Y=np.meshgrid(x_,x_);warp=per(3,3,1)*.010+per(12,8,2)*.0022
lam=per(2,46,20,4,.75);lam2=per(5,150,21,3,.6);rough_=per(9,14,22,6,.9);grain=per(210,210,23,3,.35);lump=per(26,34,24,5,.8)
h=.30*lump+.26*lam+.13*lam2+.34*rough_+.10*grain
pits=per(48,40,9,3,.45);h-=1.1*np.clip(pits-1.35,0,1.2);chips=per(14,20,10,4,.7);h-=.55*(1/(1+np.exp(-(chips-1.0)*14)))
# broken fractures: short dark lines that start and stop
f1=np.abs(per(5,3,31,5,.85));m1=np.clip(per(6,6,32,3)-.25,0,1);h-=.75*np.exp(-(f1/.035)**2)*m1;f2=np.abs(per(3,9,33,5,.85));m2=np.clip(per(7,7,34,3)-.5,0,1);h-=.6*np.exp(-(f2/.03)**2)*m2
h=g(h,.8);h=(h-np.quantile(h,.001))/(np.quantile(h,.999)-np.quantile(h,.001));h=np.clip(h,0,1);Hh=h*.17
hard=np.ones(1);i=np.zeros((S,S),int)
px=SZ/S;gy,gx=np.gradient(np.pad(Hh,1,mode='wrap'));gx=gx[1:-1,1:-1]/px;gy=gy[1:-1,1:-1]/px;nx,ny=-gx,gy;l=np.sqrt(nx*nx+ny*ny+1);nx/=l;ny/=l
occ=np.clip(.78+5.5*(Hh-g(Hh,26))+6*(Hh-g(Hh,7)),.30,1.12)
tone=(.86+.16*(hard[i]-.5))*occ*(1+.05*per(12,30,12))*(1+.05*per(160,160,13,3,.5));col=np.dstack([tone*q for q in (.80,.765,.72)]);col*=(1+.03*per(4,20,14))[...,None]
rough=np.clip(.86-.10*hard[i]+.05*per(80,80,15,3,.5),.5,1)
dn=lambda a:np.asarray(Image.fromarray(a.astype(np.float32)).resize((1024,1024),Image.LANCZOS))
c=np.clip(np.dstack([dn(col[...,k]) for k in range(3)])*255*.86,0,255).astype(np.uint8);q=np.zeros((2048,2048),np.uint8);q[:1024,:1024]=np.clip((dn(nx)*.5+.5)*255,0,255);q[:1024,1024:]=np.clip((dn(ny)*.5+.5)*255,0,255);q[1024:,:1024]=np.clip(dn(h)*255,0,255);q[1024:,1024:]=dn(rough)*255
def w(a,ql):b=io.BytesIO();Image.fromarray(a).convert('RGB').save(b,'WEBP',quality=ql,method=5);return base64.b64encode(b.getvalue()).decode()
d=dict(size=SZ,z0=0,z1=.17,mid=float(h.mean()),c=w(c,82),m=w(q,78));open('/home/claude/race/out/strata.js','w').write('groundData("strata",'+json.dumps(d,separators=(',',':'))+')');Image.fromarray(c).save('/tmp/tile.png');print(len(d['c'])+len(d['m']))
