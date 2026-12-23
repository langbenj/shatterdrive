# Shared tools for the smaller circuits: a road given as points, land shaped round it (roads may cross above each other
# as long as the upper one is a gap you fly over), light, edges, and the file the game reads.
import numpy as np,json,zlib,base64,pickle
from numba import njit,prange
from scipy.ndimage import gaussian_filter as G2,gaussian_filter1d as gf
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree as cKD
from world import fbm,ss,noise
import light
N=1281;H=640;ax=np.arange(N)-H;X,Z=np.meshgrid(ax.astype(float),ax.astype(float))
def circuit(C,ysm=10,wsm=9):
    P=np.array([c[:3] for c in C],float);W=np.array([c[3] for c in C],float);SEC=[c[4] for c in C]
    d=np.linalg.norm(np.diff(np.vstack([P,P[:1]])[:,:2],axis=0),axis=1);t=np.r_[0,np.cumsum(d**.62)];cs=CubicSpline(t,np.vstack([P,P[:1]]),bc_type='periodic')
    u=np.linspace(0,t[-1],80001);q=cs(u);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))];L=l[-1];n=int(round(L));s=np.arange(n)*L/n
    uu=np.interp(s,l,u);q=cs(uu);x,z=q[:,0],q[:,1];m=lambda v,k:gf(np.interp(uu,t,np.r_[v,v[0]]),k,mode='wrap');y=m(P[:,2],ysm);w=m(W,wsm)
    D=lambda v:(np.roll(v,-1)-np.roll(v,1))/2;dx,dz=D(x),D(z);k=np.hypot(dx,dz);tx,tz=dx/k,dz/k;a=np.arctan2(tz,tx);da=np.angle(np.exp(1j*(np.roll(a,-1)-a)));cur=gf(da/(L/n),4,mode='wrap')
    ci=np.searchsorted(t,uu,side='right')-1;return dict(L=L,n=n,s=s,x=x,z=z,y=y,w=w,tx=tx,tz=tz,cur=cur,sec=np.array([SEC[i] for i in ci]))
