# The abbey in pieces: one bay of the nave with aisle and flying buttress, the vault above it, the two end walls, and graveyard things
from kit import *
import pickle,sys
S1='#c9bda6';S2='#b8aa90';S3='#d8cdb8';DK='#8d8372';RF='#5d6672';GD='#c89a48';OUT={}
L=10.;HW=15.5
def wall(w,h,holes,t,y=0.):
    "upright wall in the x-z plane, thickness t behind y"
    m=slab([(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)],t,0,holes=holes);return m,T(0,y+t,0,rx=pi/2)
def mould(out,r,y,closed=False,seg=7):
    return tube([(x,y,z) for x,z in out],r,seg,0,closed=closed,cap=True,ang=70)
def pointed(w,h,x=0,z=0,n=9):
    "arch line only, from one springing up and over to the other"
    P=[(x+w/2,z),(x+w/2,z+h)]
    for i in range(1,n+1):a=i/n*pi/3;P.append((x-w/2+w*cos(a),z+h+w*sin(a)))
    for i in range(n-1,-1,-1):a=i/n*pi/3;P.append((x+w/2-w*cos(a),z+h+w*sin(a)))
    P.append((x-w/2,z));return P
def shaft(k,x,y,z0,z1,r,c=S3,cap=True):
    k.add(cyl(r,z1-z0,12,0),c,T(x,y,z0))
    if cap:
        k.add(lathe([(r*2.0,0),(r*2.0,.12),(r*1.5,.20),(r*1.7,.30),(r*1.05,.42)],12,30),S3,T(x,y,z0));k.add(lathe([(r*1.05,-.55),(r*1.25,-.42),(r*1.35,-.2),(r*1.95,-.05),(r*2.0,.10),(r*1.2,.10)],12,30),S3,T(x,y,z1))
