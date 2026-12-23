# The bamboo forest: a ribbon of packed earth between two green walls, mist in the hollows
from make import *
import bamboo_t
T=circuit(bamboo_t.C);n=T['n'];near=lambda x,z:int(np.argmin((T['x']-x)**2+(T['z']-z)**2))
J=[(near(-170,258),1.9,22),(near(-120,120),1.8,20),(near(-240,28),1.6,18),(near(-118,-74),2.4,24),(near(-72,-215),1.8,20),(near(52,-284),1.7,18),(near(105,-180),2.0,22),(near(222,-184),2.2,24),(near(205,-41),2.6,26),(near(96,58),1.7,18),(near(215,83),2.0,22),(near(306,136),1.7,18)]
tr=Track(T,J,seed=21,bankk=11.);h=tr.level();rz=ss(13,2.4,tr.edge);h=h*(1-rz)+T['y'][tr.bi]*rz
# land rises a little on both sides so the road runs in a shallow trough where mist can gather
h=h+1.5*ss(2.2,9,tr.edge)+fbm(X,Z,1/42,5,4)*7*ss(9,40,tr.edge)-3*ss(9,40,tr.edge)+ss(60,300,tr.edge)*34*fbm(X,Z,1/150,9,4)+.14*(fbm(X,Z,1/5,15,3)-.5)*ss(1,6,tr.edge)
# dressed stone terraces on one stretch
tc=np.isin(T['sec'],['terrace']);tm=gf(tc.astype(float),14,mode='wrap')[tr.bi];side=np.sign(tr.lat);h=h+tm*4.5*ss(2.9,3.7,tr.edge)*(side>0)+tm*3.2*ss(9,9.8,tr.edge)*(side>0)
h=np.where(tr.inside,tr.ry,h);tr.ground(h);gh=tr.gh;P=tr.P;put=tr.put;rng=tr.rng;at=tr.at
SUN=np.array([-.60,.62,.50]);S,A=sunsky(h,*SUN,160.);S=G2(S,.6);A=G2(A,.6)*.80
isT=lambda i:tm_[int(i)%n]>.5
tm_=gf(tc.astype(float),4,mode='wrap')
# ---- the edge
tr.edges(lambda i,q:'stonewall' if T['sec'][i] in('gate','terrace') else 'bfence',lambda i:False,tight=1/46)
# ---- gates over the road
GT=[near(60,296),near(-206,184),near(-292,-50),near(-292,-20),near(-290,-80),near(74,-264),near(318,-120),near(246,76)]
for g in GT:
    x,z=P(g);put('torii',x,z,1.,tr.ang(g),y=float(T['y'][g]),dy=-.15)
    for q in(-1,1):lx,lz=P(g,q*9);tr.lamp(lx,T['y'][g]+6,lz,20,(1,.55,.25),7)
    for q in(-1,1):px,pz=P(g,q*13.4);tr.solid.append([px,pz,.9,12])
# ---- stone lanterns beside the road, lit
k=0
for i in range(8,n,19):
    q=1 if k%2 else -1;k+=1;x,z=P(i,q*(T['w'][i]+3.3))
    if min(abs((i-g+n/2)%n-n/2) for g in GT)<7:continue
    put('toro',x,z,.62,tr.ang(i),dy=-.05);lx,lz=P(i,q*(T['w'][i]+2.4));tr.lamp(lx,gh(x,z)+1.9,lz,17,(1,.62,.27),6.0,None,-1,.8)
