# Glass Canyon: the circuit itself. x east, z south, y up, metres.
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d as gf
#   x     z     y   half-width  section
C=[(-470,612,14,14,'start'),(-290,612,14,14,'start'),(-90,608,14,14,'start'),(110,602,15,13,'start'),
(290,590,17,12.5,'dune'),(450,602,21,12.5,'dune'),(585,560,25,13,'dune'),(610,455,28,13,'dune'),(520,390,27,12.5,'dune'),(395,415,24,12,'dune'),
(285,375,21,12.5,'dune'),(290,275,20,12.5,'dune'),(405,235,19,12,'dune'),(530,265,18,12,'dune'),(650,215,17,12.5,'bones'),(655,100,16,12.5,'bones'),
(540,60,15,12,'bones'),(420,80,15,12,'bones'),(300,30,17,11.5,'climb'),(300,-75,22,11.5,'climb'),(420,-120,28,11.5,'climb'),(550,-110,34,11.5,'climb'),
(645,-180,41,12.5,'climb'),(600,-275,48,12.5,'climb'),(475,-285,54,11.5,'climb'),(355,-305,60,11.5,'climb'),(300,-400,66,12.5,'climb'),(370,-485,71,12.5,'climb'),
(395,-585,75,12,'mesa'),(290,-655,78,12,'mesa'),(140,-640,80,12,'mesa'),(0,-590,81,12,'mesa'),(-105,-560,81,12,'leap'),(-200,-490,83,13,'leap'),(-296,-404,73,13,'leap'),(-385,-322,59,13,'leap'),
(-475,-235,54,12,'slot'),(-590,-215,47,11.5,'slot'),(-672,-300,39,11.5,'slot'),(-640,-420,31,11,'slot'),(-530,-490,24,10.5,'slot'),(-405,-500,18,10.5,'slot'),
(-300,-412,14,10.5,'slot'),(-205,-325,13,10.5,'slot'),(-75,-305,13,11,'slot'),(5,-225,12,12,'slot'),(-60,-140,11,12,'slot'),(-190,-155,10,11,'slot'),
(-320,-120,9,11,'cave'),(-440,-55,7,11,'cave'),(-560,-35,6,11.5,'cave'),(-630,55,6,12,'cave'),(-560,140,7,12,'temple'),(-435,115,8,13,'temple'),(-310,65,9,13,'temple'),(-180,75,9,13,'temple'),
(-50,30,10,12.5,'temple'),(75,50,11,12.5,'temple'),(120,150,11,12.5,'oasis'),(35,232,10,12.5,'oasis'),(-85,232,9,12,'oasis'),(-198,285,9,12,'oasis'),
(-145,378,10,12.5,'oasis'),(-10,372,11,12,'oasis'),(100,410,12,12.5,'oasis'),(60,495,13,12.5,'oasis'),(-90,492,13,12,'oasis'),(-250,450,13,12,'oasis'),(-420,430,13,12,'oasis'),(-585,455,14,12.5,'oasis'),(-640,545,14,13.5,'start'),(-575,608,14,14,'start')]
SC=.80
# other ways round: leave the main road near a, rejoin near b. Points between; w = half-width
ALT=dict(
 crest=dict(a=(420,410),b=(450,244),pts=[(362,328,27)],w=9),       # over the dune inside the hairpin: short, steep, a blind jump
 mine=dict(a=(-165,-318),b=(-135,-150),pts=[(-105,-238,12)],w=7.5),   # an old mine working through the rock inside the hairpin
 causeway=dict(a=(-400,102),b=(70,48),pts=[(-300,150,8),(-165,172,8),(-30,135,9)],w=11.5), # round the temple instead of through it: longer, open, boost pads
 lagoon=dict(a=(20,497),b=(-470,433),pts=[(-95,548,11),(-225,528,10),(-355,500,10)],w=11)) # along the water's edge
P=np.array([c[:3] for c in C],float);P[:,:2]*=SC;P[:,2]*=.92;W=np.array([c[3] for c in C],float);SEC=[c[4] for c in C]
def build(step=1.0):
    d=np.linalg.norm(np.diff(np.vstack([P,P[:1]])[:,:2],axis=0),axis=1);t=np.r_[0,np.cumsum(d**.72)];cs=CubicSpline(t,np.vstack([P,P[:1]]),bc_type='periodic')
    u=np.linspace(0,t[-1],80001);q=cs(u);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))];L=l[-1];n=int(round(L/step));s=np.arange(n)*L/n
    uu=np.interp(s,l,u);q=cs(uu);x,z=q[:,0],q[:,1];m=lambda v,k:gf(np.interp(uu,t,np.r_[v,v[0]]),k,mode='wrap');y=m(P[:,2],24);w=m(W,18)
    D=lambda v:(np.roll(v,-1)-np.roll(v,1))/2;dx,dz=D(x),D(z);k=np.hypot(dx,dz);tx,tz=dx/k,dz/k;a=np.arctan2(tz,tx);da=np.angle(np.exp(1j*(np.roll(a,-1)-a)));cur=gf(da/(L/n),5,mode='wrap')
    ci=np.searchsorted(t,uu,side='right')-1;return dict(L=L,n=n,s=s,x=x,z=z,y=y,w=w,tx=tx,tz=tz,cur=cur,sec=np.array([SEC[i] for i in ci]),ctl=np.interp(t[:-1],u,l))