def bay():
    k=K()
    # the great pier: a core with eight shafts round it, one of them running all the way up to the vault
    for sx in(-1,1):
        X=sx*L/2
        k.add(lathe([(1.55,0),(1.55,.25),(1.35,.38),(1.30,.75),(1.18,.85)],8,20),S2,T(X,0,0,rz=pi/8));k.add(cyl(.86,6.0,8,0),S2,T(X,0,.6,rz=pi/8));k.add(lathe([(.95,-.7),(1.1,-.45),(1.35,-.1),(1.5,.0),(1.5,.28),(1.0,.28)],8,20),S3,T(X,0,6.6,rz=pi/8))
        for i in range(8):
            a=i*pi/4+pi/8
            if sin(a)<-.85:continue
            shaft(k,X+.93*cos(a),.93*sin(a),.7,6.5,.17)
        for dx in(-.34,0,.34):shaft(k,X+dx,-1.02+abs(dx)*.5,.7,15.2,.16 if dx else .2)
    # nave wall: arcade arch, a gallery of small arches, and the tall upper window
    ho=[arch(7.4,6.6,9,True,0,-.01)[:],*[arch(1.35,1.5,5,True,x,12.75) for x in(-2.7,-.9,.9,2.7)],arch(4.8,3.0,9,True,0,16.4)];ho[0]=[(x,max(z,.0)+.001) for x,z in ho[0]]
    m,x=wall(L,24.6,[],1.1,-.55)
    b=slab([(-L/2,6.6),*pointed(7.4,.01,0,6.6)[1:-1][::-1],(L/2,6.6),(L/2,24.6),(-L/2,24.6)],1.1,0,holes=[*[arch(1.35,1.5,5,True,q,12.75) for q in(-2.7,-.9,.9,2.7)],arch(4.8,3.0,9,True,0,16.4)])
    k.add(b,S1,T(0,.55,0,rx=pi/2))
    for w_,r_,y_ in((7.4,.16,-.52),(7.85,.13,-.62),(8.35,.11,-.60),(7.4,.16,.52)):k.add(mould(pointed(w_,.3,0,6.4),r_,y_),S3)
    for q in(-2.7,-.9,.9,2.7):k.add(mould(pointed(1.5,1.5,q,12.75,6),.075,-.60),S3);k.add(cyl(.09,1.5,8,0),DK,T(q-.80,-.62,12.75),T(q+.80,-.62,12.75))
    k.add(mould(pointed(5.1,3.0,0,16.4),.14,-.60),S3);k.add(mould(pointed(5.1,3.0,0,16.4),.14,.60),S3)
    for z,h_,d in((12.0,.32,.22),(15.75,.28,.20)):k.add(box(L,1.1+2*d,h_,.06,2),S3,T(0,0,z))
    # stone bars of the upper window
    for q in(-.8,.8):k.add(box(.17,.34,4.6,.03,1,z0=2.3),S3,T(q,0,16.4))
    for q in(-1.6,0,1.6):k.add(mould(pointed(1.6,.0,q,19.3,5)[1:-1],.075,0),S3)
    k.add(torus(.78,.09,20,6),S3,T(0,0,21.6,rx=pi/2))
    # the aisle: outer wall with a lancet window, floor-level bench, and a lean-to roof
    b=slab([(-L/2,0),(L/2,0),(L/2,11.2),(-L/2,11.2)],.9,0,holes=[arch(3.6,4.6,8,True,0,2.4)]);k.add(b,S1,T(0,7.9,0,rx=pi/2))
    for y in(6.95,7.95):k.add(mould(pointed(3.9,4.6,0,2.4),.12,y),S3)
    k.add(box(.15,.3,6.6,.03,1,z0=3.3),S3,T(0,7.45,2.4));k.add(box(L,.6,.5,.05,1),S2,T(0,6.7,.25));k.add(box(L,1.3,.34,.07,2),S3,T(0,7.5,11.2));k.add(box(L,1.2,.7,.05,1),S2,T(0,7.9,.35))
    k.add(surf(lambda u,v:V(((u-.5)*L,.5+7.6*v,14.1-2.7*v)),4,3),RF);k.add(surf(lambda u,v:V(((.5-u)*L,.5+7.0*v,11.2-.35*v)),4,3),S2)
    # flying buttress, one to each pier (half here, half from the next bay)
    X=L/2;k.add(box(1.5,2.5,12.6,.06,1,z0=6.3),S2,T(X,9.0,0));k.add(box(1.15,2.0,4.6,.05,1,z0=2.3),S1,T(X,8.9,12.6));k.add(box(1.8,2.8,.4,.08,2),S3,T(X,9.0,12.6));k.add(lathe([(.85,0),(.95,.2),(.55,.5),(.10,3.1),(.22,3.3),(.0,3.7)],4,20),S3,T(X,8.9,17.2,rz=pi/4))
    fl=[(.4+i/12*8.0,(lambda t:16.0+4.6*(1-t)**.0*(1-(t)**1.7))(i/12)) for i in range(13)];lo=[(a,b-1.0-1.6*sin(pi*i/12)*0-.0) for i,(a,b) in enumerate(fl)]
    under=[(.4+i/12*8.0,14.0+5.2*math.sqrt(max(0,1-(i/12)**2))*.86) for i in range(13)]
    k.add(slab([*[(a,21.0-(a-.4)/8*4.2) for a in(.4,8.4)],*[(a,b) for a,b in under[::-1]]],.7,0),S1,M.Translation((X-.35,0,0))@M.Rotation(pi/2,4,'Z')@M.Rotation(pi/2,4,'X')@T(0,0,0))
    # parapet
    k.add(box(L,1.5,.4,.08,2),S3,T(0,.1,24.6));k.add(box(.62,.35,.9,.05,1),S1,[T(-4.6+i*1.15,.55,25.15) for i in range(9)])
    return k