def crossings(T,gap=3):
    k=cKD(np.c_[T['x'],T['z']]);n=T['n'];w=T['w'];out={}
    for i,j in k.query_pairs(2*w.max()+gap):
        g=abs(i-j);g=min(g,n-g)
        if g<70 or np.hypot(T['x'][i]-T['x'][j],T['z'][i]-T['z'][j])>w[i]+w[j]+gap:continue
        key=(i//60,j//60);out.setdefault(key,[]).append((i,j))
    return [(int(np.mean([a for a,_ in v])),int(np.mean([b for _,b in v])),len(v)) for v in out.values()]
@njit(parallel=True)
def paint(x,z,y,w,bank,lev,marg,N,H):
    # which road each metre belongs to: the lowest one whose bed covers it, or else the one whose edge is nearest
    n=len(x);R=np.full((N,N),1e3);I=np.zeros((N,N),np.int32);LA=np.full((N,N),99.);IN=np.full((N,N),-1,np.int32)
    for j in prange(N):
        for i in range(N):
            px=i-H;pz=j-H;b=1e3;bi=0;low=1e9;li=-1
            for k in range(n):
                dx=px-x[k];dz=pz-z[k]
                if abs(dx)>70 or abs(dz)>70:continue
                d=np.sqrt(dx*dx+dz*dz)-w[k]
                if d<b:b=d;bi=k
                if d<marg and y[k]<low-.6:low=y[k];li=k
            R[j,i]=b;I[j,i]=bi;IN[j,i]=li
    return R,I,IN
def refine(T,I,IN):
    n=T['n'];k=np.where(IN>=0,IN,I);best=np.full((N,N),1e9);bi=k.copy()
    for o in range(-9,10):
        q=(k+o)%n;d=(X-T['x'][q])**2+(Z-T['z'][q])**2;m=d<best;best=np.where(m,d,best);bi=np.where(m,q,bi)
    lat=-(X-T['x'][bi])*T['tz'][bi]+(Z-T['z'][bi])*T['tx'][bi];al=(X-T['x'][bi])*T['tx'][bi]+(Z-T['z'][bi])*T['tz'][bi];return bi,lat,np.sqrt(best),np.clip(al,-.5,.5)
def ramps(T,J,land=.5):
    n=T['n'];r=np.zeros(n)
    for a,h,run in J:
        d=(np.arange(n)-a+n/2)%n-n/2;up=(d<=0)&(d>-run);r[up]=np.maximum(r[up],h*np.clip(1+d[up]/run,0,1)**1.5);dn=(d>0)&(d<2.2);r[dn]=np.maximum(r[dn],h*(1-d[dn]/2.2)**1.2)
        if h<3:
            k=(d>=16)&(d<40);r[k]=np.maximum(r[k],h*land*np.sin(np.pi*(d[k]-16)/24)**1.5)
    return r
@njit(parallel=True)
def sunsky(h,lx,ly,lz,reach):
    n=h.shape[0];S=np.zeros((n,n),np.float32);A=np.zeros((n,n),np.float32);l=np.hypot(lx,lz);ux=lx/l;uz=lz/l;tt=ly/l
    for j in prange(n):
        for i in range(n):
            y=h[j,i]+.15;t=1.;m=1.
            while t<reach:
                x=i+ux*t;z=j+uz*t
                if x<1 or z<1 or x>n-2 or z>n-2:break
                a=int(x);b=int(z);u=x-a;v=z-b;g=h[b,a]*(1-u)*(1-v)+h[b,a+1]*u*(1-v)+h[b+1,a]*(1-u)*v+h[b+1,a+1]*u*v;c=(y+tt*t-g)/(t*.02+.10)
                if c<m:
                    m=c
                    if m<=-1:break
                t+=max(.7,t*.03)
            S[j,i]=max(0.,min(1.,(m+1)*.5));o=0.
            for k in range(16):
                c=np.cos(k*.3927+.2);q=np.sin(k*.3927+.2);e=0.;t=1.5
                while t<60.:
                    a=int(i+c*t);b=int(j+q*t)
                    if a<0 or b<0 or a>=n or b>=n:break
                    e=max(e,(h[b,a]-h[j,i])/t);t*=1.32
                o+=1-e/np.sqrt(1+e*e)
            A[j,i]=o/16
    return S,A
def gh_(h):
    def gh(x,z):
        x=np.clip(np.asarray(x)+H,0,N-1.001);z=np.clip(np.asarray(z)+H,0,N-1.001);i=x.astype(int);j=z.astype(int);u=x-i;v=z-j;return np.where(u+v<=1,h[j,i]*(1-u-v)+h[j,i+1]*u+h[j+1,i]*v,h[j+1,i+1]*(u+v-1)+h[j+1,i]*(1-u)+h[j,i+1]*(1-v))
    return gh
def racing(x,z,tx,tz,w,grip=60,top=92,brake=30,ks=(40,30,20,12,8,6),marg=3.):
    n=len(x);o=np.zeros(n);px,pz=-tz,tx
    for k in ks:
        for _ in range(60):
            A=x+px*o;B=z+pz*o;mx=(np.roll(A,k)+np.roll(A,-k))/2;mz=(np.roll(B,k)+np.roll(B,-k))/2;o+=.5*((mx-A)*px+(mz-B)*pz);o=np.clip(o,-(w-marg),w-marg)
    o=gf(o,5,mode='wrap');A=x+px*o;B=z+pz*o;D=lambda v:(np.roll(v,-1)-np.roll(v,1))/2;dx,dz=D(A),D(B);a=np.arctan2(dz,dx);cur=np.angle(np.exp(1j*(np.roll(a,-1)-a)))/np.hypot(dx,dz);cur=gf(cur,4,mode='wrap');v=np.minimum(top,np.sqrt(grip/np.maximum(np.abs(cur),1e-5)))
    for _ in range(2):
        for i in range(n-1,-1,-1):v[i]=min(v[i],np.sqrt(v[(i+1)%n]**2+2*brake))
    return o,v
def pack(M): # models: name -> [(v,n,ao,t[,col]) near, far]
    blob=[];meta={}
    for k,L in M.items():
        meta[k]=[]
        for v,nn,a,t,*col in L:
            lo,hi=v.min(0),v.max(0);q=np.round((v-lo)/(hi-lo+1e-9)*65535).astype('<u2');at0=sum(map(len,blob))
            blob+=[q.tobytes(),np.c_[np.round(nn*127).astype(np.int8),np.round(a*127).astype(np.int8)].tobytes(),*([np.round(np.clip(col[0],0,1)**.5*255).astype(np.uint8).tobytes()+b'\0'*(-3*len(v)%4)] if col else []),t.astype('<u4' if len(v)>65535 else '<u2').tobytes()];pad=-sum(map(len,blob))%4;blob.append(b'\0'*pad);meta[k].append(dict(at=at0,nv=len(v),nt=len(t),lo=lo.round(3).tolist(),hi=hi.round(3).tolist(),**(dict(col=1) if col else {})))
    return b''.join(blob),meta
def write(out,h,edge,lat,prg,kerbn,NX,NZ,S,A,masks,EE,DD,info,models):
    h16=np.clip(np.rint(h/.004),0,65535).astype(np.int64);d=np.diff(h16,axis=1,prepend=0);d2=d.copy();d2[1:]-=d[:-1];w_=lambda q:np.where(q>=32768,q-65536,np.where(q<-32768,q+65536,q));zig=lambda q:((q<<1)^(q>>63)).astype(np.uint16);zz=zig(w_(w_(d2)))
    enc=lambda v:np.clip(np.rint(127.5+127.5*np.sign(v)*np.sqrt(np.abs(v))),0,255).astype(np.uint8);q8=lambda v:np.clip(np.rint(v*255),0,255).astype(np.uint8)
    ns=np.stack([enc(NX),enc(NZ),q8(S),q8(A)]);ns2=np.stack([q8(m) for m in masks]);e16=np.clip(np.rint((np.clip(edge,-39,120)+40)*400),0,65535).astype(np.int64);la=np.clip(np.rint((np.clip(lat,-59,100)+60)*400),0,65535).astype(np.int64);kerb=(127.5+127.5*np.sin(2*np.pi*prg/kerbn)).astype(np.uint8)
    dl=lambda a:zig(w_(np.diff(a,axis=1,prepend=0)));split=lambda a:(a&255).astype(np.uint8).tobytes()+(a>>8).astype(np.uint8).tobytes();db=lambda a:np.diff(a.astype(np.int16),axis=-1,prepend=0).astype(np.uint8).tobytes()
    el=np.clip(np.rint(255*np.sqrt(EE/24)),0,255).astype(np.uint8);dq=np.where(el.max(2)>0,1,0);dd=np.stack([np.clip(np.rint(DD[...,k]*127+128),0,255)*dq+128*(1-dq) for k in (0,2)]).astype(np.uint8)
    raw=split(zz)+split(dl(e16))+split(dl(la))+db(kerb)+b''.join(db(c) for c in ns)+b''.join(db(c) for c in ns2)+b''.join(db(el[...,k]) for k in range(3))+b''.join(db(c) for c in dd)
    z=zlib.compress(raw,9);b,meta=pack(models);zb=zlib.compress(b,9);info['rocks']=meta
    js='raceData('+json.dumps(info,separators=(',',':'),default=float)+',"'+base64.b64encode(z).decode()+'","'+base64.b64encode(zb).decode()+'")';open(out,'w').write(js);print(out,'%.2f MB maps %.2f models %.2f'%(len(js)/1e6,len(z)/1e6,len(zb)/1e6),{k:len(v) for k,v in info['props'].items()})
def plot(T,path,h=None,marks=()):
    from PIL import Image,ImageDraw
    S=3.;x0,z0=T['x'].min()-40,T['z'].min()-40;W_,H_=int((np.ptp(T['x'])+80)*S),int((np.ptp(T['z'])+80)*S);im=Image.new('RGB',(W_,H_),(24,26,34));d=ImageDraw.Draw(im);f=lambda x,z:((x-x0)*S,(z-z0)*S);lo,hi=T['y'].min(),T['y'].max()
    for i in np.argsort(T['y']):
        a,b=f(T['x'][i],T['z'][i]);r=T['w'][i]*S;t=(T['y'][i]-lo)/(hi-lo+1e-6);d.ellipse([a-r,b-r,a+r,b+r],fill=(int(60+190*t),int(120+60*t),int(230-190*t)))
    for i in range(0,T['n'],50):d.text(f(T['x'][i]-6,T['z'][i]-4),'%d/%.0f'%(i,T['y'][i]),fill='white')
    for m in marks:d.rectangle([*f(m[0],m[1]),*f(m[2],m[3])],outline='#ff60a0',width=3)
    im.save(path)