def alts(T,step=1.0):
    from scipy.spatial import cKDTree
    k=cKDTree(np.c_[T['x'],T['z']]);out={}
    for n,a in ALT.items():
        i,j=[k.query(np.array(a[q])*SC)[1] for q in 'ab'];M=np.array([[p[0]*SC,p[1]*SC,p[2]*.92] for p in a['pts']]);A=[T['x'][i],T['z'][i],T['y'][i]];B=[T['x'][j],T['z'][j],T['y'][j]]
        Q=np.vstack([A,M,B]);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q[:,:2],axis=0),axis=1))];g=lambda i:[T['tx'][i],T['tz'][i],0]
        cs=CubicSpline(t,Q,bc_type=((1,g(i)),(1,g(j))));u=np.linspace(0,t[-1],4001);q=cs(u);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))];m=int(l[-1]/step);ss=np.linspace(0,l[-1],m);q=cs(np.interp(ss,l,u))
        dx,dz=np.gradient(q[:,0]),np.gradient(q[:,1]);h=np.hypot(dx,dz);tx,tz=dx/h,dz/h;aa=np.unwrap(np.arctan2(tz,tx));span=(j-i)%T['n'];e=np.minimum(ss,l[-1]-ss)
        out[n]=dict(x=q[:,0],z=q[:,1],y=gf(q[:,2],10,mode='nearest'),w=np.interp(e,[0,45],[9,a['w']]),tx=tx,tz=tz,cur=gf(np.gradient(aa)/(l[-1]/m),5),L=l[-1],n=m,sa=i,sb=j,prog=i+span*ss/l[-1],main=span)
    return out
if __name__=='__main__':
    T=build();c=np.abs(T['cur']);print('length %.0f'%T['L'],'min radius %.0f at %.0f'%(1/c.max(),T['s'][c.argmax()]))
    # rough lap time: corner speed from sideways grip, then speed up and brake
    v=np.minimum(50,np.sqrt(26/np.maximum(c,1e-5)));
    for _ in range(2):
        for i in range(T['n']):v[i]=min(v[i],np.sqrt(v[i-1]**2+2*11))
        for i in range(T['n']-1,-1,-1):v[i-1]=min(v[i-1],np.sqrt(v[i]**2+2*24))
    print('lap about %.0f s, average %.0f m/s, slowest %.0f'%((1/v).sum(),T['L']/(1/v).sum(),v.min()))
    # closest that two different bits of road come to each other
    from scipy.spatial import cKDTree
    k=cKDTree(np.c_[T['x'],T['z']]);bad=set()
    for i,j in k.query_pairs(52):
        g=abs(i-j);g=min(g,T['n']-g)
        if g>170:bad.add((i//40*40,j//40*40))
    print('close pairs',sorted(bad)[:20])
    from PIL import Image,ImageDraw
    AL=alts(T);print({n:(round(a['L']),int(a['main']),'r%.0f'%(1/np.abs(a['cur']).max())) for n,a in AL.items()})
    im=Image.new('RGB',(900,900),(30,26,24));d=ImageDraw.Draw(im);S=900/1280;f=lambda x,z:(x*S+450,z*S+450);col=dict(start='white',dune='#ffcf6a',bones='#e8e0d0',climb='#ff8a4a',mesa='#ff5a5a',leap='#5ad0ff',slot='#d0502a',cave='#b06aff',temple='#6affb0',oasis='#8ad06a')
    for i in range(0,T['n'],2):
        X,Y=f(T['x'][i],T['z'][i]);r=T['w'][i]*S;d.ellipse([X-r,Y-r,X+r,Y+r],fill=col[T['sec'][i]])
    for a in AL.values():
        for i in range(0,a['n'],2):
            X,Y=f(a['x'][i],a['z'][i]);r=a['w'][i]*S;d.ellipse([X-r,Y-r,X+r,Y+r],fill='#ff70c0')
    for i in range(0,T['n'],200):d.text(f(T['x'][i]+16,T['z'][i]-6),str(i),fill='yellow')
    im.save('/tmp/track.png')
