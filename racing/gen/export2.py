import numpy as np,json,gzip,zlib,base64,pickle
import track,world
from world import lake,WL,fbm,ss,N,H,JUMPS
from scipy.spatial import cKDTree as cKD
from scipy.ndimage import gaussian_filter1d as gf,gaussian_filter as G2,distance_transform_edt as edt
rng=np.random.default_rng(12);w=np.load('w.npz');l=np.load('l.npz');w2=np.load('w2.npz');h=w['h'];T=track.build();AL=track.alts(T);n=T['n'];T['y']=w['yb']
fa,fb=int(w2['fa']),int(w2['fb']);JUMPS[:]=[j for j in JUMPS if not fa-150<j[0]<fb+140]+[(fa-12,1.9,20)]
def gh(x,z):
    x=np.clip(np.asarray(x)+H,0,N-1.001);z=np.clip(np.asarray(z)+H,0,N-1.001);i=x.astype(int);j=z.astype(int);u=x-i;v=z-j;return np.where(u+v<=1,h[j,i]*(1-u-v)+h[j,i+1]*u+h[j+1,i]*v,h[j+1,i+1]*(u+v-1)+h[j+1,i]*(1-u)+h[j,i+1]*(1-v))
def pt(r,i,lat):i=int(i)%len(r['x']);return r['x'][i]-r['tz'][i]*lat,r['z'][i]+r['tx'][i]*lat
edge=w['edge'];lk=w2['lake'];STAND=[];h=h.copy();ledge=np.array(edge)
zones=[(14,340,1,22),(14,340,-1,22),(7180,7470,1,14),(7180,7470,-1,14),(6700,7000,1,8),(6700,7000,-1,8),(820,1130,1,8),(820,1130,-1,8),(1330,1560,1,6),(1330,1560,-1,6),(3000,3560,1,14),(3000,3560,-1,14),(3690,3800,1,6),(3690,3800,-1,6),(5480,5760,1,8),(5480,5760,-1,8),(5880,6080,1,8),(5880,6080,-1,8),(6320,6640,1,10),(6320,6640,-1,10),(2150,2420,1,6),(2150,2420,-1,6)]
busy=np.zeros((N,N),bool)
for a,b,q,mx in zones:
    c=0;s_=a
    while s_<b and c<mx:
        i=s_%n;W=T['w'][i]+1.7+3.4;P_=np.array([[pt(T,i,q*(W+f))[k]+(T['tx'][i],T['tz'][i])[k]*e for k in(0,1)] for e in np.linspace(-4.3,4.3,6) for f in np.linspace(-.8,8.4,6)]);y=gh(P_[:,0],P_[:,1]);jj=np.rint(P_[:,1]+H).astype(int);ii=np.rint(P_[:,0]+H).astype(int)
        if y.max()-y.min()<3.0 and ledge[jj,ii].min()>2.6 and lk[jj,ii].min()>4 and not busy[jj,ii].any() and abs(y.mean()-T['y'][i])<3.5:
            y0=float(np.quantile(y,.35));gx_,gz_=np.meshgrid(np.arange(N)-H,np.arange(N)-H);cx,cz=pt(T,i,q*(W+3.8));dx,dz=gx_-cx,gz_-cz;al=np.abs(dx*T['tx'][i]+dz*T['tz'][i]);la=np.abs(-dx*T['tz'][i]+dz*T['tx'][i]);k=np.clip((9-al)/3.5,0,1)*np.clip((8.6-la)/3.2,0,1);k=k*k*(3-2*k)*np.clip((ledge-1.8)/1.5,0,1);h=h*(1-k)+y0*k;busy|=(al<5)&(la<6);x,z=pt(T,i,q*W);STAND.append((float(x),float(z),float(np.arctan2(T['tz'][i]*q,-T['tx'][i]*q)),y0,i,q));c+=1;s_+=8
        else:s_+=4
