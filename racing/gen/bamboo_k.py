# Bamboo, a gate, and the low fences, all modelled in Blender
from kit import *
import pickle,sys
GR=['#5f7a2c','#76903a','#8aa24a','#4f6b28','#9aa85a'];LF=['#6d9a2e','#86b03a','#57822a','#a2bf52','#4a7026','#b9b65a']
def cane(k,x,y,h,r,lean,bend,az,seg,sides,c,nodes=True):
    n=seg;P=[]
    for i in range(n+1):
        t=i/n;d=lean*t+bend*t**3.2;P.append((x+cos(az)*d,y+sin(az)*d,h*(t-.10*(bend/6)*t**3)))
    k.add(tube(P,lambda t,a:r*(1-.62*t**1.6),sides,0,cap=False,ang=80),c)
    if nodes:
        C_=[V(p) for p in P];m=int(h/.42)
        for j in range(2,m,1):
            t=j/m;f=t*n;i=min(n-1,int(f));p=C_[i].lerp(C_[i+1],f-i);d=(C_[i+1]-C_[i]).normalized()
            if p.z>7.5:break
            k.add(NODE,'#c4c79a' if j%2 else '#b3b884',M.Translation(p)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@M.Scale(r*(1-.62*t**1.6)/.05,4))
    return P
