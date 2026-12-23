# The abbey: high terraces of dressed stone round a cathedral you drive straight through
from make import *
import abbey_t
T=circuit(abbey_t.C);n=T['n'];FL=12.0;Z0,Z1=-58,76  # nave floor, and where its two end walls stand
near=lambda x,z,y=None:int(np.argmin((T['x']-x)**2+(T['z']-z)**2+(0 if y is None else 30*(T['y']-y)**2)))
sW,sR=near(0,91,15),near(0,-46,12);c1,c2,c3=near(62,177,40),near(0,175,37),near(-157,96,26);print('window lip',sW,'rose lip',sR,'crossings',c1,c2,c3)
J=[(c1-16,2.3,24),(c2-15,2.0,17),(c3-15,1.9,22),(sW,3.0,26),(sR,5.3,22),(near(-206,34,11),1.5,18),(near(92,-6,10),1.4,16),(near(118,58,12),1.3,16),(near(88,-182,22),2.0,22),(near(186,-78,31),2.0,22),(near(200,60,37),1.8,22)]
tr=Track(T,J,seed=8,fast=[(c1-90,c1+20,58),(c2-40,c2+20,56),(c3-60,c3+20,52),(sW-50,sW+25,56),(sR-95,sR+60,64)])
h=tr.level();rz=np.where(tr.edge<14,ss(13,2.4,tr.edge),0);nearY=T['y'][tr.bi];h=h*(1-rz)+nearY*rz
far=np.maximum(np.hypot(X-5,Z-20)-215,0);h=h+fbm(X,Z,1/60,5,4)*7*ss(14,60,tr.edge)-3*ss(14,60,tr.edge)-ss(0,120,far)*18+ss(80,330,far)*60*fbm(X,Z,1/170,9,4)
h=h+.10*(fbm(X,Z,1/7,15,3)-.5)*ss(1,6,tr.edge)
nave=(np.abs(X)<24.6)&(Z>Z0-2)&(Z<Z1+2);k=ss(34,25,np.abs(X))*ss(Z0-14,Z0-3,Z)*ss(Z1+13,Z1+3,Z);k=np.where((tr.IN>=0)&~nave,0,k);h=h*(1-k)+FL*k
h=np.where(tr.inside,tr.ry,h);inn=(np.abs(X)<23.6)&(Z>Z0)&(Z<Z1);floor=FL+0*X;ramped=tr.inside&(tr.ry>FL+.02);h=np.where(inn,np.where(ramped,tr.ry,floor),h)
# beyond the lip the altar floor drops back to the nave
h=np.where(inn&(Z<T['z'][sR]-2)&(Z>Z0),FL,h);
# low banks are turf, so round them off; only tall faces are cut stone
from scipy.ndimage import maximum_filter as mxf,minimum_filter as mnf
rg_=mxf(h,5)-mnf(h,5);q_=G2(ss(4.2,2.6,rg_),1.)*ss(.5,1.5,tr.edge)*(~inn)*(~nave);h=h*(1-q_)+G2(h,1.5)*q_
tr.ground(h);gh=tr.gh;P=tr.P;put=tr.put;rng=tr.rng;at=tr.at
# ---- light: the building throws its shadow over the grounds; inside, the windows take over
hb=h.copy();hb=np.where((np.abs(X)<16.6)&(Z>Z0)&(Z<Z1),np.maximum(hb,FL+36-.6*np.abs(X)),hb);hb=np.where((np.abs(X)>=16.6)&(np.abs(X)<24.5)&(Z>Z0)&(Z<Z1),np.maximum(hb,FL+13),hb)
SUN=np.array([.40,.40,-.82]);S,A=sunsky(hb,*SUN,260.);S=G2(S,.6);A=G2(A,.6);S=np.where(inn,1,S);A=np.where(inn,.34,A)
# ---- the building
L=10.;nb=13;zc=lambda i:Z1-1-L*(i+.5)-.0
for i in range(nb):
    z=zc(i)
    put('abay',15.5,z,1,np.pi/2*3,y=FL);put('abay',-15.5,z,1,np.pi/2,y=FL);put('avault',0,z,1,np.pi/2,y=FL)
    for s in(-1,1):tr.solid.append([s*15.5,z+L/2,1.5,20])
put('awest',0,Z1,1,np.pi,y=FL);put('arose',0,Z0+.6,1,0,y=FL)
for z in(Z0,Z1):
    for s in(-1,1):[tr.solid.append([s*q,z,1.6,20]) for q in(10.2,13,16)]
# ---- inside: pews in four files, candle stands by the piers, the lectern under the great window
for r in range(26):
    z=50.-r*2.7
    if z<-21:break
    for q in(-1,1):
        for u in(4.7,8.7):put('pew',q*u,z,1,np.pi,y=FL)
for i in range(nb+1):
    z=Z1-1-L*i
    for q in(-1,1):
        if -40<z<72:put('candles',q*12.3,z,1,None,y=FL);tr.lamp(q*12.3,FL+2.2,z,13,(1,.62,.28),4.2,None,-1,.5)
        if -50<z<72:tr.lamp(q*20,FL+4,z-5,12,(1,.66,.36),2.6)
put('lectern',0,-52.5,1.25,0,y=FL);tr.lamp(0,FL+5,-51,16,(1,.80,.52),8)
for q in(-1,1):put('candelabra',q*4.2,-53,1.,0,y=FL);tr.lamp(q*4.2,FL+3,-52,12,(1,.62,.28),6,None,-1,.7);put('organ',q*20.2,-20,.82,-q*np.pi/2,y=FL);put('organ',q*20.2,30,.82,-q*np.pi/2,y=FL)
for z in np.arange(-45,70,10):
    for q in(-1,1):
        for u in(18.6,20.0):
            if rng.random()<.75 and not(abs(z+20)<6 or abs(z-30)<6):tr.spots.append([round(q*u,2),float(z),float(np.round(-q*np.pi/2,2))])
