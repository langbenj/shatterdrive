import numpy as np,json,gzip,zlib,base64,pickle
import track,world
from world import lake,WL,fbm,ss,N,H,JUMPS
from scipy.ndimage import gaussian_filter1d as gf,gaussian_filter as G2,distance_transform_edt as edt
rng=np.random.default_rng(12);w=np.load('w.npz');l=np.load('l.npz');w2=np.load('w2.npz');h=w['h'];T=track.build();AL=track.alts(T);n=T['n'];T['y']=w['yb']
fa,fb=int(w2['fa']),int(w2['fb']);JUMPS[:]=[j for j in JUMPS if not fa-150<j[0]<fb+140]+[(fa-12,1.9,20)]
def gh(x,z):
    x=np.clip(np.asarray(x)+H,0,N-1.001);z=np.clip(np.asarray(z)+H,0,N-1.001);i=x.astype(int);j=z.astype(int);u=x-i;v=z-j;return np.where(u+v<=1,h[j,i]*(1-u-v)+h[j,i+1]*u+h[j+1,i]*v,h[j+1,i+1]*(u+v-1)+h[j+1,i]*(1-u)+h[j,i+1]*(1-v))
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
    o=gf(o,6,mode=md);X=x+px*o;Z=z+pz*o;D=(lambda v:(np.roll(v,-1)-np.roll(v,1))/2) if loop else np.gradient;dx,dz=D(X),D(Z);a=np.unwrap(np.arctan2(dz,dx));cur=(np.angle(np.exp(1j*(np.roll(a,-1)-a))) if loop else np.gradient(a))/np.hypot(dx,dz);cur=gf(cur,5,mode=md);v=np.minimum(62,np.sqrt(38/np.maximum(np.abs(cur),1e-5)))
    for _ in range(2):
        for i in range(n-1 if not loop else n-1,-1,-1):
            j=(i+1)%n if loop else min(i+1,n-1);v[i]=min(v[i],np.sqrt(v[j]**2+2*20))
    return o,v
R=[]
def road(name,x,z,y,w,tx,tz,cur,loop,extra):
    o,v=line(x,z,tx,tz,w,loop);q=lambda a,k:[int(round(float(t)*k)) for t in a];R.append(dict(name=name,n=len(x),x=q(x,50),z=q(z,50),y=q(gh(x,z),50),w=q(w,10),tx=q(tx,1000),tz=q(tz,1000),o=q(o,20),v=q(v,5),**extra));return o,v
ov=road('main',T['x'],T['z'],None,T['w'],T['tx'],T['tz'],T['cur'],True,{})
for k,a in AL.items():road(k,a['x'],a['z'],None,a['w'],a['tx'],a['tz'],a['cur'],False,dict(sa=int(a['sa']),sb=int(a['sb']),main=int(a['main'])))
print('lap at racing speed %.0f s'%(1/np.minimum(ov[1],46)).sum())
sec=T['sec'];spans=[];i=0
while i<n:
    j=i
    while j<n and sec[j]==sec[i]:j+=1
    spans.append([str(sec[i]),i,j]);i=j
P=lambda s,lat=0:(T['x'][int(s)%n]-T['tz'][int(s)%n]*lat,T['z'][int(s)%n]+T['tx'][int(s)%n]*lat);ang=lambda s:float(np.arctan2(-T['tx'][int(s)%n],-T['tz'][int(s)%n]))
# ---------------- what stands where
edge=w['edge'];lk=w2['lake'];props={};solid=[]
def put(k,x,z,s=1,ry=None,dy=0,rx=0,rz=0,y=None):props.setdefault(k,[]).append([round(float(x),2),round(float((gh(x,z) if y is None else y)+dy),2),round(float(z),2),round(float(s),2),round(float(rng.random()*6.28 if ry is None else ry),2)]+([round(float(rx),2),round(float(rz),2)] if rx or rz else []))
taken=np.zeros((N,N),bool)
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
scatter(300,(edge>.8)&(edge<4)&(slope<.4)&(cliff>.05)&(lk>6),boulder(.25,.8),4)
OBS=[(2900,-5),(2935,6),(4075,5),(4180,-6),(4330,2),(4520,-4),(4700,6),(4835,-5),(5290,5)]
for s,q in OBS:
    x,z=P(s,q);k=1.5+.5*rng.random();put('b%d'%rng.integers(4),x,z,k,dy=-.15*k);solid.append([x,z,.85*k,1.4*k])
for s,q in [(1330,30),(2700,-30),(520,34),(1010,-36),(2310,34),(7300,-34),(1650,-30)]:
    x,z=P(s,q)
    if at(edge,x,z)>8 and at(slope,x,z)<.3:put('hood%d'%rng.integers(2),x,z,.9+.5*rng.random(),dy=-1.5);solid.append([x,z,3.6,12])