def clump(seed,n,h0,h1,r0,r1,lite=0,spread=1.25,leaves=2300):
    global NODE
    R.seed(seed);k=K();NODE=lathe([(.050,-.012),(.0585,-.004),(.0585,.004),(.050,.012)],7,80,cap=False);tips=[]
    for i in range(n):
        a=rnd(0,6.283);q=spread*math.sqrt(rnd(0,1));h=rnd(h0,h1);r=rnd(r0,r1);az=rnd(0,6.283);x,y=q*cos(a),q*sin(a)
        P=cane(k,x,y,h,r,rnd(.1,.55),rnd(.35,1.9),az,3 if lite else 11,3 if lite else 7,GR[R.randrange(5)],not lite);tips.append(P)
    # leaves hang in sprays off thin side branches, most of them high up
    blade=surf(lambda u,v:V(((u-.5)*.066*sin(pi*min(1,.12+v*.95)),v*.38,-.16*v*v)),1,2,180) if not lite else surf(lambda u,v:V(((u-.5)*.30*(1-abs(v-.4)),v*.92,-.32*v*v)),1,2,180)
    m=420 if lite else leaves;sp=1 if lite else 6
    for s in range(m//sp):
        P=tips[R.randrange(len(tips))];t=.34+.66*rnd(0,1)**.55;f=t*(len(P)-1);i=min(len(P)-2,int(f));p=V(P[i]).lerp(V(P[i+1]),f-i);a=rnd(0,6.283);l=rnd(.25,1.25)*(1.15-.5*t);b=p+V((cos(a)*l,sin(a)*l,rnd(-.05,.35)*l))
        if not lite and s%3==0:k.add(tube([tuple(p),tuple(p.lerp(b,.5)+V((0,0,.05))),tuple(b)],.006,3,0,cap=False),'#7c8a44')
        for q in range(sp):
            c=p.lerp(b,rnd(.35,1.05));k.add(blade,LF[R.randrange(6)],M.Translation(c)@M.Rotation(a-pi/2+rnd(-1.1,1.1),4,'Z')@M.Rotation(-rnd(.1,.9),4,'X')@M.Rotation(rnd(-.7,.7),4,'Y')@M.Scale(rnd(.75,1.3),4))
    return k
def torii():
    k=K();RD='#b3271a';BK='#17161a';W=12.6
    for s in(-1,1):
        k.add(tube([(s*(W+.75),0,0),(s*(W+.35),0,5),(s*W,0,10.4)],lambda t,a:.62-.10*t,22,0,ang=80),RD);k.add(lathe([(.86,0),(.86,.9),(.80,1.0),(.66,1.06)],22,40),BK,T(s*(W+.74),0,0));k.add(lathe([(.70,0),(.74,.05),(.74,.22),(.66,.3)],22,40),BK,T(s*W,0,10.1))
        for q in(-1,1):k.add(tube([(s*(W+.55),q*2.1,0),(s*(W+.4),q*1.95,4.4)],.30,14,0),RD);k.add(box(.5,.5,.16,.03,1),BK,T(s*(W+.4),q*1.95,4.45))
        k.add(box(.40,4.9,.52,.03,1),RD,T(s*(W+.45),0,3.3))
    k.add(box(2*W+3.2,.52,.86,.03,1),RD,T(0,0,8.3));k.add(box(1.0,.36,1.4,.03,1),RD,T(0,0,9.4))
    f=lambda x:10.75+.95*abs(x/(W+3.4))**2.6
    k.add(tube([(x,0,f(x)) for x in np.linspace(-W-3.2,W+3.2,29)],1,sect=[(-.42,-.42),(.42,-.42),(.50,.30),(-.50,.30)],sm=0,ang=30),RD);k.add(tube([(x,0,f(x)+.62) for x in np.linspace(-W-3.7,W+3.7,31)],1,sect=[(-.60,-.28),(.60,-.28),(.78,.22),(-.78,.22)],sm=0,ang=30),BK)
    k.add(box(1.5,.20,1.7,.04,1),BK,T(0,-.42,9.45));k.add(box(1.2,.22,1.4,.02,1),'#caa03a',T(0,-.45,9.45))
    # straw rope with paper streamers
    k.add(tube([(x,-.55,7.65-.75*(1-(x/W)**2)) for x in np.linspace(-W+.2,W-.2,30)],lambda t,a:(.10+.13*sin(pi*t))*(1+.16*sin(a*3+t*160)),9,0,ang=180),'#c9a65a')
    for x in(-7.5,-3.8,0,3.8,7.5):
        for j in range(3):k.add(box(.36,.02,.44,.0,1),'#f4f0e6',T(x+(.16 if j%2 else -.05),-.6,6.75-.75*(1-(x/W)**2)-j*.40))
    return k
def fence():
    k=K();R.seed(4);tie='#1c1a16'
    for z,r in((.30,.045),(.72,.045),(1.14,.050)):
        for y in(-.055,.055):k.add(tube([(-2.02,y,z),(0,y,z+.006),(2.02,y,z)],r*.8,7,0),GR[R.randrange(5)])
    for i in range(14):x=-1.88+i*.29;k.add(tube([(x,0,0),(x+rnd(-.01,.01),0,1.32+rnd(-.05,.05))],.036,7,0),GR[R.randrange(5)]);[k.add(box(.085,.19,.05,.0,1),tie,T(x,0,z)) for z in(.72,1.14) if i%2]
    for x in(-1.95,0,1.95):k.add(cyl(.085,1.5,9,0),'#6b5a34',T(x,0,0));k.add(lathe([(.09,0),(.10,.02),(.05,.07)],9),'#4c3f24',T(x,0,1.5))
    return k
def fern(lite=0):
    R.seed(9);k=K();fr=surf(lambda u,v:V(((u-.5)*.26*(1-v)**.7*(1+.5*abs(math.sin(v*22))),v*.95,.42*math.sin(v*2.2)-.30*v*v)),2,3 if lite else 7,120)
    for i in range(7 if lite else 15):k.add(fr,['#3f6a26','#548232','#6a9440'][i%3],T(0,0,.03,rz=i*2.39996,s=rnd(.7,1.15))@M.Rotation(rnd(-.1,.35),4,'X'))
    return k
if __name__=='__main__':
    only=sys.argv[1].split(',') if len(sys.argv)>1 else None
    J=dict(bam0=(lambda:clump(1,9,13,17.5,.052,.074),lambda:clump(1,9,13,17.5,.052,.074,1),2.2),bam1=(lambda:clump(2,11,12,16.5,.048,.068),lambda:clump(2,11,12,16.5,.048,.068,1),2.2),bam2=(lambda:clump(3,8,7.5,11.5,.032,.048,leaves=1500),lambda:clump(3,8,7.5,11.5,.032,.048,1),2.0),torii=(torii,None,3.),bfence=(fence,None,.9),fern=(fern,lambda:fern(1),.6))
    try:OUT=pickle.load(open('bamboo_k.pkl','rb'))
    except Exception:OUT={}
    for n,(f,l,ao) in J.items():
        if only and n not in only:continue
        reset();print(n,flush=True);OUT[n]=finish(f(),dict(torii=700,bfence=170).get(n,400),1.2 if n=='torii' else 0,ao,lite=l and l())
    pickle.dump(OUT,open('bamboo_k.pkl','wb'));look({k:OUT[k] for k in (only or J)},'/tmp/lb.jpg')