def vault():
    k=K();f=lambda t:math.sqrt(max(0,1-(min(1,abs(t))*.985)**2.3))
    zA=lambda y:15.2+9.2*f(y/HW);zB=lambda x:15.2+9.0*f(x/(L/2))
    k.add(surf(lambda u,v:V(((.5-u)*L,(v-.5)*2*HW,max(zA((v-.5)*2*HW),zB((u-.5)*L)))),12,36,ang=28),'#dcd2bf')
    for sx in(-1,1):
        k.add(tube([(sx*(L/2-.02)*1,y,zA(y)-.16) for y in np.linspace(-HW,HW,26)],.22,8,0,ang=70),S3)
        k.add(tube([(sx*q*L/2,q*HW,max(zA(q*HW),zB(q*L/2))-.12) for q in np.linspace(-1,1,28)],.17,7,0,ang=70),S3)
    k.add(tube([(x,0,24.2) for x in np.linspace(-L/2,L/2,8)],.14,7,0),S3);k.add(lathe([(.12,-.62),(.45,-.42),(.62,-.15),(.4,.05)],14,40),GD,T(0,0,24.35))
    for s in(-1,1):k.add(surf(lambda u,v,s=s:V(((u-.5)*L*s,s*(1-v)*(HW+1.2),24.7+9.6*v)),6,8),RF)
    k.add(tube([(x,0,34.35) for x in(-L/2,0,L/2)],.2,8,0),DK);k.add(box(.12,.2,.5,.02,1),DK,[T(-4.4+i*1.1,0,34.7) for i in range(9)])
    return k
def endwall(rose):
    k=K();W=HW+1.1;out=[(-W,0),(W,0),(W,25.),(0,35.4),(-W,25.)]
    if rose:h=[circle(7.4,40,0,12.2)]
    else:h=[];out=[(-W,0),*pointed(13.6,7.6,0,0,14)[::-1],(W,0),(W,25.),(0,35.4),(-W,25.)]
    k.add(slab(out,1.5,0,holes=h),S1,T(0,.75,0,rx=pi/2))
    if rose:
        for r,rr,y in((7.45,.30,-.8),(8.0,.20,-.86),(7.45,.30,.8),(8.1,.2,.86)):k.add(torus(r,rr,56,8),S3,T(0,y,12.2,rx=pi/2))
        k.add(torus(8.7,.10,56,6),GD,T(0,-.82,12.2,rx=pi/2))
        for x in np.linspace(-12.6,12.6,10):
            if abs(x)<9.4 and False:continue
            k.add(mould(pointed(1.9,1.6,x,.6,5),.10,-.80),S3);k.add(mould(pointed(1.9,1.6,x,.6,5),.10,.80),S3)
    else:
        for w_,r_,y in((13.7,.26,-.82),(14.5,.2,-.95),(15.3,.18,-1.0),(13.7,.26,.82),(14.5,.22,1.0),(15.4,.2,1.12)):k.add(mould(pointed(w_,7.6,0,0,14),r_,y),S3)
    for z in(12.0,25.):
        for s in(-1,1):
            w_=W-8.3 if z<20 and rose else W-7.6 if z<20 else W;k.add(box(w_,2.0,.4,.08,2),S3,T(s*(W-w_/2),0,z))
    for s in(-1,1): # corner turrets
        X=s*(W+.6);k.add(cyl(1.9,27.,8,0),S2,T(X,0,0,rz=pi/8))
        for z in(6,12,18,24):k.add(lathe([(1.95,-.2),(2.2,0),(2.2,.22),(1.95,.4)],8,20),S3,T(X,0,z,rz=pi/8))
        k.add(lathe([(2.3,0),(2.4,.4),(2.0,.7),(.16,8.6),(.38,8.9),(.36,9.2),(0,9.9)],8,20),RF,T(X,0,27,rz=pi/8));k.add(ball(.24,10,8),GD,T(X,0,37.2))
        k.add(tube([(0,0,0),(s*-W,0,0)],.2,6,0),S3,T(s*W,0,25.2)@M.Rotation(0,4,'Z')) if False else None
        k.add(tube([(s*W,-.0,25.3),(0,0,35.8)],.36,8,0),S3)
    k.add(box(.28,.28,2.2,.03,1,z0=1.1),GD,T(0,0,35.6));k.add(box(1.4,.28,.28,.03,1),GD,T(0,0,37.0));return k
