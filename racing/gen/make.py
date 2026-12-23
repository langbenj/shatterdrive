# From a circuit and a description to a finished track file
from base import *
import pickle
class Track:
    def __init__(s,T,J,seed=3,grip=60,fast=(),marg=2.2,bankk=9.):
        s.T=T;s.J=J;s.n=T['n'];s.rng=np.random.default_rng(seed);s.props={};s.solid=[];s.lamps=[];s.glow=[];s.fest=[];s.spots=[];s.stands=[];s.obst=[];s.pads=[];s.busy=np.zeros((N,N),bool);s.fast=list(fast);s.posts=[]
        s.ramp=ramps(T,J);s.yr=T['y']+s.ramp;b=np.clip(T['cur']*bankk,-.26,.26);s.bank=gf(gf(b,10,mode='wrap'),8,mode='wrap')
        s.R,s.I,s.IN=paint(T['x'],T['z'],s.yr,T['w'],s.bank,0,marg,N,H);s.bi,s.lat,s.dist,s.al=refine(T,s.I,s.IN);s.inside=(s.IN>=0);s.edge=np.where(s.inside,np.abs(s.lat)-T['w'][s.bi],s.R);s.marg=marg
        # smooth heights along the road by how far past the sample we are
        nx=(s.bi+1)%s.n;pv=(s.bi-1)%s.n;f=np.abs(s.al);s.ry=np.where(s.al>=0,s.yr[s.bi]*(1-f)+s.yr[nx]*f,s.yr[s.bi]*(1-f)+s.yr[pv]*f)+np.clip(s.lat,-T['w'][s.bi]-3,T['w'][s.bi]+3)*s.bank[s.bi]
        s.by=T['y'][s.bi]+np.clip(s.lat,-T['w'][s.bi]-3,T['w'][s.bi]+3)*s.bank[s.bi]*0
    def level(s,sg=((3,1),(7,.08),(16,.004),(40,1e-4),(110,2e-6)),y=None):
        T=s.T;num=np.zeros((N,N));den=np.zeros((N,N));i=np.clip(np.rint(T['z']+H).astype(int),0,N-1);j=np.clip(np.rint(T['x']+H).astype(int),0,N-1);np.add.at(num,(i,j),T['y'] if y is None else y);np.add.at(den,(i,j),1);A=0;B=0
        for q,w in sg:A=A+w*G2(num,q)*q*q;B=B+w*G2(den,q)*q*q
        return A/np.maximum(B,1e-30)
    def P(s,i,lat=0):i=int(i)%s.n;T=s.T;return T['x'][i]-T['tz'][i]*lat,T['z'][i]+T['tx'][i]*lat
    def ang(s,i):i=int(i)%s.n;return float(np.arctan2(-s.T['tx'][i],-s.T['tz'][i]))
    def ground(s,h):s.h=h;s.gh=gh_(h);gz,gx=np.gradient(G2(h,.45));s.ny=1/np.sqrt(gx*gx+gz*gz+1);s.NX=-gx*s.ny;s.NZ=-gz*s.ny;s.slope=1-s.ny
    def at(s,a,x,z):return a[np.clip(np.rint(np.asarray(z)+H).astype(int),0,N-1),np.clip(np.rint(np.asarray(x)+H).astype(int),0,N-1)]
    def put(s,k,x,z,sc=1,ry=None,dy=0,rx=0,rz=0,y=None):
        s.props.setdefault(k,[]).append([round(float(x),2),round(float((s.gh(x,z) if y is None else y)+dy),2),round(float(z),2),round(float(sc),2),round(float(s.rng.random()*6.28 if ry is None else ry),2)]+([round(float(rx),2),round(float(rz),3)] if rx or rz else []))
    def lamp(s,x,y,z,R,c,I,aim=None,cone=-1.,glow=0):
        a=(0,0,0) if aim is None else np.array(aim,float)/np.linalg.norm(aim);s.lamps.append([x,y,z,R,c[0]*I,c[1]*I,c[2]*I,*a,cone])
        if glow:s.glow.append([round(float(v),2) for v in (x,y,z,glow,*c)])
    def festoon(s,i,la,up,sag,I,off=3,kd=0,c=(1,.60,.27),R=20):
        a=s.P(i,-la);b=s.P(i+off,la);ya=s.gh(*s.P(i))+up;s.fest.append([round(float(v),2) for v in (a[0],ya,a[1],b[0],ya+.5,b[1],sag)]+[kd])
        for t in (.1,.36,.64,.9):s.lamp(a[0]+(b[0]-a[0])*t,ya-sag*4*t*(1-t)-.2,a[1]+(b[1]-a[1])*t,R,c,I)
    def edges(s,kind,skip=lambda i:False,la=1.7,out='tyrewall',tight=1/60,drop=9.):
        "a barrier each side, in four metre pieces, wherever there is no wall already"
        T=s.T;cu=gf(T['cur'],6,mode='wrap');m=s.n;cnt={}
        for q in(-1,1):
            L=T['w']+la;px=T['x']-T['tz']*q*L;pz=T['z']+T['tx']*q*L;g=s.gh(px,pz);ok=np.abs(g-(s.yr+s.bank*q*L))<.75;W=T['w']+3.6;lx=T['x']-T['tz']*q*W;lz=T['z']+T['tx']*q*W;wall=s.gh(lx,lz)-g>1.7
            see=ok&~wall&~np.array([skip(i) for i in range(m)]);D=np.r_[0,np.cumsum(np.hypot(np.diff(px),np.diff(pz)))];d=0.
            while d<D[-1]-4.05:
                i=int(np.searchsorted(D,d+2));i0,i1=int(np.searchsorted(D,d)),min(m-1,int(np.searchsorted(D,d+4)))
                if not see[i0:i1+1].all():d+=1;continue
                near=np.arange(i-12,i+13)%m;k=cu[near][np.argmax(np.abs(cu[near]))];o=np.sign(k)!=q and abs(k)>tight;kn=out if o else kind(i,q);ix,iz=T['tz'][i]*q,-T['tx'][i]*q;ry=float(np.arctan2(ix,iz));sl=float(np.arctan2(g[i1]-g[i0],np.hypot(px[i1]-px[i0],pz[i1]-pz[i0])))*(1 if np.cos(ry)*T['tx'][i]-np.sin(ry)*T['tz'][i]>0 else -1)
                if kn:s.put(kn,(px[i0]+px[i1])/2,(pz[i0]+pz[i1])/2,1,ry,y=(g[i0]+g[i1])/2,dy=-.03,rz=sl or 1e-3);cnt[kn]=cnt.get(kn,0)+1
                d+=4
        i=0
        while i<m:
            k=cu[i];q=-1 if k>0 else 1;W=T['w'][i]+3.1;x,z=s.P(i,q*W)
            if abs(k)>tight and not skip(i) and abs(s.gh(x,z)-s.yr[i])<1.6:
                fx,fz=-T['tx'][i]*.8+T['tz'][i]*q*.6,-T['tz'][i]*.8-T['tx'][i]*q*.6;s.put('chevron' if k>0 else 'chevronl',x,z,1.05,float(np.arctan2(fx,fz)),dy=-.05);s.lamp(x+fx*.5,s.gh(x,z)+1.8,z+fz*.5,10,(1,.36,.07),2.6);i+=11;continue
            i+=1
        print('edges',cnt)
    def crates(s,L,strings=True):
        for i,q in L:
            x,z=s.P(i,q);s.put('pinata',x,z,1,s.ang(i)+(s.rng.random()-.5)*.9,dy=-.01);s.lamp(x,s.gh(x,z)+3.0,z,9,(.25,1,.50),4)
    def finish(s,out,S,A,masks,models,info,laps,kerbn=5.,grip=60):
        T=s.T;E,D=light.bake(s.h,s.lamps);print('lamps',len(s.lamps),'max',E.max());o,v=racing(T['x'],T['z'],T['tx'],T['tz'],T['w'],grip);
        for a,b,m in s.fast:
            for i in range(a,b):v[i%s.n]=max(v[i%s.n],m)
        q=lambda a,k:[int(round(float(t)*k)) for t in a];road=dict(name='main',n=s.n,x=q(T['x'],50),z=q(T['z'],50),y=q(s.gh(T['x'],T['z']),50),w=q(T['w'],10),tx=q(T['tx'],1000),tz=q(T['tz'],1000),o=q(o,20),v=q(v,5))
        lim=np.ones(s.n,np.uint8);spans=[];i=0;sec=T['sec']
        while i<s.n:
            j=i
            while j<s.n and sec[j]==sec[i]:j+=1
            spans.append([str(sec[i]),i,j]);i=j
        I=dict(posts=s.posts,obst=s.obst,stands=s.stands,spots=s.spots,glow=s.glow,fest=s.fest,lim=[base64.b64encode(np.packbits(lim).tobytes()).decode()]*2,eye=[],N=N,WL=-99,ford=[-99,-99],roads=[road],spans=spans,props=s.props,solid=[[round(float(v),1) for v in q] for q in s.solid],glass=[],jumps=[[int(j[0]),j[1]] for j in s.J],cave=[0,0],lake=None,laps=laps,pads=s.pads,**info)
        print('lap at 60: %.0f s'%(1/np.minimum(v,62)).sum(),'slowest %.0f'%v.min());write(out,s.h,s.edge,s.lat,s.bi.astype(float),s.n/round(s.n/kerbn),s.NX,s.NZ,S,A,masks,E,D,I,models);s.o,s.v=o,v
    def preview(s,path,S=None,A=None,box=None):
        from PIL import Image
        L=np.array([-.5,.7,-.5]);c=np.clip(s.NX*L[0]+s.ny*L[1]+s.NZ*L[2],0,1)*(.35+.65*(1 if S is None else S))+.3*(1 if A is None else A);h=(s.h-s.h.min())/(np.ptp(s.h)+1e-6);r=np.dstack([c*(.35+.6*h),c*(.5+.3*h),c*(.75-.4*h)]);r[s.inside]=r[s.inside]*.6+np.array([.3,.28,.25])*c[s.inside][:,None]
        im=np.clip(r*255,0,255).astype(np.uint8)
        for k,L_ in s.props.items():
            for v in L_:
                i,j=int(v[2]+H),int(v[0]+H)
                if 0<=i<N and 0<=j<N:im[i,j]=dict(pinata=(60,255,90),stonewall=(255,255,255),tyrewall=(255,40,40),pew=(150,80,30)).get(k,(255,200,60))
        if box:im=im[box[1]+H:box[3]+H,box[0]+H:box[2]+H]
        Image.fromarray(im).resize((im.shape[1]*2,im.shape[0]*2),0).save(path)