# ---- the forest
E_=tr.edge;C_=np.argwhere((E_>3.9)&(E_<75)&(np.abs(X)<600)&(np.abs(Z)<600)&(tr.slope<.45));rng.shuffle(C_);cell={};cnt=[0]*3;clear=fbm(X,Z,1/36,61,3)
for j,i in C_:
    e=E_[j,i];x,z=i-H+rng.random()-.5,j-H+rng.random()-.5;c_=clear[j,i]
    gap=1.75 if e<9 else 2.5 if e<20 else 3.9 if e<40 else 5.6
    if e>8 and c_>.66:continue
    a,b=int(x//6),int(z//6)
    if any(np.hypot(x-p,z-q)<gap for u in(-1,0,1) for v in(-1,0,1) for p,q in cell.get((a+u,b+v),())):continue
    if e<6 and any(np.hypot(x-t[0],z-t[2])<2.2 for t in tr.props['toro']) :continue
    cell.setdefault((a,b),[]).append((x,z));kk=int(rng.choice(3,p=[.30,.28,.42] if e<7 else [.46,.42,.12]));cnt[kk]+=1;put('bam%d'%kk,x,z,(.86+.42*rng.random())*(1.12 if e>12 else 1),dy=-.1,rx=rng.normal()*.035,rz=rng.normal()*.035)
print('clumps',cnt)
# ferns and cherries at the foot of it
C2=np.argwhere((E_>2.7)&(E_<13)&(tr.slope<.3));rng.shuffle(C2);cell={};c=0
for j,i in C2:
    if c>=2600:break
    x,z=i-H+rng.random()-.5,j-H+rng.random()-.5;a,b=int(x//2),int(z//2)
    if (a,b) in cell:continue
    cell[(a,b)]=1;c+=1;put('fern',x,z,.7+.9*rng.random(),dy=-.04)
for (x_,z_,q,kk,s) in ((-240,30,1,'shrinegate',1.4),(-275,-90,-1,'shrinegate',1.4),(120,84,1,'taiko',1.),(270,220,1,'taiko',1.),(20,296,-1,'taiko',1.),(-20,-300,1,'shrinegate',1.4)):
    i=near(x_,z_);x,z=P(i,q*(T['w'][i]+5.2));put(kk,x,z,s,tr.ang(i)-q*np.pi/2)
for i in range(40,n,97):
    q=rng.choice([-1,1]);x,z=P(i,q*(T['w'][i]+5));put('cherry',x,z,1.15,None,dy=-.1)
# ---- in the road: canes to plough through, screens, lanterns somebody left in a silly place
OB=[(near(-100,284),3,'bamsnap'),(near(-206,200),-4,'bamwall'),(near(-150,126),4,'bamsnap'),(near(-86,60),-3,'bamsnap'),(near(-180,28),0,'bamwall'),(near(-288,-30),4,'toro'),(near(-230,-118),-4,'bamsnap'),(near(-60,-68),4,'bamwall'),(near(-30,-160),-4,'bamsnap'),(near(-76,-240),4,'drums'),(near(0,-298),-3,'bamwall'),(near(84,-240),4,'bamsnap'),(near(160,-160),-4,'bamsnap'),(near(280,-190),4,'crates'),(near(310,-90),-4,'bamwall'),(near(170,-44),3,'bamsnap'),(near(84,20),-4,'bamsnap'),(near(150,90),4,'toro'),(near(270,84),-4,'bamwall'),(near(312,180),4,'bamsnap'),(near(250,250),-3,'bamsnap')]
for i,q,kk in OB:
    x,z=P(i,q);put(kk,x,z,.8 if kk=='toro' else 1,tr.ang(i)+np.pi+(rng.random()-.5)*.4,dy=-.03);tr.obst.append([i,q])
    if kk=='bamsnap':
        for d in(5,9):x,z=P(i+d,q+rng.normal()*2.2);put(kk,x,z,.8+.3*rng.random(),None,dy=-.03)
tr.crates([(near(-150,268),0),(near(-196,150),3),(near(-90,30),0),(near(-280,-8),-3),(near(-146,-88),3),(near(-50,-178),0),(near(40,-298),3),(near(120,-164),-3),(near(320,-130),3),(near(120,-32),0),(near(200,88),-3),(near(306,120),3)])
tr.pads=[[0,near(-20,294),0],[0,near(-262,20),0],[0,near(-128,-80),-3],[0,near(66,-272),0],[0,near(236,-42),3],[0,near(100,72),0],[0,near(190,280),0]]
for _,i,q in tr.pads:x,z=P(i,q);tr.lamp(x,gh(x,z)+.9,z,11,(.18,.62,1),4)
for i in list(range(10,150,9))+list(range(n-70,n,9)):
    for q in(-1,1):
        x,z=P(i,q*(T['w'][i]+4.0));tr.spots.append([round(float(x),2),round(float(z),2),round(float(np.arctan2(T['tz'][i]*q,-T['tx'][i]*q)),2)])
sm=lambda L:G2(np.isin(T['sec'],L).astype(float)[None],[0,8],mode='wrap')[0][tr.bi]
stone=np.maximum(sm(['gate']),sm(['shrine'])*.0);zero=X*0
MD=pickle.load(open('bamboo_k.pkl','rb'))
info=dict(id='bamboo',base=float(np.median(T['y'])),leaps=[],marks=[[near(20,296),'Torii gate',0,-1],[near(-280,-50),'Shrine loop',-1,0],[near(24,-300),'Deep grove',0,-1],[near(205,-41),'Terrace',0,1],[near(246,76),'Lanterns',0,-1]],sun=[float(v) for v in SUN/np.linalg.norm(SUN)])
if __name__=='__main__':
    tr.preview('/tmp/bb.png',S,A,(-380,-380,400,380));tr.finish('../out/bamboo.js',S,A,[stone,sm(['terrace']),zero,zero],MD,info,3)