scatter(26,(edge>14)&(edge<110)&(slope<.2)&(lk>40)&(world.Z<330)&inx&(dens>.42),lambda x,z:(put('hood%d'%rng.integers(2),x,z,.8+1.1*rng.random()**2,dy=-1.5),solid.append([x,z,3.9,12])),34)
# cacti and other things that break
sag=(edge>2.5)&(edge<75)&(slope<.2)&(lk>30)&(dens<.62)&inx&(cliff<.3);scatter(430,sag,lambda x,z:put('saguaro',x,z,.8+.6*rng.random(),dy=-.06),7.5)
for s in range(5500,6040,30):
    for q in (-1,1):
        x,z=P(s,q*(T['w'][s]+4.5))
        if at(edge,x,z)>2.5:put('obelisk' if (s//30)%2 else ('columnb' if rng.random()<.45 else 'column'),x,z,1.15,ang(s),dy=-.05);((s//30)%2==0) and solid.append([x,z,1.5,9])
for s,q in [(1120,7),(1130,3.4),(2380,-7.5),(2392,-3.8),(3010,6.5),(3018,3),(5400,-7),(5410,-3.2),(6700,7),(6712,3.6),(6990,-6)]:x,z=P(s,q);put('cart' if s%3 else 'fanous',x,z,.95,ang(s)+.4)
for s in range(1745,1960,24):
    k=(s-1745)/215;sc=1.0-.35*abs(k-.45)*1.2
    for q in (-1,1):x,z=P(s);put('rib',x,z,round(sc,2),ang(s)+(0 if q>0 else np.pi),y=float(gh(x,z)),dy=-.4);solid.append([*P(s,q*19*sc),1.7,12])
x,z=P(1712,25);put('skull',x,z,1.25,ang(1712)+2.5,dy=-.5);solid.append([x,z,6,9])
for s,q in ((150,1),(185,1),(220,1),(-60,1),(-95,1),(60,-1),(95,-1),(130,-1)):
    x,z=P(s,q*(T['w'][s%n]+7))
    if max(abs(gh(*P(s+e,q*(T['w'][s%n]+f)))-gh(*P(s))) for e in(-14,0,14) for f in(6,16))>2.5:print('no stand',s,q);continue
    put('stand',x,z,1,ang(s)+(np.pi/2 if q>0 else -np.pi/2),dy=-.1);props.setdefault('standg',[]).append(props['stand'][-1]);[solid.append([*P(s+e,q*(T['w'][s%n]+11)),5.5,9]) for e in (-10,-3,4,10)]
x,z=P(4);put('gantry',x,z,1,ang(4),dy=0);[solid.append([*P(4,q*17.2),1.9,12]) for q in (-1,1)]
# barriers of stained glass across part of the road, stacks of tyres on the outside of the hairpins
glass=[[s,q] for s,q in [(840,-6),(840,2),(1420,6),(2150,-6),(2150,-1),(3300,6),(3300,0),(4000,-5),(5600,5),(5760,-5),(6480,0),(6780,-6),(7150,5),(7150,0)]]
cu=np.abs(gf(T['cur'],12,mode='wrap'));i=0
while i<n:
    if cu[i]>1/62 and sec[i] not in ('slot','cave') and not fa-40<i<fb+30:
        s=-np.sign(T['cur'][i])
        for k in range(1):
            x,z=P(i,s*(T['w'][i]+2.6))
            if at(edge,x,z)>1.2 and at(slope,x,z)<.3:put('tyres',x,z,.95)
        i+=13
    else:i+=1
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
        if rng.random()<.8:x,z=P(s,q*(T['w'][s]+1.2+rng.random()*1.6));put('cryst%d'%rng.integers(3),x,z,.7+1.2*rng.random(),dy=-.3,rz=-q*.25*np.cos(ang(s)),rx=q*.25*np.sin(ang(s)))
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
AS=pickle.load(open('assets.pkl','rb'))
for k,L in AS['m'].items():R3[k]=L
O_=AS['O'];props['serpent']=props['spines']=props['shead']=[[*O_,1,0]]
blob=[];meta={}
for k,L in R3.items():
    meta[k]=[]
    for v,nn,a,t,*col in L:
        lo,hi=v.min(0),v.max(0);q=np.round((v-lo)/(hi-lo+1e-9)*65535).astype('<u2');at0=sum(map(len,blob));blob+=[q.tobytes(),np.c_[np.round(nn*127).astype(np.int8),np.round(a*127).astype(np.int8)].tobytes(),*([np.round(np.clip(col[0],0,1)**.5*255).astype(np.uint8).tobytes()+b'\0'*(-3*len(v)%4)] if col else []),t.astype('<u4' if len(v)>65535 else '<u2').tobytes()];pad=-sum(map(len,blob))%4;blob.append(b'\0'*pad);meta[k].append(dict(at=at0,nv=len(v),nt=len(t),lo=lo.round(3).tolist(),hi=hi.round(3).tolist(),**({'col':1} if col else {})))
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
db=lambda a:np.diff(a.astype(np.int16),axis=-1,prepend=0).astype(np.uint8).tobytes()
raw=split(zz)+split(dl(e16))+split(dl(la))+db(kerb)+b''.join(db(c) for c in ns)+b''.join(db(c) for c in ns2);z=zlib.compress(raw,9);zb=zlib.compress(b''.join(blob),9);print('maps',len(z)/1e6,'rocks',len(zb)/1e6)
info=dict(eye=AS['eye'],N=N,WL=WL,ford=[fa,fb],roads=R,spans=spans,props=props,solid=[[round(float(v),1) for v in s] for s in solid],glass=glass,jumps=[[int(j[0]),j[1]] for j in JUMPS],cave=[c0,c1],rocks=meta,lake=[-140,86,270,176])
js='raceData('+json.dumps(info,separators=(',',':'),default=float)+',"'+base64.b64encode(z).decode()+'","'+base64.b64encode(zb).decode()+'")';open('../out/canyon.js','w').write(js);print('file %.1f MB'%(len(js)/1e6),{k:len(v) for k,v in props.items()},len(solid))
