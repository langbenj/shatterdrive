import numpy as np,time
from numba import njit,prange
from scipy.ndimage import gaussian_filter as G2,gaussian_filter1d as gf
from scipy.spatial import cKDTree
import track
N=1281;H=640.0
T=track.build();AL=track.alts(T)
rng=np.random.default_rng(5)
@njit
def h2(i,j,s):
    n=(i*374761393+j*668265263+s*1274126177)&0xffffffff;n=((n^(n>>13))*1103515245)&0xffffffff;return ((n^(n>>16))&0xffffff)/16777215.0
@njit(parallel=True)
def noise(X,Z,f,s):
    o=np.zeros(X.shape)
    for a in prange(X.shape[0]):
        for b in range(X.shape[1]):
            x=X[a,b]*f+1000;z=Z[a,b]*f+1000;i=int(np.floor(x));j=int(np.floor(z));u=x-i;v=z-j;u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10)
            o[a,b]=(h2(i,j,s)*(1-u)+h2(i+1,j,s)*u)*(1-v)+(h2(i,j+1,s)*(1-u)+h2(i+1,j+1,s)*u)*v
    return o
def fbm(X,Z,f,s,o=5,g=.5):
    r=0;a=1;t=0
    for k in range(o):r=r+a*noise(X+k*13.7,Z-k*7.1,f,s+k);t+=a;a*=g;f*=2.03
    return r/t
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
ax=np.linspace(-H,H,N);X,Z=np.meshgrid(ax,ax)
WL=7.0   # the lake in the middle
def lake(x,z,nz=0):
    d=np.full(np.shape(x),1e3)
    for a,b,r in [(58,184,56),(-6,190,60),(-62,176,46),(22,150,44)]:
        q=np.hypot(x-a,z-b)-r;h=np.clip(.5+.5*(d-q)/26,0,1);d=np.where(d>500,q,d*(1-h)+q*h-26*h*(1-h))
    isle=11-np.hypot((x-14)*.8,z-153)
    return np.maximum(d+nz,isle*1.0-3)