# ---- outside
skip=lambda i:(sW-14<i<near(0,-112,13)) or any(abs(i-c)<17 for c in(c1,c2,c3))
tr.edges(lambda i,q:'stonewall',skip,tight=1/52)
for i in range(6,n,27):
    if skip(i):continue
    q=1 if (i//27)%2 else -1
    for q in(q,-q):
        x,z=P(i,q*(T['w'][i]+3.0))
        if abs(gh(x,z)-tr.yr[i])<1.0:put('alamp',x,z,1.15,tr.ang(i)+(np.pi if q>0 else 0),dy=-.05);lx,lz=P(i,q*(T['w'][i]+2.1));tr.lamp(lx,gh(x,z)+3.9,lz,23,(1,.70,.38),8.5,None,-1,1.3);break
free=(tr.edge>4.5)&~(k>.05)&(tr.slope<.16);C_=np.argwhere(free&(tr.edge<70));rng.shuffle(C_);got=[]
def spread(cnt,gap,fn,ok=lambda x,z:True):
    c=0
    for j,i in C_:
        x,z=i-H+rng.random()-.5,j-H+rng.random()-.5
        if c>=cnt:break
        if not ok(x,z) or any((x-a)**2+(z-b)**2<(gap+g)**2/4 for a,b,g in got):continue
        got.append((x,z,gap));fn(x,z);c+=1
spread(150,6,lambda x,z:put('cyp%d'%rng.integers(2),x,z,.8+.7*rng.random(),dy=-.1),lambda x,z:at(tr.edge,x,z)>6)
spread(260,2.6,lambda x,z:put('grave%d'%rng.choice([0,0,0,1,1,2]),x,z,.85+.4*rng.random(),np.round(rng.random()*4)*np.pi/2+rng.normal()*.1,dy=-.06,rz=rng.normal()*.07,rx=rng.normal()*.05),lambda x,z:at(tr.edge,x,z)<34 and np.sin(x*.05)+np.cos(z*.06)>-.2)
spread(9,20,lambda x,z:put('bell',x,z,.9,None));spread(6,20,lambda x,z:put('shrine',x,z,.9,None))
STN=[(20,-1),(20,1),(208,1),(230,1),(near(60,-184,20),-1),(near(110,-172,23),-1)]
# things in the way, and glass to mend with
OB=[(near(-138,158,30),-4,'saint'),(near(-146,42,22),4,'crates'),(near(-88,104,14),-4,'drums'),(near(-200,76,12),4,'saint'),(near(-134,-18,9),4,'saint'),(near(-46,-88,5),-4,'drums'),(near(60,-88,5),4,'crates'),(near(126,-40,9),-4,'saint'),(near(66,30,11),4,'crates'),(near(140,120,12),-3,'saint'),(near(30,230,13),3,'drums'),(near(44,-188,19),-4,'saint'),(near(140,-150,26),4,'crates'),(near(192,-26,33),-4,'saint'),(near(204,126,39),3,'drums')]
for i,q,kk in OB:x,z=P(i,q);put(kk,x,z,1,tr.ang(i)+np.pi+(rng.random()-.5)*.5,dy=-.03);tr.obst.append([i,q])
tr.crates([(near(-45,172,35),0),(near(-112,20,19),-3),(near(-166,98,12),3),(near(-116,-56,8),0),(near(92,-84,7),-3),(near(98,128,12),3),(near(0,140,15),0),(near(0,-140,14),3),(near(166,-126,28),-3),(near(198,40,36),3)])
tr.pads=[[0,int(c1-44),-3.5],[0,int(c1-44),3.5],[0,int(c2-27),-3.5],[0,int(c2-27),3.5],[0,int(near(0,14,12)),0],[0,int(near(0,-14,12)),0],[0,int(c3-62),0],[0,int(near(0,150,15)),0],[0,int(near(196,28,36)),-3]]
for _,i,q in tr.pads:x,z=P(i,q);tr.lamp(x,gh(x,z)+.9,z,11,(.18,.62,1),4)
w_=np.clip
flag=np.where(inn,1.,0);cob=np.where(tr.inside&~inn,ss(.4,-.6,tr.edge),0.);grass=np.where(inn|tr.inside,0,ss(1.5,3.5,tr.edge));wet=ss(.52,.70,fbm(X,Z,1/14,77,3))*cob
MD=pickle.load(open('abbey_k.pkl','rb'))
info=dict(id='abbey',lipz=float(T['z'][sR]),nave=[0,FL,Z0,Z1,L],sun=[float(v) for v in SUN/np.linalg.norm(SUN)],west=[0,FL,Z1],rose=[0,FL+12.2,Z0+.6,7.2],leaps=[[int(a),int(b),float(y),r,v] for a,b,y,r,v in[(c1-16,c1+26,30,80,68),(c2-15,c2+26,28,70,68),(c3-15,c3+26,19,70,60),(sR-2,sR+72,9,120,68)]],marks=[[int(c1),'Leap',0,1],[int(c2),'Leap',0,1],[int(near(0,20,12)),'Nave',1,0],[int(near(0,-60,12)),'Rose window',1,0],[int(c3),'Crossover',-1,0]])
if __name__=='__main__':
    tr.preview('/tmp/ab.png',S,A,(-250,-230,250,260));tr.finish('../out/abbey.js',S,A,[flag,cob,grass,wet],MD,info,4)