print('stands',len(STAND))
gz,gx=np.gradient(G2(h,.6));ny=1/np.sqrt(gx*gx+gz*gz+1);NX=-gx*ny;NZ=-gz*ny
at=lambda a,x,z:a[np.clip(np.rint(np.asarray(z)+H).astype(int),0,N-1),np.clip(np.rint(np.asarray(x)+H).astype(int),0,N-1)]
# ---------------- roads for the game: every metre, plus a racing line and what speed each metre can be taken at
def line(x,z,tx,tz,w,loop):
    n=len(x);o=np.zeros(n);px,pz=-tz,tx;md='wrap' if loop else 'nearest'
    for k in (60,44,30,20,12,8):
        for _ in range(60):
            X=x+px*o;Z=z+pz*o
            if loop:mx=(np.roll(X,k)+np.roll(X,-k))/2;mz=(np.roll(Z,k)+np.roll(Z,-k))/2
            else:
                i=np.arange(n);a=np.maximum(i-k,0);b=np.minimum(i+k,n-1);f=(i-a)/np.maximum(b-a,1);mx=X[a]*(1-f)+X[b]*f;mz=Z[a]*(1-f)+Z[b]*f
            o+=.5*((mx-X)*px+(mz-Z)*pz);o=np.clip(o,-(w-3.2),w-3.2)
    o=gf(o,6,mode=md);X=x+px*o;Z=z+pz*o;D=(lambda v:(np.roll(v,-1)-np.roll(v,1))/2) if loop else np.gradient;dx,dz=D(X),D(Z);a=np.unwrap(np.arctan2(dz,dx));cur=(np.angle(np.exp(1j*(np.roll(a,-1)-a))) if loop else np.gradient(a))/np.hypot(dx,dz);cur=gf(cur,5,mode=md);v=np.minimum(92,np.sqrt(60/np.maximum(np.abs(cur),1e-5)))
    for _ in range(2):
        for i in range(n-1 if not loop else n-1,-1,-1):
            j=(i+1)%n if loop else min(i+1,n-1);v[i]=min(v[i],np.sqrt(v[j]**2+2*30))
    return o,v
R=[]
def road(name,x,z,y,w,tx,tz,cur,loop,extra):
    o,v=line(x,z,tx,tz,w,loop);q=lambda a,k:[int(round(float(t)*k)) for t in a];R.append(dict(name=name,n=len(x),x=q(x,50),z=q(z,50),y=q(gh(x,z),50),w=q(w,10),tx=q(tx,1000),tz=q(tz,1000),o=q(o,20),v=q(v,5),**extra));return o,v
ov=road('main',T['x'],T['z'],None,T['w'],T['tx'],T['tz'],T['cur'],True,{})
for k,a in AL.items():road(k,a['x'],a['z'],None,a['w'],a['tx'],a['tz'],a['cur'],False,dict(sa=int(a['sa']),sb=int(a['sb']),main=int(a['main'])))
print('lap at racing speed %.0f s'%(1/np.minimum(ov[1],62)).sum())
sec=T['sec'];spans=[];i=0
while i<n:
    j=i
    while j<n and sec[j]==sec[i]:j+=1
    spans.append([str(sec[i]),i,j]);i=j