def grave(v):
    k=K()
    if v==0:k.add(slab(arch(.8,.75,7,False),.17,.03),S2,T(0,.08,.1,rx=pi/2+.06));k.add(box(1.0,.42,.2,.04,1),DK,T(0,0,.06));k.add(torus(.2,.03,16,5),S3,T(0,-.10,.85,rx=pi/2))
    if v==1:k.add(box(.24,.20,1.7,.03,1,z0=.85),S2,T(0,0,.1));k.add(box(1.0,.20,.24,.03,1),S2,T(0,0,1.3));k.add(torus(.34,.055,20,6),S2,T(0,0,1.3,rx=pi/2));k.add(box(.9,.8,.3,.05,1),DK,T(0,0,.12))
    if v==2:k.add(box(1.0,2.2,.7,.05,2),S1,T(0,0,.4));k.add(box(1.25,2.45,.16,.05,2),S3,T(0,0,.82));k.add(box(1.3,2.5,.18,.05,1),DK,T(0,0,.08))
    return k
def lamppost():
    k=K();I='#2a2c30';k.add(lathe([(.24,0),(.24,.12),(.15,.22),(.12,.5),(.07,.62)],10,30),I);k.add(cyl(.055,3.1,8,0),I,T(0,0,.5));k.add(tube([(0,0,3.3),(.1,0,3.75),(.55,0,3.85),(.72,0,3.62)],.03,6),I);k.add(lathe([(.02,.34),(.22,.16),(.20,.10),(.17,-.28),(.09,-.36),(0,-.38)],6,20),'#ffd9a0',T(.72,0,3.28));k.add(lathe([(.03,.36),(.25,.17),(.22,.12)],6,20),I,T(.72,0,3.29))
    for i in range(6):k.add(tube([(.21*cos(i*pi/3),.21*sin(i*pi/3),.12),(.17*cos(i*pi/3),.17*sin(i*pi/3),-.28)],.014,4),I,T(.72,0,3.28))
    return k
def cypress(seed,lite=0):
    R.seed(seed);k=K();G=['#27401f','#34552a','#1e341b','#41632f'];H_=8.5
    k.add(tube([(0,0,0),(.05,0,2),(0,0,H_*.9)],lambda t,a:.16*(1-t)+.02,7),'#4b3a2a')
    leaf=surf(lambda u,v:V(((u-.5)*.30*(1-v)**.6*(.4+v*1.2),.05*sin(u*pi),v*.95)),2,2)
    for i in range(110 if lite else 1150):
        t=rnd(.03,1)**.85;z=.5+t*(H_-.7);r=1.02*(1-t)**.62*min(1,(z)/1.6+.25)*rnd(.55,1.05);a=rnd(0,6.283);k.add(leaf,G[R.randrange(4)],T(r*cos(a),r*sin(a),z-.4,rz=a+pi/2+rnd(-.6,.6))@M.Rotation(-rnd(.05,.42),4,'X')@M.Scale(rnd(.7,1.25)*(2.9 if lite else 1)*(1-.62*max(0,t-.45)/.55),4))
    return k
if __name__=='__main__':
    only=sys.argv[1].split(',') if len(sys.argv)>1 else None;J=dict(abay=(bay,2600,1.7,5.),avault=(vault,700,1.6,6.),arose=(lambda:endwall(1),1500,1.8,5.),awest=(lambda:endwall(0),1500,1.8,5.),grave0=(lambda:grave(0),60,.5,1.5),grave1=(lambda:grave(1),70,.5,1.5),grave2=(lambda:grave(2),60,.6,1.5),alamp=(lamppost,140,0,1.5),cyp0=(lambda:cypress(1),420,0,1.2),cyp1=(lambda:cypress(2),420,0,1.2))
    try:OUT=pickle.load(open('abbey_k.pkl','rb'))
    except Exception:OUT={}
    for n,(f,far_,e,ao) in J.items():
        if only and n not in only:continue
        reset();print(n,flush=True);k=f();OUT[n]=finish(k,far_,e,ao,ground=n not in('avault',),lite=cypress(int(n[3])+1,1) if n[:3]=='cyp' else None)
    pickle.dump(OUT,open('abbey_k.pkl','wb'));look({k:OUT[k] for k in (only or J)},'/tmp/lk.jpg')