# ---- features along the main road: jumps (where, height, run-up)
JUMPS=[(690,2.6,24),(960,1.5,24),(1545,1.8,22),(2030,1.2,20),(2560,2.6,22),(3190,2.6,24),(3596,6.2,46),(4260,2.2,18),(5080,2.4,20),(5890,3.2,24),(6330,2.4,20),(7020,3.0,24)]
if __name__=='__main__':
    t0=time.time();log=lambda *a:print('%.0fs'%(time.time()-t0),*a,flush=True)
    s=T['s'];y=T['y'].copy();n=T['n'];jl=[]
    # down the bank, through the water and out the other side: two shallows, two deep channels
    ld=lake(T['x'],T['z']);inn=np.where((ld<0)&(np.arange(n)>4500))[0];fa,fb=inn.min(),inn.max();u=(np.arange(n)-fa)/(fb-fa)
    dep=np.where((u>-.6)&(u<1.6),np.clip(-ld*.05,-9,.42),-99);
    for c_,a_ in ((.30,.62),(.70,.85)):dep=dep+a_*np.exp(-((u-c_)*(fb-fa)/17)**2)*(dep>-50)
    # a causeway that dips under and comes up again: ankle deep in the dips, dry on the crests
    dep=np.where(dep>-50,(.05+.27*np.cos(2*np.pi*(np.arange(n)-fa-14)/52))*np.clip(np.minimum(np.arange(n)-fa,fb-np.arange(n))/10,0,1),-99.)
    y=np.where(dep>-50,WL-dep,y);y=gf(y,5,mode='wrap');log('ford',fa,fb,'depth',WL-y[fa:fb].min());T['y']=y
    JUMPS[:]=[j for j in JUMPS if not fa-150<j[0]<fb+140]+[(fa-12,1.9,20)];log('jumps',[j[0] for j in JUMPS])
    ramp=np.zeros(n)
    for a,h,r in JUMPS:
        d=(np.arange(n)-a+n/2)%n-n/2;up=(d<=0)&(d>-r);ramp[up]=np.maximum(ramp[up],h*np.clip(1+d[up]/r,0,1)**1.55);dn=(d>0)&(d<3.0);ramp[dn]=np.maximum(ramp[dn],h*(1-d[dn]/3.0)**1.3)
        if h<5:
            L=26;k=(d>=16)&(d<16+L);  # a landing slope of packed sand
            ramp[k]=np.maximum(ramp[k],h*.55*np.sin(np.pi*(d[k]-16)/L)**1.5*(1-(d[k]-16)/L*.3))
    # rollers in the dunes and over the river stones
    for a,b,A,l in [(1090,1210,.55,17),(1790,1900,.45,15),(6560,6660,.5,16)]:
        i=np.arange(a,b);ramp[i]+=A*(1-np.cos(2*np.pi*(i-a)/l))/2*ss(a,a+15,i)*ss(b,b-15,i)
    yr=y+ramp
    bank=np.clip(T['cur']*9.5,-.30,.30);bank=gf(bank,14,mode='wrap')*np.where(T['sec']=='temple',.35,1);bank=gf(bank,10,mode='wrap')
    bank=bank*(1-gf(((ld<8)&(np.arange(n)>5000)).astype(float),14,mode='wrap'))
    M=[dict(x=T['x'],z=T['z'],y=yr,yb=y,w=T['w'],tx=T['tx'],tz=T['tz'],bank=bank,prog=np.arange(n)*1.0,id=0)]
    for q,(k,a) in enumerate(AL.items()):
        m=a['n'];bb=gf(np.clip(a['cur']*8,-.24,.24),8);e=np.minimum(np.arange(m),m-1-np.arange(m));yy=a['y'].copy();r=np.zeros(m)
        if k=='crest':d=np.arange(m)-m*.52;r=np.where(d<=0,2.6*np.clip(1+d/26,0,1)**1.5,np.where(d<3,2.6*(1-np.clip(d/3,0,1)),0));yy+=6*np.sin(np.pi*np.arange(m)/m)**2
        if k=='lagoon':d=np.arange(m)-m*.55;r=np.where(d<=0,2.2*np.clip(1+d/20,0,1)**1.5,np.where(d<3,2.2*(1-np.clip(d/3,0,1)),0))
        a['yf']=yy+r*ss(8,40,e);M.append(dict(x=a['x'],z=a['z'],y=a['yf'],yb=yy,w=a['w'],tx=a['tx'],tz=a['tz'],bank=bb*ss(0,40,e),prog=a['prog'],id=q+1))
    log('roads')
    # ---- the desert before anyone built on it
    big=fbm(X,Z,1/420,3,4);base=10+16*(big-.35)
    wx=X+26*fbm(X,Z,1/90,40,3);wz=Z+26*fbm(X,Z,1/90,50,3)
    def dunes(l,a,sd,ang):
        c,q=np.cos(ang),np.sin(ang);u=(wx*c+wz*q)/l;v=fbm(X,Z,1/(l*2.2),sd,2)*2.4;p=(u+v)%1.0;return a*np.where(p<.72,(p/.72)**1.6,((1-p)/.28)**.9)
    east=ss(-60,240,X+.25*Z-60)*ss(-160,40,Z);dn=dunes(95,9,60,.5)*(.4+.9*fbm(X,Z,1/200,70,2))+dunes(38,1.7,80,.75)
    base=base+dn*(.22+.95*east)
    # table lands: hard rock over soft, cut into cliffs and steps
    m=fbm(X,Z,1/230,90,5,.52);mask=ss(180,-260,Z)*.36+ss(-330,-560,X)*.16+ss(420,600,X)*.12+ss(-60,-420,Z)*.16
    # the road decides where it needs high ground
    pts=np.vstack([np.c_[r['x'],r['z']] for r in M]);tree=cKDTree(pts);dist,idx=tree.query(np.c_[X.ravel(),Z.ravel()],workers=-1);dist=dist.reshape(N,N);idx=idx.reshape(N,N)
    Y0=np.concatenate([r['yb'] for r in M]);hr=G2(Y0[idx],22)
    rim=(np.abs(X)**6+np.abs(Z)**6)**(1/6);edge=ss(568,626,rim+95*(fbm(X,Z,1/130,33,4)-.52)+ss(60,20,dist)*-60)
    mesa=(m+mask-.62)*230;mesa=np.maximum(mesa,(edge*(.55+.95*fbm(X,Z,1/120,31,3)))*95)
    def strata(h):
        q=h/13.5+.55*(fbm(X,Z,1/70,120,3)-.5);f=np.floor(q);r=q-f;e=np.where(r<.62,r/.62*.16,.16+.84*ss(.62,.80,r));return (f+e)*13.5
    tab=np.where(mesa>0,strata(np.maximum(mesa,0)),0)*ss(0,10,mesa)
    # pull the plateau to road level where the road runs on top of it
    high=ss(16,36,hr)*ss(120,45,dist);land=base+tab
    land=land*(1-high)+high*np.minimum(np.maximum(land,hr-3+6*(fbm(X,Z,1/55,140,3)-.4)),hr+60)
    # canyon walls: rock must stand above the road in the slot, the mine and the cave
    sec=np.concatenate([T['sec']]+[np.full(a['n'],k) for k,a in AL.items()]);sn=sec[idx]
    can=G2(np.isin(sn,['slot','cave','mine']).astype(float)*ss(75,30,dist),7)
    wallh=hr+20+26*fbm(X,Z,1/48,150,4);wallh=strata(wallh)
    land=np.where(can>.02,np.maximum(land,land*(1-ss(.02,.35,can))+wallh*ss(.02,.35,can)),land)
    log('desert')
    # ---- wind and rare rain: droplets cut gullies into the slopes
    @njit
    def rain(h,hard,nd,seed):
        np.random.seed(seed);n=h.shape[0]
        for _ in range(nd):
            x=np.random.random()*(n-4)+1;z=np.random.random()*(n-4)+1;dx=0.;dz=0.;v=1.;w=1.;s=0.
            for k in range(46):
                i=int(x);j=int(z);u=x-i;t=z-j;a=h[j,i];b=h[j,i+1];c=h[j+1,i];d=h[j+1,i+1];gx=(b-a)*(1-t)+(d-c)*t;gz=(c-a)*(1-u)+(d-b)*u;y=a*(1-u)*(1-t)+b*u*(1-t)+c*(1-u)*t+d*u*t
                dx=dx*.12-gx*.88;dz=dz*.12-gz*.88;l=np.hypot(dx,dz)
                if l<1e-5:break
                dx/=l;dz/=l;x2=x+dx;z2=z+dz
                if x2<1 or z2<1 or x2>n-3 or z2>n-3:break
                i2=int(x2);j2=int(z2);u2=x2-i2;t2=z2-j2;y2=h[j2,i2]*(1-u2)*(1-t2)+h[j2,i2+1]*u2*(1-t2)+h[j2+1,i2]*(1-u2)*t2+h[j2+1,i2+1]*u2*t2;dh=y2-y
                cap=max(-dh,.01)*v*w*5.
                if s>cap or dh>0:
                    q=min(dh,s) if dh>0 else (s-cap)*.3;s-=q;q*=1.
                else:
                    q=-min((cap-s)*.28*hard[j,i],-dh);s-=q
                h[j,i]+=q*(1-u)*(1-t);h[j,i+1]+=q*u*(1-t);h[j+1,i]+=q*(1-u)*t;h[j+1,i+1]+=q*u*t
                v=np.sqrt(max(0.,v*v-dh*3.));w*=.965;x=x2;z=z2
    land=G2(land,.8);rain(land,np.clip(.35+.5*fbm(X,Z,1/40,200,3),.2,1)*(.35+.65*ss(2,9,np.hypot(*np.gradient(G2(land,3)))*10)),420000,3);log('rain')
    cl=G2(land,1.6);land=land*.35+cl*.65;e=ss(.35,1.1,np.hypot(*np.gradient(G2(land,2))));land=land*(1-.55*e)+strata(land)*.55*e
    # the lake bed: a shelf of sand, then deep green water
    ls=lake(X,Z,9*(fbm(X,Z,1/26,310,3)-.5));bowl=np.where(ls<0,WL-2.7*(1-np.exp(ls*.055))-.02,WL+np.minimum(ls*.085,3.2)+.02);q=ss(34,4,ls);land=land*(1-q)+bowl*q;land=np.where((ls>0)&(ls<60),np.maximum(land,WL+np.minimum(ls*.06,.8)),land)
    # ---- the river gorge under the leap is the canyon floor itself; carve the roads in
    def closest(r):
        k=cKDTree(np.c_[r['x'],r['z']]);d,i=k.query(np.c_[X.ravel(),Z.ravel()],workers=-1,distance_upper_bound=90);i=np.minimum(i,len(r['x'])-1);x,z=X.ravel(),Z.ravel();L=len(r['x']);jn=(i+1)%L if r['id']==0 else np.minimum(i+1,L-1);jp=(i-1)%L if r['id']==0 else np.maximum(i-1,0)
        al=(x-r['x'][i])*r['tx'][i]+(z-r['z'][i])*r['tz'][i];lat=-(x-r['x'][i])*r['tz'][i]+(z-r['z'][i])*r['tx'][i];f=np.clip(al,-1,1);L2=lambda v:np.where(f>0,v[i]+(v[jn]-v[i])*f,v[i]+(v[jp]-v[i])*-f)
        return np.where(np.isfinite(d),d,1e3).reshape(N,N),i.reshape(N,N),lat.reshape(N,N),L2(r['y']).reshape(N,N),L2(r['w']).reshape(N,N),L2(r['bank']).reshape(N,N),L2(r['yb']).reshape(N,N)
    def spread(rs):
        num=np.zeros((N,N));den=np.zeros((N,N))
        for r,sel in rs:
            sel=np.ones(len(r['x']),bool) if sel is None else sel;i=np.clip(np.rint(r['z'][sel]+H).astype(int),0,N-1);j=np.clip(np.rint(r['x'][sel]+H).astype(int),0,N-1);np.add.at(num,(i,j),r['yb'][sel]);np.add.at(den,(i,j),1)
        A=0;B=0
        for sg,w in ((4,1),(9,.05),(20,.002),(45,1e-4),(90,3e-6)):A=A+w*G2(num,sg)*sg*sg;B=B+w*G2(den,sg)*sg*sg
        return A/np.maximum(B,1e-30)
    out=land.copy();LAT=np.full((N,N),99.);PRG=np.zeros((N,N));WID=np.full((N,N),12.);best=np.full((N,N),1e3);RID=np.zeros((N,N),np.uint8);road=np.zeros((N,N))
    order=[M[1],M[2],M[3],M[4],M[0]]
    leap=(np.arange(n)>3400)&(np.arange(n)<3790)
    def lay(out,r,sel=None,lev=None):
        d,i,lat,yy,w,bk,yb=closest(r);a=np.abs(lat);sx=np.concatenate([T['sec']]) if r['id']==0 else np.full(len(r['x']),list(AL)[r['id']-1]);sc=sx[i]
        # how far the road's own level reaches before the land takes over
        md='wrap' if r['id']==0 else 'nearest';V=lambda a,b,c:gf(np.where(np.isin(sx,['slot','cave','mine']),a,np.where(np.isin(sx,['climb','mesa','leap']),b,c)).astype(float),16,mode=md)[i];sh=V(2.2,5,9)*(.75+.6*fbm(X,Z,1/22,210,2));fade=V(6,20,38)*(.7+.6*fbm(X,Z,1/35,220,2))
        q=np.clip(lat,-w-3,w+3)*bk;inside=ss(w+2.5,w-1,a);g=ss(w-1,w+9,a);lvl=(yb+(yy-yb)*inside)*(1-g)+(lev if lev is not None else yb)*g+q*(1-ss(w+4,w+22,a));k=1-ss(w+sh,w+sh+fade,d)
        ok=d<89
        if sel is not None:ok&=sel[i]
        k=np.where(ok,k,0);res=out*(1-k)+(lvl)*k
        return res,d-w,lat,w,i,np.where(ok,inside,0),k
    # first the high road with the leap in it, then the canyon road cuts through below
    hs=(np.arange(n)<4000)|(np.arange(n)>4900);LH=spread([(M[0],hs)]+[(r,None) for r in (M[1],M[3],M[4])]);res,e,lat,w,i,ins,k=lay(out,M[0],sel=hs,lev=LH);out=res;pr0=(e,lat,w,i,ins)
    low=(np.arange(n)>=3900)&(np.arange(n)<=5000)
    # the gorge the leap crosses: sheer sides, 50 m wide at the top
    gi=np.arange(4290,4530);gk=cKDTree(np.c_[T['x'][gi],T['z'][gi]]);gd,gq=gk.query(np.c_[X.ravel(),Z.ravel()],workers=-1);gd=gd.reshape(N,N);gy=y[gi][gq].reshape(N,N)
    prof=gy+np.maximum(0,(gd-14.5+3.2*(fbm(X,Z,1/14,230,3)-.5)))*5.2;out=np.minimum(out,np.where(gd<48,prof,1e9))
    LL=spread([(M[0],low),(M[2],None)]);res,e2,lat2,w2,i2,ins2,k2=lay(out,M[0],sel=low,lev=LL);out=np.where(k2>0,res,out)
    for r in M[1:]:
        res,e3,lat3,w3,i3,ins3,k3=lay(out,r,lev=LL if r['id']==2 else LH);end=np.minimum(i3,len(r['x'])-1-i3);kk=k3*ss(3,26,end)
        mm=np.minimum(np.abs(pr0[0]),99);keep=ss(1.5,-6,np.minimum(pr0[0],e2));out=np.where(kk>0,(out*(1-k3)+res*k3)*(1-keep)+out*keep if False else out*keep+res*(1-keep),out)
        for a,b in ((LAT,lat3),(WID,w3)):a[...]=np.where(e3<best,b,a)
        PRG=np.where(e3<best,r['prog'][i3],PRG);RID=np.where(e3<best,r['id'],RID).astype(np.uint8);best=np.minimum(best,e3)
    for (e_,la,w_,ii) in ((pr0[0],pr0[1],pr0[2],pr0[3]),(e2,lat2,w2,i2)):
        sel=((ii<4000)|(ii>4900)) if e_ is pr0[0] else ((ii>=3900)&(ii<=5000));e_=np.where(sel,e_,1e3);c=e_<best+1.0
        LAT=np.where(c,la,LAT);WID=np.where(c,w_,WID);PRG=np.where(c,ii*1.0,PRG);RID=np.where(c,0,RID).astype(np.uint8);best=np.minimum(best,e_)
    off=ss(2.2,9,best);wat=ls<30;tgt=np.where(ls<0,np.minimum(out,bowl),np.maximum(out,WL+np.minimum(ls*.05,.6)));out=np.where(wat,out*(1-off)+tgt*off,out)
    log('roads cut',best.shape)
    # the lagoon beside the return road
    lx,lz,lr=-215*.8,575*.8-24,1
    np.savez('/home/claude/race/gen/w.npz',h=out.astype(np.float32),lat=LAT.astype(np.float32),wid=WID.astype(np.float32),prg=PRG.astype(np.float32),rid=RID,edge=best.astype(np.float32),yr=yr,yb=y,bank=bank,**{'yf_'+k:a['yf'] for k,a in AL.items()})
    log('saved',out.min(),out.max())
    # ---- light: how much of the low sun and of the open sky each metre sees
    @njit(parallel=True)
    def light(h,lx,ly,lz):
        n=h.shape[0];S=np.zeros((n,n),np.float32);A=np.zeros((n,n),np.float32);l=np.hypot(lx,lz);ux=lx/l;uz=lz/l;tt=ly/l
        for j in prange(n):
            for i in range(n):
                y=h[j,i]+.15;t=1.5;m=1.
                while t<420.:
                    x=i+ux*t;z=j+uz*t
                    if x<1 or z<1 or x>n-2 or z>n-2:break
                    a=int(x);b=int(z);u=x-a;v=z-b;g=h[b,a]*(1-u)*(1-v)+h[b,a+1]*u*(1-v)+h[b+1,a]*(1-u)*v+h[b+1,a+1]*u*v;c=(y+tt*t-g)/(t*.028+.12)
                    if c<m:
                        m=c
                        if m<=-1:break
                    t+=max(.8,t*.03)
                S[j,i]=max(0.,min(1.,(m+1)*.5))
                o=0.
                for k in range(16):
                    c=np.cos(k*.3927+.2);q=np.sin(k*.3927+.2);e=0.;t=1.5
                    while t<70.:
                        a=int(i+c*t);b=int(j+q*t)
                        if a<0 or b<0 or a>=n or b>=n:break
                        e=max(e,(h[b,a]-h[j,i])/t);t*=1.32
                    o+=1-e/np.sqrt(1+e*e)
                A[j,i]=o/16
        return S,A
    L=np.array([-.4747,.24,-.8631]);S,A=light(out,*L);S=G2(S,.7);A=G2(A,.6);np.savez('/home/claude/race/gen/l.npz',S=S,A=A);log('light')
    np.savez('/home/claude/race/gen/w2.npz',lake=ls,fa=fa,fb=fb,ramp=ramp)
    from PIL import Image
    L=np.array([-.475,.30,-.863]);L/=np.linalg.norm(L);gz,gx=np.gradient(out);nn=np.dstack([-gx,np.ones_like(gx),-gz]);nn/=np.linalg.norm(nn,axis=2,keepdims=True);sh=np.clip((nn*L).sum(2),0,1)
    slope=nn[...,1];c=np.where((slope>.72)[...,None],np.array([214,170,118]),np.array([172,84,50]))*((.30+.45*A)[...,None]+S[...,None]*.75*sh[...,None]);c=np.where((best<0)[...,None],c*.45+np.array([70,66,64])*.55,c);c*=np.clip(.75+out/140,.6,1.3)[...,None];c=np.where(((out<WL)&(ls<40))[...,None],c*.4+np.array([20,110,110])*.6,c)
    Image.fromarray(np.clip(c,0,255).astype(np.uint8)).save('/tmp/world.png')