P=lambda s,lat=0:(T['x'][int(s)%n]-T['tz'][int(s)%n]*lat,T['z'][int(s)%n]+T['tx'][int(s)%n]*lat);ang=lambda s:float(np.arctan2(-T['tx'][int(s)%n],-T['tz'][int(s)%n]))
# ---------------- what stands where
edge=w['edge'];lk=w2['lake'];props={};solid=[]
def put(k,x,z,s=1,ry=None,dy=0,rx=0,rz=0,y=None):props.setdefault(k,[]).append([round(float(x),2),round(float((gh(x,z) if y is None else y)+dy),2),round(float(z),2),round(float(s),2),round(float(rng.random()*6.28 if ry is None else ry),2)]+([round(float(rx),2),round(float(rz),2)] if rx or rz else []))
taken=busy.copy()|((edge>.3)&(edge<4.2))
def scatter(count,ok,fn,gap):
    ok=ok&~taken;c=np.argwhere(ok);rng.shuffle(c);got=[];cell={}
    for j,i in c:
        if len(got)>=count:break
        x,z=i-H+rng.random()-.5,j-H+rng.random()-.5;k=(int(x//gap),int(z//gap))
        if any(np.hypot(x-a,z-b)<gap for p in (-1,0,1) for q in (-1,0,1) for a,b in cell.get((k[0]+p,k[1]+q),[])):continue
        cell.setdefault(k,[]).append((x,z));got.append(1);fn(x,z)
slope=1-ny;dens=fbm(world.X,world.Z,1/45,401,3);cliff=G2((slope>.35).astype(float),4)
inx=np.maximum(abs(world.X),abs(world.Z))<628
# arches astride the road
arches=[(1700,0),(2440,1),(4620,0),(4960,1),(5130,0)]
for s,k in arches:
    x,z=P(s);y=min(gh(*P(s,18)),gh(*P(s,-18)),gh(x,z)+2);a=ang(s);put('arch%d'%k,x,z,1.0,a,y=y,dy=-.8)
    for q in (-1,1):solid.append([*P(s,q*(23+1.5*k)),6.0,14])
# boulders: at the foot of the cliffs, along the shoulders, and a few that rolled onto the road
def boulder(lo,hi):
    def f(x,z):
        s=lo+(hi-lo)*rng.random()**2.4;put('b%d'%rng.integers(4),x,z,s,dy=-.12*s,rx=(rng.random()-.5)*.5,rz=(rng.random()-.5)*.5)
        if s>1.0:solid.append([x,z,.82*s,1.3*s])
    return f
scatter(260,(edge>5)&(edge<60)&(cliff>.12)&(slope<.3)&(lk>14)&inx,boulder(1.2,5.2),7);scatter(520,(edge>3)&(edge<45)&(slope<.25)&(dens>.5)&(lk>6)&inx,boulder(.3,1.3),3)
scatter(120,(edge>3.4)&(edge<6)&(slope<.4)&(cliff>.05)&(lk>6),boulder(.25,.8),4)
# what is in the way breaks: crates, drums and roadworks nobody finished
OBS=[(610,-5,'drums'),(622,-2,'drums'),(1010,6,'crates'),(1320,-5,'barricade'),(1326,5,'crates'),(2080,5,'drums'),(2620,-6,'crates'),(2628,-3.4,'crates'),(2900,-5,'barricade'),(2935,6,'drums'),(3270,-1,'crates'),(3950,6,'drums'),(4075,5,'crates'),(4180,-6,'drums'),(4330,2,'crates'),(4520,-4,'barricade'),(4700,6,'drums'),(4835,-5,'crates'),(5290,5,'barricade'),(5296,-5,'crates'),(5650,-6,'crates'),(5860,6,'drums'),(6450,5,'barricade'),(6640,-5,'drums'),(6648,-2.4,'drums'),(7090,5,'crates'),(7360,-6,'drums')]
for s,q,k in OBS:x,z=P(s,q);put(k,x,z,1.0,ang(s)+(rng.random()-.5)*(.3 if k=='barricade' else 1.2),dy=-.02)
for s,q in [(1330,30),(2700,-30),(520,34),(1010,-36),(2310,34),(7300,-34),(1650,-30)]:
    x,z=P(s,q)
    if at(edge,x,z)>8 and at(slope,x,z)<.3:put('hood%d'%rng.integers(2),x,z,.9+.5*rng.random(),dy=-1.5);solid.append([x,z,3.6,12])
scatter(26,(edge>14)&(edge<110)&(slope<.2)&(lk>40)&(world.Z<330)&inx&(dens>.42),lambda x,z:(put('hood%d'%rng.integers(2),x,z,.8+1.1*rng.random()**2,dy=-1.5),solid.append([x,z,3.9,12])),34)
# cacti and other things that break
flat=(slope<.22)&(lk>26)&inx&(cliff<.3)&(edge>5)
for k,cnt,gap,far in (('saguaro2',330,9,85),('pear',300,5,40),('ocotillo',190,7,50),('joshua',150,12,90)):scatter(cnt,flat&(edge<far)&(dens<.62),(lambda k:lambda x,z:put(k,x,z,(.8+.45*rng.random()),dy=-.08))(k),gap)
for s in range(5500,6040,30):
    for q in (-1,1):
        x,z=P(s,q*(T['w'][s]+5.2))
        if at(edge,x,z)>2.5 and not at(busy,x,z):put('obelisk' if (s//30)%2 else ('columnb' if rng.random()<.45 else 'column'),x,z,1.15,ang(s),dy=-.05);((s//30)%2==0) and solid.append([x,z,1.5,9])
for s,q in [(1120,7),(1130,3.4),(2380,-7.5),(2392,-3.8),(3010,6.5),(3018,3),(5400,-7),(5410,-3.2),(6700,7),(6712,3.6),(6990,-6)]:x,z=P(s,q);put('cart' if s%3 else 'fanous',x,z,.95,ang(s)+.4)
for s in range(1745,1960,24):
    k=(s-1745)/215;sc=1.04-.10*abs(k-.45)*1.2
    for q in (-1,1):x,z=P(s);put('rib',x,z,round(sc,2),ang(s)+(0 if q>0 else np.pi),y=float(gh(x,z)),dy=-.4);solid.append([*P(s,q*19*sc),1.7,12])
x,z=P(1712,25);put('skull',x,z,1.25,ang(1712)+2.5,dy=-.5);solid.append([x,z,6,9])
x,z=P(4);put('gantry',x,z,1,ang(4),dy=0);[solid.append([*P(4,q*17.2),1.9,12]) for q in (-1,1)]
# barriers of stained glass across part of the road, stacks of tyres on the outside of the hairpins
PIN=[(860,-5),(860,4),(1420,0),(2170,-4),(2170,5),(2760,3),(3300,-5),(3300,5),(4010,-4),(4010,4),(4610,0),(4900,4),(5600,-5),(5600,5),(6420,-4),(6420,4),(6780,-5),(7170,-4),(7170,5)]
glass=[[s,q] for s,q in [(840,-6),(840,2),(1420,6),(2150,-6),(2150,-1),(3300,6),(3300,0),(4000,-5),(5600,5),(5760,-5),(6480,0),(6780,-6),(7150,5),(7150,0)]]
# the oasis
def palm(x,z):put('palm%d'%rng.integers(3),x,z,.85+.5*rng.random(),dy=-.1);solid.append([x,z,.45,8])
scatter(105,(lk>1.5)&(lk<17)&(edge>2.5)&(slope<.3),palm,5.2);scatter(6,(lk>1.0)&(np.hypot(world.X-14,world.Z-153)<13),palm,3.6)
scatter(330,(lk>-3.2)&(lk<2.2)&(edge>1.5),lambda x,z:put('reed%d'%rng.integers(2),x,z,.8+.7*rng.random(),dy=-.15),1.7);scatter(170,(lk>1)&(lk<20)&(edge>1)&(slope<.3),lambda x,z:put('bush',x,z,.6+.8*rng.random(),dy=-.05),3.2);scatter(70,(lk<-7)&(edge>2)&(h<WL-.6),lambda x,z:put('pad',x,z,.7+.8*rng.random(),y=WL+.02),3)
scatter(300,(edge>1)&(edge<50)&(slope<.2)&(lk>20)&(dens>.4)&(cliff<.4)&inx,lambda x,z:put('scrub',x,z,.5+.8*rng.random(),dy=-.05),6)
# the cave: a vault over the road, crystals along the walls
c0=[a for a in spans if a[0]=='cave'][0];c0,c1=c0[1]+25,c0[2]-55
m=[];ca=np.arange(c0,c1,1.5);K=26
A=l['A'].copy();S=l['S'].copy();ii=w['prg'];cv=ss(c0-2,c0+8,ii)*ss(c1+2,c1-8,ii)*(edge<9)*(w['rid']==0)*(np.abs(w['lat'])<30);cv=G2(cv,1.0);S*=(1-np.clip(cv*1.2,0,1));A*=1-.80*np.clip(cv,0,1)
for s in range(c0+6,c1-6,9):
    for q in (-1,1):
        if rng.random()<.8:x,z=P(s,q*(T['w'][s]+2.6+rng.random()*1.2));put('cryst%d'%rng.integers(3),x,z,.7+1.2*rng.random(),dy=-.3,rz=-q*.25*np.cos(ang(s)),rx=q*.25*np.sin(ang(s)))
import rocks
sd=np.arange(c0,c1+.1,1.6);X=[];AO=[]
for s in sd:
    i=int(s)%n;W=T['w'][i]+4.4+3*(rocks.n3(np.array([[s*.07,3,1.]]),1,5)[0]-.5);HH=10.5+3.5*(rocks.n3(np.array([[s*.05,7,1.]]),1,6)[0]-.5);y0=gh(T['x'][i],T['z'][i]);b=np.linspace(-.06,np.pi+.06,K+1);X.append(np.c_[T['x'][i]-T['tz'][i]*W*np.cos(b),y0-1+HH*np.abs(np.sin(b))**.75*np.sign(np.sin(b)+.001),T['z'][i]+T['tx'][i]*W*np.cos(b)])
X=np.array(X);sh=X.shape[:2]
def wob(X):
    Q=X.reshape(-1,3);c=np.repeat(np.c_[[T['x'][int(s)%n] for s in sd],[gh(*P(s))+4 for s in sd],[T['z'][int(s)%n] for s in sd]],K+1,0);o=Q-c;o/=np.linalg.norm(o,axis=1,keepdims=True);d=2.6*(rocks.fb3(Q,.22,71,4)-.45)+1.1*(rocks.n3(Q*[.02,1.1,.02],1,9)-.5);return (Q+o*d[:,None]).reshape(X.shape)
X=wob(X)
def shell(X,flip):
    a,b=X.shape[:2];du=np.gradient(X,axis=0);dv=np.gradient(X,axis=1);nn=np.cross(du,dv);nn/=np.linalg.norm(nn,axis=2,keepdims=True)+1e-9;I=[]
    g=np.arange(a*b).reshape(a,b);q=np.stack([g[:-1,:-1],g[1:,:-1],g[:-1,1:],g[:-1,1:],g[1:,:-1],g[1:,1:]],-1).reshape(-1,3);nn=nn*flip;return X.reshape(-1,3),nn.reshape(-1,3),(q if flip>0 else q[:,::-1])
mid=X[len(X)//2];tst=np.cross(X[1]-X[0],np.gradient(X[0],axis=0));up=tst[K//2][1];fl=-1 if up>0 else 1
V0,N0,I0=shell(X,fl);parts=[(V0,N0,np.full(len(V0),.5),I0)]
for e,sg in ((0,-1),(len(sd)-1,1)):  # the mouths: rock from the arch up to the rim
    base=X[e];i=int(sd[e])%n;top=np.stack([base+(np.array([0,1,0])*q*(26-(base[:,1:2]-gh(*P(sd[e])))*.75))+np.array([T['tx'][i],0,T['tz'][i]])*(-sg)*(q*5.5) for q in np.linspace(0,1,14)]);Q=top.reshape(-1,3);d=2.4*(rocks.fb3(Q,.25,44,4)-.5)+1.4*(rocks.n3(Q*[.03,.9,.03],1,8)-.5);top=(Q+d[:,None]*np.array([T['tx'][i],0,T['tz'][i]])*sg*np.repeat(np.linspace(0,1,14),K+1)[:,None]).reshape(top.shape)
    nn=np.cross(np.gradient(top,axis=0),np.gradient(top,axis=1))[6,K//2];f=1 if nn@np.array([T['tx'][i],0,T['tz'][i]])*sg>0 else -1;v,nq,I=shell(top,f);parts.append((v,nq,np.clip(np.repeat(np.linspace(.55,1,14),K+1),0,1),I))
o=0;vs=[];ns=[];aos=[];Is=[]
for v,nq,a,I in parts:vs.append(v);ns.append(nq);aos.append(a);Is.append(I+o);o+=len(v)
R3=pickle.load(open('rocks.pkl','rb'));R3['cave']=[(np.vstack(vs),np.vstack(ns),np.hstack(aos),np.vstack(Is))]
AS=pickle.load(open('assets.pkl','rb'));AS['m'].pop('stand',0);AS['m'].pop('standg',0);AS['m'].update(pickle.load(open('people.pkl','rb')))
for k,L in AS['m'].items():R3[k]=L
O_=AS['O'];props['serpent']=props['spines']=props['shead']=[[*O_,1,0]]
blob=[];meta={}
for k,L in R3.items():
    meta[k]=[]
    for v,nn,a,t,*col in L:
        lo,hi=v.min(0),v.max(0);q=np.round((v-lo)/(hi-lo+1e-9)*65535).astype('<u2');at0=sum(map(len,blob));blob+=[q.tobytes(),np.c_[np.round(nn*127).astype(np.int8),np.round(a*127).astype(np.int8)].tobytes(),*([np.round(np.clip(col[0],0,1)**.5*255).astype(np.uint8).tobytes()+b'\0'*(-3*len(v)%4)] if col else []),t.astype('<u4' if len(v)>65535 else '<u2').tobytes()];pad=-sum(map(len,blob))%4;blob.append(b'\0'*pad);meta[k].append(dict(at=at0,nv=len(v),nt=len(t),lo=lo.round(3).tolist(),hi=hi.round(3).tolist(),**({'col':1} if col else {})))
# ---------------- the edge of the road, in things you can see and cannot drive through
PATH=[('main',dict(T,loop=True))]+[(k,dict(a,loop=False)) for k,a in AL.items()];cen=[np.c_[r['x'],r['z']] for _,r in PATH];from_=[cKD(c) for c in cen];LIM=[];LAMP=[];GLOW=[]
def lamp(x,y,z,R_,c,I,aim=None,cone=-1.,glow=0):
    a=(0,0,0) if aim is None else np.array(aim,float)/np.linalg.norm(aim);LAMP.append([x,y,z,R_,c[0]*I,c[1]*I,c[2]*I,*a,cone])
    if glow:GLOW.append([round(float(v),2) for v in (x,y,z,glow,*c)])
warm=(1,.80,.56);white=(1,.90,.76);amb=(1,.44,.12)
def slopes(x0,z0,x1,z1):return float(np.arctan2(gh(x1,z1)-gh(x0,z0),np.hypot(x1-x0,z1-z0)))
cnt={}
for pi_,(name,r) in enumerate(PATH):
    m=len(r['x']);cu=gf(r['cur'],7,mode='wrap' if r['loop'] else 'nearest');lim=np.zeros((2,m),np.uint8);I=np.arange(m)
    for qi,q in enumerate((-1,1)):
        lat=q*(r['w']+1.7);px=r['x']-r['tz']*lat;pz=r['z']+r['tx']*lat;ok=np.ones(m,bool)
        for o,(_,r2) in enumerate(PATH):
            if o==pi_:continue
            d,j=from_[o].query(np.c_[px,pz]);ok&=~(d<r2['w'][j]+1.5)
        if name=='main':ok&=~((I>3597)&(I<3662))
        else:ok&=(I>8)&(I<m-9)
        lx=r['x']-r['tz']*q*(r['w']+3.6);lz=r['z']+r['tx']*q*(r['w']+3.6);wall=gh(lx,lz)-gh(px,pz)>1.9;lim[qi]=ok
        see=ok&~wall;L=np.r_[0,np.cumsum(np.hypot(np.diff(px),np.diff(pz)))];s_=0.
        while s_<L[-1]-4.05:
            i=int(np.searchsorted(L,s_+2.));i0,i1=int(np.searchsorted(L,s_)),min(m-1,int(np.searchsorted(L,s_+4.)))
            if not see[i0:i1+1].all():s_+=1.;continue
            wadi=name=='main' and fa-8<i<fb+8
            if wadi and int(s_/4)%3==2:s_+=4.;continue
            sc=sec[i] if name=='main' else {'crest':'dune','mine':'slot','causeway':'temple','lagoon':'oasis'}[name];near=slice(max(0,i-14),i+15);k=cu[near][np.argmax(np.abs(cu[near]))];out=np.sign(k)!=q and abs(k)>1/78
            kind='tyrewall' if out or wadi else {'start':'jersey','mesa':'jersey','leap':'jersey','temple':'stonewall','slot':'jersey','cave':'jersey'}.get(sc,'bales' if (i//44)%4==1 else 'armco')
            ix,iz=r['tz'][i]*q,-r['tx'][i]*q;ry=float(np.arctan2(ix,iz));sl=slopes(px[i0],pz[i0],px[i1],pz[i1])*(1 if np.cos(ry)*r['tx'][i]-np.sin(ry)*r['tz'][i]>0 else -1);x,z=(px[i0]+px[i1])/2,(pz[i0]+pz[i1])/2
            put(kind,x,z,1,ry,y=(gh(px[i0],pz[i0])+gh(px[i1],pz[i1]))/2,dy=-.03,rz=sl or 1e-3);cnt[kind]=cnt.get(kind,0)+1
            if kind=='jersey' and int(s_/4)%2==0:lamp(x+ix*.25,gh(x,z)+.86,z+iz*.25,8,(1,.72,.42),1.5)
            s_+=4.
        LIM.append(lim[qi])
    # arrow boards round the outside of every real corner
    i=0
    while i<m:
        k=cu[i];q=-1 if k>0 else 1
        if abs(k)>1/80 and lim[0 if q<0 else 1][i]:
            la=q*(r['w'][i]+3.3);x,z=r['x'][i]-r['tz'][i]*la,r['z'][i]+r['tx'][i]*la
            if at(edge,x,z)>1.2 and not at(busy,x,z) and gh(x,z)-gh(*pt(r,i,q*r['w'][i]))<2.6:
                fx,fz=-r['tx'][i]*.8+r['tz'][i]*q*.6,-r['tz'][i]*.8-r['tx'][i]*q*.6;put('chevron' if k>0 else 'chevronl',x,z,1.12,float(np.arctan2(fx,fz)),dy=-.05);lamp(x+fx*.5,gh(x,z)+1.8,z+fz*.5,11,(1,.36,.07),3.2);i+=13;continue
        i+=1
print('barriers',cnt,'signs',len(props.get('chevron',[]))+len(props.get('chevronl',[])))
# floodlights along the open road
side=1
for s in range(20,n,52):
    if sec[s] in ('slot','cave','temple') or fa-20<s<fb+20 or 3560<s<3690:continue
    for q in (side,-side):
        la=q*(T['w'][s]+4.6);x,z=P(s,la)
        if at(edge,x,z)>2 and not at(busy,x,z) and at(lk,x,z)>2 and abs(gh(x,z)-gh(*P(s)))<6:
            ix,iz=T['tz'][s]*q,-T['tx'][s]*q;ry=float(np.arctan2(ix,iz));y=gh(x,z);put('mastlight',x,z,1,ry,dy=-.1);lamp(x+ix*.6,y+15.2,z+iz*.6,54,white,44,(ix*.72,-1,iz*.72),.30,3.2);side=-q;break
for k,(x,z,ry,y,i,q) in enumerate(STAND):
    put('bleacher',x,z,1,ry,y=y,dy=-.05)
    if k%5!=4:put('canopy',x,z,1,ry,y=y,dy=0);lamp(x+np.sin(ry)*.5,y+8.0,z+np.cos(ry)*.5,24,warm,11)
# fire in the temple and round the lake
for s in range(5492,6060,21):
    for q in (-1,1):
        x,z=P(s,q*(T['w'][s]+3.3))
        if at(edge,x,z)>1.4 and not at(busy,x,z):put('brazier',x,z,1.1,0.);lamp(x,gh(x,z)+3.3,z,30,amb,17,None,-1,1.6)
ring=np.argwhere((lk>2.2)&(lk<3.4)&(edge>3.5));last=[]
for j,i in ring[rng.permutation(len(ring))]:
    x,z=i-H,j-H
    if all(np.hypot(x-a,z-b)>24 for a,b in last):last.append((x,z));put('brazier',x,z,.9,0.);lamp(x,gh(x,z)+2.8,z,28,amb,14,None,-1,1.5)
# strings of bulbs from wall to wall
FEST=[]
def fest(s,la,up,sag,I=7,off=3,kd=0,c=(1,.60,.27),R=26):
    a=P(s,-la);b=P(s+off,la);ya=gh(*P(s,0))+up;FEST.append([round(float(v),2) for v in (a[0],ya,a[1],b[0],ya+.6,b[1],sag)]+[kd])
    for t in (.06,.28,.5,.72,.94):lamp(a[0]+(b[0]-a[0])*t,ya-sag*4*t*(1-t)-.2,a[1]+(b[1]-a[1])*t,R*(.62 if t in(.06,.94) else 1),c,I*(1.5 if t in(.06,.94) else 1),None,-1,.0)
for s in range(3830,5110,24):fest(s,T['w'][s]+2.6,7.9,2.0,2.5,3,1,R=18)
for s in list(range(24,340,26))+list(range(7200,7460,26)):fest(s,T['w'][s]+4.4,11.5,2.6,5,0)
POST=[]
for s in sorted({s for s,_ in PIN}):
    fest(s,T['w'][s]+2.9,4.95,.12,5,0,2,(.25,1,.50),15)
    for q in(-1,1):x,z=P(s,q*(T['w'][s]+2.9));POST.append([round(float(v),2) for v in(x,gh(x,z),z,gh(*P(s,0))+(4.95 if q<0 else 5.55)-gh(x,z))])
for s,q in PIN:x,z=P(s,q);put('pinata',x,z,1.0,ang(s)+(rng.random()-.5)*.9,dy=-.01)
AR=AL['mine']
for s in range(14,AR['n']-14,18):
    a=pt(AR,s,-9.6);b=pt(AR,s+2,9.6);ya=gh(AR['x'][s],AR['z'][s])+7.4;FEST.append([round(float(v),2) for v in (a[0],ya,a[1],b[0],ya+.4,b[1],1.5)]+[1]);lamp(AR['x'][s],ya-1.6,AR['z'][s],19,(1,.60,.27),5)
for k,c in ((0,(.15,.75,1)),(1,(.75,.30,1)),(2,(1,.45,.35))):
    for v in props.get('cryst%d'%k,[]):lamp(v[0],v[1]+1.6*v[3],v[2],19,c,5.*v[3])
for p,s,la in ((0,235,-4),(0,1235,4),(0,2470,-4),(0,3468,-6),(0,3468,0),(0,3468,6),(0,4215,0),(0,5545,-5),(0,5545,5),(0,6860,4),(0,7230,-4),(1,60,0),(2,80,0),(3,120,-4),(3,300,4),(4,130,3)):
    x,z=pt(PATH[p][1],s,la);lamp(x,gh(x,z)+.9,z,11,(.18,.62,1),5)
# the paddock: trucks and containers behind the stands, some with their lights on
PK=[];cand=np.argwhere((edge>17)&(edge<40)&(slope<.10)&(lk>30)&~busy&inx&(world.Z>395));rng.shuffle(cand)
for j,i in cand:
    x,z=i-H,j-H
    if len(PK)>=34:break
    if any(np.hypot(x-a,z-b)<9.5 for a,b in PK) or any(np.hypot(x-t[0],z-t[1])<13 for t in STAND):continue
    PK.append((x,z));a=float(np.round(rng.random()*4)*np.pi/2+rng.normal()*.12);k='container' if rng.random()<.38 else 'pickup';put(k,x,z,1,a,dy=-.04)
    if k=='container':lamp(x+np.sin(a)*1.8,gh(x,z)+1.7,z+np.cos(a)*1.8,14,warm,6)
    else:lamp(x-np.cos(a)*2.9,gh(x,z)+.95,z+np.sin(a)*2.9,26,white,16,(-np.cos(a),-.12,np.sin(a)),.86,.0)
# people who prefer to stand: behind the barriers, wherever there is something to see
SPOT=[]
for s in list(range(700,1100,26))+list(range(1500,1700,30))+list(range(2560,3580,34))+list(range(3680,3790,20))+list(range(5880,6080,22))+list(range(6320,7480,30))+list(range(8,360,40)):
    for q in (-1,1):
        x,z=P(s,q*(T['w'][s%n]+4.4))
        if at(edge,x,z)>2.4 and not at(busy,x,z) and at(slope,x,z)<.3 and at(lk,x,z)>2:SPOT.append([round(float(v),2) for v in (x,z,np.arctan2(T['tz'][s%n]*q,-T['tx'][s%n]*q))])
print('lamps',len(LAMP),'spots',len(SPOT),'parked',len(PK))
import light;EE,DD=light.bake(h,LAMP);print('light max',EE.max((0,1)))
# ---------------- maps
h16=np.clip(np.rint(h/.004),0,65535).astype(np.int64);d=np.diff(h16,axis=1,prepend=0);d2=d.copy();d2[1:]-=d[:-1];zz=((d2<<1)^(d2>>63)).astype(np.uint32)&0xffff;zz=((np.where(d2>=32768,d2-65536,np.where(d2<-32768,d2+65536,d2))<<1)^(np.where(d2>=32768,d2-65536,np.where(d2<-32768,d2+65536,d2))>>63)).astype(np.uint16)
enc=lambda v:np.clip(np.rint(127.5+127.5*np.sign(v)*np.sqrt(np.abs(v))),0,255).astype(np.uint8)
ns=np.stack([enc(NX),enc(NZ),(S*255).astype(np.uint8),(np.clip(A,0,1)*255).astype(np.uint8)])
prg=w['prg'];si=np.clip(np.rint(prg).astype(int),0,n-1);sm=lambda names:G2(np.isin(sec,names).astype(float)[None],[0,8],mode='wrap')[0][si]
slab=sm(['temple'])*(w['rid']==0);asph=sm(['start','mesa'])*1.0;sandy=np.clip(ss(-60,200,world.X+.25*world.Z-60)*ss(-160,40,world.Z)+sm(['dune','slot'])*(edge<3)*.8,0,1);wet=np.clip(ss(9,-1,lk),0,1)
ns2=np.stack([(asph*255),(slab*255),(sandy*255),(wet*255)]).astype(np.uint8)
e16=np.clip(np.rint((edge+40)*400),0,65535).astype(np.int64);la=np.clip(np.rint((w['lat']+60)*400),0,65535).astype(np.int64);kerb=(127.5+127.5*np.sin(2*np.pi*prg/(n/round(n/5.)))).astype(np.uint8)
def dl(a):q=np.diff(a,axis=1,prepend=0);q=np.where(q>=32768,q-65536,np.where(q<-32768,q+65536,q));return ((q<<1)^(q>>63)).astype(np.uint16)
split=lambda a:(a&255).astype(np.uint8).tobytes()+(a>>8).astype(np.uint8).tobytes()
db=lambda a:np.diff(a.astype(np.int16),axis=-1,prepend=0).astype(np.uint8).tobytes();el=np.clip(np.rint(255*np.sqrt(EE/24)),0,255).astype(np.uint8);dq=np.where(el.max(2)>0,1,0);dd=np.stack([np.clip(np.rint(DD[...,k]*127+128),0,255)*dq+128*(1-dq) for k in (0,2)]).astype(np.uint8)
raw=split(zz)+split(dl(e16))+split(dl(la))+db(kerb)+b''.join(db(c) for c in ns)+b''.join(db(c) for c in ns2)+b''.join(db(el[...,k]) for k in range(3))+b''.join(db(c) for c in dd);z=zlib.compress(raw,9);zb=zlib.compress(b''.join(blob),9);print('maps',len(z)/1e6,'rocks',len(zb)/1e6)
info=dict(posts=POST,obst=[[s,q] for s,q,_ in OBS],stands=[[round(float(v),2) for v in t[:4]] for t in STAND],spots=SPOT,glow=GLOW,fest=FEST,lim=[base64.b64encode(np.packbits(l).tobytes()).decode() for l in LIM],eye=AS['eye'],N=N,WL=WL,ford=[fa,fb],roads=R,spans=spans,props=props,solid=[[round(float(v),1) for v in s] for s in solid],glass=[],jumps=[[int(j[0]),j[1]] for j in JUMPS],cave=[c0,c1],rocks=meta,lake=[-140,86,270,176])
js='raceData('+json.dumps(info,separators=(',',':'),default=float)+',"'+base64.b64encode(z).decode()+'","'+base64.b64encode(zb).decode()+'")';open('../out/canyon.js','w').write(js);print('file %.1f MB'%(len(js)/1e6),{k:len(v) for k,v in props.items()},len(solid))

B,CL=pickle.load(open('cliffs.pkl','rb'));blob=[];ix=[];z16=lambda a:np.diff(a.astype(np.int64),axis=0,prepend=0).astype(np.uint16)
def sp(a):a=a.astype(np.uint16).T.ravel();return (a&255).astype(np.uint8).tobytes()+(a>>8).astype(np.uint8).tobytes()
o=0
for k in sorted(CL):
    e=[]
    for lv in (0,1):
        if lv not in CL[k]:e.append(None);continue
        v,nn,a,t=CL[k][lv];lo,hi=v.min(0),v.max(0);q=np.round((v-lo)/(hi-lo+1e-6)*16383);I=np.diff(t.ravel().astype(np.int64),prepend=0);I=((I<<1)^(I>>63)).astype(np.uint16);b=sp(z16(q))+np.diff(np.round(nn*127).astype(np.int16),axis=0,prepend=0).astype(np.uint8).T.tobytes()+np.diff(np.round(a*127).astype(np.int16),prepend=0).astype(np.uint8).tobytes()+(I&255).astype(np.uint8).tobytes()+(I>>8).astype(np.uint8).tobytes();e.append([o,len(v),len(t),*[round(float(x),2) for x in (*lo,*hi)]]);blob.append(b);o+=len(b)
    ix.append(e)
z=zlib.compress(b''.join(blob),9);open('../out/cliffs.js','w').write('raceCliffs('+json.dumps(ix,separators=(',',':'))+',"'+base64.b64encode(z).decode()+'")');print('cliffs %.1f MB'%(len(z)*4/3e6))
